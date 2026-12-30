"""Base declarativa das tabelas das APIs de Dados Abertos da Câmara e do Senado.

Cada tabela é uma subclasse de :class:`APIScraper` que declara o nome, a raiz
da API, os schemas de entrada e de saída e as :class:`Rota` (endpoints) que
atende. A base cuida do resto:

- **id_* como filtro e como coluna.** A rota é escolhida pelo parâmetro de id
  que veio (``id_votacao``, ``id_proposicao``...). O id aceita valor ou lista (uma
  consulta por item) e volta como coluna, com o mesmo nome, em todas as linhas.
- **Caminho e datas.** O id, ou as partes dele (``PEC 45/2019``), e as datas vão no
  caminho ou na query, no formato de data de cada rota.
- **Paginação da Câmara** (``pagina`` e ``itens``), com o total do header
  ``X-Total-Count``, e conferência das linhas recebidas contra esse total.
- **Janela de período.** Onde a API limita o período de uma consulta, a busca é
  dividida em janelas; onde ela devolveria uma janela padrão sem avisar (sem
  data inicial), ``raspar()`` recusa a busca.
- **Leitura.** Objetos aninhados viram colunas com prefixo (``deputado_`` +
  ``siglaPartido`` = ``deputado_sigla_partido``), listas ficam na célula, e os
  nomes passam de camelCase a snake_case. As colunas e os tipos vêm do schema de
  saída: campo que o schema declara sem ``None`` e falta na resposta é erro.

Exemplo de tabela (``camara.votos()``)::

    class ScraperCamaraVotos(CamaraAPIScraper):
        nome = "CAMARA_VOTOS"
        schema_entrada = InputCamaraVotos
        schema_saida = OutputCamaraVotos
        rotas = {"id_votacao": Rota("/votacoes/{id}/votos")}

As tabelas da Câmara herdam de :class:`CamaraAPIScraper`, que fixa a raiz; as do Senado,
de :class:`SenadoAPIScraper`, que acha os registros na resposta (``registros``) e
desembrulha as listas do XML convertido (``listas``).
O passo a passo para acrescentar uma tabela está no ``CONTRIBUTING.md``.
"""

import calendar
import csv
import glob
import os
import re
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import cache, cached_property
from typing import Any, ClassVar, Literal, NoReturn
from urllib.parse import quote

import pandas as pd
import requests

from .base_scraper import BaseScraper
from .corpo_json import TRECHO, exigir_csv, exigir_ical, exigir_json, ler_json
from .exceptions import APIError, ValidationError
from .schemas.base import _aceita_nulo, _tipos, campos_de_dia
from .utils import API_CAMARA, API_SENADO, API_SENADO_ADM

#: Filtro de período mais comum das duas APIs: ``data_inicio`` -> ``dataInicio``, ``data_fim`` -> ``dataFim``.
FILTROS_DE_DATA = {'data_inicio': 'dataInicio', 'data_fim': 'dataFim'}

#: Formato de data (de ``strftime``) de boa parte das rotas do Senado, em ``Rota.formato_data``: ``20241231``.
AAAAMMDD = "%Y%m%d"

#: Formato da resposta que toda rota lê: o JSON. Os demais vêm de :attr:`Rota.formatos`.
FORMATO_PADRAO = "json"

