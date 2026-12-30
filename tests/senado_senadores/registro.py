"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoSenadores, schemas.InputSenadoSenadores, schemas.OutputSenadoSenadores,
        "senado_senadores", amostras("senado_senadores", "single_page", "uf", "suplentes"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresAfastados, schemas.InputSenadoSenadoresAfastados, schemas.OutputSenadoSenadores,
        "senado_senadores", amostras("senado_senadores_afastados", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresLegislatura,
        schemas.InputSenadoSenadoresLegislatura, schemas.OutputSenadoSenadoresLegislatura,
        "senado_senadores", amostras("senado_senadores_legislatura", "single_page", "leg_56", "leg_57", "intervalo"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresDetalhes, schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresDetalhes,
        "senado_senadores", amostras("senado_senadores_detalhes", "5672", "5012", "4981", "5666"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresProfissoes,
        schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresProfissoes,
        "senado_senadores", amostras("senado_senadores_profissoes", "4981", "5012"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresMandatos, schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresMandatos,
        "senado_senadores", amostras("senado_senadores_mandatos", "4981", "5672", "6358"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresLicencas,
        schemas.InputSenadoSenadoresLicencas, schemas.OutputSenadoSenadoresLicencas,
        "senado_senadores", amostras("senado_senadores_licencas", "5672", "4981_2020"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresHistoricoAcademico,
        schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresHistoricoAcademico,
        "senado_senadores", amostras("senado_senadores_historico_academico", "5012", "35"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresFiliacoes, schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresFiliacoes,
        "senado_senadores", amostras("senado_senadores_filiacoes", "5672", "4981", "1451", "1569"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresComissoes,
        schemas.InputSenadoSenadoresComissoes, schemas.OutputSenadoSenadoresComissoes,
        "senado_senadores", amostras("senado_senadores_comissoes", "ativas", "ccj"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresCargos,
        schemas.InputSenadoSenadoresComissoes, schemas.OutputSenadoSenadoresCargos,
        "senado_senadores", amostras("senado_senadores_cargos", "5672", "5012"),
    ),
)
