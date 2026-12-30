"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperBcbPenalidades, schemas.InputBcbPenalidades, schemas.OutputBcbPenalidades,
        "bcb_supervisao", amostras("bcb_penalidades", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbInabilitados, schemas.InputBcbInabilitados, schemas.OutputBcbInabilitados,
        "bcb_supervisao", amostras("bcb_inabilitados", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbProibidos, schemas.InputBcbProibidos, schemas.OutputBcbProibidos,
        "bcb_supervisao", amostras("bcb_proibidos", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbMultas, schemas.InputBcbMultas, schemas.OutputBcbMultas,
        "bcb_supervisao", amostras("bcb_multas", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbRegimesResolucao, schemas.InputBcbRegimesResolucao, schemas.OutputBcbRegimesResolucao,
        "bcb_supervisao", amostras("bcb_regimes_resolucao", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbProcessosAutorizacao, schemas.InputBcbProcessosAutorizacao,
        schemas.OutputBcbProcessosAutorizacao, "bcb_supervisao", amostras("bcb_processos_autorizacao", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbProcessosAutorizacaoSituacao, schemas.InputBcbProcessosAutorizacaoSituacao,
        schemas.OutputBcbProcessosAutorizacaoSituacao, "bcb_supervisao",
        amostras("bcb_processos_autorizacao_situacao", "typical"),
    ),
)
