"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

TEXTOS = ("raspar/Arquivos_csv_2025.zip", "raspar/Arquivos_csv_2015.zip")

REGISTROS = (
    Registro(
        scrapers.ScraperCGUPedidos, schemas.InputCGU, schemas.OutputCGUPedidos, "cgu",
        ("raspar/Pedidos_csv_2024.zip", "raspar/Pedidos_csv_2025.zip"),
    ),
    Registro(
        scrapers.ScraperCGURecursos, schemas.InputCGU, schemas.OutputCGURecursos, "cgu",
        ("raspar/Recursos_Reclamacoes_csv_2025.zip", "raspar/Recursos_Reclamacoes_csv_2026.zip"),
    ),
    Registro(
        scrapers.ScraperCGUPedidosTextos, schemas.InputCGU, schemas.OutputCGUPedidosTextos, "cgu",
        TEXTOS,
    ),
    Registro(
        scrapers.ScraperCGURecursosTextos, schemas.InputCGU, schemas.OutputCGURecursosTextos, "cgu",
        TEXTOS,
    ),
)
