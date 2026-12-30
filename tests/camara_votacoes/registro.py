"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

_VOTACOES_CAMARA = amostras("camara_votacoes", "page_01", "page_02", "single_page", "proposicao", "evento")
_POR_VOTACAO = ("votacao_01", "votacao_02")

REGISTROS = (
    Registro(
        scrapers.ScraperCamaraVotacoes, schemas.InputCamaraVotacoes, schemas.OutputCamaraVotacoes,
        "camara_votacoes", _VOTACOES_CAMARA,
    ),
    Registro(
        scrapers.ScraperCamaraVotacoesDetalhes, schemas.InputCamaraPorVotacao, schemas.OutputCamaraVotacoesDetalhes,
        "camara_votacoes", amostras("camara_votacoes_detalhes", *_POR_VOTACAO),
    ),
    Registro(
        scrapers.ScraperCamaraVotos, schemas.InputCamaraPorVotacao, schemas.OutputCamaraVotos,
        "camara_votacoes", amostras("camara_votos", *_POR_VOTACAO),
    ),
    Registro(
        scrapers.ScraperCamaraOrientacoes, schemas.InputCamaraPorVotacao, schemas.OutputCamaraOrientacoes,
        "camara_votacoes", amostras("camara_orientacoes", *_POR_VOTACAO),
    ),
)
