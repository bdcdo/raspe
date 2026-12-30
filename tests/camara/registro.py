"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PAGINAS_HTML, Registro

REGISTROS = (
    Registro(scrapers.ScraperCamaraDeputados, schemas.InputCamara, schemas.OutputCamara, "camara", PAGINAS_HTML),
)
