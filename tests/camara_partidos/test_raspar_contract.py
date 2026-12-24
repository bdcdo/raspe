"""Contratos offline dos partidos e blocos da Câmara.

Samples reais de ``tests/fixtures/capture/camara_partidos.py``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_partidos import (
    ScraperCamaraBlocos,
    ScraperCamaraBlocosPartidos,
    ScraperCamaraPartidos,
    ScraperCamaraPartidosDetalhes,
    ScraperCamaraPartidosLideres,
    ScraperCamaraPartidosMembros,
)
from tests._helpers import registrar_pagina_api, registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2"
POR_ID = {"ordenarPor": "id", "ordem": "ASC"}
PASTA = "camara_partidos"


def _pagina(caminho: str, amostra: str, total: int, pagina: int = 1, **params: str) -> None:
    registrar_pagina_api(f"{API}{caminho}", PASTA, amostra, total, pagina, **params)


class TestPartidos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _pagina("/partidos", "camara_partidos/single_page", 67, dataInicio="1990-01-01", **POR_ID)

        df = ScraperCamaraPartidos(debug=False).raspar(data_inicio="1990-01-01")

        assert list(df.columns) == ScraperCamaraPartidos.schema_saida.colunas()
        assert len(df) == 67 and df["id"].is_unique
        assert {"PT", "PDC"} <= set(df["sigla"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_filtro_os_partidos_de_hoje(self):
        _pagina("/partidos", "camara_partidos/atual", 21, **POR_ID)

        df = ScraperCamaraPartidos(debug=False).raspar()

        assert len(df) == 21 and "PDC" not in df["sigla"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _pagina("/partidos", "camara_partidos/no_results", 0, sigla="XYZ", **POR_ID)

        df = ScraperCamaraPartidos(debug=False).raspar(sigla="XYZ")

        assert df.empty
        assert list(df.columns) == ScraperCamaraPartidos.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_legislatura_vai_como_id_legislatura(self):
        _pagina("/partidos", "camara_partidos/atual", 21, idLegislatura="57", **POR_ID)

        assert len(ScraperCamaraPartidos(debug=False).raspar(id_legislatura=57)) == 21


class TestPartidosDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_partidos(self, mocker):
        mocker.patch("time.sleep")
        registrar_resposta_api(f"{API}/partidos/36898", PASTA, "camara_partidos_detalhes/partido_01")
        registrar_resposta_api(f"{API}/partidos/36783", PASTA, "camara_partidos_detalhes/partido_02")

        df = ScraperCamaraPartidosDetalhes(debug=False).raspar(id_partido=[36898, 36783])

        assert list(df.columns) == ScraperCamaraPartidosDetalhes.schema_saida.colunas()
        assert df["id_partido"].tolist() == df["id"].tolist() == [36898, 36783]
        assert df["status_situacao"].tolist() == ["Ativo", "Inativo"]
        assert df.loc[0, "status_lider_nome"] == "Waldemar Oliveira"
        assert df.loc[1, "status_lider_uri"] == ""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_resposta_api(f"{API}/partidos/36898", PASTA, "camara_partidos_detalhes/partido_01")

        assert ScraperCamaraPartidosDetalhes(debug=False).raspar(id_partido=36898)["sigla"].tolist() == ["AVANTE"]

    @responses.activate
    def test_partido_inexistente_levanta_com_a_explicacao_da_api(self):
        responses.add(
            responses.GET, f"{API}/partidos/1", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            ScraperCamaraPartidosDetalhes(debug=False).raspar(id_partido=1)


class TestPartidosMembros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        _pagina("/partidos/37906/membros", "camara_partidos_membros/page_01", 146, 1, **POR_ID)
        _pagina("/partidos/37906/membros", "camara_partidos_membros/page_02", 146, 2, **POR_ID)

        df = ScraperCamaraPartidosMembros(debug=False).raspar(id_partido=37906)

        assert list(df.columns) == ScraperCamaraPartidosMembros.schema_saida.colunas()
        assert len(df) == 146 and (df["id_partido"] == 37906).all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _pagina("/partidos/36844/membros", "camara_partidos_membros/single_page", 81, **POR_ID)

        df = ScraperCamaraPartidosMembros(debug=False).raspar(id_partido=36844)

        assert len(df) == 81 and 74041 in df["id"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _pagina("/partidos/36783/membros", "camara_partidos_membros/no_results", 0, **POR_ID)

        df = ScraperCamaraPartidosMembros(debug=False).raspar(id_partido=36783)

        assert df.empty
        assert list(df.columns) == ScraperCamaraPartidosMembros.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_filtros_vao_na_query(self):
        _pagina(
            "/partidos/36844/membros", "camara_partidos_membros/single_page", 81,
            idLegislatura="56", dataInicio="2019-02-01", dataFim="2019-12-31", **POR_ID,
        )

        df = ScraperCamaraPartidosMembros(debug=False).raspar(
            id_partido=36844, id_legislatura=56, data_inicio="2019-02-01", data_fim="2019-12-31"
        )

        assert len(df) == 81


class TestPartidosLideres:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _pagina("/partidos/37906/lideres", "camara_partidos_lideres/single_page", 25)

        df = ScraperCamaraPartidosLideres(debug=False).raspar(id_partido=37906)

        assert list(df.columns) == ScraperCamaraPartidosLideres.schema_saida.colunas()
        assert len(df) == 25 and "Líder" in df["titulo"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _pagina("/partidos/36783/lideres", "camara_partidos_lideres/no_results", 0)

        df = ScraperCamaraPartidosLideres(debug=False).raspar(id_partido=36783)

        assert df.empty
        assert list(df.columns) == ScraperCamaraPartidosLideres.schema_saida.colunas()


class TestBlocos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_legislatura(self):
        _pagina("/blocos", "camara_blocos/legislatura", 7, idLegislatura="57", **POR_ID)

        df = ScraperCamaraBlocos(debug=False).raspar(id_legislatura=57)

        assert list(df.columns) == ScraperCamaraBlocos.schema_saida.colunas()
        assert len(df) == 7 and df["id_bloco"].isna().all()
        assert df.loc[df["id"] == 584, "federacao"].tolist() == [True]
        assert str(df["id"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_filtro_os_blocos_em_vigor(self):
        _pagina("/blocos", "camara_blocos/atual", 4, **POR_ID)

        assert len(ScraperCamaraBlocos(debug=False).raspar()) == 4

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_id(self):
        registrar_resposta_api(f"{API}/blocos/584", PASTA, "camara_blocos/bloco")

        df = ScraperCamaraBlocos(debug=False).raspar(id_bloco=584)

        # A API manda o id e a legislatura como texto; as colunas são inteiras.
        assert df[["id_bloco", "id", "id_legislatura"]].values.tolist() == [[584, 584, 57]]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _pagina("/blocos", "camara_blocos/no_results", 0, idLegislatura="50", **POR_ID)

        df = ScraperCamaraBlocos(debug=False).raspar(id_legislatura=50)

        assert df.empty
        assert list(df.columns) == ScraperCamaraBlocos.schema_saida.colunas()

    @responses.activate
    def test_legislatura_com_id_recusa(self):
        with pytest.raises(ValidationError, match="não aceita"):
            ScraperCamaraBlocos(debug=False).raspar(id_bloco=584, id_legislatura=57)


class TestBlocosPartidos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self):
        registrar_resposta_api(f"{API}/blocos/589/partidos", PASTA, "camara_blocos_partidos/bloco")

        df = ScraperCamaraBlocosPartidos(debug=False).raspar(id_bloco=589)

        assert list(df.columns) == ScraperCamaraBlocosPartidos.schema_saida.colunas()
        assert len(df) == 8 and (df["id_bloco"] == 589).all()
        # O id é o do bloco ou da federação pela qual o partido entra, e não o do partido.
        assert df.loc[df["sigla"] == "PSDB", "id"].tolist() == [585]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_resposta_api(f"{API}/blocos/590/partidos", PASTA, "camara_blocos_partidos/no_results")

        df = ScraperCamaraBlocosPartidos(debug=False).raspar(id_bloco=590)

        assert df.empty
        assert list(df.columns) == ScraperCamaraBlocosPartidos.schema_saida.colunas()
