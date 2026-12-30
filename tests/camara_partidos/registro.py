"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraPartidos, schemas.InputCamaraPartidos, schemas.OutputCamaraPartidos,
        "camara_partidos", amostras("camara_partidos", "single_page", "atual", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidosDetalhes, schemas.InputCamaraPorPartido, schemas.OutputCamaraPartidosDetalhes,
        "camara_partidos", amostras("camara_partidos_detalhes", "partido_01", "partido_02"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidosMembros, schemas.InputCamaraPorPartido, schemas.OutputCamaraPartidosMembros,
        "camara_partidos", amostras("camara_partidos_membros", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidosLideres, schemas.InputCamaraPorPartido, schemas.OutputCamaraPartidosLideres,
        "camara_partidos", amostras("camara_partidos_lideres", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraBlocos, schemas.InputCamaraBlocos, schemas.OutputCamaraBlocos,
        "camara_partidos", amostras("camara_blocos", "legislatura", "atual", "bloco", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraBlocosPartidos, schemas.InputCamaraPorBloco, schemas.OutputCamaraBlocosPartidos,
        "camara_partidos", amostras("camara_blocos_partidos", "bloco", "no_results"),
    ),
)
