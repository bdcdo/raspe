"""Raspador de proposições da Câmara dos Deputados pela API oficial de Dados Abertos.

Consulta ``https://dadosabertos.camara.leg.br/api/v2/proposicoes``, que devolve
JSON. A fonte é outra em relação a ``raspe.camara()``: aquele lê a busca de
legislação (normas já publicadas) no portal; este lista proposições (projetos
de lei, PECs, requerimentos...), tenham virado norma ou não.

Exemplo:
    >>> import raspe
    >>> df = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", ano=2020)
    >>> df[["sigla_tipo", "numero", "ano", "ementa"]].head()
"""

import json
import time
from typing import Any, Literal

import pandas as pd
import requests

from ..base_scraper import BaseScraper
from ..exceptions import APIError, ValidationError
from ..schemas.camara_proposicoes import InputCamaraProposicoes, OutputCamaraProposicoes

# Filtros com que a API responde sobre a base inteira (visto ao vivo em 2026-12-23).
_FILTROS_SELETIVOS = (
    'pesquisa', 'numero', 'autor', 'id_autor', 'sigla_partido_autor', 'sigla_uf_autor', 'cod_tema',
)
# Destes, os que valem a consulta só com a data inicial (ver _coletar). Partido, UF e tema
# dão páginas demais: a consulta leva até 17 s, dá 504 e quase sempre é descartada.
_FILTROS_DO_ATALHO = ('pesquisa', 'numero', 'autor', 'id_autor')

# Coluna do DataFrame -> campo de cada item de ``dados`` na resposta da API.
_CAMPOS = {
    'id': 'id',
    'uri': 'uri',
    'sigla_tipo': 'siglaTipo',
    'cod_tipo': 'codTipo',
    'numero': 'numero',
    'ano': 'ano',
    'ementa': 'ementa',
    'data_apresentacao': 'dataApresentacao',
}


