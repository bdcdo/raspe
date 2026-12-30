"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoServidores, schemas.InputSenadoServidores, schemas.OutputSenadoServidores,
        "senado_servidores", amostras("senado_servidores", "typical", "ativos", "filtrado"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresAtivos, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoServidoresAtivos,
        "senado_servidores", amostras("senado_servidores_ativos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresAposentados,
        schemas.InputSenadoServidoresAposentados, schemas.OutputSenadoServidoresAposentados,
        "senado_servidores", amostras(
            "senado_servidores_aposentados", "efetivos", "comissionados", "matricula_efetivo", "matricula_comissionado",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresCedidosAoSenado,
        schemas.InputSenadoServidoresCedidosAoSenado, schemas.OutputSenadoServidoresCedidosAoSenado,
        "senado_servidores", amostras("senado_servidores_cedidos_ao_senado", "para_senado", "infraero"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresCedidosPeloSenado,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoServidoresCedidosPeloSenado,
        "senado_servidores", amostras("senado_servidores_cedidos_pelo_senado", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresExonerados,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoServidoresExonerados,
        "senado_servidores", amostras("senado_servidores_exonerados", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresPensionistas,
        schemas.InputSenadoServidoresPensionistas, schemas.OutputSenadoServidoresPensionistas,
        "senado_servidores", amostras("senado_servidores_pensionistas", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresReferencias,
        schemas.InputSenadoServidoresReferencias, schemas.OutputSenadoServidoresReferencias,
        "senado_servidores", amostras("senado_servidores_referencias", "lotacoes", "cargos"),
    ),
    Registro(
        scrapers.ScraperSenadoEstagiarios, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoEstagiarios,
        "senado_servidores", amostras("senado_estagiarios", "typical"),
    ),
)
