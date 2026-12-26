"""Contratos offline de ``raspe.senado_reunioes()``.

Samples reais, de ``tests/fixtures/capture/senado_reunioes.py``.
"""

import pandas as pd
import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoReunioes
from raspe.scrapers.senado_reunioes import ScraperSenadoReunioes
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/comissao"
COLUNAS = OutputSenadoReunioes.colunas()
# presidente_liderancas fica de fora: é nula na reunião sem presidente.
LISTAS = ["colegiados", "data_reuniao", "partes", "videos", "colegiado_criador_materias_originadoras"]


def _registros(df: pd.DataFrame) -> list[dict]:
    """As linhas sem ``id_reuniao``, com nulo como ``None`` (a coluna de texto toda nula sai ``nan``)."""
    df = df.drop(columns="id_reuniao")
    return df.astype(object).where(df.notna(), None).to_dict("records")


def _registrar(caminho: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", f"senado_reunioes/{amostra}")


@pytest.fixture
def scraper():
    return ScraperSenadoReunioes(debug=False)


class TestPorPeriodo:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_janelas_de_um_mes(self, scraper, mocker):
        """De 20/12/2023 a 05/02/2024: duas janelas, com as datas no caminho."""
        dormir = mocker.patch("time.sleep")
        _registrar("agenda/20231220/20240119", "janela_01")
        _registrar("agenda/20240120/20240205", "janela_02")

        df = scraper.raspar(data_inicio="2023-12-20", data_fim="2024-02-05")

        assert list(df.columns) == COLUNAS
        assert df["codigo"].tolist() == [12258, 12259, 12234, 12260] and str(df["codigo"].dtype) == "Int64"
        assert df["situacao"].tolist() == ["Realizada", "Não Realizada", "Não Realizada", "Realizada"]
        assert df["descricao_de_nao_realizacao"].tolist()[1:3] == ["Cancelada", "Cancelada"]
        assert df["id_reuniao"].isna().all()
        # As coleções saem sempre como lista: o objeto único vira lista de um, a ausente, lista vazia.
        for coluna in LISTAS:
            assert df[coluna].map(lambda valor: isinstance(valor, list)).all(), coluna
        assert df["videos"].map(len).tolist() == [1, 0, 0, 0]
        # Sem presidente, as lideranças dele ficam nulas, e não vazias.
        assert df["presidente_codigo"].isna().tolist() == [False, True, True, True]
        assert df["presidente_liderancas"].isna().tolist() == [False, True, True, True]
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_um_dia(self, scraper):
        """A consulta de um dia só vai à agenda do dia."""
        _registrar("agenda/20241128", "single_page")

        df = scraper.raspar(data_inicio="2024-11-28", data_fim="2024-11-28")

        assert list(df.columns) == COLUNAS
        assert df["codigo"].tolist() == [13159, 13185, 13152, 13127]
        assert df["data_inicio"].str[:10].eq("2024-11-28").all()
        assert df["colegiado_criador_sigla"].tolist() == ["CTI200CONFEQ", "CTIA", "CAS", "CDH"]
        assert df["presidente_liderancas"].map(len).tolist() == [3, 0, 3, 1]
        assert df["data_reuniao"].map(len).tolist() == [3, 3, 3, 3]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_mes_inteiro(self, scraper):
        """A janela do dia 1 ao último dia de um mês vai à agenda do mês (AAAAMM)."""
        _registrar("agenda/mes/202004", "mes_inteiro")

        df = scraper.raspar(data_inicio="2020-04-01", data_fim="2020-04-30")

        assert list(df.columns) == COLUNAS
        assert df["codigo"].tolist() == [9770, 9769, 9768, 9618]
        assert df["data_inicio"].str[:7].eq("2020-04").all()

    @pytest.mark.parametrize(("caminho", "amostra", "inicio", "fim"), [
        ("mes/202401", "no_results", "2024-01-01", "2024-01-31"),
        ("20240107", "dia_sem_reuniao", "2024-01-07", "2024-01-07"),
    ])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_recesso(self, scraper, caminho, amostra, inicio, fim):
        _registrar(f"agenda/{caminho}", amostra)

        df = scraper.raspar(data_inicio=inicio, data_fim=fim)

        assert df.empty
        assert list(df.columns) == COLUNAS

    @pytest.mark.parametrize(("caminho", "fim"), [
        ("20240101", "2024-01-01"), ("20240101/20240130", "2024-01-30"), ("mes/202401", "2024-01-31"),
    ])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_agenda_com_corpo_vazio_e_erro(self, scraper, caminho, fim):
        """Na agenda, o corpo vazio não é busca vazia: a janela sumiria sem aviso."""
        responses.add(responses.GET, f"{API}/agenda/{caminho}", body=b"")

        with pytest.raises(APIError, match="não é JSON"):
            scraper.raspar(data_inicio="2024-01-01", data_fim=fim)

    def test_sem_periodo_nem_codigo_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar()


class TestPorCodigo:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_suspensa_e_continuacao(self, scraper, mocker):
        mocker.patch("time.sleep")
        for codigo in (8508, 8524):
            _registrar(f"reuniao/{codigo}", str(codigo))

        df = scraper.raspar(id_reuniao=[8508, 8524])

        assert list(df.columns) == COLUNAS
        assert df["id_reuniao"].tolist() == df["codigo"].tolist() == [8508, 8524]
        suspensa, continuacao = df.iloc[0], df.iloc[1]
        assert suspensa["situacao"] == "Suspensa" and suspensa["status"] == "Continua em 14/05/2019 às 15h"
        assert suspensa["reuniao_de_continuacao_codigo"] == 8524
        assert continuacao["codigo_reuniao_anterior_suspensa"] == 8508

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_igual_a_agenda(self, scraper):
        """O registro do detalhe é o da agenda do dia, campo a campo."""
        _registrar("reuniao/13159", "13159")
        _registrar("agenda/20241128", "single_page")

        detalhe = scraper.raspar(id_reuniao=13159)
        agenda = scraper.raspar(data_inicio="2024-11-28", data_fim="2024-11-28")

        assert list(detalhe.columns) == COLUNAS
        assert _registros(detalhe) == _registros(agenda[agenda["codigo"] == 13159])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_conjunta_com_dois_colegiados(self, scraper):
        _registrar("reuniao/4100", "4100")

        df = scraper.raspar(id_reuniao=4100)

        assert df["tipo_sigla"].tolist() == ["CNJ"] and df["num_reuniao_conjunta"].tolist() == [16]
        assert len(df["colegiados"].iloc[0]) == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_codigo_inexistente(self, scraper):
        """O código inexistente vem com 200 e corpo vazio."""
        _registrar("reuniao/99999999", "nao_existe")

        df = scraper.raspar(id_reuniao=99999999)

        assert df.empty
        assert list(df.columns) == COLUNAS

    def test_codigo_com_periodo_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar(id_reuniao=8508, data_inicio="2024-01-01")
