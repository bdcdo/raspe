"""Contratos offline dos discursos de deputados da Câmara (``/deputados/{id}/discursos``).

A rota pagina, exige ``data_inicio`` e divide o período em janelas de 4 anos (a
API recusa 5 anos ou mais). Samples reais de
``tests/fixtures/capture/camara_discursos.py``, com a transcrição cortada.
"""

import pandas as pd
import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.scrapers.camara_discursos import ScraperCamaraDiscursos
from tests._helpers import janelas_contiguas, registrar_pagina_api

API = "https://dadosabertos.camara.leg.br/api/v2/deputados"
COLUNAS = ScraperCamaraDiscursos.schema_saida.colunas()


def _registrar(deputado: int, amostra: str, total: int, pagina: int = 1, **datas: str) -> None:
    registrar_pagina_api(
        f"{API}/{deputado}/discursos", f"camara_discursos/{amostra}", total, pagina,
        ordenarPor="dataHoraInicio", ordem="ASC", **datas,
    )


@pytest.fixture
def scraper():
    return ScraperCamaraDiscursos(debug=False)


# 56ª legislatura (de 2019-02-01 a 2023-01-31) e o resto de 2023, os períodos dos samples.
LEGISLATURA_56 = {"dataInicio": "2019-02-01", "dataFim": "2023-01-31"}
ANO_2023 = {"dataInicio": "2023-02-01", "dataFim": "2023-12-31"}


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        dormir = mocker.patch("time.sleep")
        _registrar(160541, "page_01", 121, 1, **LEGISLATURA_56)
        _registrar(160541, "page_02", 121, 2, **LEGISLATURA_56)

        df = scraper.raspar(id_deputado=160541, data_inicio="2019-02-01", data_fim="2023-01-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 121
        assert (df["id_deputado"] == 160541).all()
        assert df["data_hora_inicio"].between("2019-02-01", "2023-01-31T23:59").all()
        # A API manda as quebras como CRLF; o raspe as devolve como LF, igual ao Senado.
        for coluna in ("transcricao", "keywords"):
            assert df[coluna].str.contains("\n").any()
            assert not df[coluna].str.contains("\r").any()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar(74041, "single_page", 94, **ANO_2023)

        df = scraper.raspar(id_deputado=74041, data_inicio="2023-02-01", data_fim="2023-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 94
        assert df["transcricao"].str.startswith("O SR. LUIZ COUTO").any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar(74041, "no_results", 0, **LEGISLATURA_56)

        df = scraper.raspar(id_deputado=74041, data_inicio="2019-02-01", data_fim="2023-01-31")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_deputados_faz_uma_consulta_por_item(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(74041, "single_page", 94, **ANO_2023)
        _registrar(160541, "no_results", 0, **ANO_2023)

        df = scraper.raspar(id_deputado=[74041, 160541], data_inicio="2023-02-01", data_fim="2023-12-31")

        assert df["id_deputado"].tolist() == [74041] * 94

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_ate_hoje(self, scraper, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2023-12-31")
        _registrar(74041, "single_page", 94, **ANO_2023)

        assert len(scraper.raspar(id_deputado=74041, data_inicio="2023-02-01")) == 94

    @responses.activate(assert_all_requests_are_fired=True)
    def test_periodo_longo_sai_em_janelas_e_junta_as_linhas(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(160541, "page_01", 121, 1, **LEGISLATURA_56)
        _registrar(160541, "page_02", 121, 2, **LEGISLATURA_56)
        _registrar(160541, "single_page", 94, **ANO_2023)

        df = scraper.raspar(id_deputado=160541, data_inicio="2019-02-01", data_fim="2023-12-31")

        assert len(df) == 121 + 94

    @responses.activate
    @pytest.mark.parametrize(("parametros", "mensagem"), [
        ({"id_deputado": 74041}, "precisa de 'data_inicio'"),
        ({"id_deputado": 74041, "data_fim": "2023-12-31"}, "precisa de 'data_inicio'"),
        ({"data_inicio": "2023-02-01"}, "'id_deputado': parâmetro obrigatório ausente"),
        # A API mistura os discursos dos últimos sete dias no resultado por legislatura.
        ({"id_deputado": 74041, "id_legislatura": 57}, "'id_legislatura': parâmetro desconhecido"),
    ])
    def test_recusa_antes_de_pedir(self, scraper, parametros, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**parametros)


@pytest.mark.parametrize(
    ("inicio", "fim"),
    [("2023-02-01", "2023-02-01"), ("2019-02-01", "2023-02-01"), ("2015-01-01", "2023-12-31"),
     ("2000-02-29", "2026-12-23")],
)
def test_janelas_cobrem_o_periodo_sem_buraco_e_dentro_do_limite(scraper, inicio, fim):
    """Prova de que o resultado não sai cortado: janelas contíguas, que cobrem o período, de menos de 5 anos."""
    # pylint: disable=protected-access
    validados = scraper._validar_parametros(id_deputado=74041, data_inicio=inicio, data_fim=fim)
    consultas = scraper._dividir_busca(**validados)
    for comeco, termino in janelas_contiguas(consultas, inicio, fim):
        # A API aceita de 2019-01-01 a 2023-12-31 e recusa até 2024-01-01: o fim fica antes de 5 anos.
        assert termino < comeco + pd.DateOffset(years=5)
