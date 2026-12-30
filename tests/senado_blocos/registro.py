"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoBlocos, schemas.InputSenadoBlocos, schemas.OutputSenadoBlocos,
        "senado_blocos", amostras("senado_blocos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoBlocosDetalhes, schemas.InputSenadoBlocosDetalhes, schemas.OutputSenadoBlocosDetalhes,
        "senado_blocos", amostras("senado_blocos_detalhes", "346", "335", "337", "239"),
    ),
    Registro(
        scrapers.ScraperSenadoLiderancas, schemas.InputSenadoLiderancas, schemas.OutputSenadoLiderancas,
        "senado_blocos", amostras("senado_liderancas", "vigentes_sf", "cn_s", "cn_n", "5012", "5350", "bloco_346"),
    ),
)
