"""Script ad-hoc para capturar samples das sanções e da supervisão do Banco Central (serviços do Olinda).

Cobre ``bcb.penalidades()``, ``bcb.inabilitados()``, ``bcb.proibidos()``, ``bcb.multas()``,
``bcb.regimes_resolucao()``, ``bcb.processos_autorizacao()`` e ``bcb.processos_autorizacao_situacao()``.
Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.bcb_supervisao
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.bcb_supervisao --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/bcb_supervisao/samples/<tabela>/`` e sobrescrevem os commitados.

Nenhuma tabela é paginada. Registros de cada cenário, em 30/12/2026:

- ``bcb_penalidades/typical.json``: a Caixa Econômica Federal, 17.
- ``bcb_penalidades/single_page.json``: o processo 63472, 14.
- ``bcb_penalidades/no_results.json``: decisões de 1990, 0.
- ``bcb_inabilitados/typical.json``: os processos 58130 e 57852, 23; ``single_page.json``: um nome, 2.
- ``bcb_inabilitados/no_results.json``: processo 0, 0.
- ``bcb_proibidos/typical.json``: o quadro inteiro, 2; ``single_page.json``: o processo 133259, 1;
  ``no_results.json``: processo 0, 0.
- ``bcb_multas/typical.json``: 2020, 29; ``single_page.json``: 2024, 13; ``no_results.json``: 1990, 0.
- ``bcb_regimes_resolucao/typical.json``: a lista inteira, 31. Não há filtro que a deixe vazia.
- ``bcb_processos_autorizacao/typical.json``: junho de 2024, 212; ``single_page.json``: janeiro de 2022, 185;
  ``no_results.json``: janeiro de 2015, 0.
- ``bcb_processos_autorizacao_situacao/typical.json``: processo 319847, 1; ``single_page.json``: 319470, 1;
  ``no_results.json``: processo 1, 0.
"""

from raspe.scrapers.bcb_supervisao import (
    ScraperBcbInabilitados,
    ScraperBcbMultas,
    ScraperBcbPenalidades,
    ScraperBcbProcessosAutorizacao,
    ScraperBcbProcessosAutorizacaoSituacao,
    ScraperBcbProibidos,
    ScraperBcbRegimesResolucao,
)
from tests.fixtures.capture._util import capturar_tabela, pasta_saida

SEM_PROCESSO = ("no_results.json", {"pas": "0"}, 1)
CENARIOS = {
    ScraperBcbPenalidades: (
        ("typical.json", {"cpf_cnpj": "00.360.305/0001-04"}, 1),
        ("single_page.json", {"pas": "63472"}, 1),
        ("no_results.json", {"data_inicio": "1990-01-01", "data_fim": "1990-12-31"}, 1),
    ),
    ScraperBcbInabilitados: (("typical.json", {"pas": ["58130", "57852"]}, 1),
                             ("single_page.json", {"nome": "conversano"}, 1), SEM_PROCESSO),
    ScraperBcbProibidos: (("typical.json", {}, 1), ("single_page.json", {"pas": "133259"}, 1), SEM_PROCESSO),
    ScraperBcbMultas: (("typical.json", {"ano": 2020}, 1), ("single_page.json", {"ano": 2024}, 1),
                       ("no_results.json", {"ano": 1990}, 1)),
    ScraperBcbRegimesResolucao: (("typical.json", {}, 1),),
    ScraperBcbProcessosAutorizacao: (
        ("typical.json", {"mes": "2024-06"}, 1), ("single_page.json", {"mes": "2022-01"}, 1),
        ("no_results.json", {"mes": "2015-01"}, 1),
    ),
    ScraperBcbProcessosAutorizacaoSituacao: (
        ("typical.json", {"numero_pe": 319847}, 1), ("single_page.json", {"numero_pe": 319470}, 1),
        ("no_results.json", {"numero_pe": 1}, 1),
    ),
}


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in CENARIOS.items():
        capturar_tabela(classe, cenarios, saida)


if __name__ == "__main__":
    main()
