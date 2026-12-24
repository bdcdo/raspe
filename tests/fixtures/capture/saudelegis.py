"""Script ad-hoc para capturar samples do raspador SaudeLegis.

Como executar (abre o Chromium do Playwright e faz requisições reais, fora
do CI), a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.saudelegis
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.saudelegis --saida "$saida"

O raspador real faz cada busca no navegador, e o script grava o HTML que ele
lê: as páginas de resultados que ele salva ou, na busca sem resultados, a
página que a contagem lê. O HTML passa por ``enxugar_html`` (sem
``<script>`` e ``<style>``).
"""


from raspe.scrapers.saudelegis import ScraperSaudeLegis
from tests.fixtures.capture._util import Espera, capturar_paginas_lidas, pasta_saida, pasta_samples

SAMPLES_DIR = pasta_samples(__file__) / "raspar"

# (pesquisa, arquivos, o que a busca tem de dar): um arquivo por página. A typical tem
# duas páginas; a single_page, uma; a no_results, nenhuma.
CENARIOS: tuple[tuple[str, tuple[str, ...], Espera], ...] = (
    ("doença rara", ("page_01.html", "page_02.html"), "linhas"),
    ("talidomida", ("single_page.html",), "linhas"),
    ("termoextremamenteimprovavelxyz", ("no_results.html",), "vazia"),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    saida.mkdir(parents=True, exist_ok=True)
    for pesquisa, arquivos, espera in CENARIOS:
        capturar_paginas_lidas(ScraperSaudeLegis(debug=False), pesquisa, arquivos, saida, espera)


if __name__ == "__main__":
    main()
