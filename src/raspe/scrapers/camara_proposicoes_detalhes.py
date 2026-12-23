"""Tabelas por proposição da Câmara dos Deputados pela API oficial de Dados Abertos.

Cinco tabelas, que se cruzam com ``raspe.camara_proposicoes()`` pela coluna
``id_proposicao`` (o ``id`` da lista):

- ``raspe.camara_proposicoes_detalhes()``: os detalhes e o status atual;
- ``raspe.camara_proposicoes_autores()``: os autores;
- ``raspe.camara_proposicoes_relacionadas()``: as proposições relacionadas
  (pareceres, requerimentos, apensadas...);
- ``raspe.camara_proposicoes_temas()``: as áreas temáticas;
- ``raspe.camara_proposicoes_tramitacoes()``: o histórico de tramitação.

As votações de uma proposição estão em ``raspe.camara_votacoes().raspar(id_proposicao=...)``.

Regras da API, vistas ao vivo em 2026-12-23:

- As cinco rotas devolvem tudo numa resposta e respondem 400 a ``itens``.
  Proposição inexistente responde 404.
- ``/tramitacoes`` sem data traz o histórico inteiro: as 368 tramitações da
  PEC 45/2019 somam as 254 de 2019 e as 114 de 2020 em diante. As datas contam
  dias inteiros: 66 em 06/07/2023 e 17 em 07/07/2023 dão as 83 dos dois dias.
  ``sequencia`` repete e pula números (363 sequências distintas nas 368).
- ``/relacionadas`` manda ``codTipo``, ``numero`` e ``ano`` como texto.

Exemplo:
    >>> import raspe
    >>> proposicoes = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", ano=2020)
    >>> autores = raspe.camara_proposicoes_autores().raspar(id_proposicao=list(proposicoes["id"]))
"""

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..schemas.camara_proposicoes_detalhes import (
    InputCamaraPorProposicao,
    InputCamaraTramitacoes,
    OutputCamaraProposicoesAutores,
    OutputCamaraProposicoesDetalhes,
    OutputCamaraProposicoesRelacionadas,
    OutputCamaraProposicoesTemas,
    OutputCamaraProposicoesTramitacoes,
)


class ScraperCamaraProposicoesDetalhes(APIScraper):
    """Detalhes de proposições da Câmara (``/proposicoes/{id}``), uma linha por proposição."""

    nome = "CAMARA_PROPOSICOES_DETALHES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorProposicao
    schema_saida = OutputCamaraProposicoesDetalhes
    rotas = {'id_proposicao': Rota("/proposicoes/{id}")}


class ScraperCamaraProposicoesAutores(APIScraper):
    """Autores de proposições da Câmara (``/proposicoes/{id}/autores``)."""

    nome = "CAMARA_PROPOSICOES_AUTORES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorProposicao
    schema_saida = OutputCamaraProposicoesAutores
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/autores")}


class ScraperCamaraProposicoesRelacionadas(APIScraper):
    """Proposições relacionadas a proposições da Câmara (``/proposicoes/{id}/relacionadas``)."""

    nome = "CAMARA_PROPOSICOES_RELACIONADAS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorProposicao
    schema_saida = OutputCamaraProposicoesRelacionadas
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/relacionadas")}


class ScraperCamaraProposicoesTemas(APIScraper):
    """Áreas temáticas de proposições da Câmara (``/proposicoes/{id}/temas``)."""

    nome = "CAMARA_PROPOSICOES_TEMAS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorProposicao
    schema_saida = OutputCamaraProposicoesTemas
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/temas")}


class ScraperCamaraProposicoesTramitacoes(APIScraper):
    """Tramitações de proposições da Câmara (``/proposicoes/{id}/tramitacoes``), com filtro de período opcional."""

    nome = "CAMARA_PROPOSICOES_TRAMITACOES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraTramitacoes
    schema_saida = OutputCamaraProposicoesTramitacoes
    rotas = {
        'id_proposicao': Rota(
            "/proposicoes/{id}/tramitacoes", filtros={'data_inicio': 'dataInicio', 'data_fim': 'dataFim'}
        ),
    }
