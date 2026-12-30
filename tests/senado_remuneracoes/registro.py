"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoRemuneracoes, schemas.InputSenadoRemuneracoes, schemas.OutputSenadoRemuneracoes,
        "senado_remuneracoes", amostras("senado_remuneracoes", "typical", "single_page", "pensionistas"),
    ),
    Registro(
        scrapers.ScraperSenadoHorasExtras, schemas.InputSenadoHorasExtras, schemas.OutputSenadoHorasExtras,
        "senado_remuneracoes", amostras("senado_horas_extras", "typical", "single_page"),
    ),
)
