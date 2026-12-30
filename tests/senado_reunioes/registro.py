"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoReunioesDocumentos,
        schemas.InputSenadoReunioesDocumentos, schemas.OutputSenadoReunioesDocumentos,
        "senado_reunioes", amostras("senado_reunioes_documentos", "CCJ", "CAE"),
    ),
    Registro(
        scrapers.ScraperSenadoReunioes, schemas.InputSenadoReunioes, schemas.OutputSenadoReunioes,
        "senado_reunioes", amostras(
            "senado_reunioes", "janela_01", "janela_02", "single_page", "12437", "13159", "8508", "8524", "10815",
            "14601", "4050", "4100",
        ),
    ),
)