class ScraperCamaraProposicoes(BaseScraper):
    """Raspador das proposições da Câmara dos Deputados, pela API de Dados Abertos.

    Regras da API, vistas ao vivo:

    - Alguns filtros documentados não filtram (vistos ao vivo em 2026-12-23) e ficaram de
      fora: ``codSituacao`` é ignorado, mesmo com código inexistente, e
      ``tramitacaoSenado=true`` exclui proposições que passaram pelo Senado.
    - Sem filtro de tempo, ela só lista as proposições apresentadas ou
      movimentadas nos últimos 30 dias. Para a busca sem ``ano``,
      ``data_inicio`` nem ``data_fim`` cobrir a base inteira, como nas outras
      fontes do raspe, o raspador envia ``INICIO_DA_BASE`` como data inicial de
      apresentação quando nenhum dos três vem.
    - A base inteira só sai com ``pesquisa``, ``numero``, ``autor``, ``id_autor``,
      ``sigla_partido_autor``, ``sigla_uf_autor`` ou ``cod_tema``: sem um deles, a API
      não responde a tempo (504). Por isso ``raspar()`` sem nenhum deles exige ``ano``,
      ``data_inicio`` ou ``data_fim``.
    - ``data_inicio`` e ``data_fim`` juntas não podem distar mais de 3 meses (a
      API responde 400). O raspador divide o período maior em janelas seguidas
      de até ``MESES_POR_CONSULTA`` meses, faz uma consulta por janela e junta
      as proposições sem repetir. Uma data só (ou ``ano``) não tem esse limite,
      e a busca sai numa consulta.

    No período dividido com ``pesquisa``, ``numero``, ``autor`` ou ``id_autor``, o raspador tenta antes a consulta só
    com ``data_inicio``, que costuma sair em menos requisições (ver :meth:`_coletar`).
    """

    schema_entrada = InputCamaraProposicoes
    schema_saida = OutputCamaraProposicoes
    coluna_id = 'id'

    # Máximo de itens por página que a API aceita (visto ao vivo em 2026-11-16).
    ITENS_POR_PAGINA = 100
    INICIO_DA_BASE = "1900-01-01"
    # Maior distância entre ``data_inicio`` e ``data_fim`` que a API aceita numa consulta.
    MESES_POR_CONSULTA = 3

    def __init__(self, debug: bool = True):
        super().__init__("CAMARA_PROPOSICOES", debug)
        self.session.headers.update({"Accept": "application/json"})

        self._api_base = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
        self._type = 'JSON'
        self._query_page_name = 'pagina'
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
        """Valida os parâmetros e recusa a busca sem filtro seletivo e sem filtro de tempo.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados, com as datas em YYYY-MM-DD.

        Raises:
            ValidationError: Se algum parâmetro for inválido, se faltarem
                filtro seletivo e filtro de tempo (ver a docstring da classe),
                ou se ``paginas`` vier numa busca que sai em mais de uma consulta.
        """
        kwargs = super()._validar_parametros(**kwargs)
        if not any(kwargs.get(nome) for nome in (*_FILTROS_SELETIVOS, 'ano', 'data_inicio', 'data_fim')):
            seletivos = ", ".join(f"'{nome}'" for nome in _FILTROS_SELETIVOS)
            raise ValidationError(
                f"{type(self).__name__}.raspar() precisa de um destes filtros: {seletivos}; ou de um filtro de "
                "tempo ('ano', 'data_inicio' ou 'data_fim'). Sem eles, a API da Câmara não responde a tempo."
            )
        if kwargs.get('paginas') is None:
            return kwargs
        consultas = len(self._dividir_busca(**kwargs))
        if consultas > 1:
            raise ValidationError(
                f"{type(self).__name__}.raspar() não aceita 'paginas' nesta busca: o período pedido passa de "
                f"{self.MESES_POR_CONSULTA} meses e sai em {consultas} consultas, cada uma com a sua paginação. "
                "Tire 'paginas' ou encurte o período."
            )
        return kwargs

    def _dividir_busca(self, **kwargs) -> list[dict[str, Any]]:
        """Divide o período com as duas datas em janelas de até ``MESES_POR_CONSULTA`` meses.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            list[dict]: Uma consulta por janela; sem as duas datas, a busca como veio.
        """
        data_inicio = kwargs.get('data_inicio')
        data_fim = kwargs.get('data_fim')
        if not (data_inicio and data_fim):
            return [kwargs]
        return self._consultas_por_janela(kwargs, data_inicio, data_fim, self.MESES_POR_CONSULTA)

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a busca; no período longo com filtro restrito, tenta antes uma consulta só.

        O período dividido em janelas custa ao menos uma requisição por janela, e
        na busca por termo quase todas vêm vazias. Com ``pesquisa``, ``numero``, ``autor`` ou
        ``id_autor``, a consulta só
        com ``data_inicio`` responde em 1 a 2 s e traz as mesmas proposições, mais
        as apresentadas depois de ``data_fim``, que o raspador tira (ver
        :meth:`_coletar_sem_data_fim`). Sem um deles, ela demora ou dá 504 em
        período antigo, e a busca vai direto às janelas.

        Medido ao vivo em 2026-11-16 com ``pesquisa`` e períodos de 4 a 15 anos: os
        dois caminhos devolveram os mesmos ``id``, com 1 a 3 requisições no lugar
        de 16 a 62.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            pd.DataFrame: As proposições do período; no período dividido, em ordem de
            ``id``, a mesma de uma consulta só, seja qual for o caminho.
        """
        janelas = len(self._dividir_busca(**kwargs))
        if janelas == 1:
            return super()._coletar(**kwargs)
        if any(kwargs.get(nome) for nome in _FILTROS_DO_ATALHO):
            df = self._coletar_sem_data_fim(janelas, **kwargs)
            if df is not None:
                return df.reset_index(drop=True)
            # Pausa entre a consulta descartada e a primeira janela.
            time.sleep(self.sleep_time)
        return super()._coletar(**kwargs).sort_values('id', ignore_index=True)

    def _coletar_sem_data_fim(self, max_paginas: int, **kwargs) -> pd.DataFrame | None:
        """Coleta o período pela consulta só com ``data_inicio``, se ela couber em ``max_paginas``.

        Args:
            max_paginas: Maior número de páginas que compensa baixar (o de janelas do período).
            **kwargs: Parâmetros já validados, com ``data_inicio`` e ``data_fim``.

        Returns:
            pd.DataFrame | None: As proposições apresentadas até ``data_fim``. ``None``
            se a consulta passa de ``max_paginas`` ou se a página 1 falha (erro da API
            ou de rede): a página pedida é descartada, e a busca segue pelas janelas.

        Raises:
            RateLimitError: Se a página 1 esbarrar em rate limit (429) persistente.
        """
        try:
            query, r0, n_pags = self._pedir_pagina_1(**{**kwargs, 'data_fim': None})
        except (APIError, requests.RequestException) as e:
            self.logger.warning(
                f"Consulta só com a data inicial falhou ({type(e).__name__}: {e}); seguindo por janelas"
            )
            return None
        if n_pags > max_paginas:
            self.logger.info(f"Consulta só com a data inicial daria {n_pags} páginas; seguindo por janelas")
            return None
        df = self._ler_e_limpar(self._baixar_paginas(query, r0, n_pags))
        # ``data_apresentacao`` vem como "2020-02-04T14:02"; os 10 primeiros caracteres são o dia.
        ate_o_fim = df['data_apresentacao'].astype('string').str[:10].le(kwargs['data_fim']).fillna(False)
        filtrado: pd.DataFrame = df.loc[ate_o_fim]
        return filtrado

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta os parâmetros da consulta à API.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            dict: Parâmetros comuns a todas as páginas. A ordenação por ``id``
            mantém a paginação estável entre uma requisição e a seguinte.
        """
        data_inicio = kwargs.get('data_inicio')
        data_fim = kwargs.get('data_fim')

        query: dict[str, Any] = {
            'itens': self.ITENS_POR_PAGINA,
            'ordenarPor': 'id',
            'ordem': 'ASC',
        }
        filtros = {
            'keywords': kwargs.get('pesquisa'),
            'siglaTipo': kwargs.get('sigla_tipo'),
            'ano': kwargs.get('ano'),
            'numero': kwargs.get('numero'),
            'autor': kwargs.get('autor'),
            'idDeputadoAutor': kwargs.get('id_autor'),
            'siglaPartidoAutor': kwargs.get('sigla_partido_autor'),
            'siglaUfAutor': kwargs.get('sigla_uf_autor'),
            'codTema': kwargs.get('cod_tema'),
        }
        query.update({nome: valor for nome, valor in filtros.items() if valor})
        if not kwargs.get('ano') and not data_inicio and not data_fim:
            # Sem isto a API se limitaria aos últimos 30 dias (ver a docstring da classe).
            data_inicio = self.INICIO_DA_BASE
        if data_inicio:
            query['dataApresentacaoInicio'] = data_inicio
        if data_fim:
            query['dataApresentacaoFim'] = data_fim
        return query

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo header ``X-Total-Count`` da página 1.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: Número de páginas (0 sem resultados).

        Raises:
            APIError: Se a API recusar a consulta (4xx), com a explicação que
                ela dá, ou se a resposta vier sem o header ``X-Total-Count`` ou
                com valor que não é um número.
        """
        self._levantar_se_recusada(r0)
        total = r0.headers.get('X-Total-Count', '')
        if not total.isdigit():
            raise APIError(
                f"{self.nome_buscador}: resposta da API sem a contagem de resultados "
                f"(header X-Total-Count: {total!r})",
                status_code=r0.status_code,
                response_text=r0.text,
            )
        return self._paginas_para(int(total), self.ITENS_POR_PAGINA)

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página JSON da API, um item de ``dados`` por linha.

        Args:
            path: Caminho do arquivo JSON salvo.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            KeyError: Se a resposta ou um item vier sem um campo esperado. A API
                mudou de formato, e :meth:`_parse_data` leva o erro a quem chamou.
        """
        with open(path, 'r', encoding='utf-8') as f:
            dados = json.load(f)['dados']

        registros = [{coluna: item[campo] for coluna, campo in _CAMPOS.items()} for item in dados]
        return pd.DataFrame(registros, columns=self.colunas)
