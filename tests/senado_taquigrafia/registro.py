"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoNotasTaquigraficas,
        schemas.InputSenadoTaquigrafia, schemas.OutputSenadoNotasTaquigraficas,
        "senado_taquigrafia", amostras("senado_notas_taquigraficas", "sessao", "reuniao", "quarto_unico"),
    ),
    Registro(
        scrapers.ScraperSenadoVideos, schemas.InputSenadoTaquigrafia, schemas.OutputSenadoVideos,
        "senado_taquigrafia", amostras("senado_videos", "sessao", "reuniao"),
    ),
    Registro(
        scrapers.ScraperSenadoReunioesNotas, schemas.InputSenadoReunioesNotas, schemas.OutputSenadoReunioesNotas,
        "senado_taquigrafia", amostras("senado_reunioes_notas", "com_notas", "sem_notas"),
    ),
)
