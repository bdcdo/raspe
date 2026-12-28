"""Script ad-hoc para capturar samples do inteiro teor das proposições da Câmara.

Como executar (faz requisições reais ao site, fora do CI), a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_proposicoes_inteiro_teor
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_proposicoes_inteiro_teor --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_proposicoes_inteiro_teor/samples/`` e
sobrescrevem os commitados.

Cenários capturados em 28/12/2026, com o código do arquivo no nome:

- ``1867127.pdf`` — PL 696/2020, só com o começo do PDF.
- ``61528.html`` — PL 2288/1999, a página que redireciona ao Diário digitalizado.
- ``999999999.html`` — arquivo que não existe, só com o trecho do aviso.
"""

from raspe.scrapers.camara_proposicoes_inteiro_teor import ScraperCamaraProposicoesInteiroTeor
from tests.fixtures.capture._util import capturar_tabela, pasta_saida

URL = "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor="
AVISO = "Inteiro teor não encontrado".encode()
CENARIOS = tuple(
    (arquivo, {"url_inteiro_teor": URL + arquivo.split(".")[0]}, 1)
    for arquivo in ("1867127.pdf", "61528.html", "999999999.html")
)


def _curto(corpo: bytes) -> bytes:
    """O começo do PDF, o trecho do aviso ou a página do Diário inteira."""
    if AVISO in corpo:
        inicio = corpo.index(AVISO)
        return b"<!DOCTYPE html>\n" + corpo[corpo.rindex(b"<", 0, inicio):inicio + len(AVISO)] + b"\n"
    return corpo[:1024] if corpo.startswith(b"%PDF-") else corpo


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    capturar_tabela(ScraperCamaraProposicoesInteiroTeor, CENARIOS, saida, _curto)


if __name__ == "__main__":
    main()
