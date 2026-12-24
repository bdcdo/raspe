"""Contratos offline de ``raspe.senado_discursos_texto()``.

Samples reais, de ``tests/fixtures/capture/senado_discursos.py``.
"""

import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError
from raspe.schemas import OutputSenadoDiscursosTexto
from raspe.scrapers.senado_discursos import ScraperSenadoDiscursosTexto
from tests._helpers import load_sample_bytes

API = "https://legis.senado.leg.br/dadosabertos/discurso/texto-integral"
COLUNAS = OutputSenadoDiscursosTexto.colunas()
SEM_TEXTO = 511915


def _registrar(codigo: int) -> None:
    responses.add(
        responses.GET, f"{API}/{codigo}",
        body=load_sample_bytes("senado_discursos", f"senado_discursos_texto/{codigo}.txt"),
        content_type="text/plain;charset=UTF-8",
        match=[matchers.query_param_matcher({}), matchers.header_matcher({"Accept": "text/plain"})],
    )


def _registrar_erro(codigo: int, status: int) -> None:
    """O erro da API, como ela o manda (visto em 2026-12-24: 511915 é da sessão do Congresso de 20/12/2024)."""
    responses.add(
        responses.GET, f"{API}/{codigo}", status=status, content_type="application/problem+json",
        json={"instance": f"/dadosabertos/discurso/texto-integral/{codigo}", "status": status, "title": "Erro"},
    )


@pytest.fixture
def scraper():
    return ScraperSenadoDiscursosTexto(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_pronunciamentos(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(510287)
        _registrar(452027)

        df = scraper.raspar(codigo_pronunciamento=[510287, 452027])

        assert list(df.columns) == COLUNAS
        assert df["codigo_pronunciamento"].tolist() == [510287, 452027]
        # O texto vem inteiro, com os espaços e as quebras de linha da API.
        esperado = load_sample_bytes("senado_discursos", "senado_discursos_texto/452027.txt").decode("utf-8")
        assert df["texto"].tolist()[1] == esperado
        assert df["texto"].tolist()[0].startswith("\xa0\xa0\xa0\xa0O SR. PRESIDENTE (Weverton.")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar(510287)

        df = scraper.raspar(codigo_pronunciamento=510287)

        assert list(df.columns) == COLUNAS
        assert len(df) == 1 and "Primeiro homenageado, Rafael Cervone." in df["texto"].iloc[0]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_404_da_linha_com_texto_nulo(self, scraper, mocker):
        """O pronunciamento sem texto puro responde 404: a linha fica, com ``texto`` nulo."""
        mocker.patch("time.sleep")
        _registrar_erro(SEM_TEXTO, 404)
        _registrar(510287)

        df = scraper.raspar(codigo_pronunciamento=[SEM_TEXTO, 510287])

        assert list(df.columns) == COLUNAS
        assert df["codigo_pronunciamento"].tolist() == [SEM_TEXTO, 510287]
        assert df["texto"].isna().tolist() == [True, False]


@responses.activate
def test_outro_erro_da_api_levanta(scraper):
    _registrar_erro(SEM_TEXTO, 400)
    with pytest.raises(APIError, match="HTTP 400"):
        scraper.raspar(codigo_pronunciamento=SEM_TEXTO)
