"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoCeaps, schemas.InputSenadoCeaps, schemas.OutputSenadoCeaps,
        "senado_adm", amostras("senado_ceaps", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoRecursosUtilizados,
        schemas.InputSenadoRecursosUtilizados, schemas.OutputSenadoRecursosUtilizados,
        "senado_adm", amostras("senado_recursos_utilizados", "typical", "ano_corrente"),
    ),
    Registro(
        scrapers.ScraperSenadoAuxilioMoradia, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoAuxilioMoradia,
        "senado_adm", amostras("senado_auxilio_moradia", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoEscritoriosApoio, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoEscritoriosApoio,
        "senado_adm", amostras("senado_escritorios_apoio", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoGabinetes, schemas.InputSenadoGabinetes, schemas.OutputSenadoGabinetes,
        "senado_adm", amostras("senado_gabinetes", "typical", "single_page", "hal"),
    ),
    Registro(
        scrapers.ScraperSenadoQuantitativosSenadores,
        schemas.InputSenadoAdmSoFormato, schemas.OutputSenadoQuantitativosSenadores,
        "senado_adm", amostras("senado_quantitativos_senadores", "typical"),
    ),
)
