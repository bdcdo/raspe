"""Captura de samples da Corte Interamericana (listas de casos em supervisão e arquivados).

Roda ``ScraperCorteIDH.raspar()``, que faz dois pedidos (nenhum, se as listas do cache têm menos de um dia),
e recorta das duas páginas os casos de ``CASOS``, escolhidos por terem no nome uma comunidade, um
povo ou um grupo, e não uma vítima. O recorte muda só o que segue:

- saem os demais casos e os países que ficaram sem caso;
- o "Total de casos" de cada país passa a contar os que ficaram;
- saem os scripts, os estilos e o menu do site.

``page_01.html`` é a lista em supervisão (tabela comum e a do artigo 65); ``page_02.html``, a dos arquivados.
O cenário sem resultados não tem página própria: os filtros são do raspador, e não do site.

Captura de 2026-12-27: 340 casos em supervisão, 24 deles com o artigo 65, e 62 arquivados.
"""

import re
from pathlib import Path

from bs4 import BeautifulSoup

from raspe.scrapers.corteidh import LISTAS, ScraperCorteIDH
from tests.fixtures.capture._util import pasta_saida

#: ``id_expediente`` dos casos que ficam: Yakye Axa, Sawhoyamaxa, Cayos Cochinos e Caracazo; Mayagna e
#: Profesores de Chañaral.
CASOS = {"supervisao": {104, 105, 439, 151}, "arquivados": {198, 332}}


def recortar(pagina: bytes, casos: set[int]) -> bytes:
    """Deixa na página só os casos pedidos, com os totais de cada país refeitos.

    Args:
        pagina: A lista, como o site a devolveu.
        casos: ``id_expediente`` dos casos que ficam.

    Returns:
        bytes: A página recortada, em UTF-8.
    """
    # Decodificada aqui: a página é UTF-8, mas a <meta> dela diz iso-8859-1, e o BeautifulSoup acreditaria.
    soup = BeautifulSoup(pagina.decode("utf-8"), "html.parser")
    for tag in soup.select("script, style, header, nav, footer, .header, .footer"):
        tag.decompose()
    titulo_do_pais = None
    contagem = 0
    for tr in soup.find_all("tr"):
        if tr.decomposed:
            continue
        if not str(tr.get("id", "")).startswith("tr_pais_"):
            if tr.select_one("a.ver_detalle_estado_lnk"):
                titulo_do_pais, contagem = tr, 0
        elif total := tr.find(string=re.compile(r"Total de casos de")):
            if contagem:
                total.replace_with(re.sub(r"\d+\s*$", str(contagem), str(total)))
            else:
                tr.decompose()
                if titulo_do_pais is not None:
                    titulo_do_pais.decompose()
        elif int(str(tr["id"]).rsplit("_", 1)[1]) in casos:
            contagem += 1
        else:
            tr.decompose()
    return re.sub(rb"\s*\n\s*", b"\n", str(soup).encode("utf-8"))


def main() -> None:
    """Baixa as listas para o cache e grava os recortes."""
    saida = pasta_saida(__file__, __doc__, "raspar")
    raspador = ScraperCorteIDH()
    df = raspador.raspar()
    print(f"{len(df)} casos: {df['situacao'].value_counts().to_dict()}")
    saida.mkdir(parents=True, exist_ok=True)
    for numero, nome in enumerate(LISTAS, start=1):
        pagina = Path(raspador.cache_path / f"{nome}.html").read_bytes()
        (saida / f"page_{numero:02d}.html").write_bytes(recortar(pagina, CASOS[nome]))


if __name__ == "__main__":
    main()
