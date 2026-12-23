"""Contratos offline de ``raspe.senado_orientacoes()``.

Samples reais, de ``tests/fixtures/capture/senado_votacoes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoOrientacoes
from raspe.scrapers.senado_votacoes import ScraperSenadoOrientacoes
from tests._helpers import load_sample_bytes

API = "https://legis.senado.leg.br/dadosabertos/plenario/votacao/orientacaoBancada"
COLUNAS = OutputSenadoOrientacoes.colunas()


def _registrar(inicio: str, fim: str, amostra: str) -> None:
    responses.add(
        responses.GET, f"{API}/{inicio}/{fim}",
        body=load_sample_bytes("senado_votacoes", f"senado_orientacoes/{amostra}.json"),
        content_type="application/json",
    )


@pytest.fixture
def scraper():
    return ScraperSenadoOrientacoes(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_data_final_exclusiva_vai_um_dia_depois(self, scraper):
        """A API trata a data final como exclusiva: de 17 a 19/12/2024, a consulta vai até 20/12 (4 + 3 + 7)."""
        _registrar("20241217", "20241220", "typical")

        df = scraper.raspar(data_inicio="2024-12-17", data_fim="2024-12-19")

        assert list(df.columns) == COLUNAS
        assert df["data_inicio_votacao"].str[:10].value_counts().sort_index().tolist() == [4, 3, 7]
        assert df["codigo_votacao_sve"].is_unique

    @responses.activate(assert_all_requests_are_fired=True)
    def test_dias_sem_sessao_no_meio(self, scraper):
        """De 10 a 12/12/2024 (até 13/12): 20 votações, dos dias 10 e 12."""
        _registrar("20241210", "20241213", "single_page")

        df = scraper.raspar(data_inicio="2024-12-10", data_fim="2024-12-12")

        assert len(df) == 20
        assert sorted(set(df["data_inicio_votacao"].str[:10])) == ["2024-12-10", "2024-12-12"]
        assert {"partido", "voto", "dataHora"} <= set(df["orientacoes_lideranca"].explode().dropna().iloc[0])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_corta_o_dia_seguinte(self, scraper):
        """De 10 a 11/12: a consulta vai até 12/12 (o sample traz o dia 12, que sai pela coluna)."""
        _registrar("20241210", "20241212", "single_page")

        df = scraper.raspar(data_inicio="2024-12-10", data_fim="2024-12-11")

        assert len(df) == 10
        assert (df["data_inicio_votacao"].str[:10] == "2024-12-10").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("20241211", "20241212", "no_results")

        df = scraper.raspar(data_inicio="2024-12-11", data_fim="2024-12-11")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestPeriodo:
    def test_sem_data_inicio_recusa(self, scraper):
        with pytest.raises(ValidationError, match=r"precisa de \['data_inicio'\]"):
            scraper.raspar(data_fim="2024-12-31")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_ate_hoje(self, scraper, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-12-12")
        _registrar("20241210", "20241213", "single_page")

        assert len(scraper.raspar(data_inicio="2024-12-10")) == 20
