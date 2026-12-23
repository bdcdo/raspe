"""Contratos offline de ``raspe.camara_votacoes()``.

Samples reais, de ``tests/fixtures/capture/camara_votacoes.py``.
"""

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputCamaraVotacoes
from raspe.scrapers.camara_votacoes import ScraperCamaraVotacoes
from tests._helpers import load_sample_bytes

API = "https://dadosabertos.camara.leg.br/api/v2"
COLUNAS = OutputCamaraVotacoes.colunas()
ORDEM = {"ordenarPor": "id", "ordem": "ASC"}


def _registrar(caminho: str, amostra: str, total: int | None, **params: str) -> None:
    """Registra a resposta de ``caminho`` com a query exata ``params`` (strict: nada além dela)."""
    responses.add(
        responses.GET,
        API + caminho,
        body=load_sample_bytes("camara_votacoes", f"camara_votacoes/{amostra}.json"),
        headers={} if total is None else {"X-Total-Count": str(total)},
        content_type="application/json",
        match=[matchers.query_param_matcher(params)],
    )


def _janela(inicio: str, fim: str | None, pagina: int = 1) -> dict[str, str]:
    """Query de uma janela. ``fim`` é o ``dataFim`` enviado: o dia seguinte ao fim da janela (``Rota.coluna_data``)."""
    datas = {"dataInicio": inicio} if fim is None else {"dataInicio": inicio, "dataFim": fim}
    return {**ORDEM, **datas, "itens": "100", "pagina": str(pagina)}


