"""Contratos offline de ``raspe.senado_emendas()``.

Samples reais, de ``tests/fixtures/capture/senado_processos_detalhes.py``.
"""

import pandas as pd
import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoEmendas
from raspe.scrapers.senado_processos_detalhes import ScraperSenadoEmendas
from tests._helpers import janelas_contiguas, registrar_api

URL = "https://legis.senado.leg.br/dadosabertos/processo/emenda"
COLUNAS = OutputSenadoEmendas.colunas()
PL_2253 = 8294609


def _registrar(amostra: str, **params: str) -> None:
    registrar_api(URL, "senado_processos_detalhes", f"senado_emendas/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoEmendas(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_janelas_de_12_meses(self, scraper, mocker):
        """De 19/12/2023 a 20/12/2024: duas janelas, a segunda com 19 e 20/12/2024."""
        dormir = mocker.patch("time.sleep")
        _registrar("no_results", dataInicio="2023-12-19", dataFim="2024-12-18")
        _registrar("single_page", dataInicio="2024-12-19", dataFim="2024-12-20")

        df = scraper.raspar(data_inicio="2023-12-19", data_fim="2024-12-20")

        assert list(df.columns) == COLUNAS
        assert len(df) == 44
        assert set(df["data_apresentacao"]) == {"2024-12-19", "2024-12-20"}
        assert str(df["id_processo"].dtype) == "Int64" and df["id_processo"].notna().all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_processo_sem_periodo(self, scraper):
        _registrar("processo", idProcesso=str(PL_2253))

        df = scraper.raspar(id_processo=PL_2253)

        assert list(df.columns) == COLUNAS
        assert len(df) == 9
        assert (df["id_processo"] == PL_2253).all()
        assert df["identificacao"].iloc[0] == "EMENDA 1 - PL 2253/2022"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("no_results", dataInicio="2025-01-01", dataFim="2025-01-01")

        df = scraper.raspar(data_inicio="2025-01-01", data_fim="2025-01-01")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_processos_com_subemendas(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("processo", idProcesso=str(PL_2253))
        _registrar("subemendas", idProcesso="8565454")

        df = scraper.raspar(id_processo=[PL_2253, 8565454])

        assert df["id_processo"].value_counts().to_dict() == {PL_2253: 9, 8565454: 4}
        assert df["subemendas"].notna().sum() == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_autor_dispensa_janelas(self, scraper):
        _registrar("autor", codigoParlamentarAutor="5672", dataInicio="2024-11-01", dataFim="2024-11-30")

        df = scraper.raspar(id_autor=5672, data_inicio="2024-11-01", data_fim="2024-11-30")

        assert len(df) == 12

    def test_janelas_cobrem_o_periodo_em_ate_12_meses(self, scraper):
        params = scraper._validar_parametros(data_inicio="2019-03-01", data_fim="2024-02-29")
        janelas = janelas_contiguas(scraper._dividir_busca(**params), "2019-03-01", "2024-02-29")
        assert all(fim < inicio + pd.DateOffset(months=12) for inicio, fim in janelas)

    def test_sem_data_nem_filtro_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar()
