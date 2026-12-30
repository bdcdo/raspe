"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PARSE_HTML, Registro

REGISTROS = (
    Registro(scrapers.ScraperANS, schemas.InputDatalegis, schemas.OutputDatalegis, "datalegis", PARSE_HTML),
    Registro(scrapers.ScraperANVISA, schemas.InputDatalegis, schemas.OutputDatalegis, "datalegis", PARSE_HTML),
)
