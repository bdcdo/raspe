"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PAGINAS_JSON, Registro

REGISTROS = (
    Registro(scrapers.ScraperReceita, schemas.InputReceita, schemas.OutputReceita, "receita", PAGINAS_JSON),
)
