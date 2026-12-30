"""Raspador de processos legislativos do Senado Federal pela API oficial de Dados Abertos.

Consulta ``https://legis.senado.leg.br/dadosabertos/processo``, que devolve
JSON. A fonte é outra em relação a ``senado.legislacao()``: aquele lê a busca de
legislação (normas já publicadas) no portal; este lista os processos
legislativos (projetos de lei, PECs, requerimentos...) do Senado e do
Congresso Nacional, tenham virado norma ou não.

Exemplo:
    >>> import raspe
    >>> senado = raspe.scraper("senado")
    >>> df = senado.processos(pesquisa="telemedicina", ano=2020)
    >>> df[["identificacao", "ementa", "situacao_atual"]].head()
"""

import json
from datetime import date
from typing import Any, Literal

import pandas as pd
import requests

from ..base_scraper import BaseScraper
from ..exceptions import APIError, ValidationError
from ..schemas.senado_processos import InputSenadoProcessos, OutputSenadoProcessos

# Com um destes, a API devolve os processos encerrados e os em tramitação sem limitar o período.
_FILTROS_SEM_LIMITE_DE_PERIODO = ('ano', 'sigla_tipo', 'numero', 'id_autor', 'numero_norma', 'ano_norma')

# Coluna do DataFrame -> campo de cada processo na resposta da API. Estes vêm em todo processo.
_CAMPOS_OBRIGATORIOS = {
    'id': 'id',
    'codigo_materia': 'codigoMateria',
    'identificacao': 'identificacao',
    'ementa': 'ementa',
    'tipo_documento': 'tipoDocumento',
    'tipo_conteudo': 'tipoConteudo',
    'autoria': 'autoria',
    'casa_identificadora': 'casaIdentificadora',
    'ente_identificador': 'enteIdentificador',
    'data_apresentacao': 'dataApresentacao',
    'tramitando': 'tramitando',
}
# Estes a API só manda para parte dos processos; na falta, a coluna fica nula.
_CAMPOS_OPCIONAIS = {
    'apelido': 'apelido',
    'objetivo': 'objetivo',
    'situacao_atual': 'situacaoAtual',
    'data_situacao_atual': 'dataSituacaoAtual',
    'data_deliberacao': 'dataDeliberacao',
    'sigla_tipo_deliberacao': 'siglaTipoDeliberacao',
    'norma_gerada': 'normaGerada',
    'ultima_informacao_atualizada': 'ultimaInformacaoAtualizada',
    'data_ultima_atualizacao': 'dataUltimaAtualizacao',
    'url_documento': 'urlDocumento',
}


def _dispensa_periodo(parametros: dict[str, Any]) -> bool:
    """Diz se a busca tem um filtro com que a API não limita o período."""
    return any(parametros.get(nome) for nome in _FILTROS_SEM_LIMITE_DE_PERIODO)


def _hoje() -> str:
    """Devolve a data de hoje em YYYY-MM-DD (função própria para os testes fixarem o dia)."""
    return date.today().isoformat()


