"""Blocos parlamentares e lideranças pela API oficial de Dados Abertos do Senado.

Três tabelas, que se cruzam pelo código do bloco (``codigo_bloco``) e pelo código do
parlamentar (o ``codigo_parlamentar`` das tabelas de senadores):

- ``raspe.senado_blocos()``: os blocos parlamentares do Senado em atividade, com os
  partidos que aderiram e os que saíram;
- ``raspe.senado_blocos_detalhes()``: cada bloco, também os da Câmara, com a
  composição e as lideranças em listas;
- ``raspe.senado_liderancas()``: as lideranças de governo, partido, bloco, maioria e
  minoria do Senado, da Câmara e do Congresso, uma designação por linha.

Regras da API, vistas ao vivo em 2026-12-24:

- ``/composicao/lista/blocos`` não tem parâmetros e traz os blocos em atividade no
  Senado (6), cada um com os partidos membros, os que saíram com a data de
  desligamento. O bloco sem partidos (a Minoria) vem sem ``Membros``.
- ``/composicao/bloco/{codigo}`` responde também a 83 blocos da Câmara, de 2015 em
  diante, que não estão na lista (dos códigos 1 a 370, 89 têm detalhes: esses 83 e os 6
  do Senado em atividade). O bloco inexistente vem como ``{"blocos": {}}``, e a tabela
  sai vazia.
- ``/composicao/lideranca`` sem filtro traz só as lideranças vigentes (292, das três
  Casas); com ``casa`` ou os filtros de tipo, sem um de código, também. ``vigente=N``
  traz todas as encerradas, desde 1995 (13.356); ``codigo``, ``codigoParlamentar``,
  ``codigoPartido`` e ``codigoBloco`` trazem vigentes e encerradas. As datas
  (``dataInicio``, ``dataFim``) ficam de fora: a API
  só devolve a liderança contida inteira no período, da designação ao término (ou a
  hoje, na vigente), e recusa período maior que um ano. Uma busca por período
  perderia as lideranças que atravessam suas pontas, sem avisar (conferido em 12
  períodos de 2010 a 2026). Para um período, pegue a história (``vigente=["S", "N"]``
  ou um dos filtros acima) e filtre ``data_designacao``.
- As mesas do Senado e do Congresso (``/composicao/mesaSF``, ``/composicao/mesaCN``)
  são os colegiados 2015 e 1616 de ``raspe.senado_comissoes_detalhes()``, com os
  mesmos cargos, e ficam de fora (ver ``EXCLUIDOS`` no teste de cobertura).

Exemplo:
    >>> import raspe
    >>> blocos = raspe.senado_blocos().raspar()
    >>> liderancas = raspe.senado_liderancas().raspar(casa="SF", vigente=["S", "N"])
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_blocos import (
    InputSenadoBlocos,
    InputSenadoBlocosDetalhes,
    InputSenadoLiderancas,
    OutputSenadoBlocos,
    OutputSenadoBlocosDetalhes,
    OutputSenadoLiderancas,
)


class ScraperSenadoBlocos(SenadoAPIScraper):
    """Blocos parlamentares do Senado em atividade (``/composicao/lista/blocos``), um por linha."""

    nome = "SENADO_BLOCOS"
    schema_entrada = InputSenadoBlocos
    schema_saida = OutputSenadoBlocos
    registros = ("*", "Blocos", "Bloco")
    listas = {"Membros": "Membro"}
    rotas = {None: Rota("/composicao/lista/blocos")}


class ScraperSenadoBlocosDetalhes(SenadoAPIScraper):
    """Detalhes de blocos parlamentares (``/composicao/bloco/{codigo}``), um por linha.

    A composição (``composicao_bloco``) e as unidades de liderança, com as lideranças
    de cada uma (``unidades_lideranca_bloco``), ficam em listas, sempre listas.
    """

    nome = "SENADO_BLOCOS_DETALHES"
    schema_entrada = InputSenadoBlocosDetalhes
    schema_saida = OutputSenadoBlocosDetalhes
    registros = ("blocos", "bloco")
    listas = {
        "composicaoBloco": "composicao_bloco", "unidadesLiderancaBloco": "unidadeLideranca",
        "unidadesLiderancaBloco.liderancas": "lideranca",
    }
    rotas = {'codigo_bloco': Rota("/composicao/bloco/{id}")}


class ScraperSenadoLiderancas(SenadoAPIScraper):
    """Lideranças do Senado, da Câmara e do Congresso (``/composicao/lideranca``), uma designação por linha."""

    nome = "SENADO_LIDERANCAS"
    schema_entrada = InputSenadoLiderancas
    schema_saida = OutputSenadoLiderancas
    rotas = {
        None: Rota(
            "/composicao/lideranca",
            filtros={
                'codigo': 'codigo', 'casa': 'casa', 'id_tipo_unidade_lideranca': 'idTipoUnidadeLideranca',
                'codigo_parlamentar': 'codigoParlamentar', 'vigente': 'vigente',
                'sigla_tipo_lideranca': 'siglaTipoLideranca', 'codigo_partido': 'codigoPartido',
                'codigo_bloco': 'codigoBloco',
            },
        ),
    }
