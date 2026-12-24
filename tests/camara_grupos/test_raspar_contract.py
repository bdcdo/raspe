"""Contratos offline dos grupos interparlamentares da Câmara.

Samples reais de ``tests/fixtures/capture/camara_grupos.py``.
"""

import json

import pytest
import responses
from responses.matchers import query_param_matcher

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_grupos import (
    ScraperCamaraGrupos,
    ScraperCamaraGruposDetalhes,
    ScraperCamaraGruposHistorico,
    ScraperCamaraGruposMembros,
)
from tests._helpers import load_sample, registrar_pagina_api, registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2/grupos"
PASTA = "camara_grupos"


def _registrar_membros(id_grupo: int, amostra: str, data_inicio: str) -> None:
    """Membros sem ``itens``/``pagina``, com o ``X-Total-Count`` que conta os membros, como a API manda."""
    corpo = load_sample(PASTA, f"camara_grupos_membros/{amostra}.json")
    total = sum(len(grupo["membros"]) for grupo in json.loads(corpo)["dados"])
    responses.add(
        responses.GET, f"{API}/{id_grupo}/membros", body=corpo, content_type="application/json",
        headers={"X-Total-Count": str(total)}, match=[query_param_matcher({"dataInicio": data_inicio})],
    )


class TestGrupos:
    """``/grupos`` não tem filtro: não há página única nem busca vazia."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        for pagina in (1, 2):
            registrar_pagina_api(API, PASTA, f"camara_grupos/page_{pagina:02d}", 118, pagina,
                                 ordenarPor="id", ordem="ASC")

        df = ScraperCamaraGrupos(debug=False).raspar()

        assert list(df.columns) == ScraperCamaraGrupos.schema_saida.colunas()
        assert len(df) == 118 and df["id"].is_unique
        assert set(df["ativo"]) <= {0, 1} and str(df["ano_criacao"].dtype) == "Int64"
        dormir.assert_called_once_with(0.5)


class TestGruposDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_grupos(self, mocker):
        mocker.patch("time.sleep")
        registrar_resposta_api(f"{API}/4", PASTA, "camara_grupos_detalhes/grupo_01")
        registrar_resposta_api(f"{API}/12", PASTA, "camara_grupos_detalhes/grupo_02")

        df = ScraperCamaraGruposDetalhes(debug=False).raspar(id_grupo=[4, 12])

        assert list(df.columns) == ScraperCamaraGruposDetalhes.schema_saida.colunas()
        assert df["id_grupo"].tolist() == df["id"].tolist() == [4, 12]
        # O detalhe põe a última mudança em ``ultimoStatusID``; ela sai nas colunas ``ultimo_status_*`` da lista.
        assert df.loc[0, "ultimo_status_presidente_nome"] == "JULIO CESAR RIBEIRO"
        assert df.loc[0, "ultimo_status_documento"] == "236/2023"
        assert df["ultimo_status_data_status"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_resposta_api(f"{API}/4", PASTA, "camara_grupos_detalhes/grupo_01")

        assert ScraperCamaraGruposDetalhes(debug=False).raspar(id_grupo=4)["id"].tolist() == [4]

    @responses.activate
    def test_grupo_inexistente_levanta_com_a_explicacao_da_api(self):
        responses.add(
            responses.GET, f"{API}/9999", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404"):
            ScraperCamaraGruposDetalhes(debug=False).raspar(id_grupo=9999)


class TestGruposHistorico:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_resposta_api(f"{API}/4/historico", PASTA, "camara_grupos_historico/grupo")

        df = ScraperCamaraGruposHistorico(debug=False).raspar(id_grupo=4)

        assert list(df.columns) == ScraperCamaraGruposHistorico.schema_saida.colunas()
        assert len(df) == 7 and (df["id_grupo"] == 4).all()
        assert df.loc[0, "presidente"] == "WERNER WANDERER"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_resposta_api(f"{API}/9999/historico", PASTA, "camara_grupos_historico/no_results")

        df = ScraperCamaraGruposHistorico(debug=False).raspar(id_grupo=9999)

        assert df.empty
        assert list(df.columns) == ScraperCamaraGruposHistorico.schema_saida.colunas()


class TestGruposMembros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_membros_desembrulhados(self):
        _registrar_membros(4, "single_page", "1990-01-01")

        df = ScraperCamaraGruposMembros(debug=False).raspar(id_grupo=4, data_inicio="1990-01-01")

        assert list(df.columns) == ScraperCamaraGruposMembros.schema_saida.colunas()
        assert len(df) == 103 and (df["id_grupo"] == 4).all()
        assert df.loc[0, ["nome", "cargo"]].tolist() == ["JULIO CESAR RIBEIRO", "Presidente"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_periodo(self):
        _registrar_membros(4, "periodo", "2023-02-01")

        assert len(ScraperCamaraGruposMembros(debug=False).raspar(id_grupo=4, data_inicio="2023-02-01")) == 19

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _registrar_membros(9999, "no_results", "1990-01-01")

        df = ScraperCamaraGruposMembros(debug=False).raspar(id_grupo=9999, data_inicio="1990-01-01")

        assert df.empty
        assert list(df.columns) == ScraperCamaraGruposMembros.schema_saida.colunas()

    @responses.activate
    def test_sem_data_inicio_recusa(self):
        with pytest.raises(ValidationError, match="data_inicio"):
            ScraperCamaraGruposMembros(debug=False).raspar(id_grupo=4)
