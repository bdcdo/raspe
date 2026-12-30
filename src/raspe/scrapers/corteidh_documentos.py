"""Catálogo de documentos da Corte Interamericana de Direitos Humanos, pela base oficial de jurisprudência.

Exemplo:
    >>> import raspe
    >>> corteidh = raspe.scraper("corteidh")
    >>> df = corteidh.documentos(tipo="sentenca", pais="Brasil")
"""

import re
import warnings
from datetime import date
from typing import Any, Literal

import pandas as pd
import requests

from ..base_scraper import BaseScraper
from ..corpo_json import exigir_json, ler_json
from ..exceptions import APIError, ScraperError
from ..schemas.base import grafias_do_portal, sem_caixa_nem_acento
from ..schemas.corteidh import InputCorteIDHDocumentos, OutputCorteIDHDocumentos
from ..utils import nivel_de_pilha_fora_do_pacote
from .corteidh import ler_data_por_extenso

URL_BASE = "https://jurisprudencia.corteidh.or.cr"

# Os códigos dos filtros, de /v1/sources/35896/fields/{tipoDeDocumento,estado}/values.
TIPOS = {
    "sentenca": "r06r9jye99o4szy",
    "supervisao": "r06r9jz3o4olhlq",
    "medidas_provisorias": "r06r9jyw9287u29",
    "pedido_medidas_provisorias": "r06rk94k58yism3",
    "rejeicao_medidas_provisorias": "r06rk94fq86czmy",
    "opiniao_consultiva": "r06r9jyx5a802uh",
    "pedido_opiniao_consultiva": "r06r9jz2t5s79ji",
    "rejeicao_opiniao_consultiva": "r06r9jyzhc0r4lq",
    "provas_e_audiencias": "r06r9jyye4jyj2e",
    "fundo_de_assistencia": "r06r9jyti7jbpzi",
    "outras_resolucoes": "r06s4hgia250h3a",
}
PAISES = {
    "Argentina": "r06r5ybrt450400",
    "Barbados": "r06r5ybrt45d74x",
    "Bolivia": "r06r5ybrt45evm5",
    "Brasil": "r06r5ybrt45ges3",
    "Chile": "r06r5ybrt45hxex",
    "Colombia": "r06r5ybrt45jdhs",
    "Costa Rica": "r06r5ybrt45kshx",
    "Ecuador": "r06r5ybrt45o39u",
    "El Salvador": "r06r5ybrt45pjqr",
    "Guatemala": "r06r5ybrt45rpbl",
    "Haití": "r06r5ybrt45u6sq",
    "Honduras": "r06r5ybrt45v7tg",
    "México": "r06r5ybrt45xflp",
    "Nicaragua": "r06r5ybrt45yody",
    "Panamá": "r06r5ybrt45zr14",
    "Paraguay": "r06r5ybrt460rkq",
    "Perú": "r06r5ybrt461sil",
    "República Dominicana": "r06r5ybrt462t6r",
    "Surinam": "r06r5ybrt463txn",
    "Trinidad y Tobago": "r06r5ybrt464vrh",
    "Uruguay": "r06r5ybrt465zml",
    "Venezuela": "r06r5ybrt46726m",
}
# Primeiro dia pedido quando a busca não tem data inicial; a base começa em julho de 1981.
_INICIO = "1980-01-01"

_SERIE = re.compile(r"Serie ([AC]) No\.? ?(\d+)")
_DATA = re.compile(r"\d{1,2}[º°]? de \w+ del? \d{4}", re.IGNORECASE)
# O título escreve "Vs. Dominicana" em parte dos casos da República Dominicana.
_NOMES = {**grafias_do_portal(PAISES), "dominicana": "República Dominicana"}
_PAIS = re.compile(rf"(?:\bvs?\b|\brespecto\b).*?\b({'|'.join(_NOMES)})\b")


def _data_do_titulo(titulo: str) -> str | None:
    """A última data do título, que é a do documento: antes dela podem vir as de outras sentenças."""
    datas = _DATA.findall(titulo)
    try:
        return ler_data_por_extenso(datas[-1]) if datas else None
    except ValueError:
        return None


