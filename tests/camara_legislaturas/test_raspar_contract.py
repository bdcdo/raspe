"""Contratos offline das legislaturas, dos líderes e da Mesa da Câmara.

Samples reais de ``tests/fixtures/capture/camara_legislaturas.py``.
"""

import json

import pandas as pd
import pytest
import responses
from responses.matchers import query_param_matcher

from raspe.api_scraper import ORDEM_POR_ID
from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_legislaturas import (
    _CODIGO_DO_CARGO,
    ScraperCamaraLegislaturas,
    ScraperCamaraLideres,
    ScraperCamaraMesa,
)
from tests._helpers import amostra_api, load_sample_bytes, registrar_404_camara, registrar_api, registrar_pagina_api

API = "https://dadosabertos.camara.leg.br/api/v2/legislaturas"
ARQUIVO = "https://dadosabertos.camara.leg.br/arquivos/legislaturasMesas/csv/legislaturasMesas.csv"


def _registrar_arquivo_das_mesas(de: str = "", para: str = "") -> None:
    """Registra o arquivo, com ``de`` trocado por ``para``."""
    corpo = load_sample_bytes("camara_legislaturas", "camara_mesa/legislaturasMesas.csv")
    responses.add(responses.GET, ARQUIVO, body=corpo.replace(de.encode(), para.encode()) if de else corpo)


