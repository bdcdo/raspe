"""Script ad-hoc para capturar samples das resoluções da Anatel (``raspe.scraper("anatel")``).

Faz seis requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.anatel
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.anatel --saida "$saida"

Cenários de 28/12/2026, com 774 resoluções no índice:

- ``raspar/resolucoes.zip`` — o índice, com as duas primeiras resoluções e as dos casos de :data:`CASOS`.
- ``raspar/no_results.zip`` — o índice, só com o cabeçalho.
- ``anatel_normas_textos/alterada.html`` — a nº 682, vigente, alterada pela 771.
- ``anatel_normas_textos/vigente.html`` — a nº 730, sem nenhuma nota de alteração.
- ``anatel_normas_textos/revogada.html`` — a nº 200, de 30/12/1999, publicada em 2000: a pasta é a do ano da resolução.
- ``anatel_normas_textos/conjunta.html`` — a Conjunta nº 1, na pasta das conjuntas.
- ``anatel_normas_textos/no_results.html`` — a página do erro 404, de um endereço inventado (31/12/2026).
"""

import csv
import io
import tempfile
import time
import zipfile

from raspe.scrapers.anatel import URL_RESOLUCOES, ScraperAnatel, ScraperAnatelNormasTextos
from tests.fixtures.capture._util import capturar_tabela, enxugar_html, pasta_saida, primeiros_e

MEMBRO = "resolucoes/Resolucoes.csv"

CASOS = (
    lambda linha: linha["Numero"] == "717",
    lambda linha: linha["Numero"] == "1,1",
    # Publicada no ano seguinte ao da resolução.
    lambda linha: linha["Numero"] == "200",
    # Datas sem um dos "de".
    lambda linha: "de 16 dezembro de 1998" in linha["title"],
    lambda linha: "de 19 de setembro 2002" in linha["title"],
    # Ementa com quebras de linha, e data com "1º".
    lambda linha: linha["Numero"] == "786",
    # O "Link" não repete o "alias".
    lambda linha: linha["Numero"] == "792",
)

TEXTOS = tuple(
    (f"{nome}.html", {"url": f"{URL_RESOLUCOES}/{caminho}"}, 1)
    for nome, caminho in (
        ("alterada", "2017/943-resolucao-682"),
        ("vigente", "2020/1444-resolucao-730"),
        ("revogada", "1999/301-resolucao-200"),
        ("conjunta", "resolucoes-conjuntas/84-resolucao-conjunta-1"),
    )
)
INEXISTENTE = f"{URL_RESOLUCOES}/2020/999999-resolucao-999999"


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    (saida / "raspar").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as pasta:
        raspador = ScraperAnatel(debug=False, pasta_cache=pasta)
        zip_ = str(raspador._em_cache(raspador._arquivos_da_busca()[0]))
        with io.TextIOWrapper(raspador._abrir(zip_), raspador.CODIFICACAO, newline="") as f:
            leitor = csv.DictReader(f, delimiter=";")
            cabecalho = list(leitor.fieldnames or [])
            linhas = primeiros_e(leitor, *CASOS, primeiros=2)
    for nome, registros in (("resolucoes.zip", linhas), ("no_results.zip", [])):
        texto = io.StringIO(newline="")
        escritor = csv.DictWriter(texto, cabecalho, delimiter=";", lineterminator="\r\n")
        escritor.writeheader()
        escritor.writerows(registros)
        with zipfile.ZipFile(saida / "raspar" / nome, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(MEMBRO, texto.getvalue().encode(raspador.CODIFICACAO))
    capturar_tabela(ScraperAnatelNormasTextos, TEXTOS, saida, enxugar_html)
    # À parte, porque capturar_tabela recusa resposta que não seja 2xx.
    textos = ScraperAnatelNormasTextos(debug=False)
    time.sleep(textos.sleep_time)
    resposta = textos.session.get(INEXISTENTE, timeout=textos.timeout)
    if textos._find_n_pags(resposta) != 0:
        raise RuntimeError(f"{INEXISTENTE} passou a existir; troque o endereço.")
    (saida / "anatel_normas_textos" / "no_results.html").write_bytes(enxugar_html(resposta.content))


if __name__ == "__main__":
    main()
