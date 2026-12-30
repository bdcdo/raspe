"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraFrentes, schemas.InputCamaraFrentes, schemas.OutputCamaraFrentes,
        "camara_frentes", amostras("camara_frentes", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraFrentesDetalhes, schemas.InputCamaraPorFrente, schemas.OutputCamaraFrentesDetalhes,
        "camara_frentes", amostras("camara_frentes_detalhes", "frente_01", "frente_02"),
    ),
    Registro(
        scrapers.ScraperCamaraFrentesMembros, schemas.InputCamaraPorFrente, schemas.OutputCamaraFrentesMembros,
        "camara_frentes", amostras("camara_frentes_membros", "frente_01", "frente_02"),
    ),
)
