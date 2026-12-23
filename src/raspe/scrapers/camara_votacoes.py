"""Votações da Câmara dos Deputados pela API oficial de Dados Abertos.

Quatro tabelas, que se cruzam pela coluna ``id_votacao`` (ou ``id`` em
``camara_votacoes()``):

- ``raspe.camara_votacoes()``: a lista de votações, por período, proposição,
  órgão ou evento;
- ``raspe.camara_votacoes_detalhes()``: os detalhes de cada votação;
- ``raspe.camara_votos()``: como cada deputado votou, nas votações nominais;
- ``raspe.camara_orientacoes()``: a orientação de cada partido ou bloco.

Exemplo:
    >>> import raspe
    >>> votacoes = raspe.camara_votacoes().raspar(id_proposicao=2239462)
    >>> votos = raspe.camara_votos().raspar(id_votacao=list(votacoes["id"]))
"""

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..schemas.camara_votacoes import (
    InputCamaraPorVotacao,
    InputCamaraVotacoes,
    OutputCamaraOrientacoes,
    OutputCamaraVotacoes,
    OutputCamaraVotacoesDetalhes,
    OutputCamaraVotos,
)

_DATAS = {'data_inicio': 'dataInicio', 'data_fim': 'dataFim'}
# Ordem crescente de id, que é única: a mesma consulta pagina sempre igual. Votação registrada durante a
# coleta pode cair no meio (o id começa pelo da proposição) e deslocar as páginas; a base tira a repetida e
# avisa quando os ids distintos não batem com o total (ver APIScraper._download_data).
_ORDEM = {'ordenarPor': 'id', 'ordem': 'ASC'}


class ScraperCamaraVotacoes(APIScraper):
    """Lista de votações da Câmara, por período, proposição, órgão ou evento.

    Regras da API, vistas ao vivo em 2026-12-23:

    - ``/votacoes`` sem data devolve só os últimos meses; só com ``dataInicio``,
      cerca de três meses a partir dela. Com as duas datas, a mensagem de erro
      diz "não pode ser maior que 3 meses", mas a API aceitou de 01/01 a 30/04/2024
      e recusou (400) de 01/01 a 01/05/2024. O raspador exige ``data_inicio`` (sem
      ``data_fim``, vai até hoje) e divide o período em janelas de três meses, que
      com o dia a mais do item abaixo ficam dentro do limite.
    - ``/votacoes?idProposicao=`` não acha as votações de uma proposição (0 para
      a PEC 45/2019, que tem 111); o sub-recurso ``/proposicoes/{id}/votacoes``
      acha. O mesmo vale para órgão e evento: os filtros por id usam os sub-recursos.
    - ``/orgaos/{id}/votacoes`` sem data devolve só o ano corrente, e as duas
      datas precisam cair no mesmo ano. O raspador exige ``data_inicio`` e faz uma
      consulta por ano.
    - Nas duas rotas com data, ``dataFim`` deixa de fora quase todas as votações
      do próprio dia (``dataInicio=dataFim=2024-03-13`` traz 1 das 90 do dia; as
      votações de 2024-01-01 a 2024-03-31 somam 962 numa consulta e 956 em três
      consultas mensais). O raspador pede até o dia seguinte e corta pela coluna
      ``data`` (ver ``Rota.coluna_data``).
    - ``/proposicoes/{id}/votacoes`` e ``/eventos/{id}/votacoes`` devolvem tudo
      numa resposta, sem paginação nem filtro de data.
    """

    nome = "CAMARA_VOTACOES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraVotacoes
    schema_saida = OutputCamaraVotacoes
    coluna_id = 'id'
    rotas = {
        None: Rota(
            "/votacoes", paginada=True, filtros=_DATAS, fixos=_ORDEM, meses_por_consulta=3, exige_periodo=True,
            coluna_data='data',
        ),
        'id_proposicao': Rota("/proposicoes/{id}/votacoes"),
        'id_orgao': Rota(
            "/orgaos/{id}/votacoes", paginada=True, filtros=_DATAS, fixos=_ORDEM, mesmo_ano=True, exige_periodo=True,
            coluna_data='data',
        ),
        'id_evento': Rota("/eventos/{id}/votacoes"),
    }


class ScraperCamaraVotacoesDetalhes(APIScraper):
    """Detalhes de votações da Câmara (``/votacoes/{id}``), uma linha por votação."""

    nome = "CAMARA_VOTACOES_DETALHES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorVotacao
    schema_saida = OutputCamaraVotacoesDetalhes
    rotas = {'id_votacao': Rota("/votacoes/{id}")}


class ScraperCamaraVotos(APIScraper):
    """Votos de cada deputado nas votações nominais da Câmara (``/votacoes/{id}/votos``).

    Votação simbólica não tem votos registrados: a API devolve lista vazia.
    """

    nome = "CAMARA_VOTOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorVotacao
    schema_saida = OutputCamaraVotos
    rotas = {'id_votacao': Rota("/votacoes/{id}/votos")}


class ScraperCamaraOrientacoes(APIScraper):
    """Orientação de voto das lideranças nas votações da Câmara (``/votacoes/{id}/orientacoes``)."""

    nome = "CAMARA_ORIENTACOES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorVotacao
    schema_saida = OutputCamaraOrientacoes
    rotas = {'id_votacao': Rota("/votacoes/{id}/orientacoes")}
