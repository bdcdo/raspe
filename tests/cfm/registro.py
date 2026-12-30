"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PAGINAS_HTML, Registro

REGISTROS = (
    Registro(scrapers.ScraperCFM, schemas.InputCFM, schemas.OutputCFM, "cfm", PAGINAS_HTML),
)
