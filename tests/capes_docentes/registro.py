"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

REGISTROS = (
    Registro(
        scrapers.ScraperCapesDocentes, schemas.InputCapesDocentes, schemas.OutputCapesDocentes, "capes_docentes",
        ("raspar/2016.csv", "raspar/2024.csv"),
    ),
)
