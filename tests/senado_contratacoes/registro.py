"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoContratos, schemas.InputSenadoContratos, schemas.OutputSenadoContratos,
        "senado_contratacoes", amostras("senado_contratos", "typical", "em_renovacao", "encerrado"),
    ),
    Registro(
        scrapers.ScraperSenadoAtasRegistroPreco, schemas.InputSenadoAtasNotas, schemas.OutputSenadoAtasNotas,
        "senado_contratacoes", amostras("senado_atas_registro_preco", "typical", "vigente"),
    ),
    Registro(
        scrapers.ScraperSenadoNotasEmpenho, schemas.InputSenadoAtasNotas, schemas.OutputSenadoAtasNotas,
        "senado_contratacoes", amostras("senado_notas_empenho", "typical", "vigente"),
    ),
    Registro(
        scrapers.ScraperSenadoEmpresasContratadas,
        schemas.InputSenadoEmpresasContratadas, schemas.OutputSenadoEmpresasContratadas,
        "senado_contratacoes", amostras("senado_empresas_contratadas", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoes, schemas.InputSenadoLicitacoes, schemas.OutputSenadoLicitacoes,
        "senado_contratacoes", amostras("senado_licitacoes", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesDiretas,
        schemas.InputSenadoContratacoesDiretas, schemas.OutputSenadoContratacoesDiretas,
        "senado_contratacoes", amostras("senado_contratacoes_diretas", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoesConvocacoes,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoLicitacoesConvocacoes,
        "senado_contratacoes", amostras("senado_licitacoes_convocacoes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoesCredenciamentos,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoLicitacoesCredenciamentos,
        "senado_contratacoes", amostras("senado_licitacoes_credenciamentos", "typical"),
    ),
)
