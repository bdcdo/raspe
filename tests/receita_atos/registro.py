"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperReceitaTextos, schemas.InputReceitaPorAto, schemas.OutputReceitaTextos,
        "receita_atos", amostras("receita_textos", "ato_01", "ato_02", "anexo_html", "so_original"),
    ),
    Registro(
        scrapers.ScraperReceitaRelacoes, schemas.InputReceitaPorAto, schemas.OutputReceitaRelacoes,
        "receita_atos", amostras("receita_relacoes", "ato_01", "ato_02"),
    ),
)
