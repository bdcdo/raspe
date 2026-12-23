"""Contratos offline de ``raspe.senado_votacoes()``.

Samples reais, de ``tests/fixtures/capture/senado_votacoes.py``.
"""

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoVotacoes
from raspe.scrapers.senado_votacoes import ScraperSenadoVotacoes
from tests._helpers import load_sample_bytes

URL = "https://legis.senado.leg.br/dadosabertos/votacao"
COLUNAS = OutputSenadoVotacoes.colunas()


def _registrar(amostra: str, **params: str) -> None:
    """Registra a resposta de ``/votacao`` à query exata ``params``."""
    responses.add(
        responses.GET, URL, body=load_sample_bytes("senado_votacoes", f"senado_votacoes/{amostra}.json"),
        content_type="application/json", match=[matchers.query_param_matcher(params)],
    )


@pytest.fixture
def scraper():
    return ScraperSenadoVotacoes(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_janelas_de_12_meses(self, scraper, mocker):
        """De 17/12/2023 a 18/12/2024: duas janelas seguidas, com uma pausa entre elas."""
        dormir = mocker.patch("time.sleep")
        _registrar("no_results", dataInicio="2023-12-17", dataFim="2024-12-16")
        _registrar("single_page", dataInicio="2024-12-17", dataFim="2024-12-18")

        df = scraper.raspar(data_inicio="2023-12-17", data_fim="2024-12-18")

        assert list(df.columns) == COLUNAS
        assert len(df) == 7
        assert df["id_senador"].isna().all()
        assert str(df["codigo_sessao"].dtype) == "Int64" and str(df["total_votos_sim"].dtype) == "Int64"
        assert df["votos"].map(len).tolist() == [81] * 7
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar("single_page", dataInicio="2024-12-17", dataFim="2024-12-18")

        df = scraper.raspar(data_inicio="2024-12-17", data_fim="2024-12-18")

        assert list(df.columns) == COLUNAS
        assert len(df) == 7
        assert set(df["data_sessao"]) == {"2024-12-17", "2024-12-18"}
        assert df["identificacao"].iloc[0] == "PEC 3/2020"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("no_results", dataInicio="2024-01-01", dataFim="2024-01-31")

        df = scraper.raspar(data_inicio="2024-01-01", data_fim="2024-01-31")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_senador_traz_so_o_voto_dele_e_o_id_na_coluna(self, scraper):
        _registrar("senador", codigoParlamentar="5672", dataInicio="2024-12-17", dataFim="2024-12-18")

        df = scraper.raspar(id_senador=5672, data_inicio="2024-12-17", data_fim="2024-12-18")

        assert (df["id_senador"] == 5672).all() and str(df["id_senador"].dtype) == "Int64"
        assert df["votos"].map(lambda votos: [voto["codigoParlamentar"] for voto in votos]).tolist() == [[5672]] * 7

    @responses.activate(assert_all_requests_are_fired=True)
    def test_senador_sem_periodo_numa_consulta_so(self, scraper):
        """Com ``codigoParlamentar``, a API não limita o período: sem datas, vem o histórico inteiro."""
        _registrar("senador", codigoParlamentar="5672")

        assert len(scraper.raspar(id_senador=5672)) == 7

    @responses.activate(assert_all_requests_are_fired=True)
    def test_processo_dispensa_o_periodo(self, scraper):
        _registrar("processo", idProcesso="8503515")

        df = scraper.raspar(id_processo=8503515)

        assert len(df) == 5
        assert (df["identificacao"] == "PEC 45/2019").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sessao_com_votacoes_secretas_traz_os_totais(self, scraper):
        _registrar("sessao", codigoSessao="412080")

        df = scraper.raspar(codigo_sessao=412080)

        assert (df["votacao_secreta"] == "S").all()
        assert df["total_votos_sim"].notna().all()
        assert {voto["siglaVotoParlamentar"] for voto in df["votos"].iloc[0]} >= {"Votou"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_processos_uma_consulta_por_item(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("processo", idProcesso="8503515")
        _registrar("no_results", idProcesso="1")

        df = scraper.raspar(id_processo=[8503515, 1])

        assert len(df) == 5

    def test_lista_vazia_recusa(self, scraper):
        """Lista vazia faria zero consultas: o DataFrame vazio pareceria "sem votações"."""
        with pytest.raises(ValidationError, match="'id_processo' não pode ser vazio"):
            scraper.raspar(id_processo=[])

    @responses.activate
    def test_recusa_da_api_levanta_com_a_explicacao(self, scraper):
        responses.add(responses.GET, URL, status=400, json={
            "detail": "Limite o período a 1 ano ou informe um dos parâmetros obrigatórios.", "status": 400,
        })
        with pytest.raises(APIError, match="HTTP 400.*Limite o período a 1 ano"):
            scraper.raspar(id_processo=8503515)


class TestCortesDePeriodo:
    @pytest.mark.parametrize(
        ("parametros", "mensagem"),
        [
            ({}, "precisa de 'data_inicio'"),
            ({"data_fim": "2024-12-31"}, "precisa de 'data_inicio'"),
            ({"sigla_tipo": "PEC"}, "precisa de 'data_inicio' sem id ou um destes filtros"),
        ],
    )
    def test_sem_periodo_nem_filtro_que_o_dispensa_recusa(self, scraper, parametros, mensagem):
        """Sem esses filtros, a API devolveria só os últimos 12 meses (ou o ano anterior a ``dataFim``)."""
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**parametros)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_ate_hoje(self, scraper, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-12-18")
        _registrar("single_page", dataInicio="2024-12-17", dataFim="2024-12-18")

        assert len(scraper.raspar(data_inicio="2024-12-17")) == 7

    def test_filtro_que_dispensa_o_periodo_nao_divide(self, scraper):
        """Com ``ano``, a API aceita qualquer período: a consulta de 2015 a 2024 sai inteira."""
        parametros = scraper._validar_parametros(  # pylint: disable=protected-access
            ano=2019, data_inicio="2015-01-01", data_fim="2024-12-31"
        )
        assert scraper._dividir_busca(**parametros) == [parametros]  # pylint: disable=protected-access

    @pytest.mark.parametrize(
        ("inicio", "fim"),
        [("2024-01-01", "2024-01-01"), ("2015-01-01", "2024-12-31"), ("2023-03-15", "2024-03-15"),
         ("2019-02-28", "2021-03-01")],
    )
    def test_janelas_cobrem_o_periodo_sem_buraco_e_dentro_do_limite(self, scraper, inicio, fim):
        """Prova de que o resultado não sai cortado: janelas contíguas, que cobrem o período, de até 12 meses."""
        consultas = scraper._dividir_busca(  # pylint: disable=protected-access
            **scraper._validar_parametros(data_inicio=inicio, data_fim=fim)  # pylint: disable=protected-access
        )
        assert consultas[0]["data_inicio"] == inicio and consultas[-1]["data_fim"] == fim
        for anterior, seguinte in zip(consultas, consultas[1:]):
            dia_seguinte = pd.Timestamp(anterior["data_fim"]) + pd.Timedelta(days=1)
            assert pd.Timestamp(seguinte["data_inicio"]) == dia_seguinte
        for consulta in consultas:
            # A API aceita de D a D + 12 meses (2023-03-15 a 2024-03-15) e recusa um dia a mais.
            limite = pd.Timestamp(consulta["data_inicio"]) + pd.DateOffset(months=12)
            assert pd.Timestamp(consulta["data_fim"]) <= limite
