"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PAGINAS_JSON, Registro

REGISTROS = (
    Registro(
        scrapers.ScraperCarf, schemas.InputCarf, schemas.OutputCarf,
        "carf", (*PAGINAS_JSON, "raspar/exportacao.json"),
    ),
    Registro(
        scrapers.ScraperCarfInteiroTeor, schemas.InputCarfInteiroTeor, schemas.OutputCarfInteiroTeor,
        "carf", ("carf_inteiro_teor/10925723207201149_6489966.pdf",),
    ),
)
