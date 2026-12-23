"""Script ad-hoc para capturar samples do portal de normas da Receita Federal.

Cobre ``raspe.receita()``, ``raspe.receita_textos()`` e ``raspe.receita_relacoes()``.

Como executar (faz requisições reais ao portal, fora do CI), a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.receita
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.receita --saida "$saida"

A forma ``-m`` é necessária porque o script importa ``tests.fixtures``;
rodado como arquivo, o Python não põe a raiz do repositório no
``sys.path``. Sem ``--saida``, os samples vão para
``tests/receita/samples/`` e sobrescrevem os commitados.

As requisições saem da sessão e da query dos próprios raspadores.

Cenários de ``raspar/``, a busca (contagens de 23/12/2026):

- ``page_01.json`` e ``page_02.json`` — páginas 1 e 2 da busca ``repetro``,
  com publicação entre 01/01/2018 e 30/06/2019 (200 atos por página).
- ``single_page.json`` — busca ``drawback`` com ``ano=2020`` (6 atos).
- ``no_results.json`` — termo absurdo, ``atos`` vazio.

Cenários de ``receita_textos/`` e ``receita_relacoes/``, um ato por arquivo:

- ``ato_01.json`` — IN SRF 537/2005 (15453), revogada, com anexo em PDF; altera um ato e foi
  revogada por outro.
- ``ato_02.json`` — nos textos, Portaria SRRF09 681/2023 (133059), com um parágrafo em quatro
  redações; nas relações, IN RFB 1982/2020 (113050), que altera um ato.
- ``anexo_html.json`` — ato 28613, com uma tabela em HTML que traz um ``<script>``.
- ``so_original.json`` — ato 14220, que só tem a visão original.
- ``no_results.json`` — Solução de Divergência Cosit 1/2020 (110848), sem relações.
"""

from pathlib import Path

from raspe.scrapers.receita import ScraperReceita
from raspe.scrapers.receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "receita" / "samples"

BUSCA_PAGINADA = {"pesquisa": "repetro", "data_inicio": "2018-01-01", "data_fim": "2019-06-30"}

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("page_01.json", BUSCA_PAGINADA, 1),
    ("page_02.json", BUSCA_PAGINADA, 2),
    ("single_page.json", {"pesquisa": "drawback", "ano": 2020}, 1),
    ("no_results.json", {"pesquisa": "termoinexistentexyz123"}, 1),
)
TEXTOS = tuple(
    (f"{arquivo}.json", {"id_ato": ato}, 1)
    for arquivo, ato in (("ato_01", 15453), ("ato_02", 133059), ("anexo_html", 28613), ("so_original", 14220))
)
RELACOES = tuple(
    (f"{arquivo}.json", {"id_ato": ato}, 1)
    for arquivo, ato in (("ato_01", 15453), ("ato_02", 113050), ("no_results", 110848))
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperReceita(debug=False), CENARIOS, saida / "raspar")
    capturar_cenarios(ScraperReceitaTextos(debug=False), TEXTOS, saida / "receita_textos")
    capturar_cenarios(ScraperReceitaRelacoes(debug=False), RELACOES, saida / "receita_relacoes")


if __name__ == "__main__":
    main()
