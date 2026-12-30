"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraGrupos, schemas.InputCamaraGrupos, schemas.OutputCamaraGrupos,
        "camara_grupos", amostras("camara_grupos", "page_01", "page_02"),
    ),
    Registro(
        scrapers.ScraperCamaraGruposDetalhes, schemas.InputCamaraPorGrupo, schemas.OutputCamaraGruposDetalhes,
        "camara_grupos", amostras("camara_grupos_detalhes", "grupo_01", "grupo_02"),
    ),
    Registro(
        scrapers.ScraperCamaraGruposHistorico, schemas.InputCamaraPorGrupo, schemas.OutputCamaraGruposHistorico,
        "camara_grupos", amostras("camara_grupos_historico", "grupo", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraGruposMembros, schemas.InputCamaraGruposMembros, schemas.OutputCamaraGruposMembros,
        "camara_grupos", amostras("camara_grupos_membros", "single_page", "periodo", "no_results"),
    ),
)
