"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperBcbTarifas, schemas.InputBcbTarifas,
        schemas.OutputBcbTarifas, "bcb_tarifas",
        amostras("bcb_tarifas", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbTarifasValores, schemas.InputBcbTarifasValores,
        schemas.OutputBcbTarifasValores, "bcb_tarifas",
        amostras("bcb_tarifas_valores", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbTarifasPorServico, schemas.InputBcbTarifasPorServico,
        schemas.OutputBcbTarifasPorServico, "bcb_tarifas",
        amostras("bcb_tarifas_por_servico", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbTarifasServicos, schemas.InputBcbTarifasServicos,
        schemas.OutputBcbTarifasServicos, "bcb_tarifas",
        amostras("bcb_tarifas_servicos", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbTarifasGrupos, schemas.InputBcbTarifasGrupos,
        schemas.OutputBcbTarifasGrupos, "bcb_tarifas",
        amostras("bcb_tarifas_grupos", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbTarifasGruposInstituicoes, schemas.InputBcbTarifasGruposInstituicoes,
        schemas.OutputBcbTarifasGruposInstituicoes, "bcb_tarifas",
        amostras("bcb_tarifas_grupos_instituicoes", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbOuvidorias, schemas.InputBcbOuvidorias,
        schemas.OutputBcbOuvidorias, "bcb_tarifas",
        amostras("bcb_ouvidorias", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbOuvidoriasRanking, schemas.InputBcbOuvidoriasRanking,
        schemas.OutputBcbOuvidoriasRanking, "bcb_tarifas",
        amostras("bcb_ouvidorias_ranking", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbOuvidoriasRankingPeriodos, schemas.InputBcbOuvidoriasRankingPeriodos,
        schemas.OutputBcbOuvidoriasRankingPeriodos, "bcb_tarifas",
        amostras("bcb_ouvidorias_ranking_periodos", "typical"),
    ),
)
