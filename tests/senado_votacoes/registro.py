"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoVotacoes, schemas.InputSenadoVotacoes, schemas.OutputSenadoVotacoes,
        "senado_votacoes", amostras("senado_votacoes", "single_page", "processo", "sessao", "senador"),
    ),
    Registro(
        scrapers.ScraperSenadoVotacoesComissao,
        schemas.InputSenadoVotacoesComissao, schemas.OutputSenadoVotacoesComissao,
        "senado_votacoes", amostras("senado_votacoes_comissao", "comissao", "voto_unico", "senador", "materia"),
    ),
    Registro(
        scrapers.ScraperSenadoOrientacoes, schemas.InputSenadoOrientacoes, schemas.OutputSenadoOrientacoes,
        "senado_votacoes", ("senado_orientacoes/typical.json", "senado_orientacoes/single_page.json"),
    ),
)
