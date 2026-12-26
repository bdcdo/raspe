"""Captura samples das tabelas por ato do portal de normas da Receita Federal.

Rodar da raiz do repositório::

    python -m tests.fixtures.capture.receita_atos

Um ato por arquivo, em ``receita_textos/`` e ``receita_relacoes/``:

- ``ato_01.json`` — IN SRF 537/2005 (15453), revogada, com anexo em PDF; altera um ato e foi
  revogada por outro.
- ``ato_02.json`` — nos textos, Portaria SRRF09 681/2023 (133059), com um parágrafo em quatro
  redações; nas relações, IN RFB 1982/2020 (113050), que altera um ato.
- ``anexo_html.json`` — ato 28613, com uma tabela em HTML que traz um ``<script>``.
- ``so_original.json`` — ato 14220, que só tem a visão original.
- ``no_results.json`` — Solução de Divergência Cosit 1/2020 (110848), sem relações.
"""

from raspe.scrapers.receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

TEXTOS = {"ato_01": 15453, "ato_02": 133059, "anexo_html": 28613, "so_original": 14220}
RELACOES = {"ato_01": 15453, "ato_02": 113050, "no_results": 110848}


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for raspador, atos, pasta in (
        (ScraperReceitaTextos, TEXTOS, "receita_textos"),
        (ScraperReceitaRelacoes, RELACOES, "receita_relacoes"),
    ):
        cenarios = [(f"{arquivo}.json", {"id_ato": ato}, 1) for arquivo, ato in atos.items()]
        capturar_cenarios(raspador(debug=False), cenarios, saida / pasta)


if __name__ == "__main__":
    main()
