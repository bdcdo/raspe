"""Autos de infração do IBAMA, pela camada de dados abertos do PAMGIA.

Exemplo:
    >>> import raspe
    >>> ibama = raspe.scraper("ibama")
    >>> df = ibama.autos(pesquisa="carvão", uf="BA", data_inicio="2024-01-01")
"""

import json
import re
import unicodedata
import warnings
from datetime import date, datetime, timedelta
from typing import Any, Literal

import pandas as pd
import requests

from ..base_scraper import BaseScraper
from ..corpo_json import TRECHO, exigir_json, ler_json
from ..exceptions import APIError, ValidationError
from ..schemas.base import sem_caixa_nem_acento
from ..schemas.ibama import InputIbamaAutos, OutputIbamaAutos
from ..utils import nivel_de_pilha_fora_do_pacote

URL_AUTOS = (
    "https://pamgia.ibama.gov.br/server/rest/services/app_dadosabertos/adm_auto_infracao_p/FeatureServer/0/query"
)

# Coluna do raspe -> campo da camada.
_CAMPOS = {
    'id': 'seq_auto_infracao',
    'auto': 'num_auto_infracao',
    'serie': 'ser_auto_infracao',
    'processo': 'nu_processo_formatado',
    'situacao': 'des_status_formulario',
    'cancelado': 'sit_cancelado',
    'tipo': 'tipo_auto',
    'tipo_multa': 'tipo_multa',
    'valor': 'val_auto_infracao',
    'gravidade': 'gravidade_infracao',
    'descricao': 'des_auto_infracao',
    'codigo_infracao': 'cod_infracao',
    'infracao': 'des_infracao',
    'tipo_infracao': 'tipo_infracao',
    'enquadramento_administrativo': 'ds_enquadramento_administrativo',
    'enquadramento_nao_administrativo': 'ds_enquadramento_nao_administrativo',
    'enquadramento_complementar': 'ds_enquadramento_complementar',
    'data_auto': 'dat_hora_auto_infracao',
    'data_fato': 'dt_fato_infracional',
    'data_ciencia': 'dat_ciencia_autuacao',
    'tipo_pessoa': 'tp_pessoa_infrator',
    'nome_infrator': 'nome_infrator',
    'cnpj_infrator': 'cpf_cnpj_infrator',
    'uf': 'uf',
    'codigo_municipio': 'cod_municipio',
    'municipio': 'municipio',
    'latitude': 'num_latitude_auto',
    'longitude': 'num_longitude_auto',
    'biomas': 'ds_biomas_atingidos',
    'unidade_conservacao': 'unidade_conservacao',
    'operacao': 'operacao',
    'termos_apreensao': 'cd_termos_apreensao',
    'termos_embargo': 'cd_termos_embargos',
    'atualizado_em': 'ultima_atualizacao_relatorio',
}
_SIM_NAO = {"S": True, "N": False}
# Coluna de data -> se ela traz a hora.
_DATAS = {'data_auto': True, 'data_fato': False, 'data_ciencia': False, 'atualizado_em': True}

# Onze dígitos, com ou sem a pontuação do CPF, que o texto livre traz de muitas formas (123.456.789/09).
_CPF = re.compile(r"(?<!\d)\d{3}[.\s]?\d{3}[.\s]?\d{3}[-./\s]{0,3}\d{2}(?!\d)")
_CPF_PONTUADO = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")


def _texto_sql(texto: str) -> str:
    """O texto entre aspas simples, com as de dentro dobradas."""
    return "'" + texto.replace("'", "''") + "'"


def _contem_sql(campo: str, termo: str) -> str:
    """A condição de que ``campo`` traz ``termo``, como veio ou sem os acentos, sem contar a caixa."""
    # NFC: o texto copiado de PDF pode trazer o acento separado da letra, que a base não tem.
    composto = unicodedata.normalize("NFC", termo.strip()).upper()
    formas = dict.fromkeys([composto, sem_caixa_nem_acento(termo).upper()])
    condicoes = []
    for forma in formas:
        literal = re.sub(r"([\\%_])", r"\\\1", forma)
        condicoes.append(f"UPPER({campo}) LIKE {_texto_sql(f'%{literal}%')} ESCAPE '\\'")
    return "(" + " OR ".join(condicoes) + ")"


