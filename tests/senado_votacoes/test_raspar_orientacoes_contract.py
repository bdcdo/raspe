"""Contratos offline de ``raspe.senado_orientacoes()``.

Samples reais, de ``tests/fixtures/capture/senado_votacoes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoOrientacoes
from raspe.scrapers.senado_votacoes import ScraperSenadoOrientacoes
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/plenario/votacao/orientacaoBancada"
COLUNAS = OutputSenadoOrientacoes.colunas()


def _registrar(*datas_e_amostra: str) -> None:
    """Registra a rota do período (início e fim) ou a de um dia (só a data), com a amostra por último."""
    *datas, amostra = datas_e_amostra
    registrar_api(f"{API}/{'/'.join(datas)}", f"senado_orientacoes/{amostra}")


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
        _registrar("20241211", "no_results")

        df = scraper.raspar(data_inicio="2024-12-11", data_fim="2024-12-11")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_um_dia_vai_a_rota_do_dia(self, scraper):
        """Com ``data_inicio`` igual a ``data_fim``, a consulta vai a ``/orientacaoBancada/{dataSessao}``."""
        _registrar("20241210", "dia")

        df = scraper.raspar(data_inicio="2024-12-10", data_fim="2024-12-10")

        assert list(df.columns) == COLUNAS
        assert df["codigo_votacao_sve"].tolist() == [10646, 10647]


class TestPeriodo:
    def test_sem_data_inicio_recusa(self, scraper):
        with pytest.raises(ValidationError, match=r"precisa de \['data_inicio'\]"):
            scraper.raspar(data_fim="2024-12-31")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_ate_hoje(self, scraper, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-12-12")
        _registrar("20241210", "20241213", "single_page")

        assert len(scraper.raspar(data_inicio="2024-12-10")) == 20