#: Ordenação por ``id`` crescente, que mantém estável a paginação das listas da Câmara (em ``Rota.fixos``).
#: Só nas listas que a aceitam: boa parte dos sub-recursos responde 400 a ``ordenarPor``.
ORDEM_POR_ID = {'ordenarPor': 'id', 'ordem': 'ASC'}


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
            paginação estável (:data:`ORDEM_POR_ID`).
        meses_por_consulta: Maior distância entre ``data_inicio`` e ``data_fim`` que
            uma consulta aceita; o período maior sai em janelas desse tamanho. Na
            rota que divide o período sem ``exige_periodo``, ``data_fim`` sem
            ``data_inicio`` é recusada: sem o começo não há janelas, e a API
            escolheria o seu.
        calendario: ``'ano'`` ou ``'mes'``: as duas datas de uma consulta precisam
            cair no mesmo ano (ou mês) do calendário, e o período sai numa consulta
            por ano (ou por mês). A rota que só recebe o início e vai até o fim do
            mês dele (``/plenario/agenda/mes/{data}``) não manda ``data_fim`` à API:
            a base corta as linhas pela ``coluna_data``, que a rota tem de declarar.
        exige_periodo: Sem data inicial, a API devolve só uma janela padrão (os
            últimos meses, o ano corrente), sem avisar. ``raspar()`` exige
            ``data_inicio``. Sem ``data_fim``, vale o padrão da API, salvo onde
            :meth:`preenche_fim` manda a data de hoje.
        ate_hoje: Sem ``data_fim``, a API não vai até hoje: filtra pelo início do
            registro e corta o que começou antes de ``data_inicio`` e ainda toca o
            período (órgãos de um deputado). A base manda ``data_fim`` com hoje.
        coluna_data: Coluna com o dia do registro (YYYY-MM-DD, com ou sem a hora, ou
            DD/MM/YYYY), para a rota cujo
            filtro deixa de fora parte do último dia do período (as votações da
            Câmara tratam ``dataFim`` quase como exclusiva). Com ela, cada consulta
            vai até o dia seguinte ao fim da janela e as linhas de fora do período
            pedido saem por esta coluna. Na rota ``calendario='ano'`` que manda
            ``data_fim`` na query, a janela que acaba em 31/12 vai sem ela, e a API
            a leva até o fim do ano. A
            coluna pode trazer a hora (``2024-12-10T14:00:00``): conta o dia. Só com
            ``data_fim``, saem as linhas posteriores a ela (há rota que ignora
            ``data_fim`` sem ``data_inicio``).
        formato_data: Formato (de ``strftime``) em que as datas vão à API, na query
            e no caminho: as do período e todo filtro que o schema de entrada declara
            :data:`~raspe.schemas.base.Dia`. O Senado usa :data:`AAAAMMDD` em boa parte das rotas.
        dispensam_periodo: Filtros com que a API deixa de limitar o período: com
            um deles, a rota não exige ``data_inicio`` nem divide o período. O id
            que vai na query (em ``filtros``, sem ``{id}`` no caminho) e dispensa o
            período entra aqui também, e a mesma rota serve à chave do id e à
            ``None``: ``rotas = {None: rota, 'id_senador': rota}``.
        exige_um_de: Filtros dos quais a consulta precisa de ao menos um: sem nenhum, a
            API devolve só uma janela padrão (o ano corrente, os últimos meses), sem
            avisar, e ``raspar()`` recusa a busca. Cada um tem de estar em ``filtros`` ou
            no caminho.
        sem_nenhum: O que acontece sem nenhum filtro de ``exige_um_de``, para a mensagem do
            erro, onde o motivo não é a janela padrão.
        corpo_vazio_sem_registros: A API responde 200 sem corpo quando não há
            registro (reunião de comissão inexistente, sessão plenária sem pauta):
            a consulta sai sem linhas. Nas demais rotas, o corpo vazio é erro.
        padrao_id: Expressão regular que o id da rota tem de casar inteiro, com
            grupos nomeados que preenchem o caminho (``PEC 45/2019`` em
            ``/materia/{sigla}/{numero}/{ano}``), no lugar de ``{id}``. Todo grupo
            nomeado vai no caminho e tem de casar: o id que deixa um grupo opcional
            de fora está fora do formato. A barra que um grupo casa fica
            no caminho: ``(?P<lista>[a-z]+/[A-Za-z]+)`` atende ``/{lista}``. Esse
            grupo não deve casar o ponto, que formaria ``..`` e mudaria a rota.
        formatos: Formato -> caminho da mesma consulta em outro formato, que o
            parâmetro ``formato`` de ``raspar()`` escolhe (o padrão,
            :data:`FORMATO_PADRAO`, é o ``caminho``). O caminho alternativo tem os
            mesmos campos que o ``caminho``. O formato ``csv`` é lido pelo
            :attr:`APIScraper.colunas_csv` da tabela; os demais, como JSON.
        caminho_do_dia: Caminho do recorte de um dia que a API oferece ao lado da
            rota de período (``/plenario/agenda/dia/{data_inicio}`` ao lado de
            ``/plenario/agenda/mes/{data_inicio}``), com os mesmos campos na resposta.
            A consulta de um dia só (``data_inicio`` igual a ``data_fim``) vai a ele,
            sem buscar o mês inteiro. Leva os campos do ``caminho`` (o id, os grupos de
            ``padrao_id``, ``{data_inicio}``), menos ``{data_fim}``; ``data_fim`` não pode ir
            em ``filtros``, que a mandariam também ao recorte. Não vale com ``formatos``,
            cujo caminho o do dia passaria por cima.
        caminho_do_mes: Caminho do recorte de um mês do calendário que a API oferece ao lado
            da rota de período (``/comissao/agenda/mes/{mes}`` ao lado de
            ``/comissao/agenda/{data_inicio}/{data_fim}``), com os mesmos campos na resposta.
            A consulta (ou a janela) do dia 1 ao último dia de um mês vai a ele, com ``{mes}``
            em AAAAMM. Leva os campos do ``caminho`` menos ``{data_inicio}`` e ``{data_fim}``,
            mais ``{mes}``, com as mesmas restrições de ``caminho_do_dia``.

    Além de ``{id}`` e dos grupos de ``padrao_id``, o caminho pode ter
    ``{<parâmetro de raspar()>}``, como ``{data_inicio}``: o parâmetro vai no
    caminho e passa a ser obrigatório na rota (``data_fim``, se faltar, vai até hoje).
    """

    caminho: str
    paginada: bool = False
    filtros: dict[str, str] = field(default_factory=dict)
    fixos: dict[str, str] = field(default_factory=dict)
    meses_por_consulta: int | None = None
    calendario: Literal['ano', 'mes'] | None = None
    exige_periodo: bool = False
    ate_hoje: bool = False
    coluna_data: str | None = None
    formato_data: str = "%Y-%m-%d"
    dispensam_periodo: tuple[str, ...] = ()
    exige_um_de: tuple[str, ...] = ()
    sem_nenhum: str = "a API devolve só uma janela padrão, sem avisar que cortou o resultado"
    corpo_vazio_sem_registros: bool = False
    padrao_id: str | None = None
    formatos: dict[str, str] = field(default_factory=dict)
    caminho_do_dia: str | None = None
    caminho_do_mes: str | None = None

    def __post_init__(self) -> None:
        """Confere as combinações que ``exige_um_de``, ``padrao_id``, ``calendario`` e o corpo vazio pedem.

        Raises:
            TypeError: Se ``exige_um_de`` tiver parâmetro fora de ``filtros`` e do caminho;
                se ``padrao_id`` não tiver grupo nomeado, tiver grupo fora do caminho ou
                vier com ``{id}`` no caminho; se ``calendario`` não for ``'ano'``, ``'mes'`` nem ``None``; se a rota
                ``calendario`` também declarar ``meses_por_consulta``; se não mandar ``data_fim`` à
                API sem declarar ``coluna_data`` para o corte; se mandar ``data_fim`` com
                ``coluna_data`` fora da query da rota ``'ano'`` (o dia seguinte ao fim da janela
                cairia noutro ano ou mês, e só a query anual sabe ir sem ``data_fim``); ou se a
                rota ``corpo_vazio_sem_registros`` ou com ``formatos`` for paginada; ou se um caminho de
                ``formatos`` não tiver os mesmos campos do ``caminho``, ou repetir o formato padrão; ou se
                ``caminho_do_dia`` ou ``caminho_do_mes`` sair da regra descrita no atributo.
        """
        if self.calendario is not None:
            self._conferir_calendario()
        if fora := sorted(set(self.exige_um_de) - set(self.filtros) - set(self.no_caminho)):
            raise TypeError(f"Rota {self.caminho}: 'exige_um_de' com parâmetros que a rota não manda à API: {fora}.")
        if self.padrao_id is not None:
            grupos_fora = sorted(set(self.grupos_do_id) - set(_CAMPO_DO_CAMINHO.findall(self.caminho)))
            if '{id}' in self.caminho or not self.grupos_do_id or grupos_fora:
                raise TypeError(
                    f"Rota {self.caminho}: com 'padrao_id', os grupos nomeados preenchem o caminho no lugar de "
                    f"'{{id}}', e todos vão nele (fora do caminho: {grupos_fora})."
                )
        if self.corpo_vazio_sem_registros and self.paginada:
            # Na paginada, o corpo vazio sem X-Total-Count é falha, e não busca vazia.
            raise TypeError(f"Rota {self.caminho}: 'corpo_vazio_sem_registros' não vale na rota paginada.")
        if self.formatos and self.paginada:
            # O CSV não traz o total que conta as páginas.
            raise TypeError(f"Rota {self.caminho}: 'formatos' não vale na rota paginada.")
        campos = sorted(_CAMPO_DO_CAMINHO.findall(self.caminho))
        diferentes = [
            caminho for caminho in self.formatos.values() if sorted(_CAMPO_DO_CAMINHO.findall(caminho)) != campos
        ]
        if diferentes or FORMATO_PADRAO in self.formatos:
            raise TypeError(
                f"Rota {self.caminho}: os caminhos de 'formatos' precisam dos mesmos campos do caminho, e o formato "
                f"padrão ({FORMATO_PADRAO!r}) é o próprio caminho; vieram {self.formatos}."
            )
        fixos = [campo for campo in campos if campo not in ('data_inicio', 'data_fim')]
        for nome, recorte, campo_do_recorte in (
            ('caminho_do_dia', self.caminho_do_dia, 'data_inicio'), ('caminho_do_mes', self.caminho_do_mes, 'mes'),
        ):
            if recorte is not None and (
                'data_inicio' not in campos or 'data_fim' in self.filtros or self.formatos
                or sorted(_CAMPO_DO_CAMINHO.findall(recorte)) != sorted([*fixos, campo_do_recorte])
            ):
                raise TypeError(
                    f"Rota {self.caminho}: {nome!r} pede {{data_inicio}} no caminho e leva os campos dele, com "
                    f"{{{campo_do_recorte}}} no lugar das datas, sem 'data_fim' em 'filtros' e sem 'formatos'; "
                    f"veio {recorte!r}."
                )

    def _conferir_calendario(self) -> None:
        """Levanta ``TypeError`` se a rota ``calendario`` sair das combinações de :meth:`__post_init__`."""
        if self.calendario not in ('ano', 'mes'):
            raise TypeError(f"Rota {self.caminho}: 'calendario' é 'ano', 'mes' ou None; veio {self.calendario!r}.")
        if self.meses_por_consulta is not None:
            raise TypeError(f"Rota {self.caminho}: 'calendario' e 'meses_por_consulta' dividem o período cada um a "
                            "seu jeito; declare só um.")
        if self.corta_data_fim:
            if self.coluna_data is None:
                raise TypeError(
                    f"Rota {self.caminho}: a rota 'calendario' que não manda 'data_fim' à API precisa de "
                    "'coluna_data' para cortar o último período em data_fim."
                )
        elif self.coluna_data is not None and not (self.calendario == 'ano' and 'data_fim' in self.filtros):
            raise TypeError(
                f"Rota {self.caminho}: com 'calendario' e 'coluna_data', 'data_fim' só vai à API na query da rota "
                "'ano'; noutra rota, o dia seguinte ao fim da janela sairia do ano ou do mês."
            )

    @property
    def divide_periodo(self) -> bool:
        """Diz se a rota divide o período em janelas."""
        return self.meses_por_consulta is not None or self.calendario is not None

    @property
    def corta_data_fim(self) -> bool:
        """Diz se ``data_fim`` só serve ao corte local: rota ``calendario`` que não a manda à API."""
        return self.calendario is not None and 'data_fim' not in self.filtros and 'data_fim' not in self.no_caminho

    @cached_property
    def grupos_do_id(self) -> tuple[str, ...]:
        """Os grupos nomeados de ``padrao_id``, que vão no caminho no lugar do id."""
        return tuple(self._regex_id.groupindex) if self._regex_id else ()

    @cached_property
    def _regex_id(self) -> re.Pattern[str] | None:
        """``padrao_id`` compilado, uma vez por rota."""
        return re.compile(self.padrao_id) if self.padrao_id else None

    def casar_id(self, valor: Any) -> dict[str, Any] | None:
        """Os grupos de ``padrao_id`` que um id preenche.

        Args:
            valor: O id pedido.

        Returns:
            dict | None: Grupo -> trecho do id; ``None`` se o id não casa inteiro ou deixa um grupo de fora
            (ou se a rota não tem ``padrao_id``).
        """
        casou = self._regex_id.fullmatch(str(valor)) if self._regex_id else None
        grupos = casou.groupdict() if casou else None
        return None if grupos is None or None in grupos.values() else grupos

    @property
    def caminhos(self) -> tuple[str, ...]:
        """Todos os caminhos que a rota atende: o ``caminho``, os de ``formatos``, o ``caminho_do_dia`` e o do mês."""
        recortes = (caminho for caminho in (self.caminho_do_dia, self.caminho_do_mes) if caminho)
        return (self.caminho, *self.formatos.values(), *recortes)

    @cached_property
    def no_caminho(self) -> tuple[str, ...]:
        """Os parâmetros de ``raspar()`` que vão no caminho (fora o id e os grupos de ``padrao_id``)."""
        nomes: list[str] = _CAMPO_DO_CAMINHO.findall(self.caminho)
        return tuple(nome for nome in nomes if nome != 'id' and nome not in self.grupos_do_id)

    @cached_property
    def lidos(self) -> frozenset[str]:
        """Os parâmetros de ``raspar()`` que a rota lê, fora o id: os filtros, os do caminho e os locais.

        A rota de :attr:`corta_data_fim` não manda ``data_fim`` à API, mas o lê para cortar o último período; a
        rota com ``formatos`` lê ``formato`` para escolher o caminho.
        """
        locais = (*(('data_fim',) if self.corta_data_fim else ()), *(('formato',) if self.formatos else ()))
        return frozenset((*self.filtros, *self.no_caminho, *locais))

    def periodo_livre(self, kwargs: dict[str, Any]) -> bool:
        """Diz se a consulta tem um filtro de ``dispensam_periodo``, com que a API não limita o período.

        Args:
            kwargs: Parâmetros da consulta.

        Returns:
            bool: ``True`` se algum desses filtros veio com valor.
        """
        return any(_tem_valor(kwargs.get(nome)) for nome in self.dispensam_periodo)

    def divide(self, kwargs: dict[str, Any]) -> bool:
        """Diz se esta consulta sai em janelas: a rota limita o período e nenhum filtro o dispensa.

        Args:
            kwargs: Parâmetros da consulta.

        Returns:
            bool: ``True`` se o período da consulta é dividido.
        """
        return self.divide_periodo and not self.periodo_livre(kwargs)

    def preenche_fim(self, kwargs: dict[str, Any]) -> bool:
        """Diz se ``data_fim`` que falta vai até hoje: consulta em janelas, data no caminho ou rota ``ate_hoje``.

        Args:
            kwargs: Parâmetros da consulta.

        Returns:
            bool: ``True`` se ``data_fim`` ausente vira a data de hoje.
        """
        return self.divide(kwargs) or 'data_fim' in self.no_caminho or self.ate_hoje


_CAMPO_DO_CAMINHO = re.compile(r"\{(\w+)\}")


def _tem_valor(valor: Any) -> bool:
    """Diz se um parâmetro validado veio: nem nulo nem a pesquisa vazia (a busca sem termo).

    Depois de :meth:`APIScraper._validar_parametros`, só ``pesquisa`` chega como texto vazio:
    é o default de ``PesquisaOpcionalMixin``, e não vai à API.
    """
    return not (valor is None or (isinstance(valor, str) and not valor))


def _mes_inteiro(inicio: str | None, fim: str | None) -> bool:
    """Diz se o período (YYYY-MM-DD) vai do dia 1 ao último dia de um mês do calendário."""
    return bool(inicio and fim) and _meses(inicio, fim) == [(inicio, fim)]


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


# Booleano dos CSVs da API administrativa do Senado: S/N nos de pessoal, true/false nos de contratações.
_BOOLEANO_CSV = {"S": True, "N": False, "true": True, "false": False}

# Accept da consulta em CSV.
_ACCEPT_CSV = "text/csv, application/json"
# Accept das agendas em iCal: a API responde 406 ao pedido só de JSON, e o erro vem em JSON.
_ACCEPT_ICAL = "text/calendar, application/json"

# Número escrito à brasileira, com vírgula decimal e, se houver, ponto de milhar: ``1.915,00``, ``-0,5``.
_NUMERO_COM_VIRGULA = r"-?(?:\d{1,3}(?:\.\d{3})+|\d+),\d+"


def _ponto_decimal(serie: pd.Series) -> pd.Series:
    """O texto com vírgula decimal (``1.331,12``) com ponto (``1331.12``); o resto fica como veio.

    O que não é número (``1,234.50``) fica como veio, para :meth:`APIScraper._tipar` recusar.
    """
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    # Sem o acessor .str, que recusa a coluna object só de números: a coluna pode vir assim do JSON.
    virgula = serie.map(lambda valor: isinstance(valor, str) and re.fullmatch(_NUMERO_COM_VIRGULA, valor) is not None)
    virgula = virgula.astype(bool)
    if not virgula.any():
        return serie
    serie = serie.copy()
    serie[virgula] = [valor.replace(".", "").replace(",", ".") for valor in serie[virgula]]
    return serie


# Dtype numérico -> como a mensagem de erro chama a coluna e os valores que ela aceita.
_ROTULO_NUMERICO = {"Int64": ("inteira", "inteiros"), "float64": ("numérica", "números")}


def _dtype(anotacao: Any) -> str | None:
    """Dtype do pandas que guarda a coluna sem perder o tipo: inteiro com nulo vira ``Int64``.

    O ``float`` vira ``float64`` mesmo quando a página só traz números redondos, que o JSON
    manda sem a parte decimal e o pandas leria como inteiros.
    """
    tipos = _tipos(anotacao)
    if tipos == {int}:
        return "Int64"
    if tipos == {float}:
        return "float64"
    if tipos == {bool}:
        return "boolean"
    return None


class APIScraper(BaseScraper):
    """Base das tabelas das APIs de Dados Abertos: uma subclasse por tabela, só com declarações.

    Atributos de classe (a subclasse declara):
        nome: Nome da fonte no logger e na pasta de download (``CAMARA_VOTOS``).
        api_raiz: :data:`API_CAMARA`, :data:`API_SENADO` ou :data:`API_SENADO_ADM` (já
            declarada em :class:`CamaraAPIScraper`, :class:`SenadoAPIScraper` e
            :class:`SenadoAdmAPIScraper`), ou a raiz de outra API com um endpoint por id, em
            JSON, como a do portal de normas da Receita.
        rotas: Parâmetro de id que escolhe a rota -> :class:`Rota`. A chave
            ``None`` é a rota sem id; sem ela, um dos ids é obrigatório. Os ids
            são campos do schema de entrada e colunas do de saída.
        coluna_id: Coluna que identifica o registro, ou tupla de colunas (chave
            composta), para tirar repetição entre as janelas de um período dividido
            (ver :class:`BaseScraper`).
        colunas_csv: Cabeçalho do CSV -> coluna do schema de saída, na tabela que tem
            rota com o formato ``csv``. A coluna fora daqui sai nula no CSV. O cabeçalho
            vazio (``""``) é o valor que cada linha traz depois da última coluna do
            cabeçalho, quando a API esquece o nome dela.
    """

    nome: ClassVar[str]
    api_raiz: ClassVar[str]
    rotas: ClassVar[dict[str | None, Rota]] = {}
    # Parâmetros que vão à API no formato de data da rota: o período e os campos Dia do schema de entrada.
    _campos_de_dia: ClassVar[frozenset[str]] = frozenset(FILTROS_DE_DATA)
    colunas_csv: ClassVar[Mapping[str, str]] = {}

    # Máximo de itens por página que a Câmara aceita.
    ITENS_POR_PAGINA = 100

    #: Chave da resposta com a lista de registros (a da Câmara).
    CHAVE_DA_LISTA: ClassVar[str] = 'dados'

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Tira as colunas de id de ``colunas``: o parser não as lê, :meth:`_coletar` as acrescenta.

        Raises:
            TypeError: Se uma rota com ``coluna_data`` divide o período e a tabela não
                declara ``coluna_id``: as linhas do dia seguinte entram em duas janelas
                vizinhas e só saem repetidas com ela. Também se ``coluna_id`` for inválida
                (ver :meth:`_conferir_coluna_id`), ou se a tabela tiver rota com o formato
                ``csv`` e ``colunas_csv`` vazio ou com coluna que o parser não lê.
        """
        declarou = 'colunas' in cls.__dict__
        super().__init_subclass__(**kwargs)
        if cls.coluna_id is None and any(r.coluna_data and r.divide_periodo for r in cls.rotas.values()):
            raise TypeError(f"{cls.__name__}: rota com 'coluna_data' que divide o período exige 'coluna_id'.")
        if cls.schema_saida is not None and not declarou:
            cls.colunas = [coluna for coluna in cls.colunas if coluna not in cls.rotas]
        if cls.schema_entrada is not None:
            cls._campos_de_dia = campos_de_dia(cls.schema_entrada)
        cls._conferir_coluna_id()
        if any('csv' in rota.formatos for rota in cls.rotas.values()):
            fora = sorted(set(cls.colunas_csv.values()) - set(cls.colunas))
            if not cls.colunas_csv or fora:
                raise TypeError(
                    f"{cls.__name__}: rota com o formato 'csv' exige 'colunas_csv' com colunas do schema de saída "
                    f"que o parser lê (fora: {fora})."
                )

    @classmethod
    def _conferir_coluna_id(cls) -> None:
        """Levanta ``TypeError`` se ``coluna_id`` for tupla vazia ou tiver coluna que o parser não lê.

        A repetição sai antes de :meth:`_coletar` acrescentar as colunas de id de rota,
        que por isso também não servem.
        """
        if cls.coluna_id is None:
            return
        ids = cls.colunas_id()
        fora = sorted(set(ids) - set(cls.colunas)) if cls.schema_saida is not None else []
        if not ids or fora:
            raise TypeError(
                f"{cls.__name__}: 'coluna_id' precisa de colunas do schema de saída que o parser lê; "
                f"veio {cls.coluna_id!r} (fora: {fora})."
            )

    def __init__(self, debug: bool = True):
        super().__init__(self.nome, debug)
        self.session.headers.update({"Accept": "application/json"})
        self.sleep_time = 0.5
        self._url = self.api_raiz
        self._rota_atual: Rota | None = None
        self._formato = FORMATO_PADRAO
        # Registros achatados de cada página gravada na consulta em curso: a conferência do total e o parser os
        # leem daqui, sem decodificar o arquivo de novo nem achatar duas vezes.
        self._planos: dict[str, list[dict[str, Any]]] = {}

    @property
    def api_base(self) -> str:
        return self._url

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS']:
        """O formato da consulta em curso: ``CSV`` quando ``formato='csv'``, ``JSON`` nas demais."""
        return 'CSV' if self._formato == 'csv' else 'JSON'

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
        return set(cls.parametros_de_id()).union(*(rota.lidos for rota in cls.rotas.values()))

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
        metodo = self._metodo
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
            dict: Parâmetros validados, com as datas em YYYY-MM-DD; ``data_fim``
            preenchida com hoje quando faltou e :meth:`Rota.preenche_fim` manda; e as
            listas sem repetição, na ordem em que vieram. Lista vazia passa: a busca
            devolve um DataFrame vazio, com as colunas do schema, sem requisição.

        Raises:
            ValidationError: Se algum parâmetro for inválido; se um parâmetro vier como
                texto vazio ou só de espaços (salvo ``pesquisa``, cujo vazio é a busca sem
                termo), ou como lista com um texto assim;
                se vier mais de um id, ou nenhum quando a tabela exige; se vier um
                filtro que a rota não aceita; ou se a rota exige período e falta
                ``data_inicio``, ou divide o período e vem ``data_fim`` sem
                ``data_inicio`` (ver :class:`Rota`).
        """
        kwargs = super()._validar_parametros(**kwargs)
        metodo = self._metodo
        # Texto vazio iria à API como filtro vazio, que ela ignora ou recusa. A lista faz uma consulta por item
        # (BaseScraper._raspar): a vazia não faz nenhuma, e o item repetido repetiria a consulta e as linhas.
        for nome, valor in kwargs.items():
            vazios = [item for item in (valor if isinstance(valor, list) else [valor])
                      if isinstance(item, str) and not item.strip()]
            # A pesquisa vazia é o default de PesquisaOpcionalMixin, a busca só pelos demais filtros: não vai à API.
            if nome == 'pesquisa' and isinstance(valor, str) and vazios:
                kwargs[nome] = ""
                continue
            if vazios:
                raise ValidationError(f"{metodo}: '{nome}' não pode ser vazio.")
            if isinstance(valor, list):
                kwargs[nome] = list(dict.fromkeys(valor))
        ids = self.parametros_de_id()
        chave, rota = self._escolher_rota(kwargs)
        onde = f"com '{chave}'" if chave else "sem id"
        formato = kwargs.get('formato') or FORMATO_PADRAO
        if formato != FORMATO_PADRAO and formato not in rota.formatos:
            raise ValidationError(
                f"{metodo} não tem o formato {formato!r} {onde}: {rota.caminho} só sai em "
                f"{[FORMATO_PADRAO, *rota.formatos]}."
            )
        # O formato que a rota não tem já foi recusado acima; o padrão vale em toda rota.
        recusados = [
            nome for nome, valor in kwargs.items() if _tem_valor(valor) and nome not in (*ids, *rota.lidos, 'formato')
        ]
        if recusados:
            raise ValidationError(
                f"{metodo} não aceita {recusados} {onde}: a API não filtra {rota.caminho} por eles. "
                "Filtre o DataFrame depois da coleta."
            )
        if chave is not None and rota.padrao_id is not None:
            valores = kwargs[chave] if isinstance(kwargs[chave], list) else [kwargs[chave]]
            fora = [valor for valor in valores if rota.casar_id(valor) is None]
            if fora:
                campo = self.schema_entrada.model_fields.get(chave) if self.schema_entrada else None
                exemplo = f" (como {campo.examples[0]!r})" if campo and campo.examples else ""
                raise ValidationError(f"{metodo}: '{chave}' fora do formato esperado{exemplo}: {fora}.")
        if rota.exige_um_de and not any(_tem_valor(kwargs.get(nome)) for nome in rota.exige_um_de):
            *outros, ultimo = [f"'{nome}'" for nome in rota.exige_um_de]
            nomes = f"{', '.join(outros)} ou {ultimo}" if outros else ultimo
            raise ValidationError(
                f"{metodo} precisa de {nomes} {onde}: sem nenhum deles, {rota.sem_nenhum}."
            )
        if rota.exige_periodo and not rota.periodo_livre(kwargs) and not kwargs.get('data_inicio'):
            livres = f" ou um destes filtros: {list(rota.dispensam_periodo)}" if rota.dispensam_periodo else ""
            raise ValidationError(
                f"{metodo} precisa de 'data_inicio' {'com' if chave else 'sem'} id{livres}: sem ela, a API devolve "
                "só uma janela padrão recente (ou recusa a consulta), sem avisar que cortou o resultado."
            )
        if kwargs.get('data_fim') and not kwargs.get('data_inicio') and rota.divide(kwargs):
            raise ValidationError(
                f"{metodo} precisa de 'data_inicio' com 'data_fim' {onde}: a API limita o período de cada consulta, "
                "e sem a data inicial ela escolhe o começo, sem avisar que cortou o resultado."
            )
        if kwargs.get('data_inicio') and not kwargs.get('data_fim') and rota.preenche_fim(kwargs):
            if kwargs['data_inicio'] > _hoje():
                raise ValidationError(
                    f"'data_inicio' ({kwargs['data_inicio']}) não pode ser posterior a hoje: sem 'data_fim', a busca "
                    "vai até hoje."
                )
            kwargs['data_fim'] = _hoje()
        faltando = [nome for nome in rota.no_caminho if not _tem_valor(kwargs.get(nome))]
        if faltando:
            raise ValidationError(f"{metodo} precisa de {faltando} {onde}: a API os pede no caminho {rota.caminho}.")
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
        if not (inicio and fim and rota.divide(kwargs)):
            return [kwargs]
        if rota.meses_por_consulta is not None:
            return self._consultas_por_janela(kwargs, inicio, fim, rota.meses_por_consulta)
        return [
            {**kwargs, 'data_inicio': max(inicio, comeco), 'data_fim': min(fim, final)}
            for comeco, final in (_meses(inicio, fim) if rota.calendario == 'mes' else _anos(inicio, fim))
        ]

    def _resultado_da_lista_vazia(self) -> pd.DataFrame:
        """A lista vazia sai com as colunas de id e os dtypes do resultado com linhas.

        Ela não passa por :meth:`_coletar`, que põe as colunas de id e tipa cada coleta.

        Returns:
            pd.DataFrame: Vazio, com as colunas do parser e as de id, tipadas por :meth:`_tipar`.
        """
        return self._com_ids(super()._resultado_da_lista_vazia(), {})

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
        try:
            df = super()._coletar(**kwargs)
        finally:
            # O parser solta os registros de cada página; a coleta que para no meio deixaria os demais guardados.
            self._planos = {}
        _, rota = self._escolher_rota(kwargs)
        if rota.coluna_data is not None and kwargs.get('data_fim'):
            dias = self._dias(df[rota.coluna_data])
            dentro = dias <= kwargs['data_fim']
            if kwargs.get('data_inicio'):
                dentro &= dias >= kwargs['data_inicio']
            df = df[dentro.fillna(False)].reset_index(drop=True)
        return self._com_ids(df, kwargs)

    def _com_ids(self, df: pd.DataFrame, ids: dict[str, Any]) -> pd.DataFrame:
        """Põe as colunas de id (nulo no id não pedido) e tipa: o último passo de toda coleta, também da lista vazia.

        Args:
            df: Linhas coletadas.
            ids: Os parâmetros da coleta, com um valor só em cada id.

        Returns:
            pd.DataFrame: As linhas, com as colunas de id e os dtypes do schema (ver :meth:`_tipar`).
        """
        for nome in self.parametros_de_id():
            df[nome] = ids.get(nome)
        return self._tipar(df)

    def _dias(self, coluna: pd.Series) -> pd.Series:
        """O dia de cada valor da coluna de data, em YYYY-MM-DD, para o corte do período.

        Aceita YYYY-MM-DD, com ou sem a hora depois, e DD/MM/YYYY (a mesma coluna do
        Senado traz os dois, conforme o ano). Nulo e texto vazio ficam nulos, e o
        corte tira a linha.

        Args:
            coluna: A coluna ``coluna_data``.

        Returns:
            pd.Series: Os dias, como texto.

        Raises:
            APIError: Se algum valor vier em outro formato: comparado como texto, ele
                ficaria dentro ou fora do período por acaso.
        """
        texto = coluna.astype("string").str.strip().replace("", pd.NA)
        iso = texto.str.extract(r"^(\d{4}-\d{2}-\d{2})(?:$|[ T])")[0]
        partes = texto.str.extract(r"^(\d{2})/(\d{2})/(\d{4})$")
        dias: pd.Series = iso.fillna(partes[2] + "-" + partes[1] + "-" + partes[0])
        validos = pd.to_datetime(dias, format="%Y-%m-%d", errors="coerce").notna()
        fora = texto[texto.notna() & ~validos]
        if not fora.empty:
            raise APIError(
                f"{self.nome_buscador}: a coluna de data {coluna.name!r} veio com valores que não são datas em "
                f"YYYY-MM-DD nem em DD/MM/YYYY: {list(dict.fromkeys(fora))[:5]}. A API pode ter mudado o formato."
            )
        return dias

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta a URL da rota e os parâmetros da consulta.

        Args:
            **kwargs: Parâmetros de uma consulta (um valor só em cada id).

        Returns:
            dict: Parâmetros comuns a todas as páginas da consulta.
        """
        chave, rota = self._escolher_rota(kwargs)
        self._rota_atual = rota
        self._formato = kwargs.get('formato') or FORMATO_PADRAO
        # A API administrativa do Senado responde 406 ao CSV pedido só com o Accept do JSON e, na rota que
        # rotula o CSV como JSON (/contratacoes/empresas/csv), também só com o do CSV. Depois do CSV, a
        # consulta seguinte volta ao JSON (o Accept que a tabela pôs no __init__ fica nas demais).
        if self.type == 'CSV':
            self.session.headers["Accept"] = _ACCEPT_CSV
        elif self.session.headers.get("Accept") == _ACCEPT_CSV:
            self.session.headers["Accept"] = "application/json"
        valores = dict(kwargs)
        if rota.coluna_data is not None and valores.get('data_fim'):
            # Sem data_fim, a API vai até o fim do ano de data_inicio: só vale na janela de um ano (a dividida). A
            # rota calendario com coluna_data que manda data_fim é a anual com data_fim na query (__post_init__).
            if rota.calendario == 'ano' and rota.divide(valores) and valores['data_fim'].endswith('-12-31'):
                valores['data_fim'] = None
            else:
                valores['data_fim'] = _dia_seguinte(valores['data_fim'])
        for nome in self._campos_de_dia:
            if valores.get(nome):
                valores[nome] = date.fromisoformat(valores[nome]).strftime(rota.formato_data)
        no_caminho = {nome: valores[nome] for nome in rota.no_caminho}
        grupos: dict[str, Any] = {}
        if chave is not None and rota.padrao_id is not None:
            casados = rota.casar_id(valores[chave])
            if casados is None:
                raise ValidationError(f"{self._metodo}: '{chave}' fora do formato esperado: "
                                      f"{valores[chave]!r}.")
            grupos = casados
            no_caminho.update(grupos)
        elif chave is not None:
            no_caminho['id'] = valores[chave]
        # O dia único se vê em kwargs: em valores, data_fim já pode ter ido ao dia seguinte.
        um_dia = kwargs.get('data_inicio') and kwargs['data_inicio'] == kwargs.get('data_fim')
        caminho = rota.formatos.get(self._formato, rota.caminho)
        if rota.caminho_do_dia and um_dia:
            caminho = rota.caminho_do_dia
        elif rota.caminho_do_mes and _mes_inteiro(kwargs.get('data_inicio'), kwargs.get('data_fim')):
            caminho = rota.caminho_do_mes
            no_caminho['mes'] = kwargs['data_inicio'][:7].replace('-', '')
        # A barra que padrao_id deixa num grupo separa trechos do caminho.
        self._url = self.api_raiz + caminho.format(**{
            nome: quote(str(valor), safe="/" if nome in grupos else "") for nome, valor in no_caminho.items()
        })
        return self._montar_query(rota, valores)

    def _montar_query(self, rota: Rota, valores: dict[str, Any]) -> dict[str, Any]:
        """Junta os parâmetros fixos da rota, os filtros com valor e, na rota paginada, o tamanho da página.

        Args:
            rota: A rota da consulta.
            valores: Parâmetros de ``raspar()``, com as datas já no formato da API.

        Returns:
            dict: Parâmetros comuns a todas as páginas da consulta.
        """
        query: dict[str, Any] = dict(rota.fixos)
        # Vai todo filtro com valor, também o 0: periodo_livre conta o filtro presente, e tirá-lo da query
        # devolveria a janela padrão da API sem o filtro.
        query.update({
            parametro: valores[nome] for nome, parametro in rota.filtros.items() if _tem_valor(valores.get(nome))
        })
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
        """Os registros de uma resposta: a lista em :attr:`CHAVE_DA_LISTA`; um objeto só vira lista de um.

        As tabelas do Senado, cuja resposta tem outra forma, herdam de :class:`SenadoAPIScraper`.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro.

        Raises:
            APIError: Se a resposta não tiver a lista (ou o objeto) na chave.
        """
        dados = corpo.get(self.CHAVE_DA_LISTA) if isinstance(corpo, dict) else None
        if isinstance(dados, dict):
            return [dados]
        if not isinstance(dados, list):
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} não traz a lista {self.CHAVE_DA_LISTA!r}, "
                "e a coleta parou. "
                f"Começo do corpo: {str(corpo)[:TRECHO]}"
            )
        return dados

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas e guarda o total que a API informa, para :meth:`_download_data` conferir.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: Número de páginas (0 sem registros). A rota não paginada tem uma
            página, ou nenhuma se ``dados`` vier vazio (ou o corpo, na rota
            ``corpo_vazio_sem_registros``; no CSV, se só vier o cabeçalho).

        Raises:
            APIError: Se a API recusar a consulta (4xx), com a explicação que ela
                dá; se a rota paginada vier sem o header ``X-Total-Count``; ou se a
                consulta em CSV não vier em CSV (uma página de manutenção, por exemplo).
        """
        self._levantar_se_recusada(r0)
        if self._rota_atual is not None and self._rota_atual.corpo_vazio_sem_registros and not r0.content.strip():
            return 0
        if self.type == 'CSV':
            # Rota com formatos não é paginada; o CSV vale uma página, ou nenhuma se só trouxer o cabeçalho.
            return 1 if b"\n" in exigir_csv(r0, self.nome_buscador).content.strip() else 0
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
            planos = [
                plano for arquivo in sorted(glob.glob(os.path.join(pasta, f"*.{self.type.lower()}")))
                for plano in self._planos_da_pagina(arquivo)
            ]
            # Registro novo no meio da ordenação desloca as páginas: um item sai repetido e outro some, e
            # a contagem bruta ainda bate. Por isso conta os ids distintos, onde a tabela declara um.
            # As colunas da chave são as do schema: conta pelo registro achatado, como o parser.
            ids = self.colunas_id()
            recebidos = len(self._sem_repetidas(pd.DataFrame(planos, columns=ids)) if ids else planos)
            self._conferir_total(recebidos, f" em {self._url}")
            # Conferido: a base não reconta com as linhas prontas, que podem ser mais (um registro em várias)
            # ou menos (o corte do período).
            self._total_esperado = None
        return pasta

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> Any:
        """Grava a página e, se há total a conferir, guarda os registros dela, achatados, para não a reler."""
        corpo = super()._gravar_pagina(r, arquivo)
        if self.type == 'JSON':
            itens = self._itens(corpo)
            if self._total_esperado is not None:
                self._planos[arquivo] = [achatar(item) for item in itens]
        return corpo

    def _planos_da_pagina(self, path: str) -> list[dict[str, Any]]:
        """Os registros achatados de uma página: os guardados ao gravá-la ou, sem eles, os lidos do arquivo."""
        if path in self._planos:
            return self._planos[path]
        return [achatar(item) for item in self._itens(ler_json(path))]

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página, JSON ou CSV: um registro por linha, com as colunas do schema de saída.

        Args:
            path: Página gravada.

        Returns:
            pd.DataFrame: As colunas de ``self.colunas`` (as do schema, sem as de id). No CSV,
            a coluna fora de ``colunas_csv`` sai nula.

        Raises:
            ScraperError: Se nenhum registro da página puder ser lido (ver
                :meth:`AbstractScraper._conferir_itens`).
            APIError: Se a resposta não tiver ``dados``, ou se o CSV não trouxer uma coluna de ``colunas_csv``.
        """
        campos = self.schema_saida.model_fields if self.schema_saida is not None else {}
        if self.type == 'CSV':
            tabela = self._tabela_csv(path, campos)
            self._conferir_itens(path, [], len(tabela))
            return self._tipar(tabela)
        obrigatorias = [coluna for coluna in self.colunas if not _aceita_nulo(campos[coluna].annotation)]
        linhas = []
        erros: list[Exception] = []
        planos = self._planos_da_pagina(path)
        self._planos.pop(path, None)  # lida a página, os registros guardados não servem mais
        for plano in planos:
            faltando = [coluna for coluna in obrigatorias if coluna not in plano]
            if faltando:
                erros.append(KeyError(f"campos obrigatórios ausentes: {faltando}"))
                continue
            linhas.append({coluna: plano.get(coluna) for coluna in self.colunas})
        self._conferir_itens(path, erros, len(linhas))
        return self._tipar(pd.DataFrame(linhas, columns=self.colunas))

    def _tabela_csv(self, path: str, campos: Mapping[str, Any]) -> pd.DataFrame:
        """Lê uma página CSV (``;``, com aspas) nas colunas de ``colunas_csv``.

        O valor vazio vira nulo, como o que falta no fim da linha mais curta que o cabeçalho, e o
        ``S`` ou ``N`` da coluna booleana, booleano, para :meth:`_tipar` ler. A coluna do CSV fora
        de ``colunas_csv`` fica de fora, como o campo do JSON fora do schema, e a coluna do schema
        que o CSV não traz sai nula e ``object``, não o ``float64`` de NaN do ``reindex`` (a de texto
        ganha o dtype de texto em :func:`~raspe.schemas.base.conferir_saida`).

        Args:
            path: Página gravada.
            campos: Os campos do schema de saída.

        Returns:
            pd.DataFrame: As colunas de ``self.colunas``, ainda sem os dtypes do schema, que
            :meth:`_tipar` põe.

        Raises:
            APIError: Se o cabeçalho não trouxer uma coluna de ``colunas_csv``, ou se uma linha
                tiver mais valores que ele: a API mudou o CSV, e as colunas sairiam trocadas.
        """
        tabela = self._ler_csv(path, self.colunas_csv).rename(columns=self.colunas_csv)
        for coluna in tabela.columns:
            if _dtype(campos[coluna].annotation) == "boolean":
                # Outro valor fica como veio, para _tipar recusar.
                tabela[coluna] = tabela[coluna].map(lambda valor: _BOOLEANO_CSV.get(valor, valor))
        lida: pd.DataFrame = tabela.where(tabela.ne(""), None).reindex(columns=self.colunas)
        for coluna in set(self.colunas) - set(tabela.columns):
            lida[coluna] = pd.Series(None, index=lida.index, dtype=object)
        return lida

    def _ler_csv(self, path: str, esperadas: Collection[str]) -> pd.DataFrame:
        """Lê do CSV as colunas de cabeçalho ``esperadas``, como texto; o que falta no fim da linha curta sai vazio.

        Args:
            path: Página gravada.
            esperadas: Os cabeçalhos a ler; ``""`` lê o valor sem nome, além do cabeçalho.

        Returns:
            pd.DataFrame: As colunas ``esperadas``, com o nome do CSV.

        Raises:
            APIError: Como em :meth:`_tabela_csv`.
        """
        # Com um valor a mais que o cabeçalho, o pandas tomaria a primeira coluna por índice e deslocaria
        # as outras sem avisar: a leitura é do módulo csv.
        with open(path, encoding="utf-8-sig", newline="") as arquivo:
            cabecalhos, *linhas = [linha for linha in csv.reader(arquivo, delimiter=";") if linha]
        largura = max(map(len, linhas), default=0)
        if "" in esperadas and largura > len(cabecalhos):
            cabecalhos.append("")
        faltando = [cabecalho for cabecalho in esperadas if cabecalho not in cabecalhos]
        if faltando or largura > len(cabecalhos):
            problema = f"não traz as colunas {faltando}" if faltando else f"traz linha com {largura} valores"
            raise APIError(
                f"{self.nome_buscador}: o CSV de {self._url} {problema}, e a coleta parou. Cabeçalho: {cabecalhos}"
            )
        tabela = pd.DataFrame([linha + [""] * (len(cabecalhos) - len(linha)) for linha in linhas],
                              columns=cabecalhos, dtype=str)
        lidas: pd.DataFrame = tabela[list(esperadas)]
        return lidas

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Põe o dtype que guarda o tipo do schema: inteiro com nulo vira ``Int64``, e não float.

        Inteiro que chega como texto (``"5672"``, no XML convertido do Senado) vira número. O
        ``float`` vira ``float64``, mesmo quando todos os valores da página são redondos.

        Args:
            df: Linhas lidas.

        Returns:
            pd.DataFrame: O mesmo DataFrame, com os dtypes ajustados.

        Raises:
            APIError: Se uma coluna que o schema declara ``int``, ``float`` ou ``bool`` trouxer valor
                que não é desse tipo (texto, objeto, booleano, infinito e, no inteiro, fração): a API mudou o
                formato do campo, e convertê-lo em nulo perderia o dado.
        """
        if self.schema_saida is None:
            return df
        for coluna, campo in self.schema_saida.model_fields.items():
            dtype = _dtype(campo.annotation)
            # A coluna Int64 ou boolean já passou pela conferência: :meth:`_parse_page` tipa cada página, e
            # :meth:`_coletar` tipa de novo só o que mudou ao juntar as páginas (as colunas de id). A float64
            # passa de novo: o pandas já a monta assim do JSON, que pode trazer Infinity.
            if dtype is None or coluna not in df.columns or (dtype != "float64" and str(df[coluna].dtype) == dtype):
                continue
            if rotulo := _ROTULO_NUMERICO.get(dtype):
                numeros = pd.to_numeric(df[coluna], errors="coerce")
                # Texto vazio é nulo, como no pd.to_numeric sem coerce; booleano e infinito, que o
                # pd.to_numeric aceita como número, não são valor da API.
                invalidos = (
                    (numeros.isna() & df[coluna].notna() & df[coluna].ne(""))
                    | df[coluna].map(lambda valor: isinstance(valor, bool))
                    | numeros.abs().eq(float("inf"))
                )
                if dtype == "Int64":
                    invalidos |= numeros % 1 > 0
                fora = df[coluna][invalidos]
                if not fora.empty:
                    raise APIError(
                        f"{self.nome_buscador}: a coluna {coluna!r}, que o schema declara {rotulo[0]}, veio de "
                        f"{self._url} com valores que não são {rotulo[1]}: {list(dict.fromkeys(map(str, fora)))[:5]}. "
                        "A API pode ter mudado o formato do campo."
                    )
                df[coluna] = numeros
            elif not (fora := df[coluna][df[coluna].notna() & ~df[coluna].map(pd.api.types.is_bool)]).empty:
                raise APIError(
                    f"{self.nome_buscador}: a coluna {coluna!r}, que o schema declara booleana, veio de {self._url} "
                    f"com valores que não são booleanos: {list(dict.fromkeys(map(str, fora)))[:5]}. A API pode ter "
                    "mudado o formato do campo."
                )
            df[coluna] = df[coluna].astype(dtype)
        return df


class DocumentoPorId(APIScraper):
    """Base das tabelas de um documento por id (PDF, DOCX, texto), uma linha por id pedido.

    A subclasse lê o documento em ``_parse_page`` e, em ``_find_n_pags``, devolve 0 para o que a
    fonte não tem: a linha dele sai com as demais colunas nulas. A página é gravada com os bytes da
    resposta, como ``.html``, o tipo que a base conhece para o que não é JSON.
    """

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS']:
        return 'HTML'

    def _coletar(self, **kwargs: Any) -> pd.DataFrame:
        """Coleta um documento; o que a fonte não tem dá a linha com as demais colunas nulas.

        Args:
            **kwargs: Parâmetros já validados, com um id só.

        Returns:
            pd.DataFrame: Uma linha.
        """
        df = super()._coletar(**kwargs)
        if not df.empty:
            return df
        return self._com_ids(pd.DataFrame([dict.fromkeys(self.colunas)]), kwargs)

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava os bytes da resposta, sem decodificar."""
        with open(arquivo, "wb") as pagina:
            pagina.write(r.content)


