"""Testes offline do fluxo ``PlaywrightScraper.raspar``.

O navegador não é aberto: ``_browser_context`` vira um context manager que só
entrega uma página falsa (``AsyncMock``), e as esperas de ``asyncio.sleep`` e do
Cloudflare são anuladas. Assim dá para exercitar o fluxo de ``raspar``
(busca, contagem, pasta de download, ``_parse_data``, ``termo_busca``) sem rede.
"""

import asyncio
import os

import pandas as pd
import pytest

from raspe.exceptions import ScraperError, ValidationError
from raspe.playwright_scraper import PaginationStrategy, PlaywrightScraper
from tests._helpers import load_sample, navegador_falso


class _DummyPlaywright(PlaywrightScraper):
    """Raspador Playwright mínimo, sem resultados."""

    colunas = ["titulo", "link"]

    def __init__(self, debug: bool = False, **opcoes):
        super().__init__("DUMMY_PW", debug=debug, **opcoes)
        self.buscas: list[dict] = []

    @property
    def url_base(self) -> str:
        return "https://exemplo.gov.br/busca"

    async def _executar_busca(self, **kwargs) -> None:
        self.buscas.append(kwargs)

    async def _encontrar_total_paginas(self) -> int:
        return 0

    def _parse_page(self, path: str) -> pd.DataFrame:
        raise AssertionError("sem resultados, nenhuma página deveria ser lida")


def _raspador(
    mocker, pasta=None, debug: bool = False, classe: type[_DummyPlaywright] = _DummyPlaywright
) -> _DummyPlaywright:
    """Raspador com navegador falso; ``pasta`` troca o ``download_path`` (padrão: mkdtemp)."""
    r = classe(debug=debug)
    if pasta is not None:
        r.download_path = str(pasta)
    navegador_falso(mocker, r)
    r.pagina_falsa.content.return_value = "<html><body>Nenhum resultado encontrado</body></html>"
    return r


class TestRasparSemResultados:
    def test_devolve_as_colunas_da_fonte_e_o_termo(self, mocker):
        raspador = _raspador(mocker)
        df = raspador.raspar(assunto="termo inexistente")
        assert df.empty
        assert {"titulo", "link", "termo_busca"} <= set(df.columns)
        assert raspador.buscas == [{"assunto": "termo inexistente"}]
        raspador.pagina_falsa.goto.assert_awaited_once()

    def test_limpa_a_pasta_de_download_sem_debug(self, mocker):
        """Sem debug, não sobra nem a raiz criada pelo mkdtemp()."""
        raspador = _raspador(mocker)
        raspador.raspar(assunto="x")
        assert not os.path.exists(raspador.download_path)

    def test_mantem_a_pasta_com_debug(self, mocker, tmp_path):
        raspador = _raspador(mocker, tmp_path, debug=True)
        raspador.raspar(assunto="x")
        assert os.listdir(raspador.download_path)


class TestPastaDeDownloadComErro:
    def test_sem_debug_apaga_a_pasta_quando_a_raspagem_falha(self, mocker):
        raspador = _raspador(mocker)
        raspador.pagina_falsa.content.return_value = load_sample("datalegis", "raspar/acesso_negado.html")
        with pytest.raises(ScraperError):
            raspador.raspar(assunto="x")
        assert not os.path.exists(raspador.download_path)

    def test_com_debug_mantem_a_pasta_quando_a_raspagem_falha(self, mocker, tmp_path):
        raspador = _raspador(mocker, tmp_path, debug=True)
        raspador.pagina_falsa.content.return_value = load_sample("datalegis", "raspar/acesso_negado.html")
        with pytest.raises(ScraperError):
            raspador.raspar(assunto="x")
        assert os.listdir(tmp_path / "DUMMY_PW")


class TestBuscaVaziaConfirmada:
    """Zero páginas só vira DataFrame vazio se a página traz o aviso de busca vazia."""

    def test_acesso_recusado_levanta_scraper_error(self, mocker):
        """O ANSLegis recusando o módulo público ("URL inválida") não vira 0 resultados."""
        raspador = _raspador(mocker)
        raspador.pagina_falsa.content.return_value = load_sample("datalegis", "raspar/acesso_negado.html")
        with pytest.raises(ScraperError, match="ANSlegis"):
            raspador.raspar(assunto="doença rara")
        assert raspador._page is None

    def test_busca_vazia_real_devolve_df_vazio(self, mocker):
        """O AnvisaLegis sem resultados ("Nenhum ato encontrado") segue devolvendo DataFrame vazio."""
        raspador = _raspador(mocker)
        raspador.pagina_falsa.content.return_value = load_sample("datalegis", "raspar/no_results.html")
        df = raspador.raspar(assunto="termoextremamenteimprovavelxyz")
        assert df.empty
        assert list(df.columns) == [*_DummyPlaywright.colunas, "termo_busca"]


class _DuasPaginas(_DummyPlaywright):
    """Duas páginas: a primeira rende uma linha, a segunda vem vazia."""

    async def _encontrar_total_paginas(self) -> int:
        return 2

    async def _navegar_proxima_pagina(self, pagina_atual: int) -> bool:
        return True

    def _parse_page(self, path: str) -> pd.DataFrame:
        if "_00002_" in os.path.basename(path):
            return pd.DataFrame(columns=self.colunas)
        return pd.DataFrame([{"titulo": "t", "link": "l"}])


