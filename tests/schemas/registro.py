"""O registro de um raspador na suíte anti-drift de ``tests/schemas/``.

Cada pasta de testes de raspador tem um ``registro.py`` com a tupla ``REGISTROS``, que
``tests/schemas/test_schema_coverage.py`` acha e junta. Fonte nova não edita arquivo comum: o
registro dela nasce na pasta dela.
"""

from dataclasses import dataclass, field
from typing import Any

from raspe import schemas
from raspe.abstract_scraper import AbstractScraper

PAGINAS_HTML = ("raspar/page_01.html", "raspar/page_02.html", "raspar/single_page.html")
PAGINAS_JSON = ("raspar/page_01.json", "raspar/page_02.json", "raspar/single_page.json")
PARSE_HTML = ("parse/typical.html",)


@dataclass(frozen=True)
class Registro:
    """O que a suíte anti-drift sabe de um raspador ligado a schema.

    Atributos:
        raspador: Classe do raspador.
        entrada: Schema dos parâmetros de ``raspar()``.
        saida: Schema das colunas do DataFrame.
        pasta: Pasta do raspador em ``tests/``, onde ficam as amostras.
        amostras: Caminhos dentro de ``samples/``. A primeira é a ``typical``,
            que o parser lê no teste de paridade de colunas; todas servem à
            conferência dos exemplos dos schemas.
        argumentos: O que o construtor exige (o NYT exige chave, mesmo falsa).
    """

    raspador: type[AbstractScraper]
    entrada: type[schemas.InputBase]
    saida: type[schemas.OutputRaiz]
    pasta: str
    amostras: tuple[str, ...]
    argumentos: dict[str, Any] = field(default_factory=dict, hash=False)

    def construir(self) -> AbstractScraper:
        """Cria o raspador, sem tocar a rede."""
        return self.raspador(**self.argumentos)


def amostras(tabela: str, *arquivos: str) -> tuple[str, ...]:
    """Os samples JSON de uma tabela de API, que ficam numa subpasta de ``samples/`` com o nome dela."""
    return tuple(f"{tabela}/{arquivo}.json" for arquivo in arquivos)