class CamaraAPIScraper(APIScraper):
    """Base das tabelas da API de Dados Abertos da Câmara: a raiz é :data:`API_CAMARA`.

    A resposta traz os registros em ``dados`` (ver :meth:`APIScraper._itens`).
    """

    api_raiz = API_CAMARA

    def _pedir_a(self, raspador: BaseScraper, **parametros: Any) -> pd.DataFrame:
        """Coleta com outro raspador da Câmara, com a sessão, o ritmo e a pasta de downloads deste."""
        for atributo in (
            'session', 'timeout', 'max_retries', 'max_retry_after', 'sleep_time', '_intervalo',
            '_download_path', '_raiz_temporaria',
        ):
            setattr(raspador, atributo, getattr(self, atributo))
        return raspador.raspar(**parametros)


def _anos(inicio: str, fim: str) -> list[tuple[str, str]]:
    """Primeiro e último dia de cada ano de ``inicio`` a ``fim`` (YYYY-MM-DD)."""
    return [(f"{ano}-01-01", f"{ano}-12-31") for ano in range(int(inicio[:4]), int(fim[:4]) + 1)]


def _meses(inicio: str, fim: str) -> list[tuple[str, str]]:
    """Primeiro e último dia de cada mês de ``inicio`` a ``fim`` (YYYY-MM-DD), sem o limite de data do pandas."""
    meses = []
    for indice in range(int(inicio[:4]) * 12 + int(inicio[5:7]) - 1, int(fim[:4]) * 12 + int(fim[5:7])):
        ano, mes = divmod(indice, 12)
        mes += 1
        meses.append((f"{ano}-{mes:02d}-01", f"{ano}-{mes:02d}-{calendar.monthrange(ano, mes)[1]:02d}"))
    return meses


