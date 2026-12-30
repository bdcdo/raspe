"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoAutores, schemas.InputSenadoAutores, schemas.OutputSenadoAutores,
        "senado_tramitacao", amostras("senado_autores", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoProcessosEmTramitacao,
        schemas.InputSenadoProcessosEmTramitacao, schemas.OutputSenadoProcessosEmTramitacao,
        "senado_tramitacao", amostras("senado_processos_em_tramitacao", "typical", "single_page", "filtros"),
    ),
    Registro(
        scrapers.ScraperSenadoDistribuicaoAutoria,
        schemas.InputSenadoDistribuicaoAutoria, schemas.OutputSenadoDistribuicaoAutoria,
        "senado_tramitacao", amostras("senado_distribuicao_autoria", "typical", "senador"),
    ),
    Registro(
        scrapers.ScraperSenadoDistribuicaoRelatoria,
        schemas.InputSenadoDistribuicaoRelatoria, schemas.OutputSenadoDistribuicaoRelatoria,
        "senado_tramitacao", amostras("senado_distribuicao_relatoria", "typical", "single_page"),
    ),
)