def _e_cpf(trecho: str) -> bool:
    """Diz se o trecho é CPF: pela pontuação ou, nas outras formas (que podem ser telefone), pelos verificadores."""
    if _CPF_PONTUADO.fullmatch(trecho):
        return True
    digitos = [int(d) for d in trecho if d.isdigit()]
    return all(
        sum(d * peso for d, peso in zip(digitos, range(n + 1, 1, -1))) * 10 % 11 % 10 == digitos[n] for n in (9, 10)
    )


def _sem_cpf(texto: str | None, documento: str = "") -> str | None:
    """O texto com os CPFs trocados por ``[CPF omitido]``.

    Args:
        texto: O texto, ou nulo.
        documento: O CPF do autuado, em dígitos, que sai também se os verificadores não fecham.

    Returns:
        str | None: O texto sem os CPFs.
    """
    def trocar(achado: re.Match[str]) -> str:
        do_autuado = re.sub(r"\D", "", achado[0]) == documento
        return "[CPF omitido]" if do_autuado or _e_cpf(achado[0]) else achado[0]

    return texto and _CPF.sub(trocar, texto)


def _sem_nome(texto: str, nome: str) -> str:
    """O texto com o nome trocado por ``[nome omitido]``, com qualquer espaço, acento ou caixa.

    Args:
        texto: O texto livre.
        nome: O nome a tirar. O de uma palavra só (JOSE, ou um ``-``) apagaria trechos comuns, e fica.

    Returns:
        str: O texto, com cada acento junto da letra (NFC) quando há troca.
    """
    palavras = sem_caixa_nem_acento(nome).split()
    # A expressão é nova a cada nome, e montá-la para todos levaria minutos na base inteira.
    if len(palavras) < 2 or palavras[0] not in sem_caixa_nem_acento(texto):
        return texto
    # Na forma NFD, o acento vem depois da letra.
    letras = ("".join(re.escape(letra) + "[\u0300-\u036f]*" for letra in palavra) for palavra in palavras)
    padrao = r"(?<!\w)" + r"\s+".join(letras) + r"(?!\w)"
    trocado = re.sub(padrao, "[nome omitido]", unicodedata.normalize("NFD", texto), flags=re.IGNORECASE)
    return unicodedata.normalize("NFC", trocado)


def _sem_pessoa(auto: dict[str, Any]) -> dict[str, Any]:
    """O auto sem o nome e o CPF do autuado que não é pessoa jurídica.

    O nome sai também da descrição. Nela e no nome da empresa (o do MEI leva o CPF do dono), os CPFs saem.
    O autuado sem tipo é tratado como pessoa física: a base não diz o que ele é.

    Args:
        auto: Os campos do auto, com os nomes da camada.

    Returns:
        dict: Uma cópia; o corpo da resposta, que :func:`~raspe.corpo_json.exigir_json` guarda, não muda.
    """
    nome, descricao = auto['nome_infrator'], auto['des_auto_infracao']
    documento = auto['cpf_cnpj_infrator']
    digitos = re.sub(r"\D", "", documento or "")
    if auto['tp_pessoa_infrator'] != "PJ" or len(digitos) == 11:
        if nome and descricao:
            descricao = _sem_nome(descricao, nome)
        nome = documento = None
    return {
        **auto,
        'nome_infrator': _sem_cpf(nome, digitos),
        'des_auto_infracao': _sem_cpf(descricao, digitos),
        'cpf_cnpj_infrator': documento,
    }


def _erro_no_corpo(corpo: Any) -> Any:
    """O ``error`` que a API manda com HTTP 200, ou ``None``."""
    return corpo.get('error') if isinstance(corpo, dict) else None


