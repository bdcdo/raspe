"""Base declarativa das tabelas das APIs de Dados Abertos da Câmara e do Senado.

Cada tabela é uma subclasse de :class:`APIScraper` que declara o nome, a raiz
da API, os schemas de entrada e de saída e as :class:`Rota` (endpoints) que
atende. A base cuida do resto:

- **id_* como filtro e como coluna.** A rota é escolhida pelo parâmetro de id
  que veio (``id_votacao``, ``id_proposicao``...). O id aceita valor ou lista (uma
  consulta por item) e volta como coluna, com o mesmo nome, em todas as linhas.
- **Paginação da Câmara** (``pagina`` e ``itens``), com o total do header
  ``X-Total-Count``, e conferência das linhas recebidas contra esse total.
- **Janela de período.** Onde a API limita o período de uma consulta, a busca é
  dividida em janelas; onde ela devolveria uma janela padrão sem avisar (sem
  data inicial), ``raspar()`` recusa a busca.
- **Leitura.** Objetos aninhados viram colunas com prefixo (``deputado_`` +
  ``siglaPartido`` = ``deputado_sigla_partido``), listas ficam na célula, e os
  nomes passam de camelCase a snake_case. As colunas e os tipos vêm do schema de
  saída: campo que o schema declara sem ``None`` e falta na resposta é erro.

Exemplo de tabela (``raspe.camara_votos()``)::

    class ScraperCamaraVotos(APIScraper):
        nome = "CAMARA_VOTOS"
        api_raiz = API_CAMARA
        schema_entrada = InputCamaraVotos
        schema_saida = OutputCamaraVotos
        rotas = {"id_votacao": Rota("/votacoes/{id}/votos")}

O passo a passo para acrescentar uma tabela está no ``CONTRIBUTING.md``.
"""

import glob
import os
import re
import types
import warnings
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import cache
from typing import Any, ClassVar, Literal, Union, get_args, get_origin
from urllib.parse import quote

import pandas as pd
import requests

from .base_scraper import BaseScraper
from .corpo_json import TRECHO, exigir_json, ler_json
from .exceptions import APIError, ValidationError
from .utils import nivel_de_pilha_fora_do_pacote

API_CAMARA = "https://dadosabertos.camara.leg.br/api/v2"
API_SENADO = "https://legis.senado.leg.br/dadosabertos"


@dataclass(frozen=True)
class Rota:
    """Um endpoint de uma tabela e as regras que a API impõe a ele.

    Atributos:
        caminho: Caminho na API, a partir de ``api_raiz``. A rota escolhida por um
            parâmetro de id leva ``{id}`` no lugar do valor.
        paginada: A API pagina a lista com ``pagina`` e ``itens`` e informa o total
            no header ``X-Total-Count`` (padrão da Câmara). Rota não paginada não
            recebe esses parâmetros: a Câmara responde 400 a eles nos sub-recursos.
        filtros: Parâmetro de ``raspar()`` -> parâmetro da API, para os filtros que a
            rota aceita. Parâmetro do schema fora daqui, com valor, é recusado.
        fixos: Parâmetros enviados em toda consulta, como a ordenação que mantém a
            paginação estável.
        meses_por_consulta: Maior distância entre ``data_inicio`` e ``data_fim`` que
            uma consulta aceita; o período maior sai em janelas desse tamanho.
        mesmo_ano: As duas datas de uma consulta precisam cair no mesmo ano; o
            período que atravessa anos sai numa consulta por ano.
        exige_periodo: Sem data inicial, a API devolve só uma janela padrão (os
            últimos meses, o ano corrente), sem avisar. ``raspar()`` exige
            ``data_inicio`` e, sem ``data_fim``, vai até hoje.
        coluna_data: Coluna com o dia do registro (YYYY-MM-DD), para a rota cujo
            filtro deixa de fora parte do último dia do período (as votações da
            Câmara tratam ``dataFim`` quase como exclusiva). Com ela, cada consulta
            vai até o dia seguinte ao fim da janela e as linhas de fora do período
            pedido saem por esta coluna. Na rota ``mesmo_ano``, a janela que acaba
            em 31/12 vai sem ``data_fim``, que a API leva até o fim do ano.
    """

    caminho: str
    paginada: bool = False
    filtros: dict[str, str] = field(default_factory=dict)
    fixos: dict[str, str] = field(default_factory=dict)
    meses_por_consulta: int | None = None
    mesmo_ano: bool = False
    exige_periodo: bool = False
    coluna_data: str | None = None

    @property
    def divide_periodo(self) -> bool:
        """Diz se a rota divide o período em janelas."""
        return self.meses_por_consulta is not None or self.mesmo_ano


