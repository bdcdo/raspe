"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoSupridos, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridos,
        "senado_supridos", amostras("senado_supridos", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosAtos, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosAtos,
        "senado_supridos", amostras("senado_supridos_atos", "typical", "antigo", "sem_empenhos"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosEmpenhos, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosEmpenhos,
        "senado_supridos", amostras("senado_supridos_empenhos", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosTransacoes, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosTransacoes,
        "senado_supridos", amostras("senado_supridos_transacoes", "typical", "sem_objetos"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosMovimentacoes,
        schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosMovimentacoes,
        "senado_supridos", amostras("senado_supridos_movimentacoes", "typical", "antigo"),
    ),
)
