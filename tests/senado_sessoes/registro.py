"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoSessoes, schemas.InputSenadoSessoes, schemas.OutputSenadoSessoes,
        "senado_sessoes",
        amostras("senado_sessoes", "janela_01", "single_page", "oradores", "comunicado", "requerimentos"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesPauta, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesPauta,
        "senado_sessoes", amostras("senado_sessoes_pauta", "273718", "162023", "151303", "3869", "166454"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesDetalhes, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesDetalhes,
        "senado_sessoes", amostras(
            "senado_sessoes_detalhes", "83239", "69472", "3469", "585268", "465190", "550528", "70961", "273718",
            "550743", "39183", "70643",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesResultados,
        schemas.InputSenadoSessoesResultados, schemas.OutputSenadoSessoesResultados,
        "senado_sessoes", amostras("senado_sessoes_resultados", "janela_01", "single_page", "datas_iso"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesCongresso,
        schemas.InputSenadoSessoesCongresso, schemas.OutputSenadoSessoesCongresso,
        "senado_sessoes",
        amostras("senado_sessoes_congresso", "typical", "oradores", "requerimentos", "feriado", "sem_evento"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesResultadosCongresso,
        schemas.InputSenadoSessoesResultadosCongresso, schemas.OutputSenadoSessoesResultadosCongresso,
        "senado_sessoes", amostras(
            "senado_sessoes_resultados_congresso", "single_page", "pautas", "cedulas", "continuacao",
            "lista_presenca", "intervalo", "sem_codigo",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoLegislaturas, schemas.InputSenadoLegislaturas, schemas.OutputSenadoLegislaturas,
        "senado_sessoes", amostras("senado_legislaturas", "atual", "antiga"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesResumo, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesResumo,
        "senado_sessoes", amostras("senado_sessoes_resumo", "449578", "550743", "83239", "69472"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesRealizadas, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesRealizadas,
        "senado_sessoes", amostras("senado_sessoes_realizadas", "449578", "83239", "448189", "70961"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesProximas, schemas.InputSenadoSessoesProximas, schemas.OutputSenadoSessoesProximas,
        "senado_sessoes", ("senado_sessoes_proximas/typical.ics",),
    ),
)
