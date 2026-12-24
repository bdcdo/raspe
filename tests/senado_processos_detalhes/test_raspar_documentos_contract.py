"""Contratos offline de ``raspe.senado_documentos()``.

Samples reais, de ``tests/fixtures/capture/senado_processos_detalhes.py``.
"""

import pandas as pd
import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoDocumentos
from raspe.scrapers.senado_processos_detalhes import ScraperSenadoDocumentos
from tests._helpers import janelas_contiguas, registrar_api

URL = "https://legis.senado.leg.br/dadosabertos/processo/documento"
COLUNAS = OutputSenadoDocumentos.colunas()
PL_2253 = 8294609


def _registrar(amostra: str, **params: str) -> None:
    registrar_api(URL, "senado_processos_detalhes", f"senado_documentos/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoDocumentos(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_janelas_de_6_meses(self, scraper, mocker):
        """De 01/12/2023 a 30/06/2024, sem filtro que dispense o período: duas janelas."""
        dormir = mocker.patch("time.sleep")
        filtros = {"siglaColegiado": "CCJ", "siglaTipo": "PARECER"}
        _registrar("no_results", dataInicio="2023-12-01", dataFim="2024-05-31", **filtros)
        _registrar("colegiado", dataInicio="2024-06-01", dataFim="2024-06-30", **filtros)

        df = scraper.raspar(sigla_colegiado="CCJ", sigla_tipo="PARECER", data_inicio="2023-12-01",
                            data_fim="2024-06-30")

        assert list(df.columns) == COLUNAS
        assert len(df) == 13
        assert set(df["sigla_tipo"]) == {"PARECER"}
        assert df["data_recebimento"].between("2024-06-01", "2024-06-30").all()
        assert df["id_processo"].isna().all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_processo_sem_periodo(self, scraper):
        """Com ``id_processo``, a API não limita o período: uma consulta, e o processo vai na coluna."""
        _registrar("processo", idProcesso=str(PL_2253))

        df = scraper.raspar(id_processo=PL_2253)

        assert list(df.columns) == COLUNAS
        assert len(df) == 38
        assert (df["id_processo"] == PL_2253).all() and str(df["id_processo"].dtype) == "Int64"
        assert df["apresentado_nos_processos"].map(lambda processos: PL_2253 in [p["id"] for p in processos]).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("no_results", siglaTipo="XYZ", dataInicio="2024-11-01", dataFim="2024-11-30")

        df = scraper.raspar(sigla_tipo="XYZ", data_inicio="2024-11-01", data_fim="2024-11-30")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_autor_dispensa_janelas(self, scraper):
        _registrar("autor", codigoParlamentarAutor="5672", dataInicio="2024-11-01", dataFim="2024-11-30")

        df = scraper.raspar(id_autor=5672, data_inicio="2024-11-01", data_fim="2024-11-30")

        assert len(df) == 24
        assert df["autores"].map(lambda autores: any(a.get("codigoParlamentar") == 5672 for a in autores)).all()

    def test_janelas_cobrem_o_periodo_em_ate_6_meses(self, scraper):
        params = scraper._validar_parametros(sigla_tipo="PARECER", data_inicio="2020-01-15", data_fim="2024-03-10")
        janelas = janelas_contiguas(scraper._dividir_busca(**params), "2020-01-15", "2024-03-10")
        assert all(fim < inicio + pd.DateOffset(months=6) for inicio, fim in janelas)

    def test_sem_data_nem_filtro_que_dispense_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar(sigla_tipo="PARECER")
