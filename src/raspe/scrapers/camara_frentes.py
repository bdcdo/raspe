"""Frentes parlamentares da Câmara dos Deputados pela API oficial de Dados Abertos.

Três tabelas:

- ``camara.frentes()``: as frentes (``/frentes``);
- ``camara.frentes_detalhes()``: o coordenador, o contato e o andamento do registro de cada frente;
- ``camara.frentes_membros()``: os deputados de cada frente.

O ``id`` da lista é o ``id_frente`` das demais e o de ``camara.deputados_frentes()``.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/frentes`` sem filtro traz as frentes de todas as legislaturas (1.443); com
  ``idLegislatura``, as da legislatura (320 na 57ª), e nada antes da 52ª.
- ``/frentes`` não aceita ordenação. A conferência do total conta os ids distintos.
- ``/frentes/{id}`` e ``/frentes/{id}/membros`` respondem 400 a ``itens`` e 404
  a frente inexistente. As datas dos membros vêm sempre nulas.

Exemplo:
    >>> import raspe
    >>> camara = raspe.scraper("camara")
    >>> frentes = camara.frentes(id_legislatura=57)
    >>> membros = camara.frentes_membros(id_frente=55703)
"""

from ..api_scraper import CamaraAPIScraper, Rota
from ..schemas.camara_frentes import (
    InputCamaraFrentes,
    InputCamaraPorFrente,
    OutputCamaraFrentes,
    OutputCamaraFrentesDetalhes,
    OutputCamaraFrentesMembros,
)


class ScraperCamaraFrentes(CamaraAPIScraper):
    """Frentes parlamentares da Câmara (``/frentes``), de uma legislatura ou de todas."""

    nome = "CAMARA_FRENTES"
    coluna_id = 'id'
    schema_entrada = InputCamaraFrentes
    schema_saida = OutputCamaraFrentes
    rotas = {None: Rota("/frentes", paginada=True, filtros={'id_legislatura': 'idLegislatura'})}


class ScraperCamaraFrentesDetalhes(CamaraAPIScraper):
    """Detalhes de frentes parlamentares (``/frentes/{id}``), uma por linha."""

    nome = "CAMARA_FRENTES_DETALHES"
    schema_entrada = InputCamaraPorFrente
    schema_saida = OutputCamaraFrentesDetalhes
    rotas = {'id_frente': Rota("/frentes/{id}")}


class ScraperCamaraFrentesMembros(CamaraAPIScraper):
    """Deputados de frentes parlamentares (``/frentes/{id}/membros``)."""

    nome = "CAMARA_FRENTES_MEMBROS"
    schema_entrada = InputCamaraPorFrente
    schema_saida = OutputCamaraFrentesMembros
    rotas = {'id_frente': Rota("/frentes/{id}/membros")}
