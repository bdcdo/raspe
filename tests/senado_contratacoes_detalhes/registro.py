"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoContratacoesItens,
        schemas.InputSenadoPorContratacao, schemas.OutputSenadoContratacoesItens,
        "senado_contratacoes_detalhes",
        amostras("senado_contratacoes_itens", "typical", "ata", "nota_empenho", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesGarantias,
        schemas.InputSenadoPorContratacao, schemas.OutputSenadoContratacoesGarantias,
        "senado_contratacoes_detalhes", amostras("senado_contratacoes_garantias", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesPagamentos,
        schemas.InputSenadoContratacoesPagamentos, schemas.OutputSenadoContratacoesPagamentos,
        "senado_contratacoes_detalhes", amostras("senado_contratacoes_pagamentos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesPagamentosDocumentos,
        schemas.InputSenadoPorPagamento, schemas.OutputSenadoContratacoesPagamentosDocumentos,
        "senado_contratacoes_detalhes",
        amostras("senado_contratacoes_pagamentos_documentos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesPagamentosEmpenhos,
        schemas.InputSenadoPorPagamento, schemas.OutputSenadoContratacoesPagamentosEmpenhos,
        "senado_contratacoes_detalhes", amostras("senado_contratacoes_pagamentos_empenhos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratosAditivos,
        schemas.InputSenadoContratosAditivos, schemas.OutputSenadoContratosAditivos,
        "senado_contratacoes_detalhes", amostras("senado_contratos_aditivos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoAtasAcionamentos,
        schemas.InputSenadoAtasAcionamentos, schemas.OutputSenadoAtasAcionamentos,
        "senado_contratacoes_detalhes", amostras("senado_atas_acionamentos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoesDetalhamentos,
        schemas.InputSenadoLicitacoesDetalhamentos, schemas.OutputSenadoLicitacoesDetalhamentos,
        "senado_contratacoes_detalhes",
        amostras("senado_licitacoes_detalhamentos", "typical", "single_page", "detalhamento"),
    ),
    Registro(
        scrapers.ScraperSenadoTerceirizados, schemas.InputSenadoTerceirizados, schemas.OutputSenadoTerceirizados,
        "senado_contratacoes_detalhes", amostras("senado_terceirizados", "typical", "contrato"),
    ),
    Registro(
        scrapers.ScraperSenadoMenoresAprendizes, schemas.InputSenadoAdmSoFormato, schemas.OutputSenadoMenoresAprendizes,
        "senado_contratacoes_detalhes", amostras("senado_menores_aprendizes", "typical"),
    ),
)
