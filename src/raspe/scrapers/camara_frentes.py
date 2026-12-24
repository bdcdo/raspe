"""Frentes parlamentares da Câmara dos Deputados pela API oficial de Dados Abertos.

Três tabelas:

- ``raspe.camara_frentes()``: as frentes (``/frentes``);
- ``raspe.camara_frentes_detalhes()``: o coordenador, o contato e o andamento do registro de cada frente;
- ``raspe.camara_frentes_membros()``: os deputados de cada frente.

O ``id`` da lista é o ``id_frente`` das demais e o de ``raspe.camara_deputados_frentes()``.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/frentes`` sem filtro traz as frentes de todas as legislaturas (1.443); com
  ``idLegislatura``, as da legislatura (320 na 57ª), e nada antes da 52ª.
- ``/frentes`` não aceita ordenação. A conferência do total conta os ids distintos.
- ``/frentes/{id}`` e ``/frentes/{id}/membros`` respondem 400 a ``itens`` e 404
  a frente inexistente. As datas dos membros vêm sempre nulas.

Exemplo:
    >>> import raspe
    >>> frentes = raspe.camara_frentes().raspar(id_legislatura=57)
    >>> membros = raspe.camara_frentes_membros().raspar(id_frente=55703)
"""

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..schemas.camara_frentes import (
    InputCamaraFrentes,
    InputCamaraPorFrente,
    OutputCamaraFrentes,
    OutputCamaraFrentesDetalhes,
    OutputCamaraFrentesMembros,
)


class ScraperCamaraFrentes(APIScraper):
    """Frentes parlamentares da Câmara (``/frentes``), de uma legislatura ou de todas."""

    nome = "CAMARA_FRENTES"
    api_raiz = API_CAMARA
    coluna_id = 'id'
    schema_entrada = InputCamaraFrentes
    schema_saida = OutputCamaraFrentes
    rotas = {None: Rota("/frentes", paginada=True, filtros={'id_legislatura': 'idLegislatura'})}


class ScraperCamaraFrentesDetalhes(APIScraper):
    """Detalhes de frentes parlamentares (``/frentes/{id}``), uma por linha."""

    nome = "CAMARA_FRENTES_DETALHES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorFrente
    schema_saida = OutputCamaraFrentesDetalhes
    rotas = {'id_frente': Rota("/frentes/{id}")}


class ScraperCamaraFrentesMembros(APIScraper):
    """Deputados de frentes parlamentares (``/frentes/{id}/membros``)."""

    nome = "CAMARA_FRENTES_MEMBROS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorFrente
    schema_saida = OutputCamaraFrentesMembros
    rotas = {'id_frente': Rota("/frentes/{id}/membros")}
