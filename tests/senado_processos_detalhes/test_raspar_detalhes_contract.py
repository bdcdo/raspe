"""Contratos offline de ``raspe.senado_processos_detalhes()``.

Samples reais, de ``tests/fixtures/capture/senado_processos_detalhes.py``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoProcessosDetalhes
from raspe.scrapers.senado_processos_detalhes import ScraperSenadoProcessosDetalhes
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/processo"
COLUNAS = OutputSenadoProcessosDetalhes.colunas()
INEXISTENTE = 99999999


def _registrar(processo: int) -> None:
    registrar_api(f"{API}/{processo}", "senado_processos_detalhes", f"senado_processos_detalhes/{processo}")


def _registrar_inexistente() -> None:
    """O 404 da API, como ela o manda (visto em 2026-12-23)."""
    responses.add(
        responses.GET, f"{API}/{INEXISTENTE}", status=404,
        json={"instance": f"/dadosabertos/processo/{INEXISTENTE}", "status": 404, "title": "Not Found"},
    )


@pytest.fixture
def scraper():
    return ScraperSenadoProcessosDetalhes(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_processos(self, scraper, mocker):
        """Uma consulta por processo; os objetos aninhados viram colunas com prefixo."""
        mocker.patch("time.sleep")
        _registrar(8294609)
        _registrar(8713398)

        df = scraper.raspar(id_processo=[8294609, 8713398])

        assert list(df.columns) == COLUNAS
        assert df["id_processo"].tolist() == [8294609, 8713398] and str(df["id_processo"].dtype) == "Int64"
        assert (df["id"] == df["id_processo"]).all()
        assert df["identificacao"].tolist() == ["PL 2253/2022", "MPV 1253/2024"]
        assert df["norma_gerada_descricao"].tolist()[0] == "Lei nº 14.843 de 11/04/2024"
        assert df["norma_gerada_descricao"].isna().tolist() == [False, True]
        assert df["data_inicio_calendario"].tolist()[1] == "2024-08-15"
        assert df["deliberacoes_mpv"].isna().tolist() == [True, False]
        assert df["autuacoes"].map(len).tolist() == [1, 1]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar(579583)

        df = scraper.raspar(id_processo=579583)

        assert list(df.columns) == COLUNAS
        assert len(df) == 1
        assert df["identificacao"].iloc[0] == "PLS 487/2015"
        assert df["norma_gerada_descricao"].iloc[0] == "Lei nº 15.074 de 26/12/2024"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_id_inexistente_e_erro(self, scraper):
        """A API responde 404 ao id que não existe: o raspador não o confunde com processo sem dados."""
        _registrar_inexistente()

        with pytest.raises(APIError):
            scraper.raspar(id_processo=INEXISTENTE)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_id_inexistente_na_lista_avisa_e_segue(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(8779887)
        _registrar_inexistente()

        with pytest.warns(UserWarning, match=str(INEXISTENTE)):
            df = scraper.raspar(id_processo=[8779887, INEXISTENTE])

        assert df["id_processo"].tolist() == [8779887]


class TestCamposRaros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_campos_que_faltam_em_parte_dos_processos(self, scraper, mocker):
        """Apensados, observação, documento sem indexação, deliberação sem destino: colunas nulas no resto."""
        mocker.patch("time.sleep")
        processos = [1392559, 1433284, 2518574, 3197143, 2627587, 2906866, 7919597, 4900674, 9160843]
        for processo in processos:
            _registrar(processo)

        df = scraper.raspar(id_processo=processos).set_index("id_processo")

        assert df["apensado_a"].notna().tolist() == [p == 1392559 for p in processos]
        assert df["processos_apensados"].notna()[1433284]
        assert df["observacao"].notna()[2518574]
        assert df["deliberacao_data"].notna()[3197143] and df["deliberacao_destino"].isna()[3197143]
        assert df["autoria_iniciativa"].isna()[2627587]
        assert df["documento_indexacao"].isna()[2906866]
        assert df["documento_data_publicacao"].notna()[7919597]
        assert df["data_documento_inicial"].notna()[4900674] and df["documento_data"].notna()[4900674]


class TestValidacao:
    def test_sem_id_processo_e_recusado(self, scraper):
        with pytest.raises(ValidationError):
            scraper.raspar()
