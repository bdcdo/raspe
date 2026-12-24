"""Contratos offline de ``raspe.senado_discursos()``.

Samples reais, de ``tests/fixtures/capture/senado_discursos.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoDiscursos
from raspe.scrapers.senado_discursos import ScraperSenadoDiscursos
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/plenario/lista/discursos"
COLUNAS = OutputSenadoDiscursos.colunas()


def _registrar(inicio: str, fim: str, amostra: str, **params: str) -> None:
    registrar_api(f"{API}/{inicio}/{fim}", "senado_discursos", f"senado_discursos/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoDiscursos(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_um_pronunciamento_por_linha_com_a_sessao(self, scraper):
        """Os pronunciamentos de três sessões de 25/11/2024, a maioria de autores externos."""
        _registrar("20241125", "20241125", "typical")

        df = scraper.raspar(data_inicio="2024-11-25", data_fim="2024-11-25")

        assert list(df.columns) == COLUNAS
        assert len(df) == 30 and df["codigo_pronunciamento"].is_unique
        assert df["codigo_sessao"].nunique() == 3 and str(df["codigo_sessao"].dtype) == "Int64"
        assert (df["data_sessao"] == "2024-11-25").all()
        externos = df["tipo_autor"] == "Autor Externo"
        assert externos.sum() == 21
        # O autor externo vem sem código de parlamentar, partido e UF.
        assert df.loc[externos, "codigo_parlamentar"].isna().all() and df.loc[~externos, "partido"].notna().all()
        assert df["pais_autor"].dropna().tolist() == ["null"]
        assert df["apartes"].map(len).sum() == 2 and df["publicacoes"].map(len).min() == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_janelas_de_um_mes(self, scraper, mocker):
        """De 29/03 a 01/05/2019: duas janelas, com as datas no caminho."""
        dormir = mocker.patch("time.sleep")
        _registrar("20190329", "20190428", "deputado")
        _registrar("20190429", "20190501", "no_results")

        df = scraper.raspar(data_inicio="2019-03-29", data_fim="2019-05-01")

        assert list(df.columns) == COLUNAS
        assert len(df) == 15
        assert df.loc[df["tipo_autor"] == "Deputado(a)", "funcao_autor"].tolist() == ["DEPUTADO"]
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_sessao_do_congresso(self, scraper):
        _registrar("19960501", "19960531", "congresso", siglaCasa="CN")

        df = scraper.raspar(sigla_casa="CN", data_inicio="1996-05-01", data_fim="1996-05-31")

        assert list(df.columns) == COLUNAS
        assert df["sigla_casa"].tolist() == ["CN"] and df["casa"].tolist() == ["Congresso Nacional"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("20241201", "20241201", "no_results")

        df = scraper.raspar(data_inicio="2024-12-01", data_fim="2024-12-01")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_resumo_nem_indexacao(self, scraper):
        _registrar("20190313", "20190313", "sem_resumo", tipoSessao="DOR", numeroSessao="22")

        df = scraper.raspar(data_inicio="2019-03-13", data_fim="2019-03-13", tipo_sessao="DOR", numero_sessao=22)

        assert len(df) == 23
        assert df["resumo"].isna().sum() == 1 and df["indexacao"].isna().sum() == 1

    @pytest.mark.parametrize("datas", [{}, {"data_fim": "2024-11-30"}], ids=["sem_datas", "so_data_fim"])
    def test_sem_data_inicio_e_recusado(self, scraper, datas):
        with pytest.raises(ValidationError, match="precisa de 'data_inicio'"):
            scraper.raspar(sigla_casa="SF", **datas)

    def test_casa_fora_do_dominio_e_recusada(self, scraper):
        with pytest.raises(ValidationError, match="sigla_casa"):
            scraper.raspar(sigla_casa="CD", data_inicio="2024-11-01")
