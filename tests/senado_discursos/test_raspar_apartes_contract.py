"""Contratos offline de ``raspe.senado_senadores_apartes()``.

Samples reais, de ``tests/fixtures/capture/senado_discursos.py``.
"""

import pytest
import responses

from raspe.schemas import OutputSenadoSenadoresApartes
from raspe.scrapers.senado_discursos import ScraperSenadoSenadoresApartes
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/senador"
COLUNAS = OutputSenadoSenadoresApartes.colunas()
PAIM, ALAN_RICK = 825, 5672


def _registrar(senador: int, amostra: str, **params: str) -> None:
    registrar_api(f"{API}/{senador}/apartes", "senado_discursos", f"senado_senadores_apartes/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoSenadoresApartes(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_senadores_sem_datas(self, scraper, mocker):
        """Sem datas vem a carreira inteira, sem janelas; uma consulta por senador."""
        mocker.patch("time.sleep")
        _registrar(ALAN_RICK, "carreira")
        _registrar(PAIM, "typical")

        df = scraper.raspar(id_senador=[ALAN_RICK, PAIM])

        assert list(df.columns) == COLUNAS
        assert df["id_senador"].value_counts().to_dict() == {PAIM: 11, ALAN_RICK: 7}
        # O partido e a UF na data são os do orador aparteado.
        assert (df["sigla_partido_parlamentar_na_data"] == df["orador_sigla_partido_parlamentar_na_data"]).all()
        assert (df["orador_codigo_parlamentar"] != df["id_senador"]).all()
        assert str(df["orador_codigo_parlamentar"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_periodo(self, scraper):
        _registrar(PAIM, "typical", dataInicio="20240101", dataFim="20241231")

        df = scraper.raspar(id_senador=PAIM, data_inicio="2024-01-01", data_fim="2024-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 11 and df["data_pronunciamento"].between("2024-01-01", "2024-12-31").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar(PAIM, "no_results", dataInicio="19900101", dataFim="19901231")

        df = scraper.raspar(id_senador=PAIM, data_inicio="1990-01-01", data_fim="1990-12-31")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_aparte_sem_orador(self, scraper):
        _registrar(PAIM, "sem_orador", dataInicio="20191101", dataFim="20191130", casa="SF")

        df = scraper.raspar(id_senador=PAIM, data_inicio="2019-11-01", data_fim="2019-11-30", casa="SF")

        assert len(df) == 14
        sem = df["orador_codigo_parlamentar"].isna()
        assert sem.sum() == 2 and df.loc[sem, "sigla_partido_parlamentar_na_data"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_so_data_inicio_nao_preenche_o_fim(self, scraper):
        """A API leva ``dataInicio`` sozinha até hoje: a data final não vai na query."""
        _registrar(PAIM, "typical", dataInicio="20240101")

        assert len(scraper.raspar(id_senador=PAIM, data_inicio="2024-01-01")) == 11
