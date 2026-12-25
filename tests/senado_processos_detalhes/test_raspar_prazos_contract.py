"""Contratos offline de ``raspe.senado_prazos()``.

Samples reais, de ``tests/fixtures/capture/senado_processos_detalhes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoPrazos
from raspe.scrapers.senado_processos_detalhes import ScraperSenadoPrazos
from tests._helpers import registrar_api

URL = "https://legis.senado.leg.br/dadosabertos/processo/prazo"
COLUNAS = OutputSenadoPrazos.colunas()


def _registrar(amostra: str, **params: str) -> None:
    registrar_api(URL, "senado_processos_detalhes", f"senado_prazos/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoPrazos(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_janelas_de_12_meses(self, scraper, mocker):
        """De 23/12/2023 a 31/12/2024: duas janelas; o período filtra pelo início do prazo."""
        dormir = mocker.patch("time.sleep")
        _registrar("no_results", dataInicio="2023-12-23", dataFim="2024-12-22")
        _registrar("single_page", dataInicio="2024-12-23", dataFim="2024-12-31")

        df = scraper.raspar(data_inicio="2023-12-23", data_fim="2024-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 48
        # O mesmo prazo (o de sanção, por exemplo) vale para vários processos: uma linha por processo.
        assert df["id"].nunique() == 38 and not df.duplicated(["id", "id_processo"]).any()
        assert df["inicio_prazo"].between("2024-12-23", "2024-12-31").all()
        assert (df["fim_prazo"] > "2024-12-31").any()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_processo_sem_periodo(self, scraper):
        _registrar("processo", idProcesso="7765027")

        df = scraper.raspar(id_processo=7765027)

        assert list(df.columns) == COLUNAS
        assert df["inicio_prazo"].tolist() == ["2019-06-21", "2024-11-27", "2024-12-02"]
        assert (df["id_processo"] == 7765027).all() and str(df["codigo_colegiado"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("no_results", dataInicio="2025-01-01", dataFim="2025-01-01")

        df = scraper.raspar(data_inicio="2025-01-01", data_fim="2025-01-01")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_referencia_dispensa_o_periodo(self, scraper):
        """Os prazos vigentes no dia."""
        _registrar("referencia", dataReferencia="2010-03-15")

        df = scraper.raspar(data_referencia="2010-03-15")

        assert len(df) == 22
        assert (df["inicio_prazo"] <= "2010-03-15").all() and (df["fim_prazo"] >= "2010-03-15").all()

    def test_sem_data_nem_filtro_que_dispense_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar(sigla_tipo="MPV")

    @pytest.mark.parametrize("datas", [{"data_inicio": "2010-03-12"}, {"data_fim": "2010-03-12"}])
    def test_data_referencia_com_periodo_e_recusada(self, scraper, datas):
        with pytest.raises(ValidationError, match="data_referencia"):
            scraper.raspar(data_referencia="2010-03-15", **datas)

    def test_data_referencia_em_branco_e_recusada_como_filtro_vazio(self, scraper):
        """O dia em branco não passa por combinação com o período: é filtro vazio, que a base recusa."""
        with pytest.raises(ValidationError, match="'data_referencia' não pode ser vazio"):
            scraper.raspar(data_referencia=" ", data_inicio="2010-03-12")
