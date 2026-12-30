"""Contrato offline de ``ScraperSaudeLegis.raspar`` com páginas reais do portal.

O navegador não abre: a página falsa de ``navegador_falso`` devolve, na
ordem em que o raspador lê, os samples de ``samples/raspar/`` (capturados por
``tests/fixtures/capture/saudelegis.py``). A primeira leitura é a da contagem
de páginas, e as seguintes, as páginas salvas.
"""

import asyncio
import sys

import pytest

from raspe.exceptions import ScraperError
from raspe.schemas.saudelegis import OutputSaudeLegis
from raspe.scrapers.saudelegis import ScraperSaudeLegis
from tests._helpers import PlaywrightTimeoutFalso, load_sample, navegador_falso


def _sample(nome: str) -> str:
    return load_sample("saudelegis", f"raspar/{nome}")


def _raspador(mocker, *htmls: str) -> ScraperSaudeLegis:
    """Raspador com a página falsa devolvendo ``htmls``, um por leitura, nessa ordem."""
    raspador = navegador_falso(mocker, ScraperSaudeLegis(debug=False))
    raspador.pagina_falsa.content.side_effect = htmls
    return raspador


def _rodape_nao_muda(raspador: ScraperSaudeLegis, trecho: str) -> None:
    """Faz a espera pelo rodapé com ``trecho`` estourar o tempo, como se o portal não respondesse."""

    async def _espera(seletor, **_):
        if trecho in seletor:
            raise PlaywrightTimeoutFalso(seletor)

    raspador.pagina_falsa.wait_for_selector.side_effect = _espera


class TestRaspar:
    def test_troca_para_100_por_pagina(self, mocker):
        """As 56 normas vêm numa página só, com a troca de tamanho e nenhum link de página."""
        # A primeira leitura é a página de 10; só a contagem e o seletor dela interessam.
        html_10 = _sample("page_01.html").replace("de 14 registros", "de 56 registros")
        raspador = _raspador(mocker, html_10, _sample("page_100.html"))
        df = raspador.raspar(pesquisa="doenças raras")
        assert len(df) == 56
        assert list(df.columns) == OutputSaudeLegis.colunas()
        pagina = raspador.pagina_falsa
        pagina.select_option.assert_awaited_once_with("#form\\:pageSize", "100", timeout=5000)
        assert pagina.wait_for_selector.await_args.args == ("div.dataTables_info:has-text('Mostrando 1 a 56 de ')",)
        assert [c.args[0] for c in pagina.click.await_args_list] == ['input[type="submit"][value="Consultar"]']

    def test_pagina_2_com_100_por_pagina_comeca_no_101(self, mocker):
        html_10 = _sample("page_01.html").replace("de 14 registros", "de 156 registros")
        raspador = _raspador(mocker, html_10, _sample("page_100.html"), _sample("page_100.html"))
        assert len(raspador.raspar(pesquisa="doenças raras")) == 112
        esperas = [c.args[0] for c in raspador.pagina_falsa.wait_for_selector.await_args_list]
        assert esperas[-1] == "div.dataTables_info:has-text('Mostrando 101 a ')"

    def test_sem_seletor_de_tamanho_segue_com_10(self, mocker):
        html = _sample("page_01.html").replace('id="form:pageSize"', 'id="form:outro"')
        raspador = _raspador(mocker, html, html, _sample("page_02.html"))
        assert len(raspador.raspar(pesquisa="doença rara")) == 14
        raspador.pagina_falsa.select_option.assert_not_awaited()

    def test_troca_que_falha_le_as_duas_paginas_de_10(self, mocker):
        """O rodapé "Mostrando 1 a 10 de 14 registros" dá duas páginas; a segunda vem pelo link numerado.

        Roda sem o Playwright, como com só o extra ``dev``: o navegador falso não o importa.
        """
        mocker.patch.dict(sys.modules, dict.fromkeys(["playwright", "playwright.async_api", "playwright_stealth"]))
        raspador = _raspador(mocker, _sample("page_01.html"), _sample("page_01.html"), _sample("page_02.html"))
        _rodape_nao_muda(raspador, "Mostrando 1 a 14 de")
        df = raspador.raspar(pesquisa="doença rara")
        assert len(df) == 14
        assert list(df.columns) == OutputSaudeLegis.colunas()
        assert df["link_url"].str.startswith("http").all()
        cliques = [c.args[0] for c in raspador.pagina_falsa.click.await_args_list]
        assert cliques == ['input[type="submit"][value="Consultar"]', "a[id*='form:']:text-is('2')"]
        # A página 2 só é salva depois que o rodapé passa a mostrar os registros dela.
        espera = raspador.pagina_falsa.wait_for_selector.await_args_list[-1]
        assert espera.args == ("div.dataTables_info:has-text('Mostrando 11 a ')",)

    def test_pagina_2_que_nao_carrega_levanta_scraper_error(self, mocker):
        """Se o rodapé não muda, a raspagem para com erro em vez de devolver só a página 1."""
        raspador = _raspador(mocker, _sample("page_01.html"), _sample("page_01.html"))
        _rodape_nao_muda(raspador, "Mostrando")
        with pytest.raises(ScraperError, match="página 2 de 2"):
            raspador.raspar(pesquisa="doença rara")

    def test_single_page(self, mocker):
        raspador = _raspador(mocker, _sample("single_page.html"), _sample("single_page.html"))
        df = raspador.raspar(pesquisa="talidomida")
        assert len(df) == 6
        # Tudo já cabe na página de 10: não se paga o pedido da troca.
        raspador.pagina_falsa.select_option.assert_not_awaited()
        assert list(df.columns) == OutputSaudeLegis.colunas()

    def test_no_results(self, mocker):
        raspador = _raspador(mocker, _sample("no_results.html"), _sample("no_results.html"))
        df = raspador.raspar(pesquisa="termoextremamenteimprovavelxyz")
        assert df.empty
        assert list(df.columns) == OutputSaudeLegis.colunas()

    def test_tabela_sem_contagem_levanta_scraper_error(self, mocker):
        """Sem o rodapé, a página não vira busca vazia: a tabela de origens não vale como aviso."""
        html = _sample("page_01.html").replace("Mostrando 1 a 10 de 14 registros.", "")
        raspador = _raspador(mocker, html, html)
        with pytest.raises(ScraperError, match="aviso de busca vazia"):
            raspador.raspar(pesquisa="doença rara")


@pytest.mark.parametrize("arquivo, paginas", [
    ("page_01.html", 1), ("page_100.html", 1), ("single_page.html", 1), ("no_results.html", 0),
])
def test_contagem_pelo_rodape_da_tabela(mocker, arquivo, paginas):
    """O rodapé da tabela escondida de origens ("0 a 0 de 0 registro") não entra na conta."""
    raspador = _raspador(mocker, _sample(arquivo))
    raspador._page = raspador.pagina_falsa
    assert asyncio.run(raspador._encontrar_total_paginas()) == paginas


def test_contagem_com_separador_de_milhar(mocker):
    html = _sample("page_01.html").replace("de 14 registros", "de 1.234 registros")
    raspador = _raspador(mocker, html)
    raspador._page = raspador.pagina_falsa
    assert asyncio.run(raspador._encontrar_total_paginas()) == 13
