"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoProcessosDetalhes,
        schemas.InputSenadoProcessosDetalhes, schemas.OutputSenadoProcessosDetalhes,
        "senado_processos_detalhes", amostras(
            "senado_processos_detalhes", "8294609", "8713398", "579583", "8779887", "1392559", "1433284",
            "2518574", "3197143", "2627587", "2906866", "7919597", "4900674", "9160843",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoDocumentos, schemas.InputSenadoDocumentos, schemas.OutputSenadoDocumentos,
        "senado_processos_detalhes", amostras("senado_documentos", "processo", "autor", "colegiado"),
    ),
    Registro(
        scrapers.ScraperSenadoEmendas, schemas.InputSenadoEmendas, schemas.OutputSenadoEmendas,
        "senado_processos_detalhes", amostras("senado_emendas", "processo", "subemendas", "autor", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoRelatorias, schemas.InputSenadoRelatorias, schemas.OutputSenadoRelatorias,
        "senado_processos_detalhes",
        amostras("senado_relatorias", "processo", "colegiado_extinto", "senador", "referencia", "hoje"),
    ),
    Registro(
        scrapers.ScraperSenadoPrazos, schemas.InputSenadoPrazos, schemas.OutputSenadoPrazos,
        "senado_processos_detalhes", amostras("senado_prazos", "processo", "referencia", "single_page"),
    ),
)
