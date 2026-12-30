"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoNormas, schemas.InputSenadoNormas, schemas.OutputSenadoNormas,
        "senado_normas", amostras("senado_normas", "typical", "single_page", "data", "sem_numero", "no_results"),
    ),
    Registro(
        scrapers.ScraperSenadoNormasDetalhes, schemas.InputSenadoNormasDetalhes, schemas.OutputSenadoNormasDetalhes,
        "senado_normas", amostras(
            "senado_normas_detalhes", "identificacao", "typical", "urn", "sem_numero", "observacao", "no_results",
            "urn_inexistente", "identificacao_inexistente",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoTermos, schemas.InputSenadoTermos, schemas.OutputSenadoTermos,
        "senado_normas", amostras("senado_termos", "typical", "tipo", "single_page", "no_results"),
    ),
)
