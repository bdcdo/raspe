"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

# A API do Senado não pagina: as amostras são as consultas de uma busca dividida por período.
_JANELAS_JSON = ("raspar/janela_01.json", "raspar/janela_02.json", "raspar/single_page.json")

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoProcessos, schemas.InputSenadoProcessos, schemas.OutputSenadoProcessos,
        "senado_processos", _JANELAS_JSON,
    ),
)
