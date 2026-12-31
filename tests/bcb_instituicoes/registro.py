"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperBcbInstituicoes, schemas.InputBcbInstituicoes,
        schemas.OutputBcbInstituicoes, "bcb_instituicoes",
        amostras("bcb_instituicoes", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbInstituicoesDominios, schemas.InputBcbInstituicoesDominios,
        schemas.OutputBcbInstituicoesDominios, "bcb_instituicoes",
        amostras("bcb_instituicoes_dominios", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbTomadoresBaas, schemas.InputBcbTomadoresBaas,
        schemas.OutputBcbTomadoresBaas, "bcb_instituicoes",
        amostras("bcb_tomadores_baas", "typical"),
    ),
    Registro(
        scrapers.ScraperBcbCorrespondentes, schemas.InputBcbCorrespondentes,
        schemas.OutputBcbCorrespondentes, "bcb_instituicoes",
        amostras("bcb_correspondentes", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbAgencias, schemas.InputBcbAgencias,
        schemas.OutputBcbAgencias, "bcb_instituicoes",
        amostras("bcb_agencias", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbPostosAtendimento, schemas.InputBcbPostosAtendimento,
        schemas.OutputBcbPostosAtendimento, "bcb_instituicoes",
        amostras("bcb_postos_atendimento", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbPostosEletronicos, schemas.InputBcbPostosEletronicos,
        schemas.OutputBcbPostosEletronicos, "bcb_instituicoes",
        amostras("bcb_postos_eletronicos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbConsorciosFiliais, schemas.InputBcbConsorciosFiliais,
        schemas.OutputBcbConsorciosFiliais, "bcb_instituicoes",
        amostras("bcb_consorcios_filiais", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbEntidades, schemas.InputBcbEntidades,
        schemas.OutputBcbEntidades, "bcb_instituicoes",
        amostras("bcb_entidades", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbEntidadesCooperativas, schemas.InputBcbEntidadesCooperativas,
        schemas.OutputBcbEntidadesCooperativas, "bcb_instituicoes",
        amostras("bcb_entidades_cooperativas", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperBcbEntidadesReferencias, schemas.InputBcbEntidadesReferencias,
        schemas.OutputBcbEntidadesReferencias, "bcb_instituicoes",
        amostras("bcb_entidades_referencias", "typical", "single_page"),
    ),
)
