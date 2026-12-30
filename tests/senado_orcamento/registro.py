"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoOrcamentoLotes, schemas.InputSenadoOrcamentoLotes, schemas.OutputSenadoOrcamentoLotes,
        "senado_orcamento", amostras("senado_orcamento_lotes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoOrcamentoOficios,
        schemas.InputSenadoOrcamentoOficios, schemas.OutputSenadoOrcamentoOficios,
        "senado_orcamento", amostras("senado_orcamento_oficios", "typical", "single_page", "codigo"),
    ),
)