@pytest.fixture
def scraper():
    return ScraperCamaraVotacoes(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao_por_orgao(self, scraper, mocker):
        """CCJC em maio de 2023: 198 votações em duas páginas, com uma pausa de 0,5 s entre elas."""
        dormir = mocker.patch("time.sleep")
        _registrar("/orgaos/2003/votacoes", "page_01", 198, **_janela("2023-05-01", "2023-06-01", 1))
        _registrar("/orgaos/2003/votacoes", "page_02", 198, **_janela("2023-05-01", "2023-06-01", 2))

        df = scraper.raspar(id_orgao=2003, data_inicio="2023-05-01", data_fim="2023-05-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 198
        assert df["id"].is_unique
        assert (df["id_orgao"] == 2003).all()
        assert df["id_proposicao"].isna().all() and df["id_evento"].isna().all()
        assert str(df["id_orgao"].dtype) == "Int64" and str(df["aprovacao"].dtype) == "Int64"
        assert (df["sigla_orgao"] == "CCJC").all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_periodo_corta_o_dia_seguinte(self, scraper):
        """Um dia: a consulta vai até o dia seguinte (43 votações) e a do dia 13 sai pela coluna ``data``."""
        _registrar("/votacoes", "single_page", 43, **_janela("2024-03-12", "2024-03-13"))

        df = scraper.raspar(data_inicio="2024-03-12", data_fim="2024-03-12")

        assert list(df.columns) == COLUNAS
        assert len(df) == 42
        assert (df["data"] == "2024-03-12").all()
        assert df[["id_proposicao", "id_orgao", "id_evento"]].isna().all().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("/votacoes", "no_results", 0, **_janela("2024-01-01", "2024-01-11"))

        df = scraper.raspar(data_inicio="2024-01-01", data_fim="2024-01-10")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFiltrosPorId:
    """Os filtros por id usam os sub-recursos, que não paginam nem filtram por data."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_proposicoes_uma_consulta_por_item_com_o_id_na_coluna(self, scraper, mocker):
        dormir = mocker.patch("time.sleep")
        _registrar("/proposicoes/2239462/votacoes", "proposicao", 4)
        _registrar("/proposicoes/2196833/votacoes", "proposicao", 4)

        df = scraper.raspar(id_proposicao=[2239462, 2196833])

        assert list(df.columns) == COLUNAS
        assert df["id_proposicao"].tolist() == [2239462] * 4 + [2196833] * 4
        assert df["id_orgao"].isna().all()
        # A pausa vale também entre os itens da lista.
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_proposicao_sem_votacoes(self, scraper):
        _registrar("/proposicoes/2420000/votacoes", "proposicao_sem_votacoes", None)

        df = scraper.raspar(id_proposicao=2420000)

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_evento(self, scraper):
        _registrar("/eventos/85781/votacoes", "evento", 1)

        df = scraper.raspar(id_evento=85781)

        assert len(df) == 1
        assert df["id_evento"].tolist() == [85781]
        assert df["proposicao_objeto"].tolist() == ["REQ 34/2026 CPASF"]

    @responses.activate
    def test_id_inexistente_levanta_com_a_explicacao_da_api(self, scraper):
        responses.add(
            responses.GET, API + "/proposicoes/1/votacoes", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            scraper.raspar(id_proposicao=1)

    @responses.activate
    def test_um_id_inexistente_na_lista_avisa_e_mantem_os_demais(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("/proposicoes/2239462/votacoes", "proposicao", 4)
        responses.add(responses.GET, API + "/proposicoes/1/votacoes", status=404, json={"detail": "não existe"})

        with pytest.warns(UserWarning, match="1 de 2 valores de 'id_proposicao' falharam"):
            df = scraper.raspar(id_proposicao=[2239462, 1])

        assert df["id_proposicao"].tolist() == [2239462] * 4


class TestCortesDePeriodo:
    """Onde a API corta o período sem avisar, o raspador divide a busca ou a recusa."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_votacoes_sai_em_janelas_de_ate_3_meses(self, scraper, mocker):
        """Com as duas datas a mais de 3 meses, a API responde 400; só com dataInicio, corta em 3 meses."""
        dormir = mocker.patch("time.sleep")
        _registrar("/votacoes", "single_page", 43, **_janela("2024-01-01", "2024-04-01"))
        _registrar("/votacoes", "single_page", 43, **_janela("2024-04-01", "2024-07-01"))
        _registrar("/votacoes", "no_results", 0, **_janela("2024-07-01", "2024-07-16"))

        df = scraper.raspar(data_inicio="2024-01-01", data_fim="2024-07-15")

        # As duas primeiras janelas trazem as mesmas 43 votações (como as do dia seguinte, que entram nas
        # duas janelas vizinhas): elas entram uma vez só.
        assert len(df) == 43
        assert df["id"].is_unique
        assert dormir.call_count == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_orgao_sai_numa_consulta_por_ano(self, scraper, mocker):
        """Em ``/orgaos/{id}/votacoes`` as duas datas precisam ser do mesmo ano (400 se não forem).

        A janela que acaba em 31/12 vai sem ``dataFim`` (a API vai até o fim do ano), porque o dia
        seguinte cairia no outro ano; a outra vai até o dia seguinte, e o que passa do período sai.
        """
        mocker.patch("time.sleep")
        _registrar("/orgaos/2003/votacoes", "no_results", 0, **_janela("2023-11-01", None))
        _registrar("/orgaos/2003/votacoes", "single_page", 43, **_janela("2024-01-01", "2024-03-13"))

        df = scraper.raspar(id_orgao=2003, data_inicio="2023-11-01", data_fim="2024-03-12")

        assert len(df) == 42

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_ate_hoje(self, scraper, mocker):
        mocker.patch("time.sleep")
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-03-12")
        _registrar("/votacoes", "single_page", 43, **_janela("2024-01-01", "2024-03-13"))

        assert len(scraper.raspar(data_inicio="2024-01-01")) == 42

    @pytest.mark.parametrize(
        ("inicio", "fim"),
        [
            ("2020-01-01", "2020-01-01"),
            ("2019-02-28", "2024-12-31"),
            ("2023-11-30", "2024-03-01"),
            ("2001-01-31", "2003-07-30"),
        ],
    )
    @pytest.mark.parametrize("id_orgao", [None, 2003])
    def test_janelas_cobrem_o_periodo_sem_buraco_e_dentro_do_limite(self, scraper, inicio, fim, id_orgao):
        """Prova de que o resultado não sai cortado: as janelas são contíguas, cobrem o período e respeitam a API."""
        consultas = scraper._dividir_busca(  # pylint: disable=protected-access
            **scraper._validar_parametros(  # pylint: disable=protected-access
                id_orgao=id_orgao, data_inicio=inicio, data_fim=fim
            )
        )

        janelas = [(pd.Timestamp(c["data_inicio"]), pd.Timestamp(c["data_fim"])) for c in consultas]
        assert janelas[0][0] == pd.Timestamp(inicio) and janelas[-1][1] == pd.Timestamp(fim)
        for (_, fim_anterior), (inicio_seguinte, _) in zip(janelas, janelas[1:]):
            assert inicio_seguinte == fim_anterior + pd.Timedelta(days=1)
        for comeco, termino in janelas:
            assert comeco <= termino
            if id_orgao is None:
                assert termino <= comeco + pd.DateOffset(months=3)
            else:
                assert comeco.year == termino.year


class TestRecusas:
    """Toda recusa sai antes de qualquer requisição: ``responses`` ativo sem rota prova isso."""

    @responses.activate
    @pytest.mark.parametrize(
        ("parametros", "mensagem"),
        [
            ({}, "precisa de 'data_inicio' sem id"),
            ({"data_fim": "2024-01-31"}, "precisa de 'data_inicio' sem id"),
            ({"id_orgao": 2003}, "precisa de 'data_inicio' com id"),
            (
                {"id_proposicao": 2239462, "data_inicio": "2024-01-01"},
                r"não aceita \['data_inicio'\] com 'id_proposicao'",
            ),
            ({"id_evento": 85781, "data_fim": "2024-01-01"}, r"não aceita \['data_fim'\]"),
            ({"id_proposicao": 1, "id_evento": 2}, "um filtro de id por vez"),
            ({"id_proposicao": []}, "'id_proposicao' não pode ser vazio"),
            ({"data_inicio": "2999-01-01"}, "não pode ser posterior a hoje"),
            ({"pesquisa": "x", "data_inicio": "2024-01-01"}, "parâmetro desconhecido"),
        ],
    )
    def test_recusa(self, scraper, parametros, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**parametros)


class TestConferencia:
    @responses.activate
    def test_total_diferente_do_recebido_avisa(self, scraper, mocker):
        """Paginação que pula registros (a base mudou no meio) não passa em silêncio."""
        mocker.patch("time.sleep")
        _registrar("/orgaos/2003/votacoes", "page_01", 199, **_janela("2023-05-01", "2023-06-01", 1))
        _registrar("/orgaos/2003/votacoes", "page_02", 199, **_janela("2023-05-01", "2023-06-01", 2))

        with pytest.warns(UserWarning, match="a API informou 199 registros .* as páginas trouxeram 198"):
            df = scraper.raspar(id_orgao=2003, data_inicio="2023-05-01", data_fim="2023-05-31")

        assert len(df) == 198

    @responses.activate
    def test_pagina_deslocada_repete_um_registro_e_perde_outro(self, scraper, mocker):
        """Votação nova no meio da ordenação: a contagem bruta bate com o total, os ids distintos não."""
        mocker.patch("time.sleep")
        _registrar("/orgaos/2003/votacoes", "page_01", 200, **_janela("2023-05-01", "2023-06-01", 1))
        _registrar("/orgaos/2003/votacoes", "page_01", 200, **_janela("2023-05-01", "2023-06-01", 2))

        with pytest.warns(UserWarning, match="a API informou 200 registros .* as páginas trouxeram 100"):
            df = scraper.raspar(id_orgao=2003, data_inicio="2023-05-01", data_fim="2023-05-31")

        assert len(df) == 100 and df["id"].is_unique

    @responses.activate
    def test_resposta_sem_dados_levanta(self, scraper):
        responses.add(responses.GET, API + "/proposicoes/2239462/votacoes", json={"status": 200, "detail": "?"})
        with pytest.raises(APIError, match="não traz a lista 'dados'"):
            scraper.raspar(id_proposicao=2239462)

    @responses.activate
    def test_pagina_que_nao_e_json_levanta(self, scraper):
        responses.add(
            responses.GET, API + "/votacoes", body="<html>manutenção</html>",
            headers={"X-Total-Count": "20"}, content_type="text/html",
        )
        with pytest.raises(APIError, match="CAMARA_VOTACOES: a resposta de .*/votacoes .* não é JSON"):
            scraper.raspar(data_inicio="2024-03-12", data_fim="2024-03-12")

    @responses.activate
    def test_rota_paginada_sem_contagem_levanta(self, scraper):
        _registrar("/votacoes", "single_page", None, **_janela("2024-03-12", "2024-03-13"))
        with pytest.raises(APIError, match="sem a contagem de resultados"):
            scraper.raspar(data_inicio="2024-03-12", data_fim="2024-03-12")
