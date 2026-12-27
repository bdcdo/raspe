"""Script ad-hoc para capturar samples dos raspadores do CARF: acórdãos e PDF do inteiro teor.

Como executar (faz requisições reais ao portal, fora do CI), a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.carf
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.carf --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/carf/samples/`` e sobrescrevem os commitados.

Cenários capturados (contagens de 27/12/2026):

- ``raspar/page_01.json`` e ``raspar/page_02.json`` — busca ``"stock options"`` com publicação até
  20/04/2023 (152 acórdãos em páginas de 100).
- ``raspar/single_page.json`` — a mesma busca, com a relatora Maria Helena Cotta Cardozo.
- ``raspar/exportacao.json`` — a mesma busca, pela exportação, com sessão em 2021.
- ``raspar/no_results.json`` — termo absurdo, ``total`` zero.
- ``carf_inteiro_teor/10925723207201149_6489966.pdf`` — o primeiro acórdão, só com o começo do
  PDF, no mesmo invólucro (o COPY binário do PostgreSQL).

Nas páginas, a ementa e a decisão são cortadas em ``MAX_TEXTO`` caracteres, para o sample ficar pequeno.
"""

import struct

from raspe.scrapers.carf import ScraperCarf, ScraperCarfInteiroTeor
from tests.fixtures.capture._util import capturar_cenarios, capturar_tabela, enxugar_json, pasta_saida

BUSCA = {"pesquisa": '"stock options"', "data_fim": "2023-04-20"}
MAX_TEXTO = 400
# Assinatura, opções, tamanho da extensão, número de colunas e tamanho do valor.
CABECALHO = 25

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("page_01.json", BUSCA, 1),
    ("page_02.json", BUSCA, 2),
    ("single_page.json", {**BUSCA, "relator": "Maria Helena Cotta Cardozo"}, 1),
    (
        "exportacao.json",
        {**BUSCA, "data_sessao_inicio": "2021-01-01", "data_sessao_fim": "2021-12-31", "exportacao": True},
        1,
    ),
    ("no_results.json", {"pesquisa": "termoinexistentexyz123"}, 1),
)
PDFS = (("10925723207201149_6489966.pdf", {"arquivo_pdf": "10925723207201149_6489966.pdf"}, 1),)


@enxugar_json
def _textos_curtos(resposta: dict) -> dict:
    """Corta a ementa e a decisão de cada acórdão."""
    for acordao in resposta["resultados"]:
        for campo in ("ementa", "decisao_texto"):
            if acordao[campo]:
                acordao[campo] = acordao[campo][:MAX_TEXTO]
    return resposta


def _pdf_curto(corpo: bytes) -> bytes:
    """O mesmo invólucro, só com o primeiro KB do PDF."""
    comeco = corpo[CABECALHO:CABECALHO + 1024]
    return corpo[:CABECALHO - 4] + struct.pack(">i", len(comeco)) + comeco + corpo[-2:]


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    capturar_cenarios(ScraperCarf(debug=False), CENARIOS, saida / "raspar", _textos_curtos)
    capturar_tabela(ScraperCarfInteiroTeor, PDFS, saida, _pdf_curto)


if __name__ == "__main__":
    main()