class TestAvisoDePaginaSemLinhas:
    def test_aviso_aponta_para_quem_chamou_raspar(self, mocker):
        """O aviso do ``_parse_data`` não pode ficar com o asyncio, que roda o navegador."""
        raspador = _raspador(mocker, classe=_DuasPaginas)
        raspador.pagina_falsa.content.return_value = "<html></html>"
        with pytest.warns(UserWarning, match="1 de 2 páginas") as avisos:
            df = raspador.raspar(assunto="x")
        assert len(df) == 1
        [aviso] = [a for a in avisos if "1 de 2 páginas" in str(a.message)]
        assert aviso.filename == __file__


class _MuitasPaginas(_DuasPaginas):
    """A contagem (8 páginas) passa do teto de páginas do raspador (2)."""

    def __init__(self, debug: bool = False):
        super().__init__(debug=debug, max_paginas=2)

    async def _encontrar_total_paginas(self) -> int:
        return 8

    def _parse_page(self, path: str) -> pd.DataFrame:
        return pd.DataFrame([{"titulo": "t", "link": "l"}])


class TestAvisoDeTeto:
    def test_para_no_teto_e_avisa_quem_chamou_raspar(self, mocker):
        """Atribuído ao asyncio, o aviso de teto sairia uma vez só por sessão."""
        raspador = _raspador(mocker, classe=_MuitasPaginas)
        raspador.pagina_falsa.content.return_value = "<html></html>"
        with pytest.warns(UserWarning, match="8 páginas de resultados, mas o limite é 2") as avisos:
            df = raspador.raspar(assunto="x")
        assert len(df) == 2
        [aviso] = [a for a in avisos if "8 páginas" in str(a.message)]
        assert aviso.filename == __file__
        assert "aumente 'max_paginas' em raspe.scraper()" in str(aviso.message)

    def test_aviso_virando_erro_nao_deixa_a_pasta(self, mocker):
        raspador = _raspador(mocker, classe=_MuitasPaginas)
        raspador.pagina_falsa.content.return_value = "<html></html>"
        with pytest.raises(UserWarning):
            raspador.raspar(assunto="x")
        assert not os.path.exists(raspador.download_path)


class TestMaxPaginas:
    def test_erro_de_pagina_que_nao_abre_cita_o_total_da_busca(self, mocker):
        """O total é o da busca (8), e não o do limite (2)."""
        raspador = _raspador(mocker, classe=_MuitasPaginas)
        raspador.pagina_falsa.content.return_value = "<html></html>"
        mocker.patch.object(raspador, "_navegar_proxima_pagina", mocker.AsyncMock(return_value=False))
        with pytest.raises(ScraperError, match="página 2 de 8"):
            raspador.raspar(assunto="x")

    @pytest.mark.parametrize("valor", [0, -1, 2.0, "3", True, None, range(1, 4)])
    def test_valor_invalido_falha_na_criacao(self, valor):
        with pytest.raises(ValidationError, match="'max_paginas' deve ser um inteiro maior ou igual a 1; veio"):
            _DummyPlaywright(max_paginas=valor)


class _LinksNumerados(_MuitasPaginas):
    """Estratégia NUMBERED_LINKS sem ``_paginar_por_numero`` próprio."""

    def __init__(self, debug: bool = False):
        super().__init__(debug=debug)
        self._pagination_strategy = PaginationStrategy.NUMBERED_LINKS

    _navegar_proxima_pagina = PlaywrightScraper._navegar_proxima_pagina


class _DropdownSemImplementacao(_LinksNumerados):
    def __init__(self, debug: bool = False):
        super().__init__(debug=debug)
        self._pagination_strategy = PaginationStrategy.SELECT_DROPDOWN


class TestPaginacaoPorNumeroSemImplementacao:
    @pytest.mark.parametrize("classe", [_LinksNumerados, _DropdownSemImplementacao])
    def test_falha_alto_e_nao_deixa_a_pasta(self, mocker, classe):
        """O padrão antigo clicava e dormia sem conferir se a página tinha mudado, e salvava a anterior."""
        raspador = _raspador(mocker, classe=classe)
        raspador.pagina_falsa.content.return_value = "<html></html>"
        with pytest.raises(NotImplementedError, match="_paginar_por_numero"):
            raspador.raspar(assunto="x")
        raspador.pagina_falsa.click.assert_not_called()
        raspador.pagina_falsa.goto.assert_not_called()
        assert raspador._download_path is None

def _raspar_dentro_de_um_loop(raspador: _DummyPlaywright, **kwargs) -> pd.DataFrame:
    """Chama ``raspar()`` como numa célula do Jupyter ou do Colab, com um loop do asyncio já rodando."""

    async def _celula_do_notebook() -> pd.DataFrame:
        return raspador.raspar(**kwargs)

    return asyncio.run(_celula_do_notebook())


class TestRasparComLoopAtivo:
    def test_funciona_dentro_de_um_loop_do_asyncio(self, mocker):
        raspador = _raspador(mocker)
        df = _raspar_dentro_de_um_loop(raspador, assunto="x")
        assert df.empty
        assert raspador.buscas == [{"assunto": "x"}]

    def test_erro_do_navegador_chega_a_quem_chamou(self, mocker):
        """O erro levantado na thread do navegador sobe em ``raspar()``, e o contexto do navegador fecha."""
        raspador = _raspador(mocker)
        raspador.pagina_falsa.goto.side_effect = TimeoutError("portal fora do ar")
        with pytest.raises(TimeoutError, match="portal fora do ar"):
            _raspar_dentro_de_um_loop(raspador, assunto="x")
        assert raspador._page is None