# Marca do embrulho de lista sem a chave esperada (``None`` é lista vazia).
_FORA = object()


def _vazio(no: Any) -> bool:
    """Diz se o nó do JSON do Senado é coleção vazia: nulo, texto vazio ou objeto vazio (o XML sem itens)."""
    return no is None or (isinstance(no, (str, dict)) and not no)


def _como_lista(no: Any) -> list[Any] | None:
    """Lista de registros de um nó do JSON do Senado: objeto único vira lista de um, ausente vira vazia.

    Nas rotas que o Senado converte de XML, coleção de um item só chega como objeto,
    e coleção vazia some da resposta (ou chega nula, ou como texto vazio).

    Returns:
        list | None: A lista; ``None`` se o nó não for lista, objeto ou nulo.
    """
    if no is None or no == "":
        return []
    if isinstance(no, dict):
        return [no]
    if isinstance(no, list):
        return no
    return None


# Chaves que o XML convertido do Senado põe ao lado da coleção, e que ``"*"`` não conta.
_METADADOS_XML = frozenset({"Metadados", "noNamespaceSchemaLocation"})


class SenadoAPIScraper(APIScraper):
    """Base das tabelas da API de Dados Abertos do Senado: diz onde ficam os registros na resposta.

    A resposta do Senado tem duas formas. As rotas novas (``/votacao``, ``/processo``)
    devolvem a lista de registros direto, ou dentro de uma chave
    (``{"votacoes": [...]}``). As antigas são XML convertido: os registros ficam
    no fim de uma cadeia de objetos (``{"VotacoesComissao": {"Votacoes": {"Votacao":
    [...]}}}``), a coleção de um item só vem como objeto e a coleção vazia some.

    Atributos de classe (a subclasse declara):
        registros: Chaves do caminho até a lista de registros; vazio quando a
            resposta já é a lista. ``"*"`` casa a chave única do objeto (a raiz,
            cujo nome muda de rota para rota na mesma tabela), sem contar os
            metadados que o XML convertido põe ao lado da coleção (``Metadados``,
            ``noNamespaceSchemaLocation``): ``("*", "*", "*")`` lê ``Lista* >
            coleção > item`` de qualquer lista.
        listas: Campo do registro -> chave do item dentro dele, para as listas
            que o XML embrulha (``{"Votos": {"Voto": [...]}}``). O campo vira a
            lista (``votos``), sempre lista, vazia se faltar. Chave ``None`` é o item
            repetido sem embrulho (``{"partes": {...}}`` com um, ``{"partes": [...]}``
            com vários). O campo pode ser um caminho (``"presidente.liderancas"``): a lista
            fica no objeto de fora, que o achatamento depois vira colunas com prefixo; sem
            o objeto de fora, nada muda. O caminho atravessa também os itens de uma lista
            (``"Mandatos.Suplentes"`` desembrulha os suplentes de cada mandato), e a lista de
            fora, também em ``listas``, é desembrulhada antes, qualquer que seja a ordem da
            declaração.
        listas_de_texto: Campos de ``listas`` cujos itens são texto
            (``{"Classes": {"Classe": "Saúde"}}``): o texto único, que o XML manda sem a
            lista, vira lista de um (``["Saúde"]``), e o texto vazio, lista vazia. Nas
            demais listas o texto no lugar dos objetos é resposta fora do formato.
        sem_prefixo: Objetos do registro cujos campos sobem para o registro, sem
            prefixo: ``{"IdentificacaoParlamentar": {"CodigoParlamentar": ...}}`` dá a
            coluna ``codigo_parlamentar``, e não ``identificacao_parlamentar_codigo_parlamentar``.
            Sobem antes de ``listas``, que então os vê como campos do registro.
        explodir: Lista do registro, como ``(campo, chave)``, cujos itens viram os
            registros, cada um com os campos do registro de fora:
            ``("Pronunciamentos", "Pronunciamento")`` numa lista de sessões dá um
            registro por pronunciamento, com os campos da sessão. Chave ``None`` é a
            lista sem embrulho, como em ``listas`` (``("Partes", None)``), só para o
            campo que a API nunca embrulha: sem chave, o embrulho passaria por item
            único. O registro sem itens não dá linha. Vem antes de ``sem_prefixo`` e ``listas``, que então
            veem os campos do item.
    """

    api_raiz = API_SENADO
    registros: ClassVar[tuple[str, ...]] = ()
    listas: ClassVar[Mapping[str, str | None]] = {}
    listas_de_texto: ClassVar[frozenset[str]] = frozenset()
    sem_prefixo: ClassVar[tuple[str, ...]] = ()
    explodir: ClassVar[tuple[str, str | None] | None] = None
    # ``listas`` com cada caminho já dividido em chaves e marcado se está em ``listas_de_texto``, feito uma vez
    # na declaração da tabela.
    _listas_divididas: ClassVar[tuple[tuple[tuple[str, ...], str | None, bool], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Divide e confere os caminhos de ``listas`` na declaração da tabela.

        Raises:
            TypeError: Se um caminho de ``listas`` tiver trecho vazio (``"Sessao."``, ``"a..b"``), ou se
                ``listas_de_texto`` tiver campo fora de ``listas``.
        """
        super().__init_subclass__(**kwargs)
        if fora := sorted(cls.listas_de_texto - cls.listas.keys()):
            raise TypeError(f"{cls.__name__}: 'listas_de_texto' com campos fora de 'listas': {fora}.")
        # Do caminho mais curto ao mais longo: a lista de fora vira lista antes que o caminho de dentro a atravesse.
        cls._listas_divididas = tuple(sorted(
            ((tuple(caminho.split(".")), chave, caminho in cls.listas_de_texto)
             for caminho, chave in cls.listas.items()),
            key=lambda dividida: len(dividida[0]),
        ))
        malformados = [".".join(chaves) for chaves, _, _ in cls._listas_divididas if "" in chaves]
        if malformados:
            raise TypeError(f"{cls.__name__}: caminho de 'listas' com trecho vazio: {malformados}.")

    def _registros_de(self, corpo: Any) -> tuple[str, ...]:  # pylint: disable=unused-argument
        """O caminho até os registros de uma resposta: ``registros``.

        A tabela cujas respostas mudam de forma (listas em JSON e em XML convertido na
        mesma rota) o escolhe pela resposta.

        Args:
            corpo: Resposta decodificada.

        Returns:
            tuple[str, ...]: As chaves até os registros, como em ``registros``.
        """
        return self.registros

    def _404_do_registro(self, r0: requests.Response, detalhe: str | None = None) -> bool:
        """Diz se o 404 é o que a API dá ao registro desta consulta, e não o de rota inexistente.

        O do registro (o pronunciamento sem texto, a sessão sem notas) é o problema com
        ``instance`` igual ao caminho pedido e sem ``detail``; o de rota que o servidor não
        conhece traz ``detail`` ("No static resource").

        Args:
            r0: Resposta 404.
            detalhe: Trecho do ``detail`` da rota que explica o 404 do registro. Sem ele,
                o 404 do registro é o que não traz ``detail``.
        """
        try:
            corpo = r0.json()
        except ValueError:
            return False
        instancia = corpo.get('instance') if isinstance(corpo, dict) else None
        if not instancia or not self._url.endswith(instancia):
            return False
        return 'detail' not in corpo if detalhe is None else detalhe in str(corpo.get('detail'))

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros de uma resposta do Senado, seguindo ``registros`` (ou ``_registros_de``).

        Na resposta de XML convertido (a raiz traz ``Metadados``), a chave que falta
        depois da raiz é coleção vazia: o XML omite o elemento sem itens. Sem
        ``Metadados``, a chave que falta é resposta fora do formato (um erro com
        status 200, por exemplo), salvo quando falta num objeto vazio que veio de
        uma chave nomeada (``{"blocos": {}}``): ali não há registro nenhum. O objeto
        vazio sob ``"*"`` na raiz (``{"Erro": {}}``) continua fora do formato; depois
        da raiz do XML convertido, o objeto só com metadados é coleção vazia. ``"*"``
        não confere o nome da coleção, só que ela é a única chave de dados e traz um
        objeto ou uma lista.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro (por item de ``explodir``, onde a
            tabela o declara), com os campos de ``listas`` já como lista.

        Raises:
            APIError: Se a resposta não tiver a forma de ``registros`` ou de ``explodir``.
        """
        no = corpo
        xml_convertido = False
        registros = self._registros_de(corpo)
        for nivel, (anterior, chave) in enumerate(zip((None, *registros), registros)):
            if not isinstance(no, dict):
                self._fora_do_formato(corpo)
            if chave == "*":
                dados = [nome for nome in no if nome not in _METADADOS_XML]
                if xml_convertido and not dados:
                    return []
                # Depois da raiz, só coleção: o texto vazio de um campo não passa por coleção vazia.
                if len(dados) != 1 or (nivel and not isinstance(no[dados[0]], (dict, list))):
                    self._fora_do_formato(corpo)
                chave = dados[0]
            if xml_convertido and no.get(chave) in (None, ""):
                return []
            elif not no and anterior not in (None, "*"):
                return []
            elif chave not in no:
                self._fora_do_formato(corpo)
            else:
                no = no[chave]
            if nivel == 0:
                xml_convertido = isinstance(no, dict) and "Metadados" in no
        itens = _como_lista(no)
        if itens is None or not all(isinstance(item, dict) for item in itens):
            self._fora_do_formato(corpo)
        if self.explodir is not None:
            itens = [linha for item in itens for linha in self._explodido(item, *self.explodir)]
        return [self._desembrulhar(item) for item in itens]

    def _explodido(self, item: dict[str, Any], campo: str, chave: str | None) -> list[dict[str, Any]]:
        """Um registro por item da lista ``campo`` > ``chave`` (``campo``, sem chave), com os campos de ``item``.

        Raises:
            APIError: Se a lista não vier embrulhada em ``chave`` (sem chave, se o campo
                não for lista nem objeto), se um item não for objeto ou se tiver o nome de
                um campo de ``item``.
        """
        fora = {nome: valor for nome, valor in item.items() if nome != campo}
        linhas = []
        for dentro in self._lista_embrulhada(item, campo, chave):
            problema = None
            if not isinstance(dentro, dict):
                problema = "não é um objeto"
            elif repetidos := sorted(dentro.keys() & fora.keys()):
                problema = f"repete os campos {repetidos}"
            if problema:
                raise APIError(
                    f"{self.nome_buscador}: um item de {campo!r} de um registro de {self._url} {problema}, "
                    "e a coleta parou."
                )
            linhas.append({**fora, **dentro})
        return linhas

    def _fora_do_formato(self, corpo: Any) -> NoReturn:
        """Levanta ``APIError``: a resposta não tem os registros onde ``registros`` diz."""
        caminho = " > ".join(self._registros_de(corpo)) or "uma lista"
        raise APIError(
            f"{self.nome_buscador}: a resposta de {self._url} não traz os registros em {caminho}, e a coleta "
            f"parou. Começo do corpo: {str(corpo)[:TRECHO]}"
        )

    def _desembrulhar(self, item: dict[str, Any]) -> dict[str, Any]:
        """Sobe os campos de ``sem_prefixo`` e troca cada campo de ``listas`` pela lista que ele embrulha.

        O item nulo ou de texto vazio (o elemento sem conteúdo do XML, como o bloco de uma comissão sem
        membros) sai da lista.

        Args:
            item: Registro da resposta.

        Returns:
            dict: Cópia do registro, com os campos de ``sem_prefixo`` no registro e
            cada campo de ``listas`` como lista.

        Raises:
            APIError: Se o embrulho não trouxer a chave esperada (a API mudou o
                nome do item, e a lista sairia vazia sem aviso), ou se um campo de
                ``sem_prefixo`` não for objeto ou tiver o nome de um campo do registro.
        """
        if not self.listas and not self.sem_prefixo:
            return item
        item = dict(item)
        for objeto in self.sem_prefixo:
            campos = item.pop(objeto, None) or {}
            if not isinstance(campos, dict):
                raise APIError(
                    f"{self.nome_buscador}: {objeto!r} de um registro de {self._url} não é um objeto, e a coleta "
                    f"parou. Valor: {str(campos)[:TRECHO]}"
                )
            repetidos = sorted(campos.keys() & item.keys())
            if repetidos:
                raise APIError(
                    f"{self.nome_buscador}: {objeto!r} de um registro de {self._url} repete os campos {repetidos} "
                    "do registro, e a coleta parou."
                )
            item.update(campos)
        for caminho, chave, texto in self._listas_divididas:
            for alvo in self._objetos_de_fora(item, caminho):
                lista = self._lista_embrulhada(alvo, caminho[-1], chave, texto)
                alvo[caminho[-1]] = [valor for valor in lista if valor is not None and valor != ""]
        return item

    def _objetos_de_fora(self, item: dict[str, Any], caminho: tuple[str, ...]) -> list[dict[str, Any]]:
        """Os objetos que guardam a lista de um caminho de ``listas``, copiados da resposta, que não muda.

        Args:
            item: Registro (já uma cópia).
            caminho: O caminho dividido em chaves; o último trecho é a lista.

        Returns:
            list[dict]: Os objetos de fora: o registro, na lista do próprio registro; um por item, onde o
            caminho atravessa uma lista (o item vazio, nulo ou texto vazio, fica de fora); nenhum se algum
            trecho do caminho faltar ou vier vazio.

        Raises:
            APIError: Se um trecho do caminho, ou um item da lista atravessada, vier com outro tipo (texto).
        """
        alvos = [item]
        for nome in caminho[:-1]:
            proximos: list[dict[str, Any]] = []
            for alvo in alvos:
                dentro = alvo.get(nome)
                if _vazio(dentro):
                    continue
                objetos = dentro if isinstance(dentro, list) else [dentro]
                if not all(isinstance(objeto, dict) or _vazio(objeto) for objeto in objetos):
                    raise APIError(
                        f"{self.nome_buscador}: {nome!r} de um registro de {self._url} não é um objeto nem uma lista "
                        f"de objetos, e a lista {'.'.join(caminho)!r} não pôde ser lida. Valor: {str(dentro)[:TRECHO]}"
                    )
                copias = [dict(objeto) if isinstance(objeto, dict) else objeto for objeto in objetos]
                alvo[nome] = copias if isinstance(dentro, list) else copias[0]
                proximos.extend(objeto for objeto in copias if isinstance(objeto, dict))
            alvos = proximos
        return alvos

    def _lista_embrulhada(self, item: dict[str, Any], campo: str, chave: str | None, texto: bool = False) -> list[Any]:
        """A lista que o XML embrulha em ``item[campo][chave]`` (em ``item[campo]``, sem chave); vazia se faltar.

        Com ``texto`` (os campos de ``listas_de_texto``), o texto único vira lista de um.

        Raises:
            APIError: Se o embrulho não trouxer a chave esperada (a API mudou o nome
                do item, e a lista sairia vazia sem aviso).
        """
        dentro = item.get(campo)
        # Embrulho com outra chave é resposta fora do formato.
        if _vazio(dentro):
            return []
        if chave is not None and isinstance(dentro, dict):
            dentro = dentro.get(chave, _FORA)
        if texto and isinstance(dentro, str) and dentro:
            dentro = [dentro]
        lista = _como_lista(dentro)
        if lista is None:
            falta = f"não traz a lista {chave!r}" if chave is not None else "não é lista nem objeto"
            raise APIError(
                f"{self.nome_buscador}: o campo {campo!r} de um registro de {self._url} {falta}, e a coleta parou. "
                f"Campo: {str(item.get(campo))[:TRECHO]}"
            )
        return lista


def _status_de(corpo: Any) -> int | None:
    """O ``statusCode`` que a API administrativa do Senado põe no corpo, se ele o trouxer como inteiro."""
    status = corpo.get("statusCode") if isinstance(corpo, dict) else None
    return status if isinstance(status, int) else None


class SenadoAdmAPIScraper(SenadoAPIScraper):
    """Base das tabelas da API de Dados Abertos Administrativos do Senado: a raiz é :data:`API_SENADO_ADM`.

    A API é outra, mas a resposta tem as formas que :class:`SenadoAPIScraper` já lê: a
    lista de registros dentro de ``data``, ao lado de ``statusCode`` e ``msg`` (o
    ``registros`` padrão), ou direto (``registros = ()``). É JSON nativo, sem o XML
    convertido da API legislativa. O ``statusCode`` de erro dentro da resposta levanta
    ``APIError``, mesmo com HTTP 200; o ``statusCode`` 5xx é antes repetido como o HTTP 5xx
    (ver :meth:`_com_retry`). O valor em reais que vem como texto com vírgula decimal
    (``"1.915,00"``, no CSV e em parte do JSON) vira número nas colunas ``float``. A consulta
    sem registros (o ano sem despesas, o senador sem dados) responde 404 sem corpo e sai sem
    linhas; o 404 com corpo (rota inexistente) continua erro.

    Atributos de classe (a subclasse declara, além dos de :class:`SenadoAPIScraper`):
        prefixo_do_item: Nome sob o qual os campos do item de ``explodir`` entram no
            registro, para o item que repete nomes do registro de fora: com ``"objeto"``,
            o ``id`` de cada objeto da transação vira ``objeto_id``. Com ele, o registro
            sem itens dá uma linha, com as colunas do item nulas, como no CSV da API. O item
            tem de trazer todo campo que o schema declara sob o prefixo.
    """

    api_raiz = API_SENADO_ADM
    registros = ("data",)
    prefixo_do_item: ClassVar[str | None] = None

    def _explodido(self, item: dict[str, Any], campo: str, chave: str | None) -> list[dict[str, Any]]:
        """Explode como :class:`SenadoAPIScraper`, com os campos do item sob ``prefixo_do_item``, se declarado.

        Raises:
            APIError: Também se o registro não trouxer a lista ``campo``, ou se um item não trouxer
                um dos campos dele que o schema declara: a coluna, que aceita nulo por causa do
                registro sem itens, sairia nula sem aviso.
        """
        prefixo = self.prefixo_do_item
        if prefixo is None:
            return super()._explodido(item, campo, chave)
        if campo not in item:
            raise APIError(
                f"{self.nome_buscador}: um registro de {self._url} não traz a lista {campo!r}, e a coleta parou. "
                f"Campos: {sorted(item)}"
            )
        itens = self._lista_embrulhada(item, campo, chave)
        if not itens:
            return [item]
        com_prefixo = [{prefixo: dentro} if isinstance(dentro, dict) else dentro for dentro in itens]
        linhas = super()._explodido({**item, campo: com_prefixo}, campo, None)
        do_item = {coluna for coluna in self.colunas if coluna.startswith(f"{prefixo}_")}
        for linha in linhas:
            if faltando := do_item - achatar(linha).keys():
                raise APIError(
                    f"{self.nome_buscador}: um item de {campo!r} de um registro de {self._url} não traz os campos das "
                    f"colunas {sorted(faltando)}, e a coleta parou. Campos: {sorted(linha[prefixo])}"
                )
        return linhas

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas como :class:`APIScraper`, com o 404 sem corpo como consulta sem registros."""
        if r0.status_code == 404 and not r0.content:
            return 0
        return super()._find_n_pags(r0)

    def _com_retry(self, enviar: Callable[[], requests.Response], max_retries: int | None = None) -> requests.Response:
        """Faz a requisição com o retry da base, que repete também o ``statusCode`` 5xx no corpo com HTTP 200.

        A API responde o erro de servidor (``"Erro ao gerar dados"``) com HTTP 200 e o
        ``statusCode`` no corpo. A resposta da última tentativa volta como veio: :meth:`_itens`
        levanta ``APIError`` com a ``msg`` dela.

        Args:
            enviar: Função sem argumentos que faz a requisição.
            max_retries: Número máximo de tentativas. Se None, usa self.max_retries.

        Returns:
            requests.Response: Resposta da requisição.

        Raises:
            ScraperError: Os erros de :meth:`BaseScraper._com_retry`.
            requests.RequestException: Idem.
        """
        tentativas = max_retries if max_retries is not None else self.max_retries
        feitas = 0

        def enviar_e_conferir() -> requests.Response:
            nonlocal feitas
            feitas += 1
            r = enviar()
            # Só o corpo de objeto JSON traz o statusCode: o CSV, também o da rota que se rotula JSON, nem é lido.
            if r.status_code < 400 and feitas < tentativas and r.content[:64].lstrip()[:1] == b"{":
                try:
                    status = _status_de(exigir_json(r, self.nome_buscador))
                except APIError:
                    status = None
                if status is not None and status >= 500:
                    r.status_code = status  # a base repete a resposta com status de servidor
            return r

        return super()._com_retry(enviar_e_conferir, max_retries)

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros da resposta, depois de conferir o ``statusCode`` que ela traz.

        Raises:
            APIError: Se a resposta trouxer ``statusCode`` fora de 2xx, com a ``msg`` dela.
        """
        status = _status_de(corpo)
        if status is not None and not 200 <= status < 300:
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} traz statusCode {status}: {corpo.get('msg')}",
                status_code=status,
            )
        return super()._itens(corpo)

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Põe os dtypes como :class:`APIScraper`, com o texto em vírgula decimal (``"1.915,00"``) lido como número.

        A API escreve assim os valores em reais no CSV e, em parte das rotas, também no JSON.
        """
        campos = self.schema_saida.model_fields if self.schema_saida is not None else {}
        for coluna, campo in campos.items():
            if coluna in df.columns and _dtype(campo.annotation) == "float64":
                df[coluna] = _ponto_decimal(df[coluna])
        return super()._tipar(df)


# Linha de conteúdo do iCal (RFC 5545, 3.1): nome, parâmetros (o valor entre aspas pode ter ``:``) e valor.
_LINHA_ICAL = re.compile(r'([^:;]+)((?:;[^:;=]+=(?:"[^"]*"|[^:;]*))*):(.*)')


def ler_ical(texto: str) -> list[dict[str, str]]:
    r"""Os eventos (``VEVENT``) de um calendário iCal, um dicionário por evento.

    Desdobra as linhas continuadas e tira os escapes do formato (``\n`` vira quebra de linha;
    ``\,``, ``\;`` e ``\\``, o caractere). As chaves são os nomes das propriedades, como o
    calendário os escreve (``DTSTART``); os parâmetros (``;TZID=...``) ficam de fora. A
    propriedade repetida num evento fica com o primeiro valor, e as dos componentes de dentro
    do evento (o alarme, ``VALARM``), de fora. ``BEGIN`` e ``END`` valem em qualquer caixa.

    Args:
        texto: O calendário.

    Returns:
        list[dict[str, str]]: Um dicionário por evento, na ordem do calendário.

    Examples:
        >>> ler_ical("BEGIN:VEVENT\r\nUID:1\r\nSUMMARY:Sessão\\, às 9h\r\nEND:VEVENT\r\n")
        [{'UID': '1', 'SUMMARY': 'Sessão, às 9h'}]
    """
    linhas = re.sub(r"\n[ \t]", "", texto.replace("\r\n", "\n")).split("\n")
    eventos: list[dict[str, str]] = []
    evento: dict[str, str] | None = None
    dentro = 0  # componentes abertos dentro do evento
    for linha in linhas:
        marca = linha.strip().upper()
        if evento is None:
            if marca == "BEGIN:VEVENT":
                evento = {}
        elif marca.startswith("BEGIN:"):
            dentro += 1
        elif marca.startswith("END:"):
            if dentro:
                dentro -= 1
            else:
                eventos.append(evento)
                evento = None
        elif not dentro and (casada := _LINHA_ICAL.fullmatch(linha)):
            valor = re.sub(r"\\([\\;,nN])", lambda m: "\n" if m[1] in "nN" else m[1], casada[3])
            evento.setdefault(casada[1].upper(), valor)
    return eventos


class SenadoICalScraper(SenadoAPIScraper):
    """Base das agendas do Senado em iCal (``text/calendar``): um evento (``VEVENT``) por registro.

    As propriedades do evento viram colunas com o nome em minúsculas (``DTSTART`` dá ``dtstart``), lidas
    por :func:`ler_ical`. A página é gravada como veio, em ``.ics``; o corpo vazio é a agenda sem eventos.
    """

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self.session.headers["Accept"] = _ACCEPT_ICAL

    @property
    def type(self) -> Literal['ICS']:
        """``ICS``: as páginas são calendários, gravados em ``.ics``."""
        return 'ICS'

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Uma página com eventos; nenhuma com o corpo vazio ou o calendário sem eventos.

        Raises:
            APIError: Se a API recusar a consulta (4xx) ou se o corpo não for um calendário.
        """
        self._levantar_se_recusada(r0)
        return 1 if r0.content.strip() and ler_ical(exigir_ical(r0, self.nome_buscador)) else 0

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava o calendário como veio (em UTF-8, sem o BOM)."""
        with open(arquivo, "w", encoding="utf-8", newline="") as f:
            f.write(exigir_ical(r, self.nome_buscador))

    def _planos_da_pagina(self, path: str) -> list[dict[str, Any]]:
        """Os eventos achatados de um calendário gravado."""
        with open(path, encoding="utf-8", newline="") as f:
            return [achatar(evento) for evento in ler_ical(f.read())]