def _pais_do_titulo(titulo: str) -> str | None:
    """O Estado do caso (``Vs. Perú``) ou da medida (``respecto de la República de Colombia``)."""
    achado = _PAIS.search(sem_caixa_nem_acento(titulo))
    return _NOMES[achado[1]] if achado else None


class ScraperCorteIDHDocumentos(BaseScraper):
    """Documentos da base oficial de jurisprudência da Corte, um por linha, sem o texto nem o PDF.

    O que se viu na base em 2026-12-30, com 2.945 documentos:

    - Abre sem login nem verificação e responde em JSON. Cada busca entrega até 500 resultados: a
      página seguinte dá 404 com ``pagination_limit_exceeded``. A página vai até 100 itens (75 KB,
      5 a 10 s), mesmo que se peçam mais.
    - A busca vem da mais recente para a mais antiga. Quando passa de 500 resultados, o raspador faz
      outra, que termina no dia do último documento recebido, e assim até o fim. A soma dos trechos
      bateu com o total do portal nos três tipos que passam de 500.
    - Os itens não trazem o tipo: ele vem do filtro, e por isso há uma busca por tipo. Cerca de cem documentos
      têm dois. Dois documentos da base não têm nenhum e não são alcançados.
    - A data do portal (``document_date``) difere da do título em 72 documentos, 58 deles por um dia a mais, e
      onde se conferiu a certa é a do título: é ela que sai em ``data``. O filtro de período e a ordem da
      busca seguem a do portal, que falta em alguns itens e sai em ``data_portal``.
    - O país vem do título; o filtro do portal deu os mesmos documentos nos três países conferidos.
    """

    schema_entrada = InputCorteIDHDocumentos
    schema_saida = OutputCorteIDHDocumentos
    coluna_id = 'id_documento'
    # ``tipos`` não está na página: quem a preenche é :meth:`_coletar`.
    colunas = [coluna for coluna in OutputCorteIDHDocumentos.colunas_da_fonte() if coluna != 'tipos']
    unidade = "documentos"

    # Os máximos do portal.
    ITENS_POR_PAGINA = 100
    MAX_RESULTADOS = 500

    def __init__(self, debug: bool = True):
        super().__init__("CORTEIDH_DOCUMENTOS", debug)
        self.sleep_time = 2
        # Total da última busca, antes do corte em MAX_RESULTADOS.
        self._total = 0

    @property
    def api_base(self) -> str:
        return f"{URL_BASE}/search.json"

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS']:
        return 'JSON'

    @property
    def query_page_name(self) -> str:
        return 'page'

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta a busca de um tipo, com os parâmetros que a página do portal manda."""
        query = {
            'product_id': 'WW',
            'jurisdiction': 'EA',
            'content_type': '79',
            'bypass_rabl': 'true',
            'include_local_exclusive': 'true',
            'type': 'document',
            'locale': 'es',
            'sort': 'date',
            'per_page': self.ITENS_POR_PAGINA,
            'tipoDeDocumento': TIPOS[kwargs['tipo']],
        }
        if kwargs['pais']:
            query['estado'] = PAISES[kwargs['pais']]
        inicio = str(kwargs['data_inicio'] or "").strip()
        fim = str(kwargs['data_fim'] or "").strip()
        if inicio or fim:
            # A ponta que falta não pode inverter o período.
            inicio = inicio or min(_INICIO, fim)
            query['date'] = f"{inicio}..{fim or max(date.today().isoformat(), inicio)}"
        return query

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo total do portal, até o máximo de uma busca.

        Raises:
            APIError: Se o portal recusar a consulta ou responder sem a contagem.
        """
        self._levantar_se_recusada(r0)
        corpo = exigir_json(r0, self._metodo)
        total = corpo.get('count') if isinstance(corpo, dict) else None
        if not isinstance(total, int):
            raise APIError(
                f"{self._metodo}: resposta do portal sem a contagem de resultados ('count')",
                status_code=r0.status_code,
                response_text=r0.text,
            )
        self._total = total
        self._total_esperado = min(total, self.MAX_RESULTADOS)
        return self._paginas_para(self._total_esperado, self.ITENS_POR_PAGINA)

    def _download_data(self, **kwargs) -> str:
        """Baixa todas as páginas da busca: aqui não há a opção ``paginas``."""
        return self._baixar_paginas(*self._pedir_pagina_1(**kwargs))

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Faz a busca de cada tipo e junta, numa linha só, o documento que está em mais de um.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: Os documentos, do mais recente para o mais antigo.
        """
        tipos = [kwargs['tipo']] if kwargs['tipo'] else list(TIPOS)
        if kwargs['pais'] and not kwargs['tipo']:
            # O filtro de país não traz nenhuma: seria um pedido à toa.
            tipos.remove('opiniao_consultiva')
        buscas = [self._do_tipo(**{**kwargs, 'tipo': tipo}).assign(tipos=tipo) for tipo in tipos]
        # Busca vazia só entra se todas vierem vazias, para não mudar o tipo das colunas.
        achados = pd.concat([df for df in buscas if not df.empty] or buscas[:1], ignore_index=True)
        juntos = self._sem_repetidas(achados)
        juntos['tipos'] = juntos['id_documento'].map(achados.groupby('id_documento')['tipos'].agg(list))
        if kwargs['pais']:
            juntos['pais'] = juntos['pais'].fillna(kwargs['pais'])
        return juntos.sort_values('data', ascending=False, kind='stable', ignore_index=True)

    def _do_tipo(self, **kwargs) -> pd.DataFrame:
        """Todos os documentos de um tipo, em quantas buscas o limite do portal pedir.

        Raises:
            ScraperError: Se um só dia passa do limite, ou a busca veio sem datas, e não há como avançar.

        Warns:
            UserWarning: Se vierem mais ou menos documentos do que o portal informou.
        """
        partes = [super()._coletar(**kwargs)]
        total = self._total
        while self._total > self.MAX_RESULTADOS:
            datas = partes[-1]['data_portal'].dropna()
            if datas.empty or datas.min() == kwargs['data_fim']:
                raise ScraperError(
                    f"{self._metodo}: mais de {self.MAX_RESULTADOS} documentos do tipo {kwargs['tipo']!r} até "
                    f"{kwargs['data_fim']}, sem data anterior para continuar a busca. O portal não entrega todos."
                )
            kwargs['data_fim'] = datas.min()
            partes.append(super()._coletar(**kwargs))
        if len(partes) == 1:
            return partes[0]
        df = self._sem_repetidas(pd.concat(partes, ignore_index=True))
        self._total_esperado = total
        self._conferir_total(len(df))
        return df

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página da busca, um documento por linha; ``tipos`` fica para :meth:`_coletar`.

        Raises:
            KeyError: Se um item vier sem o id. O portal mudou de formato.
        """
        linhas = []
        for item in ler_json(path)['results']:
            # Há documento cadastrado sem título.
            titulo = " ".join((item.get('title') or "").split())
            serie = _SERIE.search(titulo)
            do_portal = (item.get('document_date') or "").replace("/", "-") or None
            linhas.append({
                'id_documento': item['id'],
                'titulo': titulo or None,
                'data': _data_do_titulo(titulo) or do_portal,
                'data_portal': do_portal,
                'pais': _pais_do_titulo(titulo),
                'serie': serie[1] if serie else None,
                'numero': int(serie[2]) if serie else None,
                'url': f"{URL_BASE}/es/vid/{item['id']}",
            })
        return pd.DataFrame(linhas, columns=self.colunas).astype({'numero': 'Int64'})

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa dos documentos que o portal cadastrou sem título, que saem quase vazios."""
        if sem_titulo := resultado.loc[resultado['titulo'].isna(), 'url'].tolist():
            warnings.warn(
                f"{self._metodo}: documentos sem título no portal, que saem sem país nem número: {sem_titulo}",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