class ScraperSenadoProcessos(BaseScraper):
    """Raspador dos processos legislativos do Senado Federal, pela API de Dados Abertos.

    Regras da API, vistas ao vivo em 2026-11-16 e 2026-12-23:

    - Ela devolve a consulta inteira numa resposta só, sem paginação.
    - ``ano``, ``sigla_tipo``, ``numero``, ``id_autor``, ``numero_norma`` e ``ano_norma``
      dispensam o período: com um deles, a busca cobre qualquer intervalo e sai numa
      consulta só.
    - Sem nenhum deles, só com ``pesquisa`` (ou ``autor``) ela devolveria apenas os
      processos que ainda tramitam, e só com ``data_fim``, apenas os do ano anterior a
      essa data. Para o resultado não sair cortado sem aviso, ``raspar()`` exige então
      ``data_inicio``.
    - Também sem nenhum deles, o período de uma consulta não passa de um ano: com as duas
      datas mais distantes, a API responde 400; só com ``data_inicio``, ela corta o
      resultado em um ano, sem avisar. O raspador divide o período (até ``data_fim`` ou,
      sem ela, até hoje) em janelas seguidas de até ``MESES_POR_CONSULTA`` meses, faz uma
      consulta por janela e junta os processos sem repetir.
    - O assunto (``codAssuntoGeral`` e ``codAssuntoEspecifico``) não é filtro do
      raspador: os processos apresentados de 2022 em diante não têm essa classificação,
      e a busca voltaria vazia sem aviso. A descrição da situação (``situacao``) também
      não, porque a API ignora valor que não reconhece; use ``sigla_situacao``.
    """

    schema_entrada = InputSenadoProcessos
    schema_saida = OutputSenadoProcessos
    coluna_id = 'id'

    # Maior período que a API aceita numa consulta sem os filtros de _FILTROS_SEM_LIMITE_DE_PERIODO.
    MESES_POR_CONSULTA = 12

    def __init__(self, debug: bool = True):
        super().__init__("SENADO_PROCESSOS", debug)
        self.session.headers.update({"Accept": "application/json"})
        # A API admite 10 requisições por segundo; 1 s entre janelas basta.
        self.sleep_time = 1

        self._api_base = "https://legis.senado.leg.br/dadosabertos/processo"
        self._type = 'JSON'
        # A API não pagina: ver _set_query_atual.
        self._query_page_name = ''
        self._api_method = 'GET'

    @property
    def api_base(self) -> str:
        return self._api_base

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return self._type

    @property
    def query_page_name(self) -> str:
        return self._query_page_name

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return self._api_method

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros e recusa a busca que a API cortaria sem avisar.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados, com as datas em YYYY-MM-DD.

        Raises:
            ValidationError: Se algum parâmetro for inválido, se faltarem
                ``data_inicio`` e os filtros que dispensam o período (ver a
                docstring da classe), ou se o período até hoje começar no futuro.
        """
        kwargs = super()._validar_parametros(**kwargs)
        if _dispensa_periodo(kwargs):
            return kwargs
        if not kwargs.get('data_inicio'):
            filtros = ", ".join(f"'{nome}'" for nome in ('data_inicio', *_FILTROS_SEM_LIMITE_DE_PERIODO))
            raise ValidationError(
                f"{self._metodo} precisa de um destes filtros: {filtros}. Sem eles, a API do Senado "
                "só devolve os processos que ainda tramitam ou, com 'data_fim', os do ano anterior a ela."
            )
        if not kwargs.get('data_fim') and kwargs['data_inicio'] > _hoje():
            raise ValidationError(f"'data_inicio' ({kwargs['data_inicio']}) não pode ser posterior a hoje.")
        return kwargs

    def _dividir_busca(self, **kwargs) -> list[dict[str, Any]]:
        """Divide o período em janelas de até ``MESES_POR_CONSULTA`` meses, quando a API o limita.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            list[dict]: Com filtro que dispensa o período, a busca como veio. Sem ele,
            uma consulta por janela, de ``data_inicio`` até ``data_fim`` ou, sem ela, até hoje.
        """
        if _dispensa_periodo(kwargs):
            return [kwargs]
        return self._consultas_por_janela(
            kwargs, kwargs['data_inicio'], kwargs.get('data_fim') or _hoje(), self.MESES_POR_CONSULTA
        )

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta os parâmetros da consulta à API.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            dict: Parâmetros da consulta.
        """
        filtros = {
            'termo': kwargs.get('pesquisa'),
            'sigla': kwargs.get('sigla_tipo'),
            'ano': kwargs.get('ano'),
            'numero': kwargs.get('numero'),
            'autor': kwargs.get('autor'),
            'codigoParlamentarAutor': kwargs.get('id_autor'),
            'siglaSituacao': kwargs.get('sigla_situacao'),
            'siglaTipoDeliberacao': kwargs.get('sigla_tipo_deliberacao'),
            'casa': kwargs.get('casa'),
            'tipoNorma': kwargs.get('tipo_norma'),
            'numeroNorma': kwargs.get('numero_norma'),
            'anoNorma': kwargs.get('ano_norma'),
            'dataInicioApresentacao': kwargs.get('data_inicio'),
            'dataFimApresentacao': kwargs.get('data_fim'),
        }
        query = {nome: valor for nome, valor in filtros.items() if valor}
        # ``False`` também filtra: só a ausência do parâmetro traz os dois casos.
        tramitando = kwargs.get('tramitando')
        if tramitando is not None:
            query['tramitando'] = 'S' if tramitando else 'N'
        return query

    def _set_query_atual(self, query_real: dict[str, Any], pag: int) -> dict[str, Any]:
        """Devolve a consulta sem parâmetro de página, que a API não tem.

        Args:
            query_real: Parâmetros de :meth:`_set_query_base`.
            pag: Página pedida (sempre 1).

        Returns:
            dict: Cópia de ``query_real``.
        """
        return dict(query_real)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta 1 página se a resposta traz processos e 0 se a lista vem vazia.

        A resposta é interpretada aqui e de novo em :meth:`_parse_page`, a partir do
        arquivo gravado. Medido ao vivo em 2026-11-16 na janela de ano inteiro sem
        ``pesquisa`` (2019 e 2023, uns 5.500 processos, 4,7 MB): esta leitura leva
        0,03 a 0,04 s, contra 3 a 4 s da requisição, que é uma só por janela.

        Args:
            r0: Resposta da consulta.

        Returns:
            int: 1 com resultados, 0 sem.

        Raises:
            APIError: Se a API recusar a consulta (4xx), com a explicação que
                ela dá, ou se a resposta não for uma lista JSON.
        """
        self._levantar_se_recusada(r0)
        try:
            processos = r0.json()
        except ValueError:
            processos = None
        if not isinstance(processos, list):
            raise APIError(
                f"{self.nome_buscador}: a resposta da API não é a lista de processos esperada",
                status_code=r0.status_code,
                response_text=r0.text,
            )
        return 1 if processos else 0

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê a resposta JSON da API, um processo por linha.

        Args:
            path: Caminho do arquivo JSON salvo.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            KeyError: Se um processo vier sem um campo que a API manda sempre. A API
                mudou de formato, e :meth:`_parse_data` leva o erro a quem chamou.
        """
        with open(path, 'r', encoding='utf-8') as f:
            processos = json.load(f)

        registros = [
            {
                **{coluna: processo[campo] for coluna, campo in _CAMPOS_OBRIGATORIOS.items()},
                **{coluna: processo.get(campo) for coluna, campo in _CAMPOS_OPCIONAIS.items()},
            }
            for processo in processos
        ]
        return pd.DataFrame(registros, columns=self.colunas)
