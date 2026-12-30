"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCorteIDH, schemas.InputCorteIDH, schemas.OutputCorteIDH,
        "corteidh", ("raspar/page_01.html", "raspar/page_02.html"),
    ),
    Registro(
        scrapers.ScraperCorteIDHDocumentos, schemas.InputCorteIDHDocumentos, schemas.OutputCorteIDHDocumentos,
        "corteidh", amostras("documentos", "page_01", "page_02", "single_page", "sentencas"),
    ),
)