def _dia_seguinte(dia: str) -> str:
    """Devolve o dia seguinte a ``dia``, ambos em YYYY-MM-DD."""
    return (date.fromisoformat(dia) + timedelta(days=1)).isoformat()


def _hoje() -> str:
    """Devolve a data de hoje em YYYY-MM-DD (função própria para os testes fixarem o dia)."""
    return date.today().isoformat()


@cache
def nome_de_coluna(chave: str) -> str:
    """Passa o nome de um campo da API para snake_case.

    Args:
        chave: Nome do campo, em camelCase ou PascalCase.

    Returns:
        str: O nome em snake_case, sem o ``_`` final que a Câmara põe em objetos
        aninhados (``deputado_``).

    Examples:
        >>> nome_de_coluna("dataHoraRegistro")
        'data_hora_registro'
        >>> nome_de_coluna("siglaUF")
        'sigla_uf'
        >>> nome_de_coluna("deputado_")
        'deputado'
    """
    return re.sub(r"(?<=[a-z0-9])([A-Z])", r"_\1", chave).lower().rstrip("_")


def achatar(objeto: dict[str, Any], prefixo: str = "") -> dict[str, Any]:
    """Achata um item da API numa linha: objeto aninhado vira colunas com prefixo, lista fica na célula.

    Args:
        objeto: Item da resposta.
        prefixo: Prefixo das colunas, já com o ``_`` final.

    Returns:
        dict: Coluna -> valor.

    Examples:
        >>> achatar({"tipoVoto": "Sim", "deputado_": {"id": 1, "siglaUf": "SP"}})
        {'tipo_voto': 'Sim', 'deputado_id': 1, 'deputado_sigla_uf': 'SP'}
    """
    linha: dict[str, Any] = {}
    for chave, valor in objeto.items():
        nome = prefixo + nome_de_coluna(chave)
        if isinstance(valor, dict):
            linha.update(achatar(valor, nome + "_"))
        else:
            linha[nome] = valor
    return linha


def _aceita_nulo(anotacao: Any) -> bool:
    return get_origin(anotacao) in (Union, types.UnionType) and type(None) in get_args(anotacao)


def _dtype(anotacao: Any) -> str | None:
    """Dtype do pandas que guarda a coluna sem perder o tipo: inteiro com nulo vira ``Int64``."""
    tipos = set(get_args(anotacao)) - {type(None)} if _aceita_nulo(anotacao) else {anotacao}
    if tipos == {int}:
        return "Int64"
    if tipos == {bool}:
        return "boolean"
    return None


