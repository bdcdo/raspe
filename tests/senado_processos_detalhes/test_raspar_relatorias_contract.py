"""Contratos offline de ``raspe.senado_relatorias()``.

Samples reais, de ``tests/fixtures/capture/senado_processos_detalhes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoRelatorias
from raspe.scrapers.senado_processos_detalhes import ScraperSenadoRelatorias
from tests._helpers import registrar_api

URL = "https://legis.senado.leg.br/dadosabertos/processo/relatoria"
COLUNAS = OutputSenadoRelatorias.colunas()
PL_2253 = 8294609


def _registrar(amostra: str, **params: str) -> None:
    registrar_api(URL, "senado_processos_detalhes", f"senado_relatorias/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoRelatorias(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_processos(self, scraper, mocker):
        """Uma consulta por processo, com o histórico inteiro, inclusive o colegiado já extinto."""
        mocker.patch("time.sleep")
        _registrar("processo", idProcesso=str(PL_2253))
        _registrar("colegiado_extinto", idProcesso="8540831")

        df = scraper.raspar(id_processo=[PL_2253, 8540831])

        assert list(df.columns) == COLUNAS
        assert df["id_processo"].tolist() == [PL_2253, PL_2253, 8540831]
        assert df["sigla_colegiado"].tolist() == ["CSP", "PLEN", "CPIBRASKEM"]
        assert df["data_fim_colegiado"].notna().tolist() == [False, False, True]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_em_curso_hoje(self, scraper):
        """Sem processo, matéria, senador nem data de referência, a API traz as relatorias em curso hoje."""
        _registrar("hoje", codigoColegiado="34", sigla="PEC")

        df = scraper.raspar(codigo_colegiado=34, sigla_tipo="PEC")

        assert list(df.columns) == COLUNAS
        assert len(df) == 9
        assert df["data_destituicao"].isna().all()
        assert set(df["sigla_colegiado"]) == {"CCJ"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("no_results", sigla="XYZ")

        df = scraper.raspar(sigla_tipo="XYZ")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_referencia_normalizada(self, scraper):
        """Vêm as relatorias em curso no dia, inclusive as que já terminaram depois dele."""
        _registrar("referencia", dataReferencia="2024-11-12", sigla="PEC")

        df = scraper.raspar(data_referencia="12/11/2024", sigla_tipo="PEC")

        assert len(df) == 24
        assert (df["data_designacao"].str[:10] <= "2024-11-12").all()
        assert (df["data_destituicao"].dropna().str[:10] >= "2024-11-12").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_senador(self, scraper):
        _registrar("senador", codigoParlamentar="5672", sigla="PEC")

        df = scraper.raspar(id_senador=5672, sigla_tipo="PEC")

        assert len(df) == 2
        assert (df["codigo_parlamentar"] == 5672).all()

    @pytest.mark.parametrize("params", [
        {"data_inicio": "2024-01-01", "data_fim": "2024-12-31"},
        {"numero": 45},
    ])
    def test_periodo_e_numero_nao_existem(self, scraper, params):
        """O período da API traz só as designadas e encerradas nele; o número devolve sempre vazio."""
        with pytest.raises(ValidationError):
            scraper.raspar(id_senador=5672, **params)

    def test_data_referencia_invalida(self, scraper):
        with pytest.raises(ValidationError, match="data_referencia"):
            scraper.raspar(data_referencia="2024-13-45")
