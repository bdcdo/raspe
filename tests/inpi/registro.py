"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro

# Cada ZIP traz todas as tabelas do ativo.
_PATENTES = ("raspar/badepiv12_ptn.zip",)
_MARCAS = ("raspar/badepiv12_mrc.zip",)

REGISTROS = (
    Registro(
        scrapers.ScraperINPIPatentes, schemas.InputINPIDepositos, schemas.OutputINPIPatentes, "inpi", _PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesDepositantes, schemas.InputINPIPessoas,
        schemas.OutputINPIDepositantes, "inpi", _PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesInventores, schemas.InputINPIPessoas,
        schemas.OutputINPIInventores, "inpi", _PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesDespachos, schemas.InputINPIDespachos,
        schemas.OutputINPIPatentesDespachos, "inpi", _PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesIPC, schemas.InputINPIPatentesIPC,
        schemas.OutputINPIPatentesIPC, "inpi", _PATENTES,
    ),
    Registro(scrapers.ScraperINPIPatentesPCT, schemas.InputINPI, schemas.OutputINPIPatentesPCT, "inpi", _PATENTES),
    Registro(
        scrapers.ScraperINPIPatentesPrioridades, schemas.InputINPI,
        schemas.OutputINPIPatentesPrioridades, "inpi", _PATENTES,
    ),
    Registro(scrapers.ScraperINPIMarcas, schemas.InputINPIDepositos, schemas.OutputINPIMarcas, "inpi", _MARCAS),
    Registro(
        scrapers.ScraperINPIMarcasDepositantes, schemas.InputINPIPessoas,
        schemas.OutputINPIDepositantes, "inpi", _MARCAS,
    ),
    Registro(
        scrapers.ScraperINPIMarcasDespachos, schemas.InputINPIDespachos,
        schemas.OutputINPIMarcasDespachos, "inpi", _MARCAS,
    ),
    Registro(
        scrapers.ScraperINPIMarcasClasses, schemas.InputINPIMarcasClasses,
        schemas.OutputINPIMarcasClasses, "inpi", _MARCAS,
    ),
)