def _momento(ms: int | None, com_hora: bool) -> str | None:
    """Os milissegundos desde 1970 da camada como data (ou data e hora) no fuso UTC-3, que ela declara.

    A data fora dos anos 1 a 9999, erro de cadastro, sai nula.
    """
    if ms is None:
        return None
    try:
        momento = datetime(1970, 1, 1) + timedelta(milliseconds=ms, hours=-3)
    except OverflowError:
        return None
    return momento.isoformat(sep=" ", timespec="seconds") if com_hora else momento.date().isoformat()


class ScraperIbamaAutos(BaseScraper):
    """Raspador dos autos de infração do IBAMA (camada ``adm_auto_infracao_p``, do PAMGIA).

    Regras da API (ArcGIS REST), vistas ao vivo em 2026-12-30, com 715.260 autos na base:

    - A página tem no máximo 2.000 autos, também com ``maxRecordCountFactor`` (2,4 a 3,2 MB, em 0,5 a 1,5 s,
      até na posição 700.000). A base inteira são 358 páginas.
    - A resposta não traz o total: ``exceededTransferLimit`` diz só que há mais. O raspador pede a contagem num
      pedido à parte, e apenas quando a busca não coube na página 1.
    - ``LIKE`` diferencia caixa e acentos: ``desmatar`` acha 3.472 autos sem o ``UPPER`` e 41.312 com ele;
      ``VEGETAÇÃO`` acha 39.775, e ``VEGETACAO``, outros 7.587. O raspador busca o termo como veio e sem acentos.
    - O mesmo município aparece em maiúsculas sem acento e em minúsculas com acento (``CEARA-MIRIM`` e
      ``Ceará-Mirim``). O raspador pede antes as grafias do nome e busca por todas.
    - As datas vêm em milissegundos UTC, e as do filtro são lidas em UTC-3, sem horário de verão: os 66 autos
      do filtro de 10/06/2025 vão de 07:23 a 23:46 desse dia, em Brasília. Todo auto tem data.
    - ``seq_auto_infracao`` não se repete (708.005 em 708.005), e falta em 1% dos autos.
    - A consulta que a API recusa responde 200, com ``error`` no corpo. O erro de servidor que vier assim é
      tentado de novo, como o que vem no status.
    - Todo auto tem ``sit_cancelado``, ``S`` (26.295) ou ``N`` (688.965).
    - O IBAMA não oferece hoje a base em arquivo sem login: em 2026-12-27, ``dadosabertos.ibama.gov.br`` respondia
      403, com o aviso da mudança para o ``dados.gov.br``, cuja API respondia 401.
    - A base é refeita todo dia. A coleta que atravessa a atualização pode misturar as duas versões, e o
      raspador avisa.

    A API publica o nome e o CPF dos autuados. O raspador os tira de cada página antes de gravá-la (ver
    :func:`_sem_pessoa`): não estão no resultado nem nos arquivos de ``debug=True``.
    """

    schema_entrada = InputIbamaAutos
    schema_saida = OutputIbamaAutos
    coluna_id = 'id'
    unidade = "autos"

    # O máximo da API.
    ITENS_POR_PAGINA = 2000

    def __init__(self, debug: bool = True):
        super().__init__("IBAMA", debug)
        self.timeout = (10, 120)
        self.query_page_multiplier = self.ITENS_POR_PAGINA
        self.query_page_increment = -self.ITENS_POR_PAGINA
        # As grafias já pedidas, por município e UF.
        self._municipios: dict[tuple[str, str], list[str]] = {}
        # A condição da busca em curso, para a contagem.
        self._condicao = ""

    @property
    def api_base(self) -> str:
        return URL_AUTOS

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return 'JSON'

    @property
    def query_page_name(self) -> str:
        return 'resultOffset'

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'POST'

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Envia a consulta e passa ao status o erro que se repete e que a API manda com HTTP 200.

        Args:
            query_atual: Parâmetros da consulta.

        Returns:
            requests.Response: A resposta; com ``error`` de código 429 ou 5xx no corpo, esse é o status dela, e a
            base tenta de novo.
        """
        r = super()._set_r(query_atual)
        erro = _erro_no_corpo(exigir_json(r, self.nome_buscador)) if r.ok else None
        codigo = erro.get('code') if isinstance(erro, dict) else None
        if isinstance(codigo, int) and (codigo == 429 or 500 <= codigo < 600):
            r.status_code = codigo
        return r

    def _ler_resposta(self, r: requests.Response) -> dict[str, Any]:
        """O corpo da resposta, conferido.

        Args:
            r: Resposta da API.

        Returns:
            dict: O corpo decodificado.

        Raises:
            APIError: Se a API recusou a consulta, com status de erro ou com ``error`` no corpo.
        """
        self._levantar_se_recusada(r)
        corpo = exigir_json(r, self.nome_buscador)
        erro = _erro_no_corpo(corpo)
        if erro or not isinstance(corpo, dict):
            raise APIError(
                f"{self.nome_buscador}: a API recusou a consulta: {erro or r.text[:TRECHO]}",
                status_code=r.status_code,
                response_text=r.text,
            )
        return corpo

    def _consultar(self, **parametros: str) -> dict[str, Any]:
        """Faz um pedido à parte (a contagem ou as grafias de um município) e devolve o corpo."""
        return self._ler_resposta(self._request_with_retry({**parametros, 'f': 'json'}))

    def _grafias_do_municipio(self, municipio: str, uf: str) -> list[str]:
        """As grafias de um município na base.

        Args:
            municipio: Nome inteiro, em qualquer caixa, com ou sem acentos.
            uf: Sigla do estado, ou vazio.

        Returns:
            list[str]: As grafias que só diferem em caixa e acentos.

        Raises:
            ValidationError: Se a base não tem o município.
        """
        if (municipio, uf) not in self._municipios:
            procurado = sem_caixa_nem_acento(municipio)
            # O "_" casa um caractere qualquer: a letra que pode ter acento, em qualquer grafia.
            padrao = _texto_sql(re.sub("[AEIOUCN]", "_", procurado.upper()))
            corpo = self._consultar(
                where=f"UPPER(municipio) LIKE {padrao}" + (f" AND uf = '{uf}'" if uf else ""),
                outFields='municipio', returnDistinctValues='true', returnGeometry='false',
            )
            nomes = [item['attributes']['municipio'] for item in corpo['features']]
            self._municipios[municipio, uf] = sorted(n for n in nomes if sem_caixa_nem_acento(n) == procurado)
        grafias = self._municipios[municipio, uf]
        if not grafias:
            raise ValidationError(
                f"{self._metodo}: a base do IBAMA não tem auto no município {municipio!r}"
                f"{f' ({uf})' if uf else ''}; o filtro pede o nome inteiro."
            )
        return grafias

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta a consulta, em SQL, à camada.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD, e o processo, só em dígitos.

        Returns:
            dict: Parâmetros comuns a todas as páginas.

        Raises:
            ValidationError: Se a base não tem o município pedido.
        """
        condicoes = []
        if kwargs['pesquisa'].strip():
            condicoes.append(_contem_sql('des_auto_infracao', kwargs['pesquisa']))
        if (inicio := kwargs['data_inicio']) and inicio.strip():
            condicoes.append(f"dat_hora_auto_infracao >= DATE '{inicio}'")
        if (fim := kwargs['data_fim']) and fim.strip():
            # O auto tem hora: o último dia vai até a meia-noite seguinte. Depois de 9999-12-31 não há dia.
            ultimo = date.fromisoformat(fim)
            if ultimo < date.max:
                condicoes.append(f"dat_hora_auto_infracao < DATE '{ultimo + timedelta(days=1)}'")
        if kwargs['municipio']:
            grafias = self._grafias_do_municipio(kwargs['municipio'], kwargs['uf'])
            condicoes.append(f"municipio IN ({', '.join(map(_texto_sql, grafias))})")
        if kwargs['auto']:
            condicoes.append(f"UPPER(num_auto_infracao) = {_texto_sql(kwargs['auto'])}")
        for campo, valor in (
            ('uf', kwargs['uf']),
            ('num_processo', kwargs['processo']),
            ('tipo_infracao', kwargs['tipo_infracao']),
            ('tp_pessoa_infrator', kwargs['tipo_pessoa']),
            ('sit_cancelado', {True: "S", False: "N"}.get(kwargs['cancelado'])),
        ):
            if valor:
                condicoes.append(f"{campo} = {_texto_sql(valor)}")
        if kwargs['base_inteira'] and not condicoes:
            self.logger.info("Busca sem filtro: a base inteira tem cerca de 360 páginas")
            condicoes.append("1=1")
        self._condicao = " AND ".join(condicoes)
        return {
            'where': self._condicao,
            'outFields': ",".join(_CAMPOS.values()),
            'returnGeometry': 'false',
            'orderByFields': 'objectid',
            'resultRecordCount': self.ITENS_POR_PAGINA,
            'f': 'json',
        }

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas; a contagem só é pedida se a busca não coube na página 1.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: Número de páginas (0 sem resultados).

        Raises:
            APIError: Se a API recusar a consulta ou responder sem os autos ou a contagem.
        """
        corpo = self._ler_resposta(r0)
        total = len(corpo['features']) if 'features' in corpo else None
        if corpo.get('exceededTransferLimit'):
            total = self._consultar(where=self._condicao, returnCountOnly='true').get('count')
        if not isinstance(total, int):
            raise APIError(f"{self.nome_buscador}: resposta da API sem os autos ou sem a contagem")
        self._total_esperado = total
        return self._paginas_para(total, self.ITENS_POR_PAGINA)

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> Any:
        """Grava os autos da página, já sem o nome e o CPF de pessoas físicas.

        Args:
            r: Resposta da página.
            arquivo: Caminho do arquivo da página.

        Returns:
            Any: O corpo gravado.

        Raises:
            APIError: Se a API recusou a consulta desta página.
        """
        corpo = self._ler_resposta(r)
        autos = [{'attributes': _sem_pessoa(item['attributes'])} for item in corpo['features']]
        gravado = {**corpo, 'features': autos}
        with open(arquivo, "w", encoding="utf-8") as f:
            f.write(json.dumps(gravado, ensure_ascii=False))
        return gravado

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa se o IBAMA atualizou a base durante a coleta.

        Args:
            resultado: O que a coleta vai devolver.
            parametros: Os parâmetros validados.

        Warns:
            UserWarning: Se há linhas de mais de uma versão da base.
        """
        versoes = sorted(resultado['atualizado_em'].dropna().unique())
        if len(versoes) > 1:
            warnings.warn(
                f"{self.nome_buscador}: o IBAMA atualizou a base durante a coleta ({' e '.join(versoes)}), e o "
                "resultado pode ter autos faltando. Rode a busca de novo.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página, um auto por linha.

        Args:
            path: Caminho do arquivo JSON salvo.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            KeyError: Se a API deixou de mandar um campo.
        """
        registros = []
        for item in ler_json(path)['features']:
            campos = item['attributes']
            auto = {
                coluna: (valor.strip() or None) if isinstance(valor := campos[campo], str) else valor
                for coluna, campo in _CAMPOS.items()
            }
            auto['cancelado'] = _SIM_NAO.get(auto['cancelado'])
            for coluna, com_hora in _DATAS.items():
                auto[coluna] = _momento(auto[coluna], com_hora)
            registros.append(auto)
        df = pd.DataFrame(registros, columns=self.colunas)
        return df.astype({
            'id': 'Int64', 'codigo_municipio': 'Int64', 'cancelado': 'boolean',
            'valor': 'float64', 'latitude': 'float64', 'longitude': 'float64',
        })
