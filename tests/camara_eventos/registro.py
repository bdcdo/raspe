"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraEventos, schemas.InputCamaraEventos, schemas.OutputCamaraEventos,
        "camara_eventos", amostras("camara_eventos", "page_01", "page_02", "orgao", "deputado", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosDetalhes, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosDetalhes,
        "camara_eventos", amostras("camara_eventos_detalhes", "evento_01", "evento_02"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosDeputados, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosDeputados,
        "camara_eventos", amostras("camara_eventos_deputados", "evento", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosOrgaos, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosOrgaos,
        "camara_eventos", amostras("camara_eventos_orgaos", "evento_01", "evento_02"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosPauta, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosPauta,
        "camara_eventos", amostras("camara_eventos_pauta", "evento", "no_results"),
    ),
)
