"""Script ad-hoc para capturar samples do raspador de revistas em OJS.

Como executar (faz requisições reais à internet, fora do CI), a partir
da raiz do repositório:

    uv run python -m tests.fixtures.capture.ojs
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.ojs --saida "$saida"

São onze pedidos em três sites: a coleta inteira de duas revistas pequenas, uma consulta sem
registros, a de um artigo só e os ``robots.txt``. Captura de 28/12/2026:

* ``page_01.xml`` e ``page_02.xml``: Revista Eletrônica de Direito Penal e Política
  Criminal, da UFRGS (OJS 3.3), 200 registros em duas páginas. De cada página ficam
  os ``REGISTROS`` primeiros, e o ``completeListSize`` do token passa a ser a soma deles.
* ``single_page.xml``: Revista Eletrônica de Direito Penal, da UERJ (OJS 3.5), 36
  registros numa página, sem token. O site redireciona o domínio e o idioma.
* ``no_results.xml``: a revista da UFRGS, só com o que mudou depois de 2100. É a mesma
  resposta (``noRecordsMatch``) da revista sem artigos.
* ``com_doi.xml``: um artigo da Revista Brasileira de Direito Processual Penal (OJS 3.4),
  pelo ``GetRecord``. As duas revistas acima não informam o DOI.
* ``robots_ufrgs.txt`` e ``robots_uerj.txt``: o da UERJ veda o site a todos os robôs e
  libera só o OAI-PMH, com ``*`` no meio do caminho.
"""

import re
import tempfile
from pathlib import Path

from raspe.scrapers.ojs import ScraperOJS
from tests.fixtures.capture._util import dump_response, pasta_saida

UFRGS = "https://seer.ufrgs.br/index.php/redppc"
UERJ = "https://www.e-publicacoes.uerj.br/index.php/redpenal"
RBDPP = "https://revista.ibraspp.com.br/RBDPP"
ARTIGO_COM_DOI = "oai:ojs.revista.ibraspp.com.br:article/30"
REGISTROS = 12


def _enxugar(pagina: str) -> str:
    """Deixa os primeiros registros da página e ajusta o total do token."""
    registros = re.findall(r"<record>.*?</record>", pagina, flags=re.S)
    for registro in registros[REGISTROS:]:
        pagina = pagina.replace(registro, "", 1)
    pagina = re.sub(r"\n\s*\n+", "\n", pagina)
    return re.sub(r'completeListSize="\d+"', f'completeListSize="{2 * REGISTROS}"', pagina)


def capturar_artigo(raspador: ScraperOJS, saida: Path) -> None:
    """Grava a resposta do ``GetRecord`` do artigo com DOI, que tem o ``record`` da lista."""
    raspador._api_base = f"{RBDPP}/oai"
    raspador._conferir_robots(f"{raspador.api_base}?verb=GetRecord")
    r = raspador._request_with_retry(
        {"verb": "GetRecord", "metadataPrefix": "oai_dc", "identifier": ARTIGO_COM_DOI}
    )
    assert raspador._find_n_pags(r) == 1
    dump_response(r, saida / "com_doi.xml")


def main() -> None:
    saida: Path = pasta_saida(__file__, __doc__, "raspar")
    saida.mkdir(parents=True, exist_ok=True)
    raspador = ScraperOJS()
    with tempfile.TemporaryDirectory() as pasta:
        raspador.download_path = pasta
        for revista, nomes in ((UFRGS, ["page_01.xml", "page_02.xml"]), (UERJ, ["single_page.xml"])):
            df = raspador.raspar(revista=revista)
            paginas = sorted(Path(pasta).rglob("*.xml"))
            print(f"{revista}: {len(df)} artigos, {len(paginas)} páginas")
            for nome, arquivo in zip(nomes, paginas, strict=True):
                texto = arquivo.read_text(encoding="utf-8")
                (saida / nome).write_text(_enxugar(texto) if len(nomes) > 1 else texto, encoding="utf-8")
                arquivo.unlink()
            if revista == UFRGS:
                vazia = raspador._request_with_retry({**raspador._set_query_base(), "from": "2100-01-01"})
                assert raspador._find_n_pags(vazia) == 0
                dump_response(vazia, saida / "no_results.xml")
    capturar_artigo(raspador, saida)
    for nome, site in (("ufrgs", "https://seer.ufrgs.br"), ("uerj", "https://www.e-publicacoes.uerj.br")):
        r = raspador._com_retry(lambda s=site: raspador.session.get(f"{s}/robots.txt", timeout=raspador.timeout))
        r.raise_for_status()
        dump_response(r, saida / f"robots_{nome}.txt")


if __name__ == "__main__":
    main()
