"""Raspador do portal de normas da Receita Federal (Sistema Normas).

Consulta a API JSON que o próprio portal (``https://normas.receita.fazenda.gov.br``)
usa. A busca cobre instruções normativas, portarias, atos declaratórios, soluções
de consulta e os demais atos que a Receita publica, inclusive os revogados.

Exemplo:
    >>> import raspe
    >>> receita = raspe.scraper("receita")
    >>> df = receita.normas(pesquisa="drawback", tipo="IN", ano=2022)
    >>> df[["tipo", "numero", "data_publicacao", "ementa"]].head()
"""

from datetime import datetime
from typing import Any, Literal

import pandas as pd
import requests
from bs4 import BeautifulSoup

from ..base_scraper import BaseScraper
from ..corpo_json import exigir_json, ler_json
from ..exceptions import APIError, ValidationError
from ..schemas.receita import InputReceita, OutputReceita
from ..utils import texto_exibido


def _data_iso(data: str) -> str:
    """Converte a data do portal (DD/MM/YYYY) para YYYY-MM-DD."""
    return datetime.strptime(data, "%d/%m/%Y").strftime("%Y-%m-%d")


def _data_do_portal(data: str | None) -> str:
    """Converte a data já validada (YYYY-MM-DD) para a do portal; sem data, texto vazio."""
    return datetime.strptime(data, "%Y-%m-%d").strftime("%d/%m/%Y") if data and data.strip() else ""


# Filtro de ``raspar()`` -> catálogo na API, campo do identificador e campos em que o valor é procurado.
_CATALOGOS = {
    'tipo': ('tipoAto', 'idTipoAto', ('siglaTipoAto', 'nomeTipoAto')),
    'orgao': ('orgao', 'idOrgao', ('siglaOrgao',)),
}


