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


def _registrar_sem_texto() -> None:
    """O 404 real do pronunciamento sem texto puro (511915, da sessão do Congresso de 20/12/2024)."""
    responses.add(
        responses.GET, f"{API}/{SEM_TEXTO}", status=404, content_type="application/problem+json",
        body=load_sample_bytes("senado_discursos", "senado_discursos_texto/sem_texto.json"),
    )


def _registrar_erro(status: int, **corpo: str) -> None:
    """Outro erro da API, no formato dela."""
    responses.add(
        responses.GET, f"{API}/{SEM_TEXTO}", status=status, content_type="application/problem+json",
        json={"instance": f"/dadosabertos/discurso/texto-integral/{SEM_TEXTO}", "status": status, **corpo},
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
        _registrar_sem_texto()
        _registrar(510287)

        df = scraper.raspar(codigo_pronunciamento=[SEM_TEXTO, 510287])

        assert list(df.columns) == COLUNAS
        assert df["codigo_pronunciamento"].tolist() == [SEM_TEXTO, 510287]
        assert df["texto"].isna().tolist() == [True, False]


class TestErros:
    @pytest.mark.parametrize(
        ("status", "corpo"),
        [(400, {"detail": "Type mismatch."}), (404, {"detail": "No static resource dadosabertos/discurso/x."})],
        ids=["400", "404_de_rota_inexistente"],
    )
    @responses.activate
    def test_outro_erro_da_api_levanta(self, scraper, status, corpo):
        """Só o 404 sem ``detail`` é o pronunciamento sem texto; o de rota inexistente traz a explicação."""
        _registrar_erro(status, **corpo)
        with pytest.raises(APIError, match=f"HTTP {status}"):
            scraper.raspar(codigo_pronunciamento=SEM_TEXTO)

    @responses.activate
    def test_resposta_200_que_nao_e_texto_puro_levanta(self, scraper):
        """Página de manutenção com status 200 não vira o texto do pronunciamento."""
        responses.add(responses.GET, f"{API}/{SEM_TEXTO}", body="<html>Em manutenção</html>", content_type="text/html")
        with pytest.raises(APIError, match="não é texto puro"):
            scraper.raspar(codigo_pronunciamento=SEM_TEXTO)
