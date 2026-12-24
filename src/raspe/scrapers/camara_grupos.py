"""Grupos interparlamentares da Câmara dos Deputados pela API oficial de Dados Abertos.

Quatro tabelas:

- ``raspe.camara_grupos()``: os grupos de cooperação com parlamentos de outros países (``/grupos``);
- ``raspe.camara_grupos_detalhes()``: cada grupo, com o ofício da última mudança de estado;
- ``raspe.camara_grupos_historico()``: as mudanças de estado de cada grupo;
- ``raspe.camara_grupos_membros()``: os parlamentares de cada grupo, um por cargo e período.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/grupos`` traz os 118 grupos, ativos e inativos, e não tem filtro.
- ``/grupos/{id}`` manda a última mudança em ``ultimoStatusID`` e deixa
  ``ultimoStatus`` nulo, ao contrário da lista; o raspador lê as duas nas
  colunas ``ultimo_status_*``.
- ``/grupos/{id}/membros`` sem data traz só os membros de hoje (0 no grupo
  Brasil/África, contra 23 desde 1990). O raspador exige ``data_inicio``; vêm as
  participações que tocam o período. A resposta embrulha os membros num objeto
  do grupo (``{"id", "nome", "membros"}``), e o ``X-Total-Count`` conta os membros.
- Os sub-recursos respondem 400 a ``itens``. Grupo inexistente responde 404 nos
  detalhes e lista vazia no histórico e nos membros.

Exemplo:
    >>> import raspe
    >>> grupos = raspe.camara_grupos().raspar()
    >>> membros = raspe.camara_grupos_membros().raspar(id_grupo=4, data_inicio="2023-02-01")
"""

from typing import Any

from ..api_scraper import API_CAMARA, FILTROS_DE_DATA, APIScraper, Rota
from ..schemas.camara_grupos import (
    InputCamaraGrupos,
    InputCamaraGruposMembros,
    InputCamaraPorGrupo,
    OutputCamaraGrupos,
    OutputCamaraGruposDetalhes,
    OutputCamaraGruposHistorico,
    OutputCamaraGruposMembros,
)


class ScraperCamaraGrupos(APIScraper):
    """Grupos interparlamentares da Câmara (``/grupos``), todos."""

    nome = "CAMARA_GRUPOS"
    api_raiz = API_CAMARA
    coluna_id = 'id'
    schema_entrada = InputCamaraGrupos
    schema_saida = OutputCamaraGrupos
    rotas = {None: Rota("/grupos", paginada=True, fixos={'ordenarPor': 'id', 'ordem': 'ASC'})}


class ScraperCamaraGruposDetalhes(APIScraper):
    """Detalhes de grupos interparlamentares (``/grupos/{id}``), um por linha."""

    nome = "CAMARA_GRUPOS_DETALHES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorGrupo
    schema_saida = OutputCamaraGruposDetalhes
    rotas = {'id_grupo': Rota("/grupos/{id}")}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """O grupo, com a última mudança de ``ultimoStatusID`` junta a ``ultimoStatus``, onde a lista a põe.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: O grupo.
        """
        return [
            {**{k: v for k, v in grupo.items() if k != 'ultimoStatusID'},
             'ultimoStatus': {**(grupo.get('ultimoStatusID') or {}), **(grupo.get('ultimoStatus') or {})} or None}
            for grupo in super()._itens(corpo)
        ]


class ScraperCamaraGruposHistorico(APIScraper):
    """Mudanças de estado de grupos interparlamentares (``/grupos/{id}/historico``)."""

    nome = "CAMARA_GRUPOS_HISTORICO"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorGrupo
    schema_saida = OutputCamaraGruposHistorico
    rotas = {'id_grupo': Rota("/grupos/{id}/historico")}


class ScraperCamaraGruposMembros(APIScraper):
    """Membros de grupos interparlamentares num período (``/grupos/{id}/membros``)."""

    nome = "CAMARA_GRUPOS_MEMBROS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraGruposMembros
    schema_saida = OutputCamaraGruposMembros
    rotas = {'id_grupo': Rota("/grupos/{id}/membros", filtros=FILTROS_DE_DATA, exige_periodo=True)}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os membros, de dentro do objeto do grupo em que a API os embrulha.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por membro.
        """
        return [membro for grupo in super()._itens(corpo) for membro in grupo.get('membros') or []]
