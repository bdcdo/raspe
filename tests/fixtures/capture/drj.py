"""Script ad-hoc para capturar samples do raspador dos atos decisórios da Receita (DRJ).

Como executar (faz requisições reais ao portal, fora do CI), a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.drj
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.drj --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/drj/samples/raspar/`` e sobrescrevem os commitados.

A página 2 depende da busca feita na mesma sessão, e por isso a captura segue a ordem do
raspador (formulário, busca, página), em vez de ``capturar_cenarios``.

Cenários capturados (contagens de 27/12/2026):

- ``formulario.html`` — a página do formulário, com as opções dos filtros.
- ``page_01.xml`` e ``page_02.xml`` — busca ``"stock options"`` até 18/04/2023 (168 atos), em páginas
  de 100, para o cenário ter duas páginas com poucos atos.
- ``single_page.xml`` — a mesma busca, só da unidade DRJ08 (7 atos).
- ``no_results.xml`` — termo absurdo, sem dígitos (o portal casa os dígitos do termo com o número do ato), zero atos.

As ementas são cortadas em ``MAX_EMENTA`` caracteres, para o sample ficar pequeno.
"""

import re
import time

from raspe.scrapers.drj import ScraperDRJ
from tests.fixtures.capture._util import enxugar_html, pasta_saida, requisitar_sem_url

BUSCA = {"pesquisa": '"stock options"', "data_fim": "2023-04-18"}
MAX_EMENTA = 300

# (arquivos de saída, um por página; parâmetros de raspar)
CENARIOS = (
    (("page_01.xml", "page_02.xml"), BUSCA),
    (("single_page.xml",), {**BUSCA, "unidade": "DRJ08"}),
    (("no_results.xml",), {"pesquisa": "xqzwvk"}),
)


def _ementas_curtas(corpo: bytes) -> bytes:
    """Corta as ementas, sem partir uma marca de HTML, e tira os scripts."""
    texto = re.sub(r"<script.*?</script>", "", corpo.decode(), flags=re.DOTALL)
    texto = re.sub(
        r"(<p><span[^>]*>)(.*?)(</span>\s*</p>)",
        lambda m: m[1] + re.sub(r"<[^>]*$", "", m[2][:MAX_EMENTA]) + m[3],
        texto, flags=re.DOTALL,
    )
    return texto.encode()


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    saida.mkdir(parents=True, exist_ok=True)
    raspador = ScraperDRJ(debug=False)
    formulario = requisitar_sem_url(lambda: raspador.session.get(raspador.api_base, timeout=30), "formulario.html")
    raspador._formulario = raspador.soup_it(formulario.text)
    (saida / "formulario.html").write_bytes(enxugar_html(formulario.content))
    for arquivos, parametros in CENARIOS:
        time.sleep(raspador.sleep_time)
        # Com ``paginas``, o raspador pede as páginas de 100 atos do site.
        validos = raspador._validar_parametros(**parametros, paginas=range(1, len(arquivos) + 1))
        base = raspador._set_query_base(**validos)
        for pagina, arquivo in enumerate(arquivos, start=1):
            time.sleep(raspador.sleep_time)
            campos = raspador._set_query_atual(base, pagina)
            resposta = requisitar_sem_url(lambda q=campos: raspador._set_r(q), arquivo)
            if raspador._find_n_pags(resposta) != len(arquivos) * (arquivo != "no_results.xml"):
                raise RuntimeError(f"{arquivo}: o número de páginas mudou; revise o cenário.")
            (saida / arquivo).write_bytes(_ementas_curtas(resposta.content))
            print(f"{arquivo}: {len(resposta.content)} bytes recebidos, {raspador._total_esperado} atos na busca")


if __name__ == "__main__":
    main()
