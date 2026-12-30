"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

_PAGINAS = ("page_01", "page_02", "single_page")

REGISTROS = (
    Registro(
        scrapers.ScraperBcbJurosDiarios, schemas.InputBcbJurosDiarios, schemas.OutputBcbJurosDiarios,
        "bcb_juros", amostras("bcb_juros_diarios", *_PAGINAS),
    ),
    Registro(
        scrapers.ScraperBcbJurosMensais, schemas.InputBcbJurosMensais, schemas.OutputBcbJurosMensais,
        "bcb_juros", amostras("bcb_juros_mensais", *_PAGINAS),
    ),
    Registro(
        scrapers.ScraperBcbJurosModalidades, schemas.InputBcbJurosModalidades, schemas.OutputBcbJurosModalidades,
        "bcb_juros", amostras("bcb_juros_modalidades", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbJurosPeriodos, schemas.InputBcbJurosPeriodos, schemas.OutputBcbJurosPeriodos,
        "bcb_juros", amostras("bcb_juros_periodos", *_PAGINAS),
    ),
)
