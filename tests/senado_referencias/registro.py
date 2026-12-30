"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoReferencias, schemas.InputSenadoReferencias, schemas.OutputSenadoReferencias,
        "senado_referencias", amostras(
            "senado_referencias", "destinos", "tipos_colegiado", "partidos", "classes_legislacao", "tipos_norma",
            "legislaturas", "tipos_sessao", "assuntos", "classes_processo", "tipos_documento", "entes",
            "tipos_atualizacao", "tipos_uso_palavra",
        ),
    ),
)
