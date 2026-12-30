"""O raspador desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraProposicoesInteiroTeor,
        schemas.InputCamaraProposicoesInteiroTeor, schemas.OutputCamaraProposicoesInteiroTeor,
        "camara_proposicoes_inteiro_teor",
        tuple(f"camara_proposicoes_inteiro_teor/{arquivo}" for arquivo in ("1867127.pdf", "61528.html")),
    ),
)
