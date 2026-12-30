"""Testes unitários para BaseScraper.

Usa ``_DummyHTTPScraper`` (subclasse mínima) para exercitar o fluxo
``raspar()`` → ``_download_data()`` → ``_request_with_retry()`` →
``_parse_data()`` sem tocar a rede (via ``responses``) e sem tocar o relógio
(via ``mocker.patch("time.sleep")``).
"""

import os
import re
from typing import Any, Literal

import pandas as pd
import pytest
import requests
import responses
from responses import matchers, registries

from raspe.base_scraper import BaseScraper
from raspe.exceptions import APIError, CaptchaError, RateLimitError, ScraperError
from raspe.scrapers import (
    ScraperCamaraDeputados,
    ScraperCamaraProposicoes,
    ScraperCapes,
    ScraperCFM,
    ScraperFolha,
    ScraperIpea,
    ScraperPresidencia,
    ScraperSenadoFederal,
)


class _DummyHTTPScraper(BaseScraper):
    """Subclasse concreta com lógica mínima para alimentar os testes."""

    def __init__(self, debug: bool = False, api_method: Literal['GET', 'POST'] = 'GET'):
        super().__init__("DUMMY", debug=debug)
        self._api_base = "http://example.com/api"
        self._type: Literal['HTML'] = 'HTML'
        self._query_page_name = 'page'
        self._api_method: Literal['GET', 'POST'] = api_method
        self.sleep_time = 0  # eliminamos sleep entre páginas além do mock

    @property
    def api_base(self) -> str:
        return self._api_base

    @property
    def type(self) -> Literal['HTML']:
        return self._type

    @property
    def query_page_name(self) -> str:
        return self._query_page_name

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return self._api_method

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        return {"q": str(kwargs.get("termo", "default"))}

    def _find_n_pags(self, r0: requests.Response) -> int:
        m = re.search(r"<total>(\d+)</total>", r0.text)
        return int(m.group(1)) if m else 0

    def _parse_page(self, path: str) -> pd.DataFrame:
        with open(path, "r", encoding="utf-8") as f:
            return pd.DataFrame({"content": [f.read()]})


# ---------------------------------------------------------------------------
# Fluxo principal: raspar() → _download_data()
# ---------------------------------------------------------------------------


