"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

_POR_DEPUTADO = ("deputado_01", "deputado_02")

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraListaDeputados, schemas.InputCamaraDeputados, schemas.OutputCamaraDeputados,
        "camara_deputados", amostras("camara_deputados", "page_01", "page_02", "single_page"),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosDetalhes, schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosDetalhes,
        "camara_deputados", amostras("camara_deputados_detalhes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDespesas, schemas.InputCamaraDespesas, schemas.OutputCamaraDespesas,
        "camara_deputados", amostras("camara_despesas", "page_01", "page_02", "single_page"),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosOrgaos, schemas.InputCamaraDeputadosOrgaos, schemas.OutputCamaraDeputadosOrgaos,
        "camara_deputados", amostras("camara_deputados_orgaos", "page_01", "page_02", "single_page"),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosFrentes, schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosFrentes,
        "camara_deputados", amostras("camara_deputados_frentes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosHistorico,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosHistorico,
        "camara_deputados", amostras("camara_deputados_historico", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosMandatosExternos,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosMandatosExternos,
        "camara_deputados", amostras("camara_deputados_mandatos_externos", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosOcupacoes,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosOcupacoes,
        "camara_deputados", amostras("camara_deputados_ocupacoes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosProfissoes,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosProfissoes,
        "camara_deputados", amostras("camara_deputados_profissoes", *_POR_DEPUTADO),
    ),
)
