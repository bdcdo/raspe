import re
from typing import Any, Literal

import pandas as pd
import requests
from bs4 import BeautifulSoup, Tag

from ..base_scraper import BaseScraper
from ..exceptions import APIError, ScraperError
from ..html_scraper import HTMLScraper
from ..schemas.camara import InputCamara, OutputCamara


class ScraperCamaraDeputados(BaseScraper, HTMLScraper):
    schema_entrada = InputCamara
    schema_saida = OutputCamara

    # O portal exibe 20 resultados por página e responde HTTP 500 a partir da
    # página 501 (visto ao vivo em 2026-11-14).
    RESULTADOS_POR_PAGINA = 20
    LIMITE_PAGINAS = 500
    # O link "Baixar (limitado a 300 documentos)" da busca traz numa resposta só os mesmos resultados, com os
    # mesmos campos e na mesma ordem das páginas (visto ao vivo em 2026-12-26).
    URL_EXPORTACAO = "https://www.camara.leg.br/legislacao/busca/exportar"
    LIMITE_EXPORTACAO = 300

    def __init__(self, debug: bool = True):
        super().__init__("CAMARA", debug)
        self.session.headers.update({
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            ),
            'Accept': (
                'text/html,application/xhtml+xml,application/xml;q=0.9,'
                'image/avif,image/webp,image/apng,*/*;q=0.8'
            ),
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'DNT': '1',
        })

        self._api_base = "https://www.camara.leg.br/legislacao/busca"
        self._type = 'HTML'
        self._query_page_name = 'pagina'
        self._api_method = 'GET'

        # Resultados que a página 1 da busca em curso informa, de _find_n_pags.
        self._total = 0

    @property
    def api_base(self) -> str:
        return self._api_base

    @property
    def type(self) -> Literal['JSON'] | Literal['HTML']:
        return self._type

    @property
    def query_page_name(self) -> str:
        return self._query_page_name

    @property
    def api_method(self) -> Literal['GET'] | Literal['POST']:
        return self._api_method

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        pesquisa = kwargs.get('pesquisa')
        ano = kwargs.get('ano')
        tipo_materia = kwargs.get('tipo_materia')

        query_inicial = {
                "ordenacao": "data:ASC",
                "abrangencia": "Legislação Federal",
                "pagina": 1,
            }

        if tipo_materia:
            query_inicial['tipo'] = tipo_materia

        if ano:
            query_inicial['ano'] = ano

        if pesquisa:
            query_inicial['geral'] = pesquisa

        return query_inicial

    def _find_n_pags(self, r0) -> int:
        # Erros 429 e 5xx são tratados automaticamente pelo BaseScraper._request_with_retry()
        self._levantar_se_recusada(r0)

        r0s = self.soup_it(r0.content)
        div_element = r0s.find('div', class_='busca-info__resultado busca-info__resultado--informado')
        # "Exibindo resultados de 1 a 20 de 59889": o total é o último número após "de".
        numeros = re.findall(r'de (\d+)', div_element.get_text(" ", strip=True)) if div_element else []
        if not numeros:
            return self._confirmar_busca_vazia(r0s)

        num = self._total = int(numeros[-1])
        self.logger.debug(f"Extracted number of results: {num}")

        # O portal só exibe os 10.000 primeiros (500 páginas de 20).
        pages = self._paginas_para(
            num, self.RESULTADOS_POR_PAGINA, self.LIMITE_PAGINAS * self.RESULTADOS_POR_PAGINA,
            dica="por ano ou tipo de matéria, por exemplo",
        )
        self.logger.debug(f"Calculated pages: {pages}")
        return pages

    def _baixar_paginas(
        self, query_base: dict[str, Any], r0: requests.Response, n_pags: int, paginas: range | None = None
    ) -> str:
        """Troca as páginas pela exportação da busca, quando ela traz todos os resultados em menos requisições.

        Com duas páginas, a exportação custaria a mesma requisição que a página 2.

        Args:
            query_base: Parâmetros de :meth:`_set_query_base`.
            r0: Resposta da página 1.
            n_pags: Número de páginas da busca.
            paginas: Páginas a baixar; ``None`` baixa todas.

        Returns:
            str: Pasta com as páginas baixadas, ou só com a exportação, gravada como página 1.
        """
        if paginas is None and n_pags > 2 and self._total <= self.LIMITE_EXPORTACAO:
            exportacao = self._pedir_exportacao(query_base)
            if exportacao is not None:
                return super()._baixar_paginas(query_base, exportacao, 1)
        return super()._baixar_paginas(query_base, r0, n_pags, paginas)

    def _pedir_exportacao(self, query_base: dict[str, Any]) -> requests.Response | None:
        """Pede, numa tentativa só, a exportação da busca, e confere se ela traz todos os resultados.

        Args:
            query_base: Parâmetros de :meth:`_set_query_base`.

        Returns:
            requests.Response | None: A exportação; ``None`` se ela falhar ou não trouxer os
            resultados que a página 1 informa, e a busca segue pelas páginas.

        Raises:
            RateLimitError: Se o portal responder 429.
        """
        query = {nome: valor for nome, valor in query_base.items() if nome != self.query_page_name}
        try:
            r = self._com_retry(
                lambda: self.session.get(self.URL_EXPORTACAO, params=query, timeout=self.timeout), max_retries=1
            )
        except (APIError, requests.RequestException) as e:
            self.logger.warning(f"A exportação falhou ({type(e).__name__}: {e}); seguindo pelas páginas")
            return None
        itens = self._itens(self.soup_it(r.content))
        if r.status_code != 200 or len(itens) != self._total:
            self.logger.warning(
                f"A exportação (HTTP {r.status_code}) trouxe {len(itens)} de {self._total} resultados; "
                "seguindo pelas páginas"
            )
            return None
        return r

    @staticmethod
    def _itens(soup: BeautifulSoup) -> list[Tag]:
        """Os resultados, no bloco de impressão que a página da busca e a exportação têm em comum."""
        return soup.select('#impressaoPDF > ul > li')

    def _parse_page(self, path) -> pd.DataFrame:
        with open(path, 'r', encoding='utf-8') as file:
            soup = BeautifulSoup(file.read(), 'html.parser')

        lista_infos = []
        erros: list[Exception] = []

        itens = self._itens(soup)
        if not itens:
            raise ScraperError(f"A página {path} não traz os resultados que a busca informa: o HTML do portal mudou?")
        for item in itens:
            try:
                link_element = item.find('a')
                if not link_element:
                    raise ValueError("Nenhum link encontrado no item")

                lista_infos.append([
                    link_element['href'],
                    link_element.get_text().strip(),
                    self._ler_campo(item, 'Ementa:'),
                    self._ler_campo(item, 'Situação:'),
                ])
            except Exception as e:
                self.logger.warning(f"Erro ao processar item em {path}: {e}")
                erros.append(e)

        self._conferir_itens(path, erros, len(lista_infos))
        return pd.DataFrame(lista_infos, columns=self.colunas)

    @staticmethod
    def _ler_campo(item: Tag, rotulo: str) -> str | None:
        """Lê o parágrafo do item que começa pelo rótulo, sem o rótulo.

        Args:
            item: Item da lista de resultados.
            rotulo: Rótulo que o portal põe antes do valor.

        Returns:
            str | None: O valor; ``None`` quando o parágrafo só tem o rótulo.

        Raises:
            ValueError: Se nenhum parágrafo do item começa pelo rótulo.
        """
        for paragrafo in item.find_all('p'):
            texto = paragrafo.get_text().strip()
            if texto.startswith(rotulo):
                return texto.removeprefix(rotulo).strip() or None
        raise ValueError(f"Parágrafo '{rotulo}' não encontrado")
