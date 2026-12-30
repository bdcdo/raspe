"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoQuantitativosPessoal,
        schemas.InputSenadoQuantitativos, schemas.OutputSenadoQuantitativosPessoal,
        "senado_gestao", amostras("senado_quantitativos_pessoal", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuantitativosCargosFuncoes,
        schemas.InputSenadoQuantitativos, schemas.OutputSenadoQuantitativosCargosFuncoes,
        "senado_gestao", amostras("senado_quantitativos_cargos_funcoes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoPrevisaoAposentadoria,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoPrevisaoAposentadoria,
        "senado_gestao", amostras("senado_previsao_aposentadoria", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroEstabilidade,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroEstabilidade,
        "senado_gestao", amostras("senado_quadro_estabilidade", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoDiretoresCoordenadores,
        schemas.InputSenadoDiretoresCoordenadores, schemas.OutputSenadoDiretoresCoordenadores,
        "senado_gestao", amostras("senado_diretores_coordenadores", "typical", "agrupado"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroCargosEfetivos,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroCargosEfetivos,
        "senado_gestao", amostras("senado_quadro_cargos_efetivos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroCargosEfetivosCategorias,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroCargosEfetivosCategorias,
        "senado_gestao", amostras("senado_quadro_cargos_efetivos_categorias", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroFuncoesComissionadas,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroFuncoesComissionadas,
        "senado_gestao", amostras("senado_quadro_funcoes_comissionadas", "typical"),
    ),
)