class APIScraper(BaseScraper):
    """Base das tabelas das APIs de Dados Abertos: uma subclasse por tabela, só com declarações.

    Atributos de classe (a subclasse declara):
        nome: Nome da fonte no logger e na pasta de download (``CAMARA_VOTOS``).
        api_raiz: :data:`API_CAMARA` ou :data:`API_SENADO`.
        rotas: Parâmetro de id que escolhe a rota -> :class:`Rota`. A chave
            ``None`` é a rota sem id; sem ela, um dos ids é obrigatório. Os ids
            são campos do schema de entrada e colunas do de saída.
        coluna_id: Coluna que identifica o registro, para tirar repetição entre
            as janelas de um período dividido (ver :class:`BaseScraper`).
    """

    nome: ClassVar[str]
    api_raiz: ClassVar[str]
    rotas: ClassVar[dict[str | None, Rota]] = {}

    # Máximo de itens por página que a Câmara aceita.
    ITENS_POR_PAGINA = 100

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Tira as colunas de id de ``colunas``: o parser não as lê, :meth:`_coletar` as acrescenta.

        Raises:
            TypeError: Se uma rota com ``coluna_data`` divide o período e a tabela não
                declara ``coluna_id``: as linhas do dia seguinte entram em duas janelas
                vizinhas e só saem repetidas com ela.
        """
        declarou = 'colunas' in cls.__dict__
        super().__init_subclass__(**kwargs)
        if cls.coluna_id is None and any(r.coluna_data and r.divide_periodo for r in cls.rotas.values()):
            raise TypeError(f"{cls.__name__}: rota com 'coluna_data' que divide o período exige 'coluna_id'.")
        if cls.schema_saida is not None and not declarou:
            cls.colunas = [coluna for coluna in cls.colunas if coluna not in cls.rotas]

    def __init__(self, debug: bool = True):
        super().__init__(self.nome, debug)
        self.session.headers.update({"Accept": "application/json"})
        self.sleep_time = 0.5
        self._url = self.api_raiz
        self._rota_atual: Rota | None = None
        self._total_esperado: int | None = None

    @property
    def api_base(self) -> str:
        return self._url

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return 'JSON'

    @property
    def query_page_name(self) -> str:
        return 'pagina'

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    @property
    def _paginada(self) -> bool:
        """Diz se a rota da consulta em curso (a de :meth:`_set_query_base`) é paginada."""
        return self._rota_atual is not None and self._rota_atual.paginada

    @classmethod
    def parametros_de_id(cls) -> list[str]:
        """Os parâmetros de id das rotas, que voltam como coluna.

        Returns:
            list[str]: Os nomes, na ordem das rotas.
        """
        return [nome for nome in cls.rotas if nome is not None]

    @classmethod
    def parametros_lidos(cls) -> set[str]:
        """Os parâmetros de ``raspar()`` que as rotas leem: os ids e os filtros.

        A base lê os parâmetros pelo nome declarado nas rotas, e não por
        ``kwargs.get('<nome>')`` literal; ``tests/schemas/test_signature_parity.py``
        confere o schema de entrada contra este conjunto.

        Returns:
            set[str]: Os nomes.
        """
        return set(cls.parametros_de_id()) | {nome for rota in cls.rotas.values() for nome in rota.filtros}

    def _escolher_rota(self, kwargs: dict[str, Any]) -> tuple[str | None, Rota]:
        """Escolhe a rota pelo parâmetro de id que veio com valor.

        Args:
            kwargs: Parâmetros já passados pelo schema.

        Returns:
            tuple: O parâmetro de id usado (``None`` na rota sem id) e a rota.

        Raises:
            ValidationError: Se vier mais de um id, ou nenhum quando a tabela exige um.
        """
        usados = [nome for nome in self.parametros_de_id() if kwargs.get(nome) is not None]
        metodo = f"{type(self).__name__}.raspar()"
        if len(usados) > 1:
            raise ValidationError(f"{metodo} aceita um filtro de id por vez; vieram {usados}.")
        if usados:
            return usados[0], self.rotas[usados[0]]
        if None not in self.rotas:
            raise ValidationError(f"{metodo} precisa de um destes parâmetros: {self.parametros_de_id()}.")
        return None, self.rotas[None]

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros contra o schema e contra as regras da rota escolhida.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados, com as datas em YYYY-MM-DD e, na rota que
            divide o período, ``data_fim`` preenchida com hoje quando faltou.

        Raises:
            ValidationError: Se algum parâmetro for inválido; se um id vier vazio;
                se vier mais de um id, ou nenhum quando a tabela exige; se vier um
                filtro que a rota não aceita; ou se a rota exige período e falta
                ``data_inicio`` (ver :class:`Rota`).
        """
        kwargs = super()._validar_parametros(**kwargs)
        metodo = f"{type(self).__name__}.raspar()"
        for nome in self.parametros_de_id():
            valor = kwargs.get(nome)
            if valor is not None and (valor in ("", []) or (isinstance(valor, list) and "" in valor)):
                raise ValidationError(f"{metodo}: '{nome}' não pode ser vazio.")
        chave, rota = self._escolher_rota(kwargs)
        recusados = [
            nome for nome, valor in kwargs.items()
            if valor is not None and nome not in self.parametros_de_id() and nome not in rota.filtros
        ]
        if recusados:
            onde = f"com '{chave}'" if chave else "sem id"
            raise ValidationError(
                f"{metodo} não aceita {recusados} {onde}: a API não filtra {rota.caminho} por eles. "
                "Filtre o DataFrame depois da coleta."
            )
        if rota.exige_periodo and not kwargs.get('data_inicio'):
            raise ValidationError(
                f"{metodo} precisa de 'data_inicio' {'com' if chave else 'sem'} id: sem ela, a API devolve só "
                "uma janela padrão recente, sem avisar que cortou o resultado."
            )
        if rota.divide_periodo and kwargs.get('data_inicio') and not kwargs.get('data_fim'):
            if kwargs['data_inicio'] > _hoje():
                raise ValidationError(f"'data_inicio' ({kwargs['data_inicio']}) não pode ser posterior a hoje.")
            kwargs['data_fim'] = _hoje()
        return kwargs

    def _dividir_busca(self, **kwargs) -> list[dict[str, Any]]:
        """Divide o período nas janelas que a rota aceita.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            list[dict]: Uma consulta por janela; sem as duas datas ou sem limite na rota, a busca como veio.
        """
        _, rota = self._escolher_rota(kwargs)
        inicio, fim = kwargs.get('data_inicio'), kwargs.get('data_fim')
        if not (inicio and fim and rota.divide_periodo):
            return [kwargs]
        if rota.meses_por_consulta is not None:
            return self._consultas_por_janela(kwargs, inicio, fim, rota.meses_por_consulta)
        return [
            {**kwargs, 'data_inicio': max(inicio, f"{ano}-01-01"), 'data_fim': min(fim, f"{ano}-12-31")}
            for ano in range(int(inicio[:4]), int(fim[:4]) + 1)
        ]

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a busca (com as janelas de :meth:`_dividir_busca`) e põe as colunas de id.

        Na busca por lista, :meth:`BaseScraper._raspar` chama este método uma vez
        por item, com o id daquele item.

        Args:
            **kwargs: Parâmetros já validados, com um valor só em cada id.

        Returns:
            pd.DataFrame: As linhas, com o id pedido na coluna de mesmo nome (nulo nas colunas dos ids não usados).
            Na rota com ``coluna_data``, só as linhas de ``data_inicio`` a ``data_fim``.
        """
        df = super()._coletar(**kwargs)
        _, rota = self._escolher_rota(kwargs)
        if rota.coluna_data is not None and kwargs.get('data_fim'):
            dias = df[rota.coluna_data]
            df = df[(dias >= kwargs['data_inicio']) & (dias <= kwargs['data_fim'])].reset_index(drop=True)
        for nome in self.parametros_de_id():
            df[nome] = kwargs.get(nome)
        return self._tipar(df)

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta a URL da rota e os parâmetros da consulta.

        Args:
            **kwargs: Parâmetros de uma consulta (um valor só em cada id).

        Returns:
            dict: Parâmetros comuns a todas as páginas da consulta.
        """
        chave, rota = self._escolher_rota(kwargs)
        self._rota_atual = rota
        caminho = rota.caminho if chave is None else rota.caminho.format(id=quote(str(kwargs[chave]), safe=""))
        self._url = self.api_raiz + caminho
        query: dict[str, Any] = dict(rota.fixos)
        query.update({parametro: kwargs[nome] for nome, parametro in rota.filtros.items() if kwargs.get(nome)})
        fim = rota.filtros.get('data_fim')
        if rota.coluna_data is not None and fim in query:
            if rota.mesmo_ano and query[fim].endswith('-12-31'):
                del query[fim]
            else:
                query[fim] = _dia_seguinte(query[fim])
        if rota.paginada:
            query['itens'] = self.ITENS_POR_PAGINA
        return query

    def _set_query_atual(self, query_real: dict[str, Any], pag: int) -> dict[str, Any]:
        """Põe o número da página só na rota paginada.

        Args:
            query_real: Parâmetros de :meth:`_set_query_base`.
            pag: Página, a partir de 1.

        Returns:
            dict: Os parâmetros da requisição.
        """
        if self._paginada:
            return super()._set_query_atual(query_real, pag)
        return dict(query_real)

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros de uma resposta: a lista em ``dados`` (Câmara); um objeto só vira lista de um.

        A tabela do Senado, cuja resposta tem outra forma, sobrescreve este método.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro.

        Raises:
            APIError: Se a resposta não tiver a lista (ou o objeto) em ``dados``.
        """
        dados = corpo.get('dados') if isinstance(corpo, dict) else None
        if isinstance(dados, dict):
            return [dados]
        if not isinstance(dados, list):
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} não traz a lista 'dados', e a coleta parou. "
                f"Começo do corpo: {str(corpo)[:TRECHO]}"
            )
        return dados

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas e guarda o total que a API informa, para :meth:`_download_data` conferir.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: Número de páginas (0 sem registros). A rota não paginada tem uma
            página, ou nenhuma se ``dados`` vier vazio.

        Raises:
            APIError: Se a API recusar a consulta (4xx), com a explicação que ela
                dá, ou se a rota paginada vier sem o header ``X-Total-Count``.
        """
        self._levantar_se_recusada(r0)
        total = r0.headers.get('X-Total-Count', '')
        self._total_esperado = int(total) if total.isdigit() else None
        if self._paginada:
            if self._total_esperado is None:
                raise APIError(
                    f"{self.nome_buscador}: resposta de {self._url} sem a contagem de resultados "
                    f"(header X-Total-Count: {total!r})",
                    status_code=r0.status_code,
                    response_text=r0.text,
                )
            return self._paginas_para(self._total_esperado, self.ITENS_POR_PAGINA)
        return 1 if self._itens(exigir_json(r0, self.nome_buscador)) else 0

    def _download_data(self, **kwargs) -> str:
        """Baixa as páginas da consulta e confere quantos registros vieram contra o total da API.

        Args:
            **kwargs: Parâmetros de uma consulta.

        Returns:
            str: Pasta com as páginas baixadas.

        Warns:
            UserWarning: Se as páginas trouxerem mais ou menos registros (ids
                distintos, com ``coluna_id``) do que o ``X-Total-Count``: a base mudou
                durante a coleta ou a paginação pulou ou repetiu registros, e o
                resultado pode estar incompleto.
        """
        pasta = super()._download_data(**kwargs)
        if self._total_esperado is not None:
            itens = [
                item for arquivo in sorted(glob.glob(os.path.join(pasta, "*.json")))
                for item in self._itens(ler_json(arquivo))
            ]
            # Registro novo no meio da ordenação desloca as páginas: um item sai repetido e outro some, e
            # a contagem bruta ainda bate. Por isso conta os ids distintos, onde a tabela declara um.
            if self.coluna_id is not None:
                recebidos = len({str(item.get(self.coluna_id)) for item in itens})
            else:
                recebidos = len(itens)
            if recebidos != self._total_esperado:
                warnings.warn(
                    f"{self.nome_buscador}: a API informou {self._total_esperado} registros em {self._url}, mas as "
                    f"páginas trouxeram {recebidos}. A base pode ter mudado durante a coleta, e o resultado pode "
                    "estar incompleto ou repetido; rode a busca de novo para conferir.",
                    stacklevel=nivel_de_pilha_fora_do_pacote(),
                )
        return pasta

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página JSON: um registro por linha, com as colunas do schema de saída.

        Args:
            path: Página gravada.

        Returns:
            pd.DataFrame: As colunas de ``self.colunas`` (as do schema, sem as de id).

        Raises:
            ScraperError: Se nenhum registro da página puder ser lido (ver
                :meth:`AbstractScraper._conferir_itens`).
            APIError: Se a resposta não tiver ``dados``.
        """
        campos = self.schema_saida.model_fields if self.schema_saida is not None else {}
        obrigatorias = [coluna for coluna in self.colunas if not _aceita_nulo(campos[coluna].annotation)]
        linhas = []
        erros: list[Exception] = []
        for item in self._itens(ler_json(path)):
            plano = achatar(item)
            faltando = [coluna for coluna in obrigatorias if coluna not in plano]
            if faltando:
                erros.append(KeyError(f"campos obrigatórios ausentes: {faltando}"))
                continue
            linhas.append({coluna: plano.get(coluna) for coluna in self.colunas})
        self._conferir_itens(path, erros, len(linhas))
        return self._tipar(pd.DataFrame(linhas, columns=self.colunas))

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Põe o dtype que guarda o tipo do schema: inteiro com nulo vira ``Int64``, e não float.

        Args:
            df: Linhas lidas.

        Returns:
            pd.DataFrame: O mesmo DataFrame, com os dtypes ajustados.
        """
        if self.schema_saida is None:
            return df
        for coluna, campo in self.schema_saida.model_fields.items():
            dtype = _dtype(campo.annotation)
            if dtype is not None and coluna in df.columns:
                df[coluna] = df[coluna].astype(dtype)
        return df
