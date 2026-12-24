"""Partidos e blocos partidários da Câmara dos Deputados pela API oficial de Dados Abertos.

Seis tabelas:

- ``raspe.camara_partidos()``: os partidos (``/partidos``);
- ``raspe.camara_partidos_detalhes()``: a situação, o líder e as páginas de cada partido;
- ``raspe.camara_partidos_membros()``: os deputados de cada partido;
- ``raspe.camara_partidos_lideres()``: líderes e vice-líderes de cada partido na legislatura atual;
- ``raspe.camara_blocos()``: os blocos e federações (``/blocos``, ``/blocos/{id}``);
- ``raspe.camara_blocos_partidos()``: os partidos de cada bloco.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/partidos`` sem filtro traz só os partidos com deputados em exercício (21);
  com ``idLegislatura``, os da legislatura (26 na 57ª); com ``dataInicio``, os
  que tiveram deputados no período (67 desde 1990).
- ``/partidos/{id}/membros`` sem filtro traz os deputados de hoje. As datas e a
  legislatura da documentação não dão o histórico e ficam de fora: no Avante, de
  01/02/2023 a 23/12/2026 vêm os 11 de hoje, a 57ª legislatura dá os mesmos 11 e o
  dia 01/01/2024 sozinho dá 7. Para quem passou pelo partido numa legislatura, use
  ``raspe.camara_deputados(id_legislatura=..., sigla_partido=...)``.
- ``/partidos/{id}/lideres`` só tem a legislatura atual e não aceita filtro; os
  partidos extintos dão lista vazia. Os líderes de outras legislaturas estão em
  ``raspe.camara_lideres()``.
- ``/blocos`` sem filtro traz os blocos em vigor (4); com ``idLegislatura``,
  todos os da legislatura (7 na 57ª), e nada antes da 52ª.
- ``/blocos/{id}/partidos`` lista os partidos só dos blocos em vigor, com o ``id``
  e a ``uri`` do bloco ou da federação pela qual o partido entra, e não os do
  partido (a federação PSDB-Cidadania, 585, dentro do bloco 589). O filtro ``data``
  da documentação não muda o resultado e fica de fora.
- Os detalhes e ``/blocos/{id}/partidos`` respondem 400 a ``itens``; os membros e
  os líderes do partido paginam. Partido inexistente responde 404, mas bloco
  inexistente dá lista vazia.

Exemplo:
    >>> import raspe
    >>> partidos = raspe.camara_partidos().raspar(data_inicio="1990-01-01")
    >>> blocos = raspe.camara_blocos().raspar(id_legislatura=57)
"""

from ..api_scraper import FILTROS_DE_DATA, ORDEM_POR_ID, CamaraAPIScraper, Rota
from ..schemas.camara_partidos import (
    InputCamaraBlocos,
    InputCamaraPartidos,
    InputCamaraPorBloco,
    InputCamaraPorPartido,
    OutputCamaraBlocos,
    OutputCamaraBlocosPartidos,
    OutputCamaraPartidos,
    OutputCamaraPartidosDetalhes,
    OutputCamaraPartidosLideres,
    OutputCamaraPartidosMembros,
)


class ScraperCamaraPartidos(CamaraAPIScraper):
    """Partidos da Câmara (``/partidos``), por sigla, legislatura ou período."""

    nome = "CAMARA_PARTIDOS"
    coluna_id = 'id'
    schema_entrada = InputCamaraPartidos
    schema_saida = OutputCamaraPartidos
    rotas = {
        None: Rota(
            "/partidos", paginada=True, fixos=ORDEM_POR_ID,
            filtros={**FILTROS_DE_DATA, 'sigla': 'sigla', 'id_legislatura': 'idLegislatura'},
        ),
    }


class ScraperCamaraPartidosDetalhes(CamaraAPIScraper):
    """Detalhes de partidos da Câmara (``/partidos/{id}``), um por linha."""

    nome = "CAMARA_PARTIDOS_DETALHES"
    schema_entrada = InputCamaraPorPartido
    schema_saida = OutputCamaraPartidosDetalhes
    rotas = {'id_partido': Rota("/partidos/{id}")}


class ScraperCamaraPartidosMembros(CamaraAPIScraper):
    """Deputados de partidos da Câmara (``/partidos/{id}/membros``)."""

    nome = "CAMARA_PARTIDOS_MEMBROS"
    schema_entrada = InputCamaraPorPartido
    schema_saida = OutputCamaraPartidosMembros
    rotas = {'id_partido': Rota("/partidos/{id}/membros", paginada=True, fixos=ORDEM_POR_ID)}


class ScraperCamaraPartidosLideres(CamaraAPIScraper):
    """Líderes e vice-líderes de partidos da Câmara na legislatura atual (``/partidos/{id}/lideres``)."""

    nome = "CAMARA_PARTIDOS_LIDERES"
    schema_entrada = InputCamaraPorPartido
    schema_saida = OutputCamaraPartidosLideres
    rotas = {'id_partido': Rota("/partidos/{id}/lideres", paginada=True)}


class ScraperCamaraBlocos(CamaraAPIScraper):
    """Blocos partidários e federações da Câmara (``/blocos``, ``/blocos/{id}``)."""

    nome = "CAMARA_BLOCOS"
    coluna_id = 'id'
    schema_entrada = InputCamaraBlocos
    schema_saida = OutputCamaraBlocos
    rotas = {
        None: Rota("/blocos", paginada=True, fixos=ORDEM_POR_ID, filtros={'id_legislatura': 'idLegislatura'}),
        'id_bloco': Rota("/blocos/{id}"),
    }


class ScraperCamaraBlocosPartidos(CamaraAPIScraper):
    """Partidos de blocos da Câmara em vigor (``/blocos/{id}/partidos``)."""

    nome = "CAMARA_BLOCOS_PARTIDOS"
    schema_entrada = InputCamaraPorBloco
    schema_saida = OutputCamaraBlocosPartidos
    rotas = {'id_bloco': Rota("/blocos/{id}/partidos")}
