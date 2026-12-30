"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoComissoesTipo, schemas.InputSenadoComissoesTipo, schemas.OutputSenadoComissoesTipo,
        "senado_composicoes", amostras("senado_comissoes_tipo", "permanente", "cpi", "temporaria"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMistas, schemas.InputSenadoComissoesMistas, schemas.OutputSenadoComissoesMistas,
        "senado_composicoes", amostras("senado_comissoes_mistas", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMistasComposicao,
        schemas.InputSenadoComissoesMistasComposicao, schemas.OutputSenadoComissoesMistasComposicao,
        "senado_composicoes", amostras("senado_comissoes_mistas_composicao", "1664", "449"),
    ),
    Registro(
        scrapers.ScraperSenadoComposicoes, schemas.InputSenadoComposicoes, schemas.OutputSenadoComposicoes,
        "senado_composicoes", amostras("senado_composicoes", "permanente", "cpi", "temporaria"),
    ),
    Registro(
        scrapers.ScraperSenadoComposicoesCongresso,
        schemas.InputSenadoComposicoesCongresso, schemas.OutputSenadoComposicoesCongresso,
        "senado_composicoes", amostras("senado_composicoes_congresso", "permanente", "orgaos", "mpv"),
    ),
    Registro(
        scrapers.ScraperSenadoMesaSenado, schemas.InputSenadoMesaSenado, schemas.OutputSenadoMesaSenado,
        "senado_composicoes", amostras("senado_mesa_senado", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoMesaCongresso, schemas.InputSenadoMesaCongresso, schemas.OutputSenadoMesaCongresso,
        "senado_composicoes", amostras("senado_mesa_congresso", "typical"),
    ),
)
