"""Ex-senadores aposentados e pensionistas na API de Dados Abertos Administrativos do Senado.

Três tabelas, uma por formato de resposta:

- ``raspe.senado_senadores_aposentados()``: os ex-senadores aposentados, com a remuneração.
- ``raspe.senado_senadores_aposentados_regime()``: os aposentados de um regime (IPC ou PSSC),
  com a data da aposentadoria.
- ``raspe.senado_senadores_pensionistas()``: os pensionistas de ex-senadores, pelo IPC.

Regras da API, vistas em 2026-12-24:

- As listas vêm inteiras. ``pagina``, ``nome`` e ``tipo`` são ignorados: a resposta é a mesma.
- ``/aposentados`` traz 59 ex-senadores (37 do IPC e 22 do PSSC); ``/aposentados-ipc``, 37, e
  ``/aposentados-pssc``, 21. Os 58 das listas por regime estão entre os 59, com o mesmo nome,
  o mesmo tipo e a mesma data. O que falta é um do PSSC, aposentado em 2018, que só está em
  ``/aposentados``. A API não diz por quê.
- As duas formas não se misturam: ``/aposentados`` é uma lista direta, com o sequencial, a data
  em AAAA-MM-DD e a remuneração; as por regime vêm em ``data``, com a data em DD/MM/AAAA e
  sem o sequencial. Entre si, cruzam pelo nome, que não se repete em nenhuma das listas.
- A remuneração vem em texto (``30.416,22``) no JSON e no CSV, sem o mês a que se refere. A base a lê como número.
- O CSV de ``/aposentados`` (``formato="csv"``) traz as mesmas 59 linhas, na mesma ordem, com os
  cinco campos iguais aos do JSON.
- ``/pensionistas-ipc`` traz 71 pensionistas, com ``dataFim`` ``---`` em 70 e uma data futura em
  um. Não diz de qual ex-senador é a pensão: o instituidor está em ``/servidores/pensionistas``,
  que traz os 71 nomes entre os 72 pensionistas de vínculo ``PARLAMENTAR``. Não há lista gêmea
  do PSSC: ``/pensionistas-pssc`` responde 400.
- Nenhum campo veio nulo ou vazio em nenhuma das listas.
- As rotas por regime e a dos pensionistas também aceitam ``?formato=csv``, com as mesmas linhas
  e campos do JSON; não têm rota ``/csv`` própria (404), e o raspe as lê só em JSON.
"""

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..schemas.senado_adm import InputSenadoAdmSemFiltro
from ..schemas.senado_aposentados import (
    InputSenadoSenadoresAposentados,
    InputSenadoSenadoresAposentadosRegime,
    OutputSenadoSenadoresAposentados,
    OutputSenadoSenadoresAposentadosRegime,
    OutputSenadoSenadoresPensionistas,
)


class ScraperSenadoSenadoresAposentados(SenadoAdmAPIScraper):
    """Ex-senadores aposentados, com a remuneração."""

    nome = "SENADO_SENADORES_APOSENTADOS"
    schema_entrada = InputSenadoSenadoresAposentados
    schema_saida = OutputSenadoSenadoresAposentados
    registros = ()
    rotas = {None: Rota("/v1/senadores/aposentados", formatos={"csv": "/v1/senadores/aposentados/csv"})}
    colunas_csv = {
        "SEQUENCIAL": "sequencial",
        "NOME": "nome",
        "TIPO": "tipo",
        "DATA_INICIAL": "data_inicial",
        "REMUNERACAO": "remuneracao",
    }


class ScraperSenadoSenadoresAposentadosRegime(SenadoAdmAPIScraper):
    """Ex-senadores aposentados de um regime, IPC ou PSSC."""

    nome = "SENADO_SENADORES_APOSENTADOS_REGIME"
    schema_entrada = InputSenadoSenadoresAposentadosRegime
    schema_saida = OutputSenadoSenadoresAposentadosRegime
    rotas = {"regime": Rota("/v1/senadores/aposentados-{regime}", padrao_id=r"(?P<regime>[a-z]+)")}


class ScraperSenadoSenadoresPensionistas(SenadoAdmAPIScraper):
    """Pensionistas de ex-senadores, pelo IPC."""

    nome = "SENADO_SENADORES_PENSIONISTAS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoSenadoresPensionistas
    rotas = {None: Rota("/v1/senadores/pensionistas-ipc")}
