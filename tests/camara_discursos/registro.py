"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraDiscursos, schemas.InputCamaraDiscursos, schemas.OutputCamaraDiscursos,
        "camara_discursos", amostras("camara_discursos", "page_01", "page_02", "single_page", "no_results"),
    ),
)
