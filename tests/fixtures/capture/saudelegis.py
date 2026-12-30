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
from tests.fixtures.capture._util import Espera, capturar_paginas_lidas, pasta_saida

# (pesquisa, arquivos, o que a busca tem de dar, itens por página): um arquivo por página. A
# typical tem duas páginas, com os 10 itens de quando a troca de tamanho falha; a page_100 traz
# mais de 10 normas numa página só; a single_page, uma página; a no_results, nenhuma.
CENARIOS: tuple[tuple[str, tuple[str, ...], Espera, int], ...] = (
    ("doença rara", ("page_01.html", "page_02.html"), "linhas", 10),
    ("doenças raras", ("page_100.html",), "linhas", 100),
    ("talidomida", ("single_page.html",), "linhas", 100),
    ("termoextremamenteimprovavelxyz", ("no_results.html",), "vazia", 100),
)


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    saida.mkdir(parents=True, exist_ok=True)
    for pesquisa, arquivos, espera, itens in CENARIOS:
        raspador = ScraperSaudeLegis(debug=False)
        raspador._itens_por_pagina = itens
        capturar_paginas_lidas(raspador, pesquisa, arquivos, saida, espera)


if __name__ == "__main__":
    main()
