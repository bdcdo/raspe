"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoSenadoresAposentados,
        schemas.InputSenadoSenadoresAposentados, schemas.OutputSenadoSenadoresAposentados,
        "senado_aposentados", amostras("senado_senadores_aposentados", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresAposentadosRegime,
        schemas.InputSenadoSenadoresAposentadosRegime, schemas.OutputSenadoSenadoresAposentadosRegime,
        "senado_aposentados", amostras("senado_senadores_aposentados_regime", "ipc", "pssc"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresPensionistas,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoSenadoresPensionistas,
        "senado_aposentados", amostras("senado_senadores_pensionistas", "typical"),
    ),
)