class TestLegislaturas:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_pagina_api(API, "camara_legislaturas/single_page", 57, **ORDEM_POR_ID)

        df = ScraperCamaraLegislaturas(debug=False).raspar()

        assert list(df.columns) == ScraperCamaraLegislaturas.schema_saida.colunas()
        assert sorted(df["id"]) == list(range(1, 58)) and df["id_legislatura"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize("data", ["2010-05-05", "05/05/2010"])
    def test_data_vai_na_query_normalizada(self, data):
        registrar_pagina_api(API, "camara_legislaturas/data", 1, data="2010-05-05", **ORDEM_POR_ID)

        assert ScraperCamaraLegislaturas(debug=False).raspar(data=data)["id"].tolist() == [53]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_id(self):
        registrar_api(f"{API}/57", "camara_legislaturas/legislatura")

        df = ScraperCamaraLegislaturas(debug=False).raspar(id_legislatura=57)

        assert df[["id_legislatura", "id", "data_inicio", "data_fim"]].values.tolist() == [
            [57, 57, "2023-02-01", "2027-01-31"]
        ]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_pagina_api(API, "camara_legislaturas/no_results", 0, data="1500-01-01", **ORDEM_POR_ID)

        df = ScraperCamaraLegislaturas(debug=False).raspar(data="1500-01-01")

        assert df.empty
        assert list(df.columns) == ScraperCamaraLegislaturas.schema_saida.colunas()

    @responses.activate
    def test_dia_impossivel_recusa(self):
        with pytest.raises(ValidationError, match="data"):
            ScraperCamaraLegislaturas(debug=False).raspar(data="2010-02-30")


class TestLideres:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        for pagina in range(1, 7):
            registrar_pagina_api(f"{API}/53/lideres", f"camara_lideres/page_{pagina:02d}", 536, pagina)

        df = ScraperCamaraLideres(debug=False).raspar(id_legislatura=53)

        assert list(df.columns) == ScraperCamaraLideres.schema_saida.colunas()
        assert len(df) == 536 and (df["id_legislatura"] == 53).all()
        assert {"Partido Político", "Governo na CD"} <= set(df["bancada_tipo"])
        assert dormir.call_count == 5

    @responses.activate(assert_all_requests_are_fired=True)
    def test_linha_repetida_pelo_cadastro_sai_uma_vez(self):
        corpo = json.loads(amostra_api("camara_lideres/page_06.json"))
        corpo["dados"].append(corpo["dados"][0])
        responses.add(
            responses.GET, f"{API}/53/lideres", json=corpo, headers={"X-Total-Count": "37"},
            match=[query_param_matcher({"itens": "100", "pagina": "1"})],
        )

        df = ScraperCamaraLideres(debug=False).raspar(id_legislatura=53)  # sem aviso: o total conta as linhas cruas

        assert len(df) == 36 and not df.duplicated().any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_pagina_api(f"{API}/51/lideres", "camara_lideres/no_results", 0)

        df = ScraperCamaraLideres(debug=False).raspar(id_legislatura=51)

        assert df.empty
        assert list(df.columns) == ScraperCamaraLideres.schema_saida.colunas()


class TestMesa:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_legislaturas(self, mocker):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/57/mesa", "camara_mesa/legislatura_01")
        registrar_api(f"{API}/53/mesa", "camara_mesa/legislatura_02")

        df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=[57, 53])

        assert list(df.columns) == ScraperCamaraMesa.schema_saida.colunas()
        assert df["id_legislatura"].value_counts().to_dict() == {53: 24, 57: 22}
        # A API manda o código do cargo como texto; a coluna é inteira.
        assert str(df["cod_titulo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_api(f"{API}/57/mesa", "camara_mesa/legislatura_01")

        df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=57)

        assert len(df) == 22 and "2º Vice-Presidente" in df["titulo"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_avisa(self):
        registrar_api(f"{API}/48/mesa", "camara_mesa/no_results")

        with pytest.warns(UserWarning, match=r"não têm a Mesa das legislaturas \[48\]"):
            df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=48)

        assert df.empty
        assert list(df.columns) == ScraperCamaraMesa.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_legislatura_que_a_api_omite_sai_do_arquivo(self, mocker):
        """Uma lista com a 48ª (nenhuma fonte tem), a 51ª (só o arquivo) e a 57ª (a API) pede o arquivo só pela 51ª."""
        mocker.patch("time.sleep")
        registrar_api(f"{API}/48/mesa", "camara_mesa/no_results")
        registrar_api(f"{API}/51/mesa", "camara_mesa/no_results")
        registrar_api(f"{API}/57/mesa", "camara_mesa/legislatura_01")
        _registrar_arquivo_das_mesas()

        with pytest.warns(UserWarning, match=r"não têm a Mesa das legislaturas \[48\]"):
            df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=[48, 51, 57])

        assert list(df.columns) == ScraperCamaraMesa.schema_saida.colunas()
        assert df["id_legislatura"].value_counts().to_dict() == {51: 23, 57: 22}
        assert sum(chamada.request.url == ARQUIVO for chamada in responses.calls) == 1
        michel_temer = df.loc[0, ["id", "nome", "titulo", "cod_titulo", "data_inicio", "data_fim"]].tolist()
        assert michel_temer == [73552, "Michel Temer", "Presidente", 1, "1999-02-02", "2001-02-14"]
        assert pd.isna(df.loc[0, "uri_partido"]) and df["cod_titulo"].notna().all()

    @responses.activate
    @pytest.mark.parametrize("de, para, mensagem", [
        ('"cargo"', '"funcao"', r"veio sem \['cargo'\]"),
        ("1º Secretário", "Primeiro-Secretário", "cargos desconhecidos"),
    ])
    def test_arquivo_fora_do_formato_nao_derruba_a_lista(self, mocker, de, para, mensagem):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/57/mesa", "camara_mesa/legislatura_01")
        registrar_api(f"{API}/51/mesa", "camara_mesa/no_results")
        _registrar_arquivo_das_mesas(de, para)

        with pytest.warns(UserWarning, match=mensagem) as avisos:
            df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=[57, 51])

        assert len(avisos) == 1  # a que falhou não é anunciada como inexistente
        assert set(df["id_legislatura"]) == {57}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cargos_do_arquivo_tem_os_codigos_da_api(self, mocker):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/57/mesa", "camara_mesa/legislatura_01")
        registrar_api(f"{API}/53/mesa", "camara_mesa/legislatura_02")

        df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=[57, 53])

        assert dict(zip(df["titulo"], df["cod_titulo"])) == _CODIGO_DO_CARGO

    @responses.activate
    def test_legislatura_inexistente_levanta_com_a_explicacao_da_api(self):
        registrar_404_camara(f"{API}/99/mesa")
        with pytest.raises(APIError, match="HTTP 404"):
            ScraperCamaraMesa(debug=False).raspar(id_legislatura=99)
