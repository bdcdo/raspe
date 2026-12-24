"""Contratos offline de ``raspe.senado_senadores_discursos()``.

Samples reais, de ``tests/fixtures/capture/senado_discursos.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoSenadoresDiscursos
from raspe.scrapers.senado_discursos import ScraperSenadoSenadoresDiscursos
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/senador"
COLUNAS = OutputSenadoSenadoresDiscursos.colunas()
PAIM, ALAN_RICK = 825, 5672


def _registrar(senador: int, amostra: str, **params: str) -> None:
    registrar_api(
        f"{API}/{senador}/discursos", "senado_discursos", f"senado_senadores_discursos/{amostra}", **params
    )


@pytest.fixture
def scraper():
    return ScraperSenadoSenadoresDiscursos(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_janelas_de_12_meses(self, scraper, mocker):
        """De 01/11/2022 a 31/12/2023: duas janelas, porque a API corta o período maior que um ano."""
        dormir = mocker.patch("time.sleep")
        _registrar(PAIM, "no_results", dataInicio="20221101", dataFim="20231031")
        _registrar(PAIM, "typical", dataInicio="20231101", dataFim="20231231")

        df = scraper.raspar(id_senador=PAIM, data_inicio="2022-11-01", data_fim="2023-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 21 and (df["id_senador"] == PAIM).all()
        assert df["data_pronunciamento"].between("2023-11-01", "2023-12-31").all()
        assert (df["sigla_partido_parlamentar_na_data"] == "PT").all()
        # A sessão sobe sem prefixo; o aparteante único, que o XML manda como objeto, vira lista de um.
        assert str(df["codigo_sessao"].dtype) == "Int64" and df["codigo_sessao"].notna().all()
        assert df["aparteantes"].map(len).tolist().count(1) == 2
        assert {"CodigoParlamentar": "5976", "NomeAparteante": "Eduardo Girão"} in df["aparteantes"].sum()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_aparteantes_em_lista(self, scraper):
        _registrar(ALAN_RICK, "aparteantes_lista", dataInicio="20240101", dataFim="20241231")

        df = scraper.raspar(id_senador=ALAN_RICK, data_inicio="2024-01-01", data_fim="2024-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 19 and df["aparteantes"].map(len).max() == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar(PAIM, "no_results", dataInicio="19900101", dataFim="19901231")

        df = scraper.raspar(id_senador=PAIM, data_inicio="1990-01-01", data_fim="1990-12-31")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_pronunciamento_sem_sessao_plenaria(self, scraper):
        _registrar(70, "sem_sessao", dataInicio="19990101", dataFim="19991231", casa="SF")

        df = scraper.raspar(id_senador=70, data_inicio="1999-01-01", data_fim="1999-12-31", casa="SF")

        assert len(df) == 6
        assert df["codigo_sessao"].isna().all() and df["data_sessao"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_ate_hoje(self, scraper, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-12-31")
        _registrar(ALAN_RICK, "aparteantes_lista", dataInicio="20240101", dataFim="20241231", tipoSessao="DOR")

        assert len(scraper.raspar(id_senador=ALAN_RICK, data_inicio="2024-01-01", tipo_sessao="DOR")) == 19

    def test_sem_data_inicio_e_recusado(self, scraper):
        """Sem datas a API não devolve nada; só com ``dataFim``, o último mês."""
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar(id_senador=PAIM, data_fim="2023-12-31")

    def test_casa_fora_do_dominio_e_recusada(self, scraper):
        with pytest.raises(ValidationError, match="casa"):
            scraper.raspar(id_senador=PAIM, casa="XX", data_inicio="2023-01-01")
