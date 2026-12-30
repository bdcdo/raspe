"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

REGISTROS = (
    Registro(
        scrapers.ScraperANSNip, schemas.InputANSNip, schemas.OutputANSNip, "ans_nip",
        ("raspar/2011.csv", "raspar/2012.csv", "raspar/2014.csv"),
    ),
)