class TestRasparBuscaUnica:
    @responses.activate
    def test_raspar_uma_pagina(self, mocker):
        """Fluxo completo com 1 página: 1 request só, a página 1, que traz a contagem e os dados.

        Como 'termo' está na lista de parâmetros reconhecidos como busca
        (junto com 'pesquisa', 'q', 'query'), o DataFrame final ganha
        coluna ``termo_busca``.
        """
        mocker.patch("time.sleep")
        responses.add(
            responses.GET,
            "http://example.com/api",
            body="<total>1</total><resultado>item</resultado>",
            status=200,
            content_type="text/html; charset=utf-8",
            match=[matchers.query_param_matcher({"q": "termo1", "page": "1"})],
        )

        scraper = _DummyHTTPScraper()
        df = scraper.raspar(termo="termo1")

        assert not df.empty
        assert "termo_busca" in df.columns
        assert df["termo_busca"].iloc[0] == "termo1"

    @responses.activate
    def test_raspar_adiciona_termo_busca_para_param_pesquisa(self, mocker):
        """Quando o param de busca é 'pesquisa', o DataFrame ganha coluna 'termo_busca'."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>1</total><resultado>item</resultado>", status=200,
            content_type="text/html; charset=utf-8",
        )

        scraper = _DummyHTTPScraper()

        # Sobrescreve _set_query_base para usar 'pesquisa' como termo
        scraper._set_query_base = lambda **kw: {"q": str(kw.get("pesquisa", ""))}

        df = scraper.raspar(pesquisa="meio ambiente")
        assert "termo_busca" in df.columns
        assert df["termo_busca"].iloc[0] == "meio ambiente"

    @responses.activate
    def test_raspar_paginacao_completa(self, mocker):
        """3 páginas: 3 requests, um por página, cada uma com body próprio; a página 1 traz a contagem."""
        mocker.patch("time.sleep")
        for pag in range(1, 4):
            contagem = "<total>3</total>" if pag == 1 else ""
            responses.add(
                responses.GET, "http://example.com/api",
                body=f"{contagem}<r>pagina{pag}</r>", status=200,
                content_type="text/html; charset=utf-8",
                match=[matchers.query_param_matcher({"q": "x", "page": str(pag)})],
            )

        scraper = _DummyHTTPScraper()
        df = scraper.raspar(termo="x")
        assert len(df) == 3

    @responses.activate(registry=registries.OrderedRegistry)
    def test_pagina_1_e_pedida_uma_vez_so(self, mocker):
        """A resposta que dá a contagem é a própria página 1: com 2 páginas, saem só 2 requests."""
        mocker.patch("time.sleep")
        for pag, corpo in ((1, "<total>2</total><r>pagina1</r>"), (2, "<r>pagina2</r>")):
            responses.add(
                responses.GET, "http://example.com/api",
                body=corpo, status=200,
                content_type="text/html; charset=utf-8",
                match=[matchers.query_param_matcher({"q": "x", "page": str(pag)})],
            )

        df = _DummyHTTPScraper().raspar(termo="x")

        assert len(responses.calls) == 2
        assert [call.request.params for call in responses.calls] == [
            {"q": "x", "page": "1"},
            {"q": "x", "page": "2"},
        ]
        assert list(df["content"]) == ["<total>2</total><r>pagina1</r>", "<r>pagina2</r>"]

    @responses.activate
    def test_raspar_zero_paginas(self, mocker):
        """Quando _find_n_pags retorna 0, nenhuma página é baixada."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>0</total>", status=200,
            content_type="text/html; charset=utf-8",
        )
        scraper = _DummyHTTPScraper()
        df = scraper.raspar(termo="vazio")
        assert df.empty

    @staticmethod
    def _primeira_pagina_ok():
        """Página 1 com a contagem de 2 páginas e dados; a página 2 fica a cargo do teste."""
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>2</total><r>ok</r>", status=200,
            content_type="text/html; charset=utf-8",
        )

    @responses.activate(registry=registries.OrderedRegistry)
    def test_pagina_com_5xx_persistente_levanta_api_error(self, mocker):
        """Uma página com 5xx é tentada de novo e, se persistir, interrompe a coleta."""
        mocker.patch("time.sleep")
        self._primeira_pagina_ok()
        for _ in range(3):
            responses.add(responses.GET, "http://example.com/api", body="erro", status=503)

        with pytest.raises(APIError):
            _DummyHTTPScraper().raspar(termo="x")

    @responses.activate(registry=registries.OrderedRegistry)
    def test_pagina_com_5xx_passageiro_e_retentada(self, mocker):
        mocker.patch("time.sleep")
        self._primeira_pagina_ok()
        responses.add(responses.GET, "http://example.com/api", body="erro", status=503)
        responses.add(
            responses.GET, "http://example.com/api",
            body="<r>ok 2</r>", status=200,
            content_type="text/html; charset=utf-8",
        )
        df = _DummyHTTPScraper().raspar(termo="x")
        assert len(df) == 2

    @responses.activate(registry=registries.OrderedRegistry)
    def test_pagina_com_429_persistente_levanta_rate_limit_error(self, mocker):
        """O 429 numa página não pode ser gravado como página de resultados."""
        mocker.patch("time.sleep")
        self._primeira_pagina_ok()
        for _ in range(3):
            responses.add(
                responses.GET, "http://example.com/api",
                body="<html>Too Many Requests</html>", status=429, headers={"Retry-After": "1"},
            )

        with pytest.raises(RateLimitError):
            _DummyHTTPScraper().raspar(termo="x")

    @responses.activate(registry=registries.OrderedRegistry)
    def test_pagina_com_4xx_levanta_api_error_com_o_motivo(self, mocker):
        mocker.patch("time.sleep")
        self._primeira_pagina_ok()
        responses.add(responses.GET, "http://example.com/api", body="proibido", status=403)

        with pytest.raises(APIError, match=r"HTTP 403\): proibido") as erro:
            _DummyHTTPScraper().raspar(termo="x")
        assert erro.value.status_code == 403

    @pytest.mark.parametrize("classe", [
        ScraperCamaraDeputados, ScraperCapes, ScraperCFM, ScraperFolha, ScraperIpea, ScraperPresidencia,
        ScraperSenadoFederal,
    ])
    def test_pagina_1_com_4xx_levanta_api_error_com_o_comeco_do_corpo(self, classe):
        """Nas fontes em HTML, a mensagem não leva a página de erro inteira."""
        recusa = requests.Response()
        recusa.status_code = 403
        recusa._content = b"proibido" + b"." * 1000

        with pytest.raises(APIError, match=r"HTTP 403\): proibido") as erro:
            classe(debug=False)._find_n_pags(recusa)
        assert len(str(erro.value)) < 400

    @responses.activate(registry=registries.OrderedRegistry)
    def test_pagina_com_erro_de_rede_levanta(self, mocker):
        """Exceções de rede numa página interrompem a coleta, em vez de pular a página."""
        mocker.patch("time.sleep")
        self._primeira_pagina_ok()
        for _ in range(3):
            responses.add(
                responses.GET, "http://example.com/api",
                body=requests.ConnectionError("falha de rede"),
            )

        with pytest.raises(requests.ConnectionError):
            _DummyHTTPScraper().raspar(termo="x")

    @responses.activate
    def test_raspar_paginas_nao_iteravel_usa_fallback(self, mocker):
        """Se _set_paginas devolver algo não iterável, usa range vazio."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>1</total>", status=200,
            content_type="text/html; charset=utf-8",
        )

        scraper = _DummyHTTPScraper()
        mocker.patch.object(scraper, "_set_paginas", return_value=42)  # int não iterável
        df = scraper.raspar(termo="x")
        assert df.empty

    @responses.activate
    @pytest.mark.parametrize("termo", ["x", ["x", "y"]])
    def test_sem_debug_nao_deixa_a_pasta_temporaria(self, mocker, termo):
        """Com debug=False, nada fica para trás, nem a raiz criada pelo mkdtemp()."""
        mocker.patch("time.sleep")
        termos = [termo] if isinstance(termo, str) else termo
        for t in termos:
            _termo_ok(t)
        scraper = _DummyHTTPScraper(debug=False)
        df = scraper.raspar(termo=termo)
        assert len(df) == len(termos)
        assert not os.path.exists(scraper.download_path)

    @responses.activate
    def test_sem_debug_preserva_o_resto_de_uma_pasta_do_usuario(self, mocker, tmp_path):
        """Se o usuário apontou download_path para uma pasta sua, só a pasta da busca sai."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>0</total>", status=200, content_type="text/html; charset=utf-8",
        )
        (tmp_path / "meu_arquivo.txt").write_text("não apagar", encoding="utf-8")
        vazia = tmp_path / "vazia"
        vazia.mkdir()
        for pasta in (tmp_path, vazia):
            scraper = _DummyHTTPScraper(debug=False)
            scraper.download_path = str(pasta)
            scraper.raspar(termo="x")
        assert sorted(p.name for p in tmp_path.iterdir()) == ["DUMMY", "meu_arquivo.txt", "vazia"]
        assert vazia.is_dir()

    @responses.activate
    def test_sem_debug_apaga_a_pasta_quando_uma_pagina_falha(self, mocker):
        """A página 2 que falha derruba a coleta, e a pasta com a página 1 não fica para trás."""
        mocker.patch("time.sleep")
        for corpo, status in (("<total>2</total><r>1</r>", 200), ("proibido", 403)):
            responses.add(responses.GET, "http://example.com/api", body=corpo, status=status)
        scraper = _DummyHTTPScraper(debug=False)
        with pytest.raises(APIError):
            scraper.raspar(termo="x")
        assert not os.path.exists(scraper.download_path)

    @responses.activate
    def test_sem_debug_apaga_a_pasta_quando_a_leitura_falha(self, mocker):
        """Páginas que não rendem linhas levantam ScraperError e, sem debug, a pasta sai igual."""
        mocker.patch("time.sleep")
        _termo_ok("x")
        scraper = _DummyHTTPScraper(debug=False)
        mocker.patch.object(scraper, "_parse_page", return_value=pd.DataFrame())
        with pytest.raises(ScraperError, match="Rode com debug=True"):
            scraper.raspar(termo="x")
        assert not os.path.exists(scraper.download_path)

    def test_sem_busca_nao_cria_pasta_temporaria(self, mocker):
        """A raiz do mkdtemp() só nasce quando uma busca precisa dela."""
        criar = mocker.patch("tempfile.mkdtemp")
        _DummyHTTPScraper(debug=False)
        criar.assert_not_called()

    @responses.activate
    def test_debug_true_preserva_download_dir(self, mocker):
        """Com debug=True, o diretório de download não é removido após raspar()."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>1</total><r>x</r>", status=200,
            content_type="text/html; charset=utf-8",
        )

        # Captura o path retornado por _download_data para verificar depois
        captured: dict[str, str] = {}
        scraper = _DummyHTTPScraper(debug=True)
        original_download = scraper._download_data

        def capture_path(**kwargs):
            path = original_download(**kwargs)
            captured["path"] = path
            return path

        mocker.patch.object(scraper, "_download_data", side_effect=capture_path)

        scraper.raspar(termo="x")
        assert "path" in captured
        # Com debug=True, o diretório deve continuar existindo
        assert os.path.isdir(captured["path"])


def _termo_ok(termo: str) -> None:
    """Registra a página 1 de um termo que dá certo, com a contagem (1 página) e os dados."""
    responses.add(
        responses.GET, "http://example.com/api",
        body=f"<total>1</total><r>{termo}</r>", status=200, content_type="text/html; charset=utf-8",
        match=[matchers.query_param_matcher({"q": termo, "page": "1"})],
    )


class TestLinhasRepetidas:
    """``coluna_id`` tira a linha que voltou noutra página; sem chave nenhuma, não há como dizer que se repete."""

    @pytest.mark.parametrize("chave", ["a", ("a", "b")], ids=["simples", "composta"])
    @responses.activate
    def test_so_a_chave_toda_nula_nao_conta_como_repetida(self, mocker, chave):
        class _ComId(_DummyHTTPScraper):
            coluna_id = chave

            def _parse_page(self, path: str) -> pd.DataFrame:
                return pd.DataFrame({"a": ["1", "1", None, None], "b": None, "linha": range(4)})

        _termo_ok("x")

        assert _ComId().raspar(termo="x")["linha"].tolist() == [0, 2, 3]


class TestRasparListaTermos:
    @responses.activate
    def test_lista_de_termos_concatena_resultados(self, mocker):
        """termo=['a','b'] dispara 2 buscas com termo_busca correspondente."""
        mocker.patch("time.sleep")
        for termo in ["a", "b"]:
            _termo_ok(termo)

        scraper = _DummyHTTPScraper()
        df = scraper.raspar(termo=["a", "b"])
        assert len(df) == 2
        assert set(df["termo_busca"]) == {"a", "b"}

    def test_intervalo_padrao_e_de_um_segundo(self):
        assert ScraperIpea().sleep_time == ScraperCamaraProposicoes().sleep_time == 1

    @responses.activate
    def test_lista_pausa_entre_os_itens(self, mocker):
        """Cada item é uma busca nova, e a pausa vale entre elas como entre páginas (antes não havia)."""
        dormir = mocker.patch("time.sleep")
        for termo in ["a", "b", "c"]:
            _termo_ok(termo)

        scraper = _DummyHTTPScraper()
        scraper.sleep_time = 0.5
        scraper.raspar(termo=["a", "b", "c"])

        assert dormir.call_args_list == [mocker.call(0.5)] * 2

    @responses.activate
    def test_termo_sem_resultados_nao_alarga_os_tipos(self, mocker):
        """Um termo vazio na lista não muda o tipo das colunas dos demais."""
        mocker.patch("time.sleep")
        _termo_ok("a")
        responses.add(
            responses.GET, "http://example.com/api",
            body="<total>0</total>", status=200,
            content_type="text/html; charset=utf-8",
            match=[matchers.query_param_matcher({"q": "vazio", "page": "1"})],
        )

        scraper = _DummyHTTPScraper()
        scraper.colunas = ["content"]
        sozinho = scraper.raspar(termo="a")
        df = scraper.raspar(termo=["a", "vazio"])
        assert len(df) == 1
        assert df.dtypes.to_dict() == sozinho.dtypes.to_dict()

    @responses.activate
    def test_termo_com_erro_nao_descarta_os_demais(self, mocker):
        """Um termo que falha fica de fora com aviso; os já coletados e os seguintes voltam."""
        mocker.patch("time.sleep")
        for termo in ["a", "c"]:
            _termo_ok(termo)
        responses.add(
            responses.GET, "http://example.com/api", body="erro", status=503,
            match=[matchers.query_param_matcher({"q": "b", "page": "1"})],
        )

        with pytest.warns(UserWarning, match=r"1 de 3 valores de 'termo' falharam.*'b' \(APIError") as avisos:
            df = _DummyHTTPScraper().raspar(termo=["a", "b", "c"])
        assert list(df["termo_busca"]) == ["a", "c"]
        # O aviso aponta para quem chamou raspar(), não para o código do raspe.
        assert avisos[0].filename == __file__

    @responses.activate
    def test_rate_limit_interrompe_a_lista_e_preserva_o_coletado(self, mocker):
        """Depois de um 429 persistente, os demais valores não são tentados, mas o já coletado volta."""
        mocker.patch("time.sleep")
        _termo_ok("a")
        responses.add(
            responses.GET, "http://example.com/api", body="", status=429,
            match=[matchers.query_param_matcher({"q": "b", "page": "1"})],
        )

        with pytest.warns(UserWarning, match=r"1 de 4 valores.*ficaram sem coletar: \['c', 'd'\]"):
            df = _DummyHTTPScraper().raspar(termo=["a", "b", "c", "d"])
        assert list(df["termo_busca"]) == ["a"]
        assert not any("q=c" in call.request.url for call in responses.calls)

    def test_captcha_interrompe_a_lista_e_diz_o_motivo(self, mocker):
        """O captcha para a lista como o 429, mas o aviso não fala em rate limit, que passa com espera."""
        scraper = _DummyHTTPScraper()
        coletado = pd.DataFrame({"content": ["x"]})
        coletar = mocker.patch.object(scraper, "_coletar", side_effect=[coletado, CaptchaError("pediu captcha")])

        with pytest.warns(UserWarning, match=r"CaptchaError: .*do captcha, ficaram sem coletar: \['c'\]") as avisos:
            df = scraper.raspar(termo=["a", "b", "c"])

        assert list(df["termo_busca"]) == ["a"]
        assert coletar.call_count == 2
        assert "rate limit" not in str(avisos[0].message)

    @pytest.mark.parametrize("bloqueio", [RateLimitError("429"), CaptchaError("captcha")], ids=["429", "captcha"])
    def test_sem_nada_coletado_sobe_o_bloqueio_e_nao_o_primeiro_erro(self, mocker, bloqueio):
        scraper = _DummyHTTPScraper()
        mocker.patch.object(scraper, "_coletar", side_effect=[ScraperError("recusou"), bloqueio])

        with pytest.raises(type(bloqueio)):
            scraper.raspar(termo=["a", "b", "c"])

    @responses.activate
    def test_valores_repetidos_contam_cada_falha(self, mocker):
        mocker.patch("time.sleep")
        _termo_ok("ok")
        responses.add(
            responses.GET, "http://example.com/api", body="erro", status=503,
            match=[matchers.query_param_matcher({"q": "x", "page": "1"})],
        )
        with pytest.warns(UserWarning, match="2 de 3 valores"):
            _DummyHTTPScraper().raspar(termo=["x", "x", "ok"])

    @responses.activate
    def test_todos_os_termos_com_erro_levanta(self, mocker):
        mocker.patch("time.sleep")
        responses.add(responses.GET, "http://example.com/api", body="erro", status=503)
        with pytest.raises(APIError):
            _DummyHTTPScraper().raspar(termo=["a", "b"])

    def test_erro_de_programacao_nao_vira_aviso(self, mocker):
        """Só falhas de coleta (ScraperError, requests) são toleradas no modo lista."""
        scraper = _DummyHTTPScraper()
        mocker.patch.object(scraper, "_download_data", side_effect=TypeError("bug"))
        with pytest.raises(TypeError):
            scraper.raspar(termo=["a", "b"])

    def test_lista_vazia_devolve_as_colunas(self, mocker):
        mocker.patch("time.sleep")
        scraper = _DummyHTTPScraper()
        scraper.colunas = ["content"]
        df = scraper.raspar(termo=[])
        assert df.empty
        assert list(df.columns) == ["content", "termo_busca"]

    def test_lista_em_multiplos_params_levanta_valueerror(self, mocker):
        """raspar() só suporta lista em um único parâmetro."""
        mocker.patch("time.sleep")
        scraper = _DummyHTTPScraper()
        with pytest.raises(ValueError, match="só suporta lista"):
            scraper.raspar(termo=["a"], outro=["x"])


# ---------------------------------------------------------------------------
# _request_with_retry: 429, 5xx e 4xx
# ---------------------------------------------------------------------------


class TestRequestWithRetry:
    @responses.activate(registry=registries.OrderedRegistry)
    def test_429_com_retry_after_aguarda_e_retenta(self, mocker):
        sleep_mock = mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=429, headers={"Retry-After": "5"}, body="",
        )
        responses.add(
            responses.GET, "http://example.com/api",
            status=200, body="ok",
        )

        scraper = _DummyHTTPScraper()
        r = scraper._request_with_retry({"q": "x"})
        assert r.status_code == 200
        # Deve ter chamado sleep com 5s (do Retry-After)
        sleep_mock.assert_any_call(5)

    @responses.activate(registry=registries.OrderedRegistry)
    def test_429_retry_after_longo_e_limitado(self, mocker):
        """Um Retry-After de um dia não pode travar o processo: a espera para em max_retry_after."""
        sleep_mock = mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=429, headers={"Retry-After": "86400"}, body="",
        )
        responses.add(responses.GET, "http://example.com/api", status=200, body="ok")

        scraper = _DummyHTTPScraper()
        assert scraper._request_with_retry({"q": "x"}).status_code == 200
        sleep_mock.assert_called_once_with(300)

    @responses.activate(registry=registries.OrderedRegistry)
    def test_falha_de_rede_e_retentada(self, mocker):
        mocker.patch("time.sleep")
        responses.add(responses.GET, "http://example.com/api", body=requests.ConnectTimeout("sem conexão"))
        responses.add(responses.GET, "http://example.com/api", status=200, body="ok")

        assert _DummyHTTPScraper()._request_with_retry({"q": "x"}).status_code == 200

    @responses.activate(registry=registries.OrderedRegistry)
    def test_corpo_cortado_e_retentado(self, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            body=requests.exceptions.ChunkedEncodingError("Connection broken: IncompleteRead"),
        )
        responses.add(responses.GET, "http://example.com/api", status=200, body="ok")

        assert _DummyHTTPScraper()._request_with_retry({"q": "x"}).text == "ok"

    @responses.activate(registry=registries.OrderedRegistry)
    def test_read_timeout_nao_e_retentado(self, mocker):
        mocker.patch("time.sleep")
        responses.add(responses.GET, "http://example.com/api", body=requests.ReadTimeout("travou"))
        with pytest.raises(requests.ReadTimeout):
            _DummyHTTPScraper()._request_with_retry({"q": "x"})

    @responses.activate(registry=registries.OrderedRegistry)
    def test_falha_de_rede_persistente_levanta(self, mocker):
        mocker.patch("time.sleep")
        for _ in range(3):
            responses.add(responses.GET, "http://example.com/api", body=requests.ConnectionError("fora"))

        with pytest.raises(requests.ConnectionError):
            _DummyHTTPScraper()._request_with_retry({"q": "x"})

    @responses.activate(registry=registries.OrderedRegistry)
    def test_429_retry_after_invalido_cai_em_backoff(self, mocker):
        sleep_mock = mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=429, headers={"Retry-After": "nao-numero"}, body="",
        )
        responses.add(
            responses.GET, "http://example.com/api",
            status=200, body="ok",
        )

        scraper = _DummyHTTPScraper()
        r = scraper._request_with_retry({"q": "x"})
        assert r.status_code == 200
        # Backoff exponencial: 2**0 = 1
        sleep_mock.assert_any_call(1)

    @responses.activate
    def test_429_persistente_com_retry_after_em_data_levanta_rate_limit(self, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=429, headers={"Retry-After": "Wed, 30 Dec 2026 12:00:00 GMT"}, body="",
        )
        with pytest.raises(RateLimitError) as erro:
            _DummyHTTPScraper()._request_with_retry({"q": "x"})
        assert erro.value.retry_after is None

    @responses.activate(registry=registries.OrderedRegistry)
    def test_429_sem_retry_after_usa_backoff_exponencial(self, mocker):
        sleep_mock = mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=429, body="",
        )
        responses.add(
            responses.GET, "http://example.com/api",
            status=200, body="ok",
        )

        scraper = _DummyHTTPScraper()
        r = scraper._request_with_retry({"q": "x"})
        assert r.status_code == 200
        sleep_mock.assert_any_call(1)

    @responses.activate(registry=registries.OrderedRegistry)
    def test_429_esgota_levanta_rate_limit_error(self, mocker):
        mocker.patch("time.sleep")
        # 3 tentativas (max_retries padrão), todas 429
        for _ in range(3):
            responses.add(
                responses.GET, "http://example.com/api",
                status=429, headers={"Retry-After": "1"}, body="",
            )

        scraper = _DummyHTTPScraper()
        with pytest.raises(RateLimitError) as exc_info:
            scraper._request_with_retry({"q": "x"})
        assert exc_info.value.retry_after == 1

    @responses.activate(registry=registries.OrderedRegistry)
    def test_5xx_recupera_apos_retry(self, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=500, body="err",
        )
        responses.add(
            responses.GET, "http://example.com/api",
            status=200, body="ok",
        )

        scraper = _DummyHTTPScraper()
        r = scraper._request_with_retry({"q": "x"})
        assert r.status_code == 200

    @responses.activate(registry=registries.OrderedRegistry)
    def test_5xx_esgota_levanta_api_error(self, mocker):
        mocker.patch("time.sleep")
        for _ in range(3):
            responses.add(
                responses.GET, "http://example.com/api",
                status=503, body="indisponivel",
            )

        scraper = _DummyHTTPScraper()
        with pytest.raises(APIError) as exc_info:
            scraper._request_with_retry({"q": "x"})
        assert exc_info.value.status_code == 503
        assert "indisponivel" in exc_info.value.response_text

    @responses.activate
    def test_4xx_nao_retenta(self, mocker):
        """Erros 4xx (exceto 429) retornam imediatamente sem retry."""
        sleep_mock = mocker.patch("time.sleep")
        responses.add(
            responses.GET, "http://example.com/api",
            status=404, body="not found",
        )

        scraper = _DummyHTTPScraper()
        r = scraper._request_with_retry({"q": "x"})
        assert r.status_code == 404
        # Nenhum sleep deve ter sido chamado para 4xx
        sleep_mock.assert_not_called()

    @responses.activate(registry=registries.OrderedRegistry)
    def test_max_retries_override(self, mocker):
        """O parâmetro max_retries sobrescreve self.max_retries."""
        mocker.patch("time.sleep")
        # 2 tentativas, ambas 503 → deve levantar após a segunda
        for _ in range(2):
            responses.add(
                responses.GET, "http://example.com/api",
                status=503, body="indisponivel",
            )

        scraper = _DummyHTTPScraper()
        # self.max_retries=3, mas o override fixa em 2
        with pytest.raises(APIError) as exc_info:
            scraper._request_with_retry({"q": "x"}, max_retries=2)
        assert exc_info.value.status_code == 503


# ---------------------------------------------------------------------------
# Helpers internos: _set_query_atual, _set_paginas, _set_r
# ---------------------------------------------------------------------------


class TestSetQueryAtual:
    def test_aplica_multiplier_e_increment(self):
        scraper = _DummyHTTPScraper()
        scraper.query_page_multiplier = 10
        scraper.query_page_increment = -10
        query = scraper._set_query_atual({"q": "x"}, pag=2)
        # page = 2*10 + (-10) = 10
        assert query["page"] == 10

    def test_old_page_name_recebe_pagina_anterior(self):
        scraper = _DummyHTTPScraper()
        scraper.old_page_name = "page_anterior"
        query = scraper._set_query_atual({"q": "x"}, pag=3)
        assert query["page"] == 3
        assert query["page_anterior"] == 2

    def test_nao_muta_query_base(self):
        scraper = _DummyHTTPScraper()
        base = {"q": "x"}
        scraper._set_query_atual(base, pag=1)
        assert base == {"q": "x"}

    def test_old_page_name_nao_muta_query_base(self):
        scraper = _DummyHTTPScraper()
        scraper.old_page_name = "page_anterior"
        base = {"q": "x"}
        scraper._set_query_atual(base, pag=3)
        assert base == {"q": "x"}


class TestSetPaginas:
    def test_sem_paginas_pega_todas(self):
        scraper = _DummyHTTPScraper()
        result = scraper._set_paginas(None, 5)
        assert list(result) == [1, 2, 3, 4, 5]

    def test_paginas_explicitas_clipam_em_n_pags(self):
        scraper = _DummyHTTPScraper()
        # Pediu 1-100 mas só há 3 páginas; deve clipar
        result = scraper._set_paginas(range(1, 100), 3)
        assert list(result) == [1, 2, 3]

    def test_n_pags_none_vira_zero(self):
        scraper = _DummyHTTPScraper()
        result = scraper._set_paginas(None, None)
        assert list(result) == []

    def test_paginas_com_step_custom(self):
        """``range`` com step != 1 preserva o step ao clipar em n_pags."""
        scraper = _DummyHTTPScraper()
        result = scraper._set_paginas(range(1, 10, 2), 8)
        # start=1, stop=min(10, 9)=9, step=2 → [1, 3, 5, 7]
        assert list(result) == [1, 3, 5, 7]


class TestSetR:
    @responses.activate
    def test_post_envia_data(self):
        responses.add(
            responses.POST, "http://example.com/api",
            body="ok", status=200,
            match=[matchers.urlencoded_params_matcher({"q": "x"})],
        )
        scraper = _DummyHTTPScraper(api_method='POST')
        r = scraper._set_r({"q": "x"})
        assert r.status_code == 200

    @responses.activate
    def test_get_envia_params(self):
        responses.add(
            responses.GET, "http://example.com/api",
            body="ok", status=200,
            match=[matchers.query_param_matcher({"q": "x"})],
        )
        scraper = _DummyHTTPScraper(api_method='GET')
        r = scraper._set_r({"q": "x"})
        assert r.status_code == 200

    def test_metodo_invalido_levanta_valueerror(self):
        scraper = _DummyHTTPScraper()
        scraper._api_method = 'PATCH'  # type: ignore[assignment]
        with pytest.raises(ValueError, match="Método de API inválido"):
            scraper._set_r({"q": "x"})


# ---------------------------------------------------------------------------
# Contagem: tratamento de erro na página 1, que traz a contagem
# ---------------------------------------------------------------------------


class TestContagemNaPagina1:
    @responses.activate(registry=registries.OrderedRegistry)
    def test_erro_persistente_levanta_api_error(self, mocker):
        """5xx persistente na página 1, que traz a contagem, falha alto, em vez de virar 0 páginas."""
        mocker.patch("time.sleep")
        for _ in range(3):
            responses.add(
                responses.GET, "http://example.com/api",
                status=500, body="erro",
            )

        scraper = _DummyHTTPScraper()
        with pytest.raises(APIError):
            scraper.raspar(termo="x")

    @responses.activate(registry=registries.OrderedRegistry)
    def test_rate_limit_persistente_levanta_rate_limit_error(self, mocker):
        """429 persistente na página 1, que traz a contagem, falha alto, em vez de virar 0 páginas."""
        mocker.patch("time.sleep")
        for _ in range(3):
            responses.add(
                responses.GET, "http://example.com/api",
                status=429, headers={"Retry-After": "1"}, body="",
            )

        scraper = _DummyHTTPScraper()
        with pytest.raises(RateLimitError):
            scraper.raspar(termo="x")
