"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoVetos, schemas.InputSenadoVetos, schemas.OutputSenadoVetos,
        "senado_vetos", amostras(
            "senado_vetos", "typical", "single_page", "milhar", "no_results", "encerrados", "aposrcn", "antesrcn"
        ),
    ),
    Registro(
        scrapers.ScraperSenadoVetosDispositivos,
        schemas.InputSenadoVetosDispositivos, schemas.OutputSenadoVetosDispositivos,
        "senado_vetos", amostras("senado_vetos_dispositivos", "typical", "veto_total", "materia"),
    ),
    Registro(
        scrapers.ScraperSenadoVetosVotacoes, schemas.InputSenadoVetosVotacoes, schemas.OutputSenadoVetosVotacoes,
        "senado_vetos", amostras("senado_vetos_votacoes", "typical", "cedula", "sem_votos"),
    ),
)
