"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

REGISTROS = (
    Registro(
        scrapers.ScraperOJS, schemas.InputOJS, schemas.OutputOJS,
        "ojs", ("raspar/page_01.xml", "raspar/page_02.xml", "raspar/single_page.xml", "raspar/com_doi.xml"),
    ),
)
