"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PAGINAS_JSON, Registro

REGISTROS = (
    Registro(
        scrapers.ScraperNYT, schemas.InputNYT, schemas.OutputNYT,
        "nyt", PAGINAS_JSON, {"api_key": "chave-de-teste"},
    ),
)
