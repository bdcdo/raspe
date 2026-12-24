"""Contratos offline das legislaturas, dos líderes e da Mesa da Câmara.

Samples reais de ``tests/fixtures/capture/camara_legislaturas.py``.
"""

import json
import warnings

import pytest
import responses
from responses.matchers import query_param_matcher

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_legislaturas import ScraperCamaraLegislaturas, ScraperCamaraLideres, ScraperCamaraMesa
from tests._helpers import load_sample, registrar_pagina_api, registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2/legislaturas"
POR_ID = {"ordenarPor": "id", "ordem": "ASC"}
PASTA = "camara_legislaturas"


class TestLegislaturas:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_pagina_api(API, PASTA, "camara_legislaturas/single_page", 57, **POR_ID)

        df = ScraperCamaraLegislaturas(debug=False).raspar()

        assert list(df.columns) == ScraperCamaraLegislaturas.schema_saida.colunas()
        assert sorted(df["id"]) == list(range(1, 58)) and df["id_legislatura"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_vai_na_query(self):
        registrar_pagina_api(API, PASTA, "camara_legislaturas/data", 1, data="2010-05-05", **POR_ID)

        df = ScraperCamaraLegislaturas(debug=False).raspar(data="2010-05-05")

        assert df["id"].tolist() == [53]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_id(self):
        registrar_resposta_api(f"{API}/57", PASTA, "camara_legislaturas/legislatura")

        df = ScraperCamaraLegislaturas(debug=False).raspar(id_legislatura=57)

        assert df[["id_legislatura", "id", "data_inicio", "data_fim"]].values.tolist() == [
            [57, 57, "2023-02-01", "2027-01-31"]
        ]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_pagina_api(API, PASTA, "camara_legislaturas/no_results", 0, data="1500-01-01", **POR_ID)

        df = ScraperCamaraLegislaturas(debug=False).raspar(data="1500-01-01")

        assert df.empty
        assert list(df.columns) == ScraperCamaraLegislaturas.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_em_outro_formato_e_normalizada(self):
        registrar_pagina_api(API, PASTA, "camara_legislaturas/data", 1, data="2010-05-05", **POR_ID)

        assert ScraperCamaraLegislaturas(debug=False).raspar(data="05/05/2010")["id"].tolist() == [53]

    @responses.activate
    def test_dia_impossivel_recusa(self):
        with pytest.raises(ValidationError, match="data"):
            ScraperCamaraLegislaturas(debug=False).raspar(data="2010-02-30")


class TestLideres:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        for pagina in range(1, 7):
            registrar_pagina_api(f"{API}/53/lideres", PASTA, f"camara_lideres/page_{pagina:02d}", 536, pagina)

        df = ScraperCamaraLideres(debug=False).raspar(id_legislatura=53)

        assert list(df.columns) == ScraperCamaraLideres.schema_saida.colunas()
        assert len(df) == 536 and (df["id_legislatura"] == 53).all()
        assert {"Partido Político", "Governo na CD"} <= set(df["bancada_tipo"])
        assert dormir.call_count == 5

    @responses.activate(assert_all_requests_are_fired=True)
    def test_linha_repetida_pelo_cadastro_sai_uma_vez(self):
        corpo = json.loads(load_sample(PASTA, "camara_lideres/page_06.json"))
        corpo["dados"].append(corpo["dados"][0])
        responses.add(
            responses.GET, f"{API}/53/lideres", json=corpo, headers={"X-Total-Count": "37"},
            match=[query_param_matcher({"itens": "100", "pagina": "1"})],
        )

        with warnings.catch_warnings():
            warnings.simplefilter("error")
            df = ScraperCamaraLideres(debug=False).raspar(id_legislatura=53)

        assert len(df) == 36 and not df.duplicated().any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_pagina_api(f"{API}/51/lideres", PASTA, "camara_lideres/no_results", 0)

        df = ScraperCamaraLideres(debug=False).raspar(id_legislatura=51)

        assert df.empty
        assert list(df.columns) == ScraperCamaraLideres.schema_saida.colunas()


class TestMesa:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_legislaturas(self, mocker):
        mocker.patch("time.sleep")
        registrar_resposta_api(f"{API}/57/mesa", PASTA, "camara_mesa/legislatura_01")
        registrar_resposta_api(f"{API}/53/mesa", PASTA, "camara_mesa/legislatura_02")

        df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=[57, 53])

        assert list(df.columns) == ScraperCamaraMesa.schema_saida.colunas()
        assert df["id_legislatura"].value_counts().to_dict() == {53: 24, 57: 22}
        # A API manda o código do cargo como texto; a coluna é inteira.
        assert str(df["cod_titulo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_resposta_api(f"{API}/57/mesa", PASTA, "camara_mesa/legislatura_01")

        df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=57)

        assert len(df) == 22 and "2º Vice-Presidente" in df["titulo"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_resposta_api(f"{API}/51/mesa", PASTA, "camara_mesa/no_results")

        df = ScraperCamaraMesa(debug=False).raspar(id_legislatura=51)

        assert df.empty
        assert list(df.columns) == ScraperCamaraMesa.schema_saida.colunas()

    @responses.activate
    def test_legislatura_inexistente_levanta_com_a_explicacao_da_api(self):
        responses.add(
            responses.GET, f"{API}/99/mesa", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404"):
            ScraperCamaraMesa(debug=False).raspar(id_legislatura=99)
