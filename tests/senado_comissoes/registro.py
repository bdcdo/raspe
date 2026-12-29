"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoComissoes, schemas.InputSenadoComissoes, schemas.OutputSenadoComissoes,
        "senado_comissoes", amostras("senado_comissoes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesDetalhes, schemas.InputSenadoPorColegiado, schemas.OutputSenadoComissoesDetalhes,
        "senado_comissoes", amostras("senado_comissoes_detalhes", "34", "449", "2805", "1664", "2245"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMembros, schemas.InputSenadoPorColegiado, schemas.OutputSenadoComissoesMembros,
        "senado_comissoes", amostras("senado_comissoes_membros", "34", "38", "2805", "1363"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMistasMembros,
        schemas.InputSenadoComissoesMistasMembros, schemas.OutputSenadoComissoesMistasMembros,
        "senado_comissoes", amostras("senado_comissoes_mistas_membros", "449", "1664"),
    ),
)
