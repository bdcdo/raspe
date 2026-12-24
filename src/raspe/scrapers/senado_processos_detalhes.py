"""Detalhes, documentos, emendas, relatorias e prazos dos processos do Senado (API de Dados Abertos).

Tabelas que se cruzam pelo id do processo (``id`` em ``raspe.senado_processos()``,
``id_processo`` nas demais):

- ``raspe.senado_processos_detalhes()``: um processo por linha, com ementa,
  autoria, situação, deliberação, norma gerada e as listas de anexados,
  relacionados e despachos;
- ``raspe.senado_documentos()``: os documentos apresentados nos processos;
- ``raspe.senado_emendas()``: as emendas;
- ``raspe.senado_relatorias()``: os relatores designados;
- ``raspe.senado_prazos()``: os prazos regimentais e constitucionais.

As rotas são as novas da API (JSON com tipos), sem paginação. Nos documentos, nas
emendas e nos prazos, sem um filtro que identifique o processo ou o autor, a API
limita o período de cada consulta e, sem data, devolveria só uma janela recente sem
avisar: essas tabelas exigem ``data_inicio`` e dividem o período em janelas. As
relatorias não têm filtro por período (ver :class:`ScraperSenadoRelatorias`).

Exemplo:
    >>> import raspe
    >>> emendas = raspe.senado_emendas().raspar(id_processo=8503515)
    >>> relatorias = raspe.senado_relatorias().raspar(id_senador=5672)
"""

from ..api_scraper import FILTROS_DE_DATA, Rota, SenadoAPIScraper
from ..schemas.senado_processos_detalhes import (
    InputSenadoDocumentos,
    InputSenadoEmendas,
    InputSenadoPrazos,
    InputSenadoProcessosDetalhes,
    InputSenadoRelatorias,
    OutputSenadoDocumentos,
    OutputSenadoEmendas,
    OutputSenadoPrazos,
    OutputSenadoProcessosDetalhes,
    OutputSenadoRelatorias,
)

_FILTROS_DOCUMENTO = {
    **FILTROS_DE_DATA, 'id_documento': 'idDocumento', 'codigo_materia': 'codigoMateria',
    'id_autor': 'codigoParlamentarAutor', 'id_ente_autor': 'idEnteAutor', 'codigo_colegiado': 'codigoColegiado',
    'sigla_colegiado': 'siglaColegiado', 'sigla': 'sigla', 'sigla_tipo': 'siglaTipo',
}


class ScraperSenadoProcessosDetalhes(SenadoAPIScraper):
    """Detalhes de processos do Senado (``/processo/{id}``), uma linha por processo.

    Visto ao vivo em 2026-12-23: id inexistente responde 404. Os objetos aninhados
    (``conteudo``, ``documento``, ``deliberacao``, ``normaGerada``...) viram colunas com
    prefixo; as listas (autuações, despachos, anexados...) ficam na célula, e a que o
    processo não tem não vem na resposta (coluna nula).
    """

    nome = "SENADO_PROCESSOS_DETALHES"
    schema_entrada = InputSenadoProcessosDetalhes
    schema_saida = OutputSenadoProcessosDetalhes
    rotas = {'id_processo': Rota("/processo/{id}")}


class ScraperSenadoDocumentos(SenadoAPIScraper):
    """Documentos apresentados em processos do Senado (``/processo/documento``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - O período filtra pelo dia de recebimento (``data_recebimento``), com as duas
      pontas incluídas, e não passa de 6 meses por consulta (de 01/01 a 01/07/2024
      passa; a 02/07, 400). Sem data, a API devolveria só os últimos 6 meses (21.460
      documentos), sem avisar. Por isso, sem ``id_processo``, ``id_documento``,
      ``codigo_materia``, ``id_autor`` ou ``id_ente_autor``, a busca exige
      ``data_inicio`` e sai em janelas de 6 meses.
    - Com um desses filtros, não há limite (``id_autor=5672`` traz de 2015 a 2026).
      O colegiado com a sigla ou o tipo também dispensaria o período na API, mas o
      raspador divide em janelas mesmo assim (mais consultas, o mesmo resultado).
    """

    nome = "SENADO_DOCUMENTOS"
    schema_entrada = InputSenadoDocumentos
    schema_saida = OutputSenadoDocumentos
    rotas = {
        None: Rota(
            "/processo/documento", filtros=_FILTROS_DOCUMENTO, meses_por_consulta=6, exige_periodo=True,
            dispensam_periodo=('id_documento', 'codigo_materia', 'id_autor', 'id_ente_autor'),
        ),
        # O documento não traz o processo numa coluna (só na lista `apresentado_nos_processos`):
        # pelo id, ele vai na coluna id_processo.
        'id_processo': Rota("/processo/documento", filtros={**_FILTROS_DOCUMENTO, 'id_processo': 'idProcesso'}),
    }


