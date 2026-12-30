"""Os raspadores desta pasta, para a suíte de ``tests/schemas/`` (ver ``tests/schemas/registro.py``)."""

from raspe import schemas, scrapers
from tests.schemas.registro import Registro, amostras

REGISTROS = (
    Registro(
        scrapers.ScraperSenadoDiscursosArquivo, schemas.InputSenadoDiscursosTexto, schemas.OutputSenadoDiscursosArquivo,
        "senado_discursos", ("senado_discursos_arquivo/510287.docx", "senado_discursos_arquivo/188633.rtf"),
    ),
    Registro(
        scrapers.ScraperSenadoDiscursos, schemas.InputSenadoDiscursos, schemas.OutputSenadoDiscursos,
        "senado_discursos", amostras("senado_discursos", "typical", "deputado", "sem_resumo", "congresso"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresDiscursos,
        schemas.InputSenadoSenadoresDiscursos, schemas.OutputSenadoSenadoresDiscursos,
        "senado_discursos", amostras("senado_senadores_discursos", "typical", "aparteantes_lista", "sem_sessao"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresApartes,
        schemas.InputSenadoSenadoresDiscursos, schemas.OutputSenadoSenadoresApartes,
        "senado_discursos", amostras("senado_senadores_apartes", "typical", "sem_orador", "carreira"),
    ),
    Registro(
        scrapers.ScraperSenadoDiscursosTexto, schemas.InputSenadoDiscursosTexto, schemas.OutputSenadoDiscursosTexto,
        "senado_discursos", ("senado_discursos_texto/510287.txt", "senado_discursos_texto/452027.txt"),
    ),
)
