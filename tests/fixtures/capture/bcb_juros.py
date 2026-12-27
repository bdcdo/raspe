"""Script ad-hoc para capturar samples das taxas de juros do Banco Central (serviço ``taxaJuros`` do Olinda).

Cobre ``raspe.bcb_juros_diarios()``, ``bcb_juros_mensais()``, ``bcb_juros_modalidades()`` e
``bcb_juros_periodos()``. Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.bcb_juros
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.bcb_juros --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/bcb_juros/samples/<fábrica>/`` e sobrescrevem os commitados.

A página de verdade tem 20 mil registros. Para o sample caber no repositório, a captura (e o contrato) usa
páginas de ``ITENS_NO_SAMPLE``, e cada uma repete o último registro da anterior. O Olinda não informa o
total; os registros de cada cenário, em 27/12/2026:

- ``bcb_juros_diarios/page_01.json`` e ``page_02.json``: cartão rotativo na janela de 2017-06-01, 48 (30 + 19).
- ``bcb_juros_diarios/single_page.json``: capital de giro pós-fixado, pessoa jurídica, na janela de 2024-01-09, 24.
- ``bcb_juros_diarios/no_results.json``: o mesmo cartão em 1990, 0.
- ``bcb_juros_mensais/page_01.json`` e ``page_02.json``: janeiro de 2024, 39 (30 + 10).
- ``bcb_juros_mensais/single_page.json``: a Caixa em janeiro de 2024, 6.
- ``bcb_juros_mensais/no_results.json``: 1990, 0.
- ``bcb_juros_modalidades/typical.json``: todas, 29.
- ``bcb_juros_modalidades/single_page.json``: as de pessoa jurídica.
- ``bcb_juros_modalidades/no_results.json``: pessoa jurídica com taxa mensal, 0.
- ``bcb_juros_periodos/page_01.json`` e ``page_02.json``: maio e junho de 2017, 45 (30 + 16).
- ``bcb_juros_periodos/single_page.json``: as janelas da primeira semana de junho de 2017, 5.
- ``bcb_juros_periodos/no_results.json``: 1990, 0.
"""

from raspe.olinda_scraper import OlindaAPIScraper
from raspe.scrapers.bcb_juros import (
    ScraperBcbJurosDiarios,
    ScraperBcbJurosMensais,
    ScraperBcbJurosModalidades,
    ScraperBcbJurosPeriodos,
)
from tests.fixtures.capture._util import capturar_tabela, pasta_saida

ITENS_NO_SAMPLE = 30

ANOS_90 = {"data_inicio": "1990-01-01", "data_fim": "1990-12-31"}
CARTAO = {"codigo_modalidade": "204101", "data_inicio": "2017-06-01", "data_fim": "2017-06-01"}
JANEIRO = {"data_inicio": "2024-01-01", "data_fim": "2024-01-31"}
MAIO_E_JUNHO = {"data_inicio": "2017-05-01", "data_fim": "2017-06-30"}

CAPITAL_DE_GIRO = {
    "codigo_modalidade": "211204", "codigo_segmento": "2", "data_inicio": "2024-01-09", "data_fim": "2024-01-09",
}

DIARIOS = (
    ("page_01.json", CARTAO, 1),
    ("page_02.json", CARTAO, 2),
    ("single_page.json", CAPITAL_DE_GIRO, 1),
    ("no_results.json", {"codigo_modalidade": "204101", **ANOS_90}, 1),
)
MENSAIS = (
    ("page_01.json", JANEIRO, 1),
    ("page_02.json", JANEIRO, 2),
    ("single_page.json", {"cnpj8": "00360305", **JANEIRO}, 1),
    ("no_results.json", ANOS_90, 1),
)
MODALIDADES = (
    ("typical.json", {}, 1),
    ("single_page.json", {"codigo_segmento": "2"}, 1),
    ("no_results.json", {"codigo_segmento": "2", "tipo_modalidade": "M"}, 1),
)
PERIODOS = (
    ("page_01.json", MAIO_E_JUNHO, 1),
    ("page_02.json", MAIO_E_JUNHO, 2),
    ("single_page.json", {"tipo_modalidade": "D", "data_inicio": "2017-06-01", "data_fim": "2017-06-07"}, 1),
    ("no_results.json", ANOS_90, 1),
)


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    OlindaAPIScraper.ITENS_POR_PAGINA = ITENS_NO_SAMPLE
    for classe, cenarios in (
        (ScraperBcbJurosDiarios, DIARIOS),
        (ScraperBcbJurosMensais, MENSAIS),
        (ScraperBcbJurosModalidades, MODALIDADES),
        (ScraperBcbJurosPeriodos, PERIODOS),
    ):
        capturar_tabela(classe, cenarios, saida)


if __name__ == "__main__":
    main()
