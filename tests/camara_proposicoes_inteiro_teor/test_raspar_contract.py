"""Contratos offline de ``camara.proposicoes_inteiro_teor()``.

Os samples são respostas reais do site da Câmara, gravadas por
``python -m tests.fixtures.capture.camara_proposicoes_inteiro_teor``; o dos detalhes da proposição é o de
``camara.proposicoes_detalhes()``.
"""

import json

import pytest
import responses
from responses.registries import OrderedRegistry

import raspe
from raspe.exceptions import APIError, ValidationError
from raspe.schemas.camara_proposicoes_inteiro_teor import OutputCamaraProposicoesInteiroTeor
from raspe.scrapers.camara_proposicoes_inteiro_teor import ScraperCamaraProposicoesInteiroTeor
from tests._helpers import amostra_api, load_sample_bytes, registrar_404_camara, registrar_api

SITE = "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra"
API = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
PDF, DIARIO, INEXISTENTE = (f"{SITE}?codteor={codigo}" for codigo in (1867127, 61528, 999999999))
URL_DIARIO = (
    "http://imagem.camara.gov.br/dc_20.asp?selCodColecaoCsv=D&Datain=07/01/2000&txpagina=151&altura=650&largura=800"
)
# O aviso das linhas sem arquivo; test_cada_resposta_tem_a_sua_situacao o confere.
SEM_ARQUIVO = pytest.mark.filterwarnings("ignore:.*linhas vieram sem o arquivo:UserWarning")


def _sample(arquivo: str) -> bytes:
    return load_sample_bytes("camara_proposicoes_inteiro_teor", f"camara_proposicoes_inteiro_teor/{arquivo}")


def _registrar(url: str, corpo: bytes) -> None:
    responses.add(responses.GET, url, body=corpo)


