"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

_POR_PROPOSICAO = ("proposicao_01", "proposicao_02")

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraProposicoesDetalhes,
        schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesDetalhes,
        "camara_proposicoes_detalhes", amostras("camara_proposicoes_detalhes", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesAutores,
        schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesAutores,
        "camara_proposicoes_detalhes", amostras("camara_proposicoes_autores", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesRelacionadas,
        schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesRelacionadas,
        "camara_proposicoes_detalhes", amostras("camara_proposicoes_relacionadas", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesTemas, schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesTemas,
        "camara_proposicoes_detalhes", amostras("camara_proposicoes_temas", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesTramitacoes,
        schemas.InputCamaraTramitacoes, schemas.OutputCamaraProposicoesTramitacoes,
        "camara_proposicoes_detalhes", amostras("camara_proposicoes_tramitacoes", *_POR_PROPOSICAO),
    ),
)
