"""Votações do Senado Federal pela API oficial de Dados Abertos.

Três tabelas:

- ``senado.votacoes()``: as votações nominais do Plenário (``/votacao``),
  uma linha por votação, com os votos de cada senador na coluna ``votos``;
- ``senado.votacoes_comissao()``: as votações nas comissões, por senador,
  comissão ou matéria, com os votos na coluna ``votos``;
- ``senado.orientacoes()``: as votações do Plenário com a orientação de
  cada liderança (coluna ``orientacoes_lideranca``), por período.

Exemplo:
    >>> import raspe
    >>> senado = raspe.scraper("senado")
    >>> votacoes = senado.votacoes(data_inicio="2024-01-01", data_fim="2024-12-31")
    >>> votos = votacoes.explode("votos")
"""

from typing import Any

from ..api_scraper import AAAAMMDD, FILTROS_DE_DATA, Rota, SenadoAPIScraper
from ..schemas.senado_votacoes import (
    InputSenadoOrientacoes,
    InputSenadoVotacoes,
    InputSenadoVotacoesComissao,
    OutputSenadoOrientacoes,
    OutputSenadoVotacoes,
    OutputSenadoVotacoesComissao,
)

_FILTROS_VOTACAO = {
    **FILTROS_DE_DATA,
    'id_processo': 'idProcesso',
    'codigo_sessao': 'codigoSessao',
    'codigo_materia': 'codigoMateria',
    'sigla_tipo': 'sigla',
    'numero': 'numero',
    'ano': 'ano',
}

# As três rotas de votação em comissão: datas em AAAAMMDD, corte pelo início da reunião.
_COMISSAO: dict[str, Any] = {
    'filtros': FILTROS_DE_DATA, 'formato_data': AAAAMMDD, 'coluna_data': 'data_hora_inicio_reuniao',
}


class ScraperSenadoVotacoes(SenadoAPIScraper):
    """Votações nominais do Plenário do Senado (``/votacao``), uma linha por votação.

    Regras da API, vistas ao vivo em 2026-12-23:

    - Só traz votações nominais (95 em 2024); a secreta vem com os totais e sem
      os votos de cada senador.
    - Sem ``codigoSessao``, ``idProcesso``, ``codigoMateria``, ``numero``, ``ano`` ou
      ``codigoParlamentar``, devolve só os últimos 12 meses (88 votações, de
      2026-02-24 a 2026-12-16), e só com ``dataInicio`` corta em um ano
      (``dataInicio=2015-01-01`` traz só 2015). Com as duas datas, aceita até 12
      meses exatos (2023-03-15 a 2024-03-15: 145) e recusa (400) um dia a mais.
      O raspador exige então ``data_inicio`` (sem ``data_fim``, vai até hoje) e
      divide o período em janelas de 12 meses; com um daqueles filtros, a
      consulta sai inteira (``codigoParlamentar=5672`` de 2019 a 2024: 236), também
      com uma data só (com ``dataInicio=2023-01-01``, as 452 até 2026; com
      ``dataFim=2024-12-31``, as 236 desde 2023; ``ano=2019`` com
      ``dataInicio=2019-01-01``, as 196 de 2019 a 2026).
    - As datas são inclusivas: 10/12/2024 (10) + 12/12/2024 (10) = 20, igual a
      10 a 12/12/2024; 17/12 (4) + 18/12 (3) = 7, igual a 17 a 18/12.
    - ``ano`` é o da proposição votada, e não o da votação (``ano=2019`` traz
      votações de 2019 a 2026).
    """

    nome = "SENADO_VOTACOES"
    schema_entrada = InputSenadoVotacoes
    schema_saida = OutputSenadoVotacoes
    # O id_senador vai na query e dispensa o período: a mesma rota serve à busca sem id.
    _ROTA = Rota(
        "/votacao", filtros={**_FILTROS_VOTACAO, 'id_senador': 'codigoParlamentar'}, meses_por_consulta=12,
        exige_periodo=True,
        dispensam_periodo=('id_senador', 'id_processo', 'codigo_sessao', 'codigo_materia', 'numero', 'ano'),
    )
    rotas = {None: _ROTA, 'id_senador': _ROTA}


class ScraperSenadoVotacoesComissao(SenadoAPIScraper):
    """Votações nas comissões do Senado e do Congresso, por senador, comissão ou matéria.

    Regras da API, vistas ao vivo em 2026-12-23:

    - As datas vão em AAAAMMDD (``2024-01-01`` dá 400, "Data inválida") e
      filtram pelo início da reunião. São inclusivas: CCJ em 18/11/2026 (2) e em
      25/11/2026 (3) somam 5, igual a 18 a 25/11.
    - Sem datas, vem o histórico inteiro (CCJ: 404 votações, de 2013 a 2026), sem
      limite de período (CCJ de 2010 a 2026: as mesmas 404). Só ``dataFim`` é
      ignorada (``dataFim=20151231`` traz as 404): o raspador corta as linhas
      posteriores a ``data_fim`` pela coluna ``data_hora_inicio_reuniao``.
    - Votação com um voto só traz ``Votos.Voto`` como objeto, e não lista (1 das
      404 da CCJ); a coluna ``votos`` é sempre lista.
    - Sigla de comissão inexistente e senador sem votações devolvem a lista
      vazia, sem erro. A sigla não diferencia maiúsculas.
    """

    nome = "SENADO_VOTACOES_COMISSAO"
    schema_entrada = InputSenadoVotacoesComissao
    schema_saida = OutputSenadoVotacoesComissao
    registros = ("*", "Votacoes", "Votacao")
    listas = {"Votos": "Voto"}
    rotas = {
        'id_senador': Rota("/votacaoComissao/parlamentar/{id}", **_COMISSAO),
        'sigla_comissao': Rota("/votacaoComissao/comissao/{id}", **_COMISSAO),
        'materia': Rota(
            "/votacaoComissao/materia/{sigla}/{numero}/{ano}", **_COMISSAO,
            padrao_id=r"(?P<sigla>[A-Za-z]+) (?P<numero>\d+)/(?P<ano>\d{4})",
        ),
    }


class ScraperSenadoOrientacoes(SenadoAPIScraper):
    """Orientação das lideranças nas votações do Plenário do Senado, por período.

    Uma linha por votação, com as orientações em ``orientacoes_lideranca`` e o
    voto de cada senador em ``votos_parlamentar``.

    Regras da API, vistas ao vivo em 2026-12-23:

    - A data final do período é exclusiva: 11 a 12/12/2024 devolve 0, embora
      12/12 tenha 10 votações; 10 a 13/12 traz as 20 dos dias 10 e 12. Com as
      duas datas iguais, vem o dia. O raspador pede até o dia seguinte e corta
      pela coluna ``data_inicio_votacao``.
    - O período não tem limite (2016 a 2022: 610 votações); a série começa em
      outubro de 2018.
    - A rota de um dia (``/orientacaoBancada/{dataSessao}``) traz o mesmo que o
      período de um dia, e a consulta de um dia só vai a ela.
    """

    nome = "SENADO_ORIENTACOES"
    schema_entrada = InputSenadoOrientacoes
    schema_saida = OutputSenadoOrientacoes
    registros = ("votacoes",)
    rotas = {
        None: Rota(
            "/plenario/votacao/orientacaoBancada/{data_inicio}/{data_fim}", formato_data=AAAAMMDD,
            coluna_data='data_inicio_votacao', caminho_do_dia="/plenario/votacao/orientacaoBancada/{data_inicio}",
        ),
    }
