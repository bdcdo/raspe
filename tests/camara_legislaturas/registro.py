"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraLegislaturas, schemas.InputCamaraLegislaturas, schemas.OutputCamaraLegislaturas,
        "camara_legislaturas", amostras("camara_legislaturas", "single_page", "data", "legislatura", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraLideres, schemas.InputCamaraPorLegislatura, schemas.OutputCamaraLideres,
        "camara_legislaturas",
        amostras("camara_lideres", "page_01", "page_02", "page_03", "page_04", "page_05", "page_06", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraMesa, schemas.InputCamaraPorLegislatura, schemas.OutputCamaraMesa,
        "camara_legislaturas", amostras("camara_mesa", "legislatura_01", "legislatura_02", "no_results"),
    ),
)
