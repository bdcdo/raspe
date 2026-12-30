"""O raspador desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import PAGINAS_JSON, Registro

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraProposicoesBusca,
        schemas.InputCamaraProposicoesBusca, schemas.OutputCamaraProposicoesBusca,
        "camara_proposicoes_busca", PAGINAS_JSON,
    ),
)
