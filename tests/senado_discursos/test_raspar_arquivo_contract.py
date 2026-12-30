"""Contratos offline de ``senado.discursos_arquivo()``.

Samples reais, de ``tests/fixtures/capture/senado_discursos.py``.
"""

import json

import pytest
import responses

from raspe.exceptions import APIError
from raspe.schemas import OutputSenadoDiscursosArquivo
from raspe.scrapers.senado_discursos import ScraperSenadoDiscursosArquivo
from tests._helpers import amostra_api, registrar_erro_senado

API = "https://legis.senado.leg.br/dadosabertos/discurso/texto-binario"
COLUNAS = OutputSenadoDiscursosArquivo.colunas()
SEM_TEXTO = 511915


def _registrar(codigo: int, extensao: str) -> bytes:
    corpo = amostra_api(f"senado_discursos_arquivo/{codigo}.{extensao}")
    responses.add(responses.GET, f"{API}/{codigo}", body=corpo, content_type="application/msword")
    return corpo


@pytest.fixture
def scraper():
    return ScraperSenadoDiscursosArquivo(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_docx_e_rtf(self, scraper, mocker):
        """Os bytes saem como vieram, e o formato é o do conteúdo, não o do nome que a API dá."""
        mocker.patch("time.sleep")
        esperados = [_registrar(510287, "docx"), _registrar(188633, "rtf")]

        df = scraper.raspar(codigo_pronunciamento=[510287, 188633])

        assert list(df.columns) == COLUNAS
        assert df["codigo_pronunciamento"].tolist() == [510287, 188633]
        assert df["formato"].tolist() == ["docx", "rtf"]
        assert df["conteudo"].tolist() == esperados

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(
        ("corpo", "formato"), [(b"outra coisa", None), (b"PK\x03\x04mimetype", "zip"), (b"\xd0\xcf\x11\xe0", "doc")]
    )
    def test_single_page_formato_fora_do_comum(self, scraper, corpo, formato):
        """O ZIP que não é DOCX não sai como ``docx``."""
        responses.add(responses.GET, f"{API}/1", body=corpo, content_type="application/msword")

        df = scraper.raspar(codigo_pronunciamento=1)

        assert df["formato"].dropna().tolist() == ([formato] if formato else [])
        assert df["conteudo"].tolist() == [corpo]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_404_da_linha_com_conteudo_nulo(self, scraper, mocker):
        mocker.patch("time.sleep")
        amostra = json.loads(amostra_api("senado_discursos_arquivo/sem_texto.json"))
        registrar_erro_senado(f"{API}/{SEM_TEXTO}", detail=amostra["detail"])
        _registrar(510287, "docx")

        df = scraper.raspar(codigo_pronunciamento=[SEM_TEXTO, 510287])

        assert list(df.columns) == COLUNAS
        assert df["codigo_pronunciamento"].tolist() == [SEM_TEXTO, 510287]
        assert df["conteudo"].isna().tolist() == df["formato"].isna().tolist() == [True, False]


class TestErros:
    @pytest.mark.parametrize(
        ("status", "detalhe"), [(400, "Type mismatch."), (404, "No static resource dadosabertos/discurso/x.")]
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_recusa_da_api_levanta(self, scraper, status, detalhe):
        registrar_erro_senado(f"{API}/510287", status, detail=detalhe)

        with pytest.raises(APIError, match=detalhe.split(".", maxsplit=1)[0]):
            scraper.raspar(codigo_pronunciamento=510287)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_404_de_outro_caminho_levanta(self, scraper):
        """O 404 só é falta do arquivo quando a API o dá ao caminho pedido."""
        registrar_erro_senado(f"{API}/510287", detail="O recurso não existe", instance="/manutencao")

        with pytest.raises(APIError, match="recusou a consulta"):
            scraper.raspar(codigo_pronunciamento=510287)

    @pytest.mark.parametrize(("corpo", "tipo"), [(b"<html>", "text/html"), (b"", "application/msword")])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_resposta_que_nao_e_arquivo_levanta(self, scraper, corpo, tipo):
        responses.add(responses.GET, f"{API}/510287", body=corpo, content_type=tipo)

        with pytest.raises(APIError, match="não é um arquivo de texto"):
            scraper.raspar(codigo_pronunciamento=510287)
