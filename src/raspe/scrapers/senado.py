import hashlib
import re
from typing import Any, Literal
from urllib.parse import urljoin, urlparse

import pandas as pd
import requests
from bs4 import Tag

from ..base_scraper import BaseScraper
from ..exceptions import ScraperError
from ..html_scraper import HTMLScraper
from ..schemas.senado import InputSenado, OutputSenado


class ScraperSenadoFederal(BaseScraper, HTMLScraper):
    schema_entrada = InputSenado
    schema_saida = OutputSenado

    # Teto de tentativas da prova de trabalho anti-robô, o mesmo do script da página.
    MAX_TENTATIVAS_DESAFIO = 10_000_000

    def __init__(self, debug: bool = True):
        super().__init__("SENADO", debug)
        self.session.headers.update({
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Connection": "keep-alive",
            "DNT": "1",
            "Priority": "u=0, i",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1",
            "Sec-GPC": "1",
            "Upgrade-Insecure-Requests": "1",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0"
        })

        self._api_base = "https://www6g.senado.leg.br/busca"
        self._type = 'HTML'
        self._query_page_name = 'p'
        self._api_method = 'GET'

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

    def _set_r(self, query_atual) -> requests.Response:
        """Faz a requisição e, se cair na verificação anti-robô, resolve o desafio e repete.

        A verificação do Senado (HTTP 200, título "Verificação de segurança") é uma
        prova de trabalho que o navegador resolve sozinho: achar ``tries`` tal que o
        SHA-256 de ``"<ip>;<host>;<ts>;<tries>"`` comece com ``diff`` zeros
        hexadecimais, e enviar a resposta por POST a ``/_challenge``. Depois disso o
        site libera o IP.

        Args:
            query_atual: Parâmetros da busca.

        Returns:
            requests.Response: A resposta da busca, já sem a verificação.

        Raises:
            ScraperError: Se o desafio não puder ser resolvido ou se a verificação
                continuar depois de resolvida.
        """
        r = super()._set_r(query_atual)
        form = self._form_desafio(r)
        if form is None:
            return r
        self.logger.info("Verificação anti-robô do Senado: resolvendo o desafio")
        self._resolver_desafio(form, r.url)
        r = super()._set_r(query_atual)
        if self._form_desafio(r) is not None:
            raise ScraperError(
                "ScraperSenadoFederal: a verificação anti-robô do site (\"Verificação de segurança\") "
                "continuou depois de resolvida. Tente de novo mais tarde."
            )
        return r

    def _form_desafio(self, r: requests.Response) -> Tag | None:
        """Devolve o formulário do desafio anti-robô, ou None se a resposta não é a verificação."""
        if b'challenge' not in r.content:
            return None
        form = self.soup_it(r.content).find('form', attrs={'name': 'challenge'})
        return form if isinstance(form, Tag) else None

    def _resolver_desafio(self, form: Tag, url_pagina: str) -> None:
        """Calcula a prova de trabalho do formulário ``challenge`` e envia a resposta.

        Args:
            form: Formulário ``challenge`` da página de verificação.
            url_pagina: URL que serviu a verificação; dá o host do hash e a base do POST.

        Raises:
            ScraperError: Se o formulário mudou de formato ou se não há solução
                dentro de ``MAX_TENTATIVAS_DESAFIO``.
        """
        campos = {str(i['name']): str(i.get('value', '')) for i in form.find_all('input') if i.get('name')}
        try:
            prefixo = '0' * int(campos['diff'])
            inicio = hashlib.sha256(f"{campos['ip']};{urlparse(url_pagina).hostname};{campos['ts']};".encode())
        except (KeyError, ValueError) as e:
            raise ScraperError(f"ScraperSenadoFederal: o desafio anti-robô mudou de formato ({e!r})") from e

        for tentativa in range(self.MAX_TENTATIVAS_DESAFIO):
            h = inicio.copy()
            h.update(str(tentativa).encode())
            if h.hexdigest().startswith(prefixo):
                break
        else:
            raise ScraperError("ScraperSenadoFederal: o desafio anti-robô não teve solução no teto de tentativas")

        campos['tries'] = str(tentativa)
        url = urljoin(url_pagina, str(form.get('action') or '/_challenge'))
        self.session.post(url, data=campos, timeout=self.timeout).raise_for_status()

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        pesquisa = kwargs.get('pesquisa')
        ano = kwargs.get('ano')
        tipo_materia = kwargs.get('tipo_materia')

        query_inicial = {
                'colecao': 'Legislação Federal',
                'p': 1
            }

        if tipo_materia:
            query_inicial['tipo-materia'] = tipo_materia

        if ano:
            query_inicial['ano'] = ano

        if pesquisa:
            query_inicial['q'] = pesquisa

        return query_inicial

    def _find_n_pags(self, r0) -> int:
        # Erros 429 e 5xx são tratados automaticamente pelo BaseScraper._request_with_retry()
        r0.raise_for_status()

        r0s = self.soup_it(r0.content)
        a_tag = r0s.find('a', attrs={"data-click-type": "dynnav.colecao.Legislação Federal"})
        # A contagem vem com separador de milhar ("8.950").
        match = re.search(r'\d[\d.]*', a_tag.text) if a_tag else None
        if not match:
            # A busca sem resultados não traz o link da coleção, só o aviso.
            return self._confirmar_busca_vazia(r0s)
        num_text = match.group()
        self.logger.debug(f"Found a text: '{num_text}'")

        num = int(num_text.replace('.', ''))

        self.logger.debug(f"Extracted number of results: {num}")

        pages = self._paginas_para(num, 10)
        self.logger.debug(f"Calculated pages: {pages}")
        return pages

    def _parse_page(self, path) -> pd.DataFrame:
        from bs4 import BeautifulSoup

        with open(path, 'r', encoding='utf-8') as file:
            html_content = file.read()

        lista_infos = []

        soup = BeautifulSoup(html_content, 'html.parser')

        container = soup.find('div', class_='col-xs-12 col-md-12 sf-busca-resultados')
        itens = container.find_all('div', class_='sf-busca-resultados-item') if container else []
        erros: list[Exception] = []

        for idx, item in enumerate(itens, 1):
            try:
                h3_element = item.find('h3')
                if not h3_element:
                    raise ValueError("Elemento h3 não encontrado")

                links_h3 = h3_element.find_all('a')
                if not links_h3:
                    raise ValueError("Nenhum link encontrado no h3")

                ementa = item.find('p', class_='sf-busca-resultados-item-ementa')
                if not isinstance(ementa, Tag):
                    raise ValueError("Ementa não encontrada")

                snippet = item.find('p', class_='sf-busca-resultados-item-snippet')
                partes = snippet.find_all('span', recursive=False) if isinstance(snippet, Tag) else []
                if len(partes) != 2:
                    raise ValueError(f"Esperados a data e o trecho, encontrados {len(partes)} blocos")
                data_norma, trecho = partes

                # O texto do parágrafo vem cortado com "..."; o ``title`` traz a ementa inteira.
                # Sem ``title``, só um parágrafo em branco passa: o texto visível pode estar cortado.
                titulo_ementa = str(ementa.get('title') or '').strip()
                if not titulo_ementa and ementa.get_text().strip():
                    raise ValueError("Ementa sem o atributo 'title'")

                lista_infos.append([
                    links_h3[0].get_text().strip(),
                    links_h3[0]['href'],
                    links_h3[1]['href'] if len(links_h3) > 1 else None,
                    titulo_ementa or None,
                    data_norma.get_text().strip().removesuffix('-').strip() or None,
                    trecho.get_text().strip() or None,
                ])
            except Exception as e:
                self.logger.warning(
                    f"Erro ao processar item {idx} de {len(itens)} em {path}: {e}"
                )
                erros.append(e)

        self._conferir_itens(path, erros, len(lista_infos))
        return pd.DataFrame(lista_infos, columns=self.colunas)
