"""Script ad-hoc para capturar samples do scraper Senado Federal.

Como executar (faz requisições reais à internet, fora do CI), a partir
da raiz do repositório:

    uv run python -m tests.fixtures.capture.senado
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.senado --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/senado/samples/raspar/`` e
sobrescrevem os commitados. As páginas passam por ``enxugar_html``. O
``anti_robo.html`` não é capturado aqui.
"""

from pathlib import Path

from raspe.scrapers.senado import ScraperSenadoFederal
from tests.fixtures.capture._util import capturar_cenarios, enxugar_html, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado" / "samples" / "raspar"

# (arquivo de saída, parâmetros de raspar, página do raspe).
CENARIOS = (
    ("page_01.html", {"pesquisa": "doenças raras"}, 1),
    ("page_02.html", {"pesquisa": "doenças raras"}, 2),
    ("single_page.html", {"pesquisa": "doenças raras", "ano": 2023}, 1),
    ("no_results.html", {"pesquisa": "xqzwvkjh"}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperSenadoFederal(debug=False), CENARIOS, saida, enxugar=enxugar_html)


if __name__ == "__main__":
    main()
