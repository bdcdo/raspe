"""Script ad-hoc para capturar samples das tarifas bancárias e das ouvidorias do Banco Central (Olinda).

Cobre os métodos ``bcb.tarifas*()`` e ``bcb.ouvidorias*()``. Faz requisições reais, fora do CI, a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.bcb_tarifas
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.bcb_tarifas --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/bcb_tarifas/samples/<tabela>/`` e sobrescrevem os commitados.

Nenhuma tabela é paginada. As listas de grupos, de serviços e de períodos não têm filtro que as deixe vazias.
"""

from raspe.scrapers.bcb_tarifas import (
    ScraperBcbOuvidorias,
    ScraperBcbOuvidoriasRanking,
    ScraperBcbOuvidoriasRankingPeriodos,
    ScraperBcbTarifas,
    ScraperBcbTarifasGrupos,
    ScraperBcbTarifasGruposInstituicoes,
    ScraperBcbTarifasPorServico,
    ScraperBcbTarifasServicos,
    ScraperBcbTarifasValores,
)
from tests.fixtures.capture._util import capturar_tabela, pasta_saida

LISTA_INTEIRA = (("typical.json", {}, 1),)
CENARIOS = {
    ScraperBcbTarifas: (
        ("typical.json", {"cnpj8": "00360305", "pessoa": "F"}, 1),
        ("single_page.json", {"cnpj8": "00360305", "pessoa": "J"}, 1),
        ("no_results.json", {"cnpj8": "99999999", "pessoa": "F"}, 1),
    ),
    ScraperBcbTarifasValores: (
        ("typical.json", {"codigo_grupo": "01", "pessoa": "F"}, 1),
        ("single_page.json", {"codigo_grupo": "02", "pessoa": "J"}, 1),
        ("no_results.json", {"codigo_grupo": "99", "pessoa": "F"}, 1),
    ),
    ScraperBcbTarifasPorServico: (
        ("typical.json", {"codigo_servico": "1101", "codigo_grupo": "01"}, 1),
        ("single_page.json", {"codigo_servico": "1101", "codigo_grupo": "02"}, 1),
        ("no_results.json", {"codigo_servico": "0100", "codigo_grupo": "01"}, 1),
    ),
    ScraperBcbTarifasServicos: LISTA_INTEIRA,
    ScraperBcbTarifasGrupos: LISTA_INTEIRA,
    ScraperBcbTarifasGruposInstituicoes: (
        ("typical.json", {"codigo_grupo": "01"}, 1), ("single_page.json", {"codigo_grupo": "02"}, 1),
        ("no_results.json", {"codigo_grupo": "99"}, 1),
    ),
    ScraperBcbOuvidorias: (
        ("typical.json", {"nome": "caixa"}, 1), ("single_page.json", {"cnpj8": "00360305"}, 1),
        ("no_results.json", {"cnpj8": "99999999"}, 1),
    ),
    ScraperBcbOuvidoriasRanking: (
        ("typical.json", {"ano": 2021, "periodo": 4}, 1),
        ("single_page.json", {"ano": 2017, "periodo": 1, "tipo_periodo": "S"}, 1),
        ("no_results.json", {"ano": 2016, "periodo": 1}, 1),
    ),
    ScraperBcbOuvidoriasRankingPeriodos: LISTA_INTEIRA,
}


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in CENARIOS.items():
        capturar_tabela(classe, cenarios, saida)


if __name__ == "__main__":
    main()