class ScraperReceita(BaseScraper):
    """Raspador dos atos do portal de normas da Receita Federal.

    Três regras da API, vistas ao vivo em 2026-12-23:

    - A consulta vai num POST com corpo JSON, e não de formulário.
    - Tipo e órgão são filtrados pelo identificador interno. O raspador os acha
      pelo nome ou pela sigla no catálogo do portal, numa requisição a mais por
      filtro. Uma sigla pode ter mais de um órgão (RFB tem dois, um para cada
      nome da secretaria), e a busca vai com todos.
    - A busca sem filtro nenhum devolve a base inteira, com cerca de 117 mil atos.
    """

    schema_entrada = InputReceita
    schema_saida = OutputReceita
    # A lista vai do ato mais novo para o mais antigo: o que o portal publica durante a
    # coleta empurra os demais, e o fim de uma página volta no começo da seguinte.
    coluna_id = 'id'

    # O máximo da API. Medido ao vivo em 2026-12-26: a página de 1.000 soluções de consulta, as de ementa mais
    # longa, veio em 0,7 s (2,5 MB), e a mais funda de 22.669 atos, em 1,2 s.
    ITENS_POR_PAGINA = 1000
    # Com ``paginas``, a página segue com 200 atos: o tamanho dela faz parte do que o usuário pede.
    ITENS_POR_PAGINA_PEDIDA = 200
    URL_API = "https://normas.receita.fazenda.gov.br/api"

    def __init__(self, debug: bool = True):
        super().__init__("RECEITA", debug)
        self.session.headers.update({"Accept": "application/json"})

        self._api_base = f"{self.URL_API}/indexacao/ato/pesquisar"
        self._type = 'JSON'
        self._query_page_name = 'paginacaoPaginaAtual'
        self._api_method = 'POST'
        # Atos por página da busca em curso, de _set_query_base.
        self._por_pagina = self.ITENS_POR_PAGINA
        # Catálogos de tipos e órgãos já baixados, por caminho na API.
        self._catalogos: dict[str, list[dict[str, Any]]] = {}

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

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Envia a consulta como JSON, a única forma que a API aceita.

        Args:
            query_atual: Corpo da consulta, com o número da página.

        Returns:
            requests.Response: Resposta da API.
        """
        return self.session.post(self.api_base, json=query_atual, timeout=self.timeout)

    def _catalogo(self, caminho: str) -> list[dict[str, Any]]:
        """Baixa um catálogo do portal, uma vez por instância do raspador.

        Args:
            caminho: Caminho do catálogo na API.

        Returns:
            list[dict]: Itens do catálogo.

        Raises:
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.
            APIError: Se o portal recusar o pedido ou não responder com uma lista.
            requests.RequestException: Se a requisição falhar com erro de rede.
        """
        if caminho not in self._catalogos:
            resposta = self._com_retry(lambda: self.session.get(f"{self.URL_API}/{caminho}", timeout=self.timeout))
            self._levantar_se_recusada(resposta)
            itens = exigir_json(resposta, self.nome_buscador)
            if not isinstance(itens, list):
                raise APIError(
                    f"{self.nome_buscador}: o catálogo '{caminho}' do portal não veio como lista",
                    status_code=resposta.status_code,
                    response_text=resposta.text,
                )
            self._catalogos[caminho] = itens
        return self._catalogos[caminho]

    def _ids_no_catalogo(self, filtro: str, valor: str) -> str:
        """Acha no catálogo do portal os identificadores de um tipo de ato ou órgão.

        Args:
            filtro: Nome do parâmetro de ``raspar()``, chave de ``_CATALOGOS``.
            valor: Sigla ou nome pedido, sem diferenciar maiúsculas; vazio não filtra.

        Returns:
            str: Identificadores separados por vírgula, como a API os recebe; vazio sem ``valor``.

        Raises:
            ValidationError: Se nenhum item tiver a sigla ou o nome pedido.
            ScraperError: Os erros de :meth:`_catalogo`.
            requests.RequestException: Idem.
        """
        caminho, campo_id, campos = _CATALOGOS[filtro]
        procurado = valor.strip().casefold()
        if not procurado:
            return ""
        ids = [
            str(item[campo_id]) for item in self._catalogo(caminho)
            if any((item[campo] or "").strip().casefold() == procurado for campo in campos)
        ]
        if not ids:
            raise ValidationError(
                f"{self._metodo}: '{filtro}' {valor!r} não existe no portal da Receita. "
                f"A lista está em {self.URL_API}/{caminho}"
            )
        return ",".join(ids)

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta o corpo da consulta à API.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            dict: Corpo comum a todas as páginas.

        Raises:
            ValidationError: Se ``tipo`` ou ``orgao`` não existir no portal.
        """
        self._por_pagina = self.ITENS_POR_PAGINA if kwargs['paginas'] is None else self.ITENS_POR_PAGINA_PEDIDA
        return {
            'tipoPesquisa': 'formulario',
            'termo': kwargs['pesquisa'],
            'tipoData': 'dataPublicacao',
            'dataInicio': _data_do_portal(kwargs['data_inicio']),
            'dataFim': _data_do_portal(kwargs['data_fim']),
            'anoAto': str(kwargs['ano'] or ''),
            'numeroAto': kwargs['numero'],
            'apenasAtosVigentes': kwargs['apenas_vigentes'],
            'apenasAtosInternos': False,
            'publicado': True,
            'internet': True,
            'tiposAtosSelecionados': self._ids_no_catalogo('tipo', kwargs['tipo']),
            'orgaosSelecionados': self._ids_no_catalogo('orgao', kwargs['orgao']),
            'refino': {},
            'ordenacaoColuna': 'publicacao',
            'ordenacaoDirecao': 'desc',
            'paginacaoQuantidadePorPagina': self._por_pagina,
            # Dispensa as contagens por órgão, tipo e ano, que o raspador não lê.
            'skipAggregations': True,
        }

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo total de atos que a API informa.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: Número de páginas (0 sem resultados).

        Raises:
            APIError: Se a API recusar a consulta ou responder sem a contagem.
        """
        self._levantar_se_recusada(r0)
        try:
            total = int(exigir_json(r0, self.nome_buscador)['quantidadeTotal'])
        except (ValueError, KeyError, TypeError) as e:
            raise APIError(
                f"{self.nome_buscador}: resposta da API sem a contagem de resultados ('quantidadeTotal')",
                status_code=r0.status_code,
                response_text=r0.text,
            ) from e
        return self._paginas_para(total, self._por_pagina)

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página JSON da API, um ato por linha.

        Args:
            path: Caminho do arquivo JSON salvo.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            KeyError: Se um ato vier sem um campo esperado. A API mudou de formato,
                e :meth:`_parse_data` leva o erro a quem chamou.
        """
        registros = [
            {
                'id': ato['idAto'],
                'tipo': ato['tipoAto']['nomeTipoAto'],
                'sigla_tipo': ato['tipoAto']['siglaTipoAto'],
                'numero': ato['numeroAto'],
                'ano': int(ato['anoAto']),
                'orgao': "; ".join(orgao['siglaOrgao'] for orgao in ato['orgaos']),
                'data_ato': _data_iso(ato['dataAto']),
                'data_publicacao': _data_iso(ato['dataPublicacao']),
                'ementa': texto_exibido(BeautifulSoup(ato['ementa'] or '', 'html.parser')),
                'vigente': ato['vigente'] == '1',
                'url': ato['urlVisualizacao'],
            }
            for ato in ler_json(path)['atos']
        ]
        return pd.DataFrame(registros, columns=self.colunas)
