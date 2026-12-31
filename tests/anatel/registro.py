"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

REGISTROS = (
    Registro(scrapers.ScraperAnatel, schemas.InputAnatel, schemas.OutputAnatel, "anatel", ("raspar/resolucoes.zip",)),
    Registro(
        scrapers.ScraperAnatelNormasTextos, schemas.InputAnatelNormasTextos, schemas.OutputAnatelNormasTextos, "anatel",
        tuple(f"anatel_normas_textos/{nome}.html" for nome in ("alterada", "vigente", "revogada", "conjunta")),
    ),
)