@pytest.fixture
def scraper():
    return ScraperCamaraProposicoesInteiroTeor(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_cada_resposta_tem_a_sua_situacao(self, scraper, mocker):
        mocker.patch("time.sleep")
        for url, arquivo in ((PDF, "1867127.pdf"), (DIARIO, "61528.html"), (INEXISTENTE, "999999999.html")):
            _registrar(url, _sample(arquivo))

        with pytest.warns(UserWarning, match="2 de 3 linhas vieram sem o arquivo"):
            df = scraper.raspar(url_inteiro_teor=[PDF, DIARIO, INEXISTENTE])

        assert list(df.columns) == OutputCamaraProposicoesInteiroTeor.colunas()
        assert df["url_inteiro_teor"].tolist() == [PDF, DIARIO, INEXISTENTE]
        assert df["situacao"].tolist() == ["arquivo", "diario", "nao_encontrado"]
        assert df.loc[0, "formato"] == "pdf" and df.loc[0, "conteudo"] == _sample("1867127.pdf")
        assert df["conteudo"].isna().tolist() == [False, True, True]
        assert df.loc[1, "url_diario"] == URL_DIARIO
        assert df["id_proposicao"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_id_acha_o_endereco_na_api(self, scraper, mocker):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/2239462", "camara_proposicoes_detalhes/proposicao_01")
        _registrar(PDF, _sample("1867127.pdf"))

        df = scraper.raspar(id_proposicao=2239462)

        assert df[["id_proposicao", "url_inteiro_teor", "situacao"]].values.tolist() == [[2239462, PDF, "arquivo"]]
        assert responses.calls[0].request.headers["Accept"] == "application/json"

    @SEM_ARQUIVO
    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_endereco_nao_pede_arquivo(self, scraper):
        """O que a API responde para o PL 2456/1991."""
        detalhes = json.loads(amostra_api("camara_proposicoes_detalhes/proposicao_01.json"))
        detalhes["dados"]["urlInteiroTeor"] = None
        responses.add(responses.GET, f"{API}/203657", json=detalhes)

        df = scraper.raspar(id_proposicao=203657)

        assert df["situacao"].tolist() == ["sem_endereco"] and df["id_proposicao"].tolist() == [203657]
        assert df[["url_inteiro_teor", "conteudo", "url_diario"]].isna().all(axis=None)

    @responses.activate
    def test_lista_vazia(self, scraper):
        df = scraper.raspar(url_inteiro_teor=[])
        assert df.empty and list(df.columns) == OutputCamaraProposicoesInteiroTeor.colunas()

    @responses.activate
    @pytest.mark.parametrize("corpo, formato", [
        (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "doc"), (b"{\\rtf1", "rtf"),
        (b"PK\x03\x04...word/document.xml", "docx"), (b"PK\x03\x04.word/document2.xml", "docx"),
        (b"PK\x03\x04mimetype", "zip"), (b"\r\n%PDF-1.4", "pdf"),
    ])
    def test_formato_sai_do_comeco_do_arquivo(self, scraper, corpo, formato):
        _registrar(PDF, corpo)
        assert scraper.raspar(url_inteiro_teor=PDF).loc[0, "formato"] == formato


class TestPasta:
    @SEM_ARQUIVO
    @responses.activate
    def test_o_que_esta_na_pasta_nao_e_pedido_de_novo(self, mocker, tmp_path):
        mocker.patch("time.sleep")
        pasta = tmp_path / "textos"
        urls = [PDF, DIARIO, INEXISTENTE]
        for url, arquivo in zip(urls, ("1867127.pdf", "61528.html", "999999999.html")):
            _registrar(url, _sample(arquivo))

        antes = raspe.scraper("camara", pasta=pasta, debug=False).proposicoes_inteiro_teor(url_inteiro_teor=urls)
        assert len(responses.calls) == 3
        depois = raspe.scraper("camara", pasta=str(pasta), debug=False).proposicoes_inteiro_teor(url_inteiro_teor=urls)

        # Só o que o site não achou volta a ser pedido: ele pode aparecer depois.
        assert [chamada.request.url for chamada in responses.calls][3:] == [INEXISTENTE]
        assert depois.equals(antes)
        assert sorted(arquivo.name for arquivo in pasta.iterdir()) == ["1867127.pdf", "61528.html"]

    @responses.activate
    def test_retomada_por_id_nao_faz_pedido(self, mocker, tmp_path):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/2239462", "camara_proposicoes_detalhes/proposicao_01")
        _registrar(PDF, _sample("1867127.pdf"))

        dfs = [
            ScraperCamaraProposicoesInteiroTeor(pasta=tmp_path, debug=False).raspar(id_proposicao=2239462)
            for _ in range(2)
        ]

        assert len(responses.calls) == 2 and dfs[0].equals(dfs[1])

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize("nome, corpo", [("1867127.pdf.99.parcial", b"%PDF-"), ("1867127.pdf", b"")])
    def test_arquivo_parcial_ou_ilegivel_e_pedido_de_novo(self, tmp_path, nome, corpo):
        (tmp_path / nome).write_bytes(corpo)
        _registrar(PDF, _sample("1867127.pdf"))

        df = ScraperCamaraProposicoesInteiroTeor(pasta=tmp_path, debug=False).raspar(url_inteiro_teor=PDF)

        assert df.loc[0, "conteudo"] == _sample("1867127.pdf")

    @responses.activate(assert_all_requests_are_fired=True, registry=OrderedRegistry)
    def test_download_cortado_e_pedido_de_novo(self, mocker, tmp_path):
        mocker.patch("time.sleep")
        inteiro = _sample("1867127.pdf")
        responses.add(responses.GET, PDF, body=inteiro[:300], headers={"Content-Length": str(len(inteiro))})
        _registrar(PDF, inteiro)

        df = ScraperCamaraProposicoesInteiroTeor(pasta=tmp_path, debug=False).raspar(url_inteiro_teor=PDF)

        assert df.loc[0, "conteudo"] == inteiro == (tmp_path / "1867127.pdf").read_bytes()

    def test_til_e_a_pasta_do_usuario(self, monkeypatch, tmp_path):
        monkeypatch.setenv("HOME", str(tmp_path))
        assert ScraperCamaraProposicoesInteiroTeor(pasta="~/textos").pasta == tmp_path / "textos"


class TestErros:
    @responses.activate
    def test_pagina_desconhecida_levanta(self, scraper, tmp_path):
        scraper.pasta = tmp_path
        _registrar(PDF, b"<html><body>Em manuten\xc3\xa7\xc3\xa3o</body></html>")
        with pytest.raises(APIError, match="não é um arquivo conhecido"):
            scraper.raspar(url_inteiro_teor=PDF)
        assert not list(tmp_path.iterdir())

    @responses.activate
    def test_proposicao_inexistente_levanta(self, scraper):
        registrar_404_camara(f"{API}/1")
        with pytest.raises(APIError, match="HTTP 404"):
            scraper.raspar(id_proposicao=1)

    @responses.activate
    @pytest.mark.parametrize("dados, mensagem", [
        ({}, "sem 'urlInteiroTeor'"),
        ({"urlInteiroTeor": "https://www.camara.leg.br/outra"}, "endereço de inteiro teor desconhecido"),
    ])
    def test_detalhe_fora_do_formato_levanta(self, scraper, dados, mensagem):
        responses.add(responses.GET, f"{API}/2239462", json={"dados": dados})
        with pytest.raises(APIError, match=mensagem):
            scraper.raspar(id_proposicao=2239462)

    @pytest.mark.parametrize("parametros", [
        {}, {"id_proposicao": 1, "url_inteiro_teor": PDF}, {"url_inteiro_teor": "https://exemplo.com/?codteor=1"},
    ])
    def test_parametros_invalidos_recusam(self, scraper, parametros):
        with pytest.raises(ValidationError):
            scraper.raspar(**parametros)
