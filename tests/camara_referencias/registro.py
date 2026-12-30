"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraReferencias, schemas.InputCamaraReferencias, schemas.OutputCamaraReferencias,
        "camara_referencias", amostras(
            "camara_referencias", "tipos_evento", "situacoes_deputado", "uf", "area_deputados", "area_proposicoes"
        ),
    ),
)
