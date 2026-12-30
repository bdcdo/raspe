"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraOrgaos, schemas.InputCamaraOrgaos, schemas.OutputCamaraOrgaos,
        "camara_orgaos", amostras("camara_orgaos", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraOrgaosDetalhes, schemas.InputCamaraPorOrgao, schemas.OutputCamaraOrgaosDetalhes,
        "camara_orgaos", amostras("camara_orgaos_detalhes", "orgao_01", "orgao_02"),
    ),
    Registro(
        scrapers.ScraperCamaraOrgaosMembros, schemas.InputCamaraOrgaosMembros, schemas.OutputCamaraOrgaosMembros,
        "camara_orgaos", amostras("camara_orgaos_membros", "page_01", "page_02", "single_page", "no_results"),
    ),
)