class ScraperSenadoEmendas(SenadoAPIScraper):
    """Emendas a processos do Senado (``/processo/emenda``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - O período filtra pelo dia de apresentação, com as duas pontas incluídas, e não
      passa de 12 meses por consulta. Sem data, a API devolveria só o último ano; só
      com ``dataInicio``, o ano seguinte a ela; só com ``dataFim``, o anterior.
    - Qualquer outro filtro tira o limite (``codigo_colegiado=34`` traz de 2004 a 2026).
      Sem nenhum, a busca exige ``data_inicio`` e sai em janelas de 12 meses.
    """

    nome = "SENADO_EMENDAS"
    schema_entrada = InputSenadoEmendas
    schema_saida = OutputSenadoEmendas
    rotas = {
        None: Rota(
            "/processo/emenda",
            filtros={
                **FILTROS_DE_DATA, 'id_processo': 'idProcesso', 'id_emenda': 'idEmenda',
                'id_documento': 'idDocumento', 'codigo_materia': 'codigoMateria',
                'id_autor': 'codigoParlamentarAutor', 'codigo_colegiado': 'codigoColegiado',
            },
            meses_por_consulta=12, exige_periodo=True,
            dispensam_periodo=('id_processo', 'id_emenda', 'id_documento', 'codigo_materia', 'id_autor',
                               'codigo_colegiado'),
        ),
    }


class ScraperSenadoRelatorias(SenadoAPIScraper):
    """Relatorias de processos do Senado (``/processo/relatoria``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - Com ``idProcesso``, ``codigoMateria`` ou ``codigoParlamentar``, vem o histórico
      inteiro, com as relatorias em curso (``codigoParlamentar=5672``: 97, 11 em curso).
      Com ``dataReferencia``, as em curso naquele dia; sem nenhum dos quatro, as em
      curso hoje (2.301). Colegiado e sigla só recortam esses resultados.
    - O raspador não oferece as datas da API, porque elas trazem só as relatorias
      designadas **e encerradas** no período: de 2024 a 2024, o 5672 tem 13, e
      faltam outras 10 designadas em 2024 (a em curso e as encerradas depois). Para
      as designadas num período, busque por senador ou processo e filtre
      ``data_designacao``.
    - O filtro ``numero`` devolve vazio (``PEC 45/2019`` dá 0, e o processo tem 3
      relatorias), e o raspador não o oferece: use ``id_processo``.
    """

    nome = "SENADO_RELATORIAS"
    schema_entrada = InputSenadoRelatorias
    schema_saida = OutputSenadoRelatorias
    rotas = {
        None: Rota(
            "/processo/relatoria",
            filtros={
                'id_processo': 'idProcesso', 'codigo_materia': 'codigoMateria', 'id_senador': 'codigoParlamentar',
                'data_referencia': 'dataReferencia', 'codigo_colegiado': 'codigoColegiado', 'sigla_tipo': 'sigla',
            },
        ),
    }


class ScraperSenadoPrazos(SenadoAPIScraper):
    """Prazos regimentais e constitucionais de processos do Senado (``/processo/prazo``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - Sem ``idProcesso``, ``codigoMateria`` ou ``dataReferencia``, a API devolve só os
      prazos vigentes hoje (97). Com as datas, os iniciados no período (pelo dia de
      ``inicio_prazo``, com as duas pontas), que não passa de 12 meses por consulta.
      Sem um daqueles três, a busca exige ``data_inicio`` e sai em janelas de 12 meses.
    - Com ``idProcesso`` ou ``codigoMateria``, o período não tem limite (7765027 de 2015
      a 2024: os 3 prazos).
    - ``dataReferencia`` com datas não tem regra clara: de 2000 a 2024, a API ignora as
      datas (os mesmos 22 prazos de 15/03/2010); em 12/03/2010, as cruza (10). O
      raspador recusa a combinação.
    """

    nome = "SENADO_PRAZOS"
    schema_entrada = InputSenadoPrazos
    schema_saida = OutputSenadoPrazos
    rotas = {
        None: Rota(
            "/processo/prazo",
            filtros={
                **FILTROS_DE_DATA, 'id_processo': 'idProcesso', 'codigo_materia': 'codigoMateria',
                'id_tipo_prazo': 'idTipoPrazo', 'codigo_colegiado': 'codigoColegiado',
                'sigla_tipo': 'sigla', 'data_referencia': 'dataReferencia',
            },
            meses_por_consulta=12, exige_periodo=True,
            dispensam_periodo=('id_processo', 'codigo_materia', 'data_referencia'),
        ),
    }
