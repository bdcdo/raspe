"""Captura de samples das atas do Cade (página inicial das sessões, duas listas e duas atas).

Roda ``raspe.cade_atas()`` em dois períodos de um dia, com até cinco pedidos (nenhum, se o cache já
tem tudo), e copia do cache:

- ``sessoes.html``: a página inicial, com os links dos anos;
- ``page_01.html`` e ``page_02.html``: a lista de 1997 a 2022 e a de 2026, só com as sessões de ``SESSOES``;
- ``ata_144.pdf`` e ``ata_262.pdf``: as atas de 11/06/2019 e de 18/03/2026, como o site as devolveu.

Das páginas saem os scripts, os estilos, o menu e as tabelas que ficaram sem sessão. O período sem
sessões não tem página própria: o filtro é do raspador, e não do site.
"""

import re
import shutil

from bs4 import BeautifulSoup

from raspe.scrapers.cade_atas import ScraperCadeAtas
from tests.fixtures.capture._util import enxugar_html, pasta_saida

#: As sessões que ficam: 207ª e 200ª (duas tabelas repetidas de 2022), 187ª (dois links de ata), 184ª (sem
#: ata), 144ª e 262ª (as atas capturadas), 116ª (2017, com as colunas em outra ordem) e 23ª (sem data).
SESSOES = re.compile(r"^(?:207|200|187|184|144|262|116|23)ª")


def recortar(pagina: bytes) -> bytes:
    """Deixa na página só o conteúdo e, nas tabelas, só as sessões de :data:`SESSOES`."""
    conteudo = BeautifulSoup(enxugar_html(pagina), "html.parser").select_one("#content")
    assert conteudo is not None
    for tabela in conteudo.find_all("table"):
        cabecalho, *linhas = tabela.find_all("tr")
        saem = [tr for tr in linhas if not any(SESSOES.match(td.get_text(" ", strip=True)) for td in tr.find_all("td"))]
        for linha in saem:
            linha.decompose()
        if len(saem) == len(linhas):
            tabela.decompose()
    return re.sub(rb"\s*\n\s*", b"\n", f"<html><body>{conteudo}</body></html>".encode())


def main() -> None:
    """Baixa para o cache o que falta e grava os samples."""
    saida = pasta_saida(__file__, __doc__, "raspar")
    raspador = ScraperCadeAtas()
    saida.mkdir(parents=True, exist_ok=True)
    for dia, sessao in (("2019-06-11", 144), ("2026-03-18", 262)):
        df = raspador.raspar(data_inicio=dia, data_fim=dia)
        print(f"{sessao}ª: {len(df)} processos")
        shutil.copyfile(df["arquivo_ata"][0], saida / f"ata_{sessao}.pdf")
    for lista, amostra in (("sessoes", "sessoes"), ("sessoes_1997_2022", "page_01"), ("sessoes_2026_2026", "page_02")):
        (saida / f"{amostra}.html").write_bytes(recortar((raspador.cache_path / f"{lista}.html").read_bytes()))


if __name__ == "__main__":
    main()
