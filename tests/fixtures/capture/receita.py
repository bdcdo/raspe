"""Script ad-hoc para capturar samples do scraper do portal de normas da Receita Federal.

Como executar (faz requisições reais ao portal, fora do CI), a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.receita
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.receita --saida "$saida"

A forma ``-m`` é necessária porque o script importa ``tests.fixtures``;
rodado como arquivo, o Python não põe a raiz do repositório no
``sys.path``. Sem ``--saida``, os samples vão para
``tests/receita/samples/raspar/`` e sobrescrevem os commitados.

As requisições saem da sessão e da query do próprio ``ScraperReceita``.

Cenários capturados (contagens de 23/12/2026):

- ``page_01.json`` e ``page_02.json`` — páginas 1 e 2 da busca ``repetro``,
  com publicação entre 01/01/2018 e 30/06/2019 (200 atos por página).
- ``single_page.json`` — busca ``drawback`` com ``ano=2020`` (6 atos).
- ``no_results.json`` — termo absurdo, ``atos`` vazio.
"""


from raspe.scrapers.receita import ScraperReceita
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

# Com ``paginas``, o raspador pede 200 atos por página; sem ele, os 258 atos viriam numa página só.
BUSCA_PAGINADA = {
    "pesquisa": "repetro", "data_inicio": "2018-01-01", "data_fim": "2019-06-30", "paginas": range(1, 3),
}

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("page_01.json", BUSCA_PAGINADA, 1),
    ("page_02.json", BUSCA_PAGINADA, 2),
    ("single_page.json", {"pesquisa": "drawback", "ano": 2020}, 1),
    ("no_results.json", {"pesquisa": "termoinexistentexyz123"}, 1),
)


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    capturar_cenarios(ScraperReceita(debug=False), CENARIOS, saida)


if __name__ == "__main__":
    main()
