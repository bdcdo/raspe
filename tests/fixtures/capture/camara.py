"""Script ad-hoc para capturar samples do scraper Câmara dos Deputados.

Como executar (faz requisições reais à internet, fora do CI), a partir
da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara --saida "$saida"

A forma ``-m`` é necessária porque o script importa ``tests.fixtures``;
rodado como arquivo, o Python não põe a raiz do repositório no
``sys.path``. Sem ``--saida``, o sample vai para
``tests/camara/samples/raspar/`` e sobrescreve o commitado.

As páginas passam por ``enxugar_html``. ``exportacao.html`` é a exportação da
busca de ``page_01.html``, com os resultados de todas as páginas dela.
"""

import time

from raspe.scrapers.camara import ScraperCamaraDeputados
from tests.fixtures.capture._util import capturar_cenarios, enxugar_html, pasta_saida

# (arquivo de saída, parâmetros de raspar, página do raspe).
CENARIOS = (
    ("page_01.html", {"pesquisa": "doenças raras"}, 1),
    ("page_02.html", {"pesquisa": "doenças raras"}, 2),
    ("single_page.html", {"pesquisa": "doenças raras", "ano": 2023}, 1),
    ("no_results.html", {"pesquisa": "xqzwvkjh"}, 1),
)


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    scraper = ScraperCamaraDeputados(debug=False)
    capturar_cenarios(scraper, CENARIOS, saida, enxugar=enxugar_html)
    time.sleep(scraper.sleep_time)
    query, _, _ = scraper._pedir_pagina_1(**scraper._validar_parametros(pesquisa="doenças raras"))
    exportacao = scraper._pedir_exportacao(query)
    if exportacao is None:
        raise SystemExit("A exportação não trouxe todos os resultados da busca; o sample ficou como estava.")
    (saida / "exportacao.html").write_bytes(enxugar_html(exportacao.content))


if __name__ == "__main__":
    main()
