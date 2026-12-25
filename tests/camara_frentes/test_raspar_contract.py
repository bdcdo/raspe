"""Contratos offline das frentes parlamentares da Câmara.

Samples reais de ``tests/fixtures/capture/camara_frentes.py``.
"""

import pandas as pd
import pytest
import responses

from raspe.exceptions import APIError
from raspe.scrapers.camara_frentes import (
    ScraperCamaraFrentes,
    ScraperCamaraFrentesDetalhes,
    ScraperCamaraFrentesMembros,
)
from tests._helpers import registrar_404_camara, registrar_api, registrar_pagina_api

API = "https://dadosabertos.camara.leg.br/api/v2/frentes"


class TestFrentes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        registrar_pagina_api(API, "camara_frentes/page_01", 113, 1, idLegislatura="52")
        registrar_pagina_api(API, "camara_frentes/page_02", 113, 2, idLegislatura="52")

        df = ScraperCamaraFrentes(debug=False).raspar(id_legislatura=52)

        assert list(df.columns) == ScraperCamaraFrentes.schema_saida.colunas()
        assert len(df) == 113 and df["id"].is_unique and (df["id_legislatura"] == 52).all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_pagina_api(API, "camara_frentes/single_page", 99, idLegislatura="53")

        assert len(ScraperCamaraFrentes(debug=False).raspar(id_legislatura=53)) == 99

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar_pagina_api(API, "camara_frentes/no_results", 0, idLegislatura="51")

        df = ScraperCamaraFrentes(debug=False).raspar(id_legislatura=51)

        assert df.empty
        assert list(df.columns) == ScraperCamaraFrentes.schema_saida.colunas()


class TestFrentesDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_frentes(self, mocker):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/55703", "camara_frentes_detalhes/frente_01")
        registrar_api(f"{API}/52171", "camara_frentes_detalhes/frente_02")

        df = ScraperCamaraFrentesDetalhes(debug=False).raspar(id_frente=[55703, 52171])

        assert list(df.columns) == ScraperCamaraFrentesDetalhes.schema_saida.colunas()
        assert df["id_frente"].tolist() == df["id"].tolist() == [55703, 52171]
        assert df.loc[0, "coordenador_nome"] == "Duarte Jr."
        # Na frente antiga, o coordenador vem só com o nome.
        assert df.loc[1, "coordenador_nome"] == "Alexandre Cardoso" and df["coordenador_id"].isna().tolist() == [
            False, True
        ]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_api(f"{API}/55703", "camara_frentes_detalhes/frente_01")

        assert ScraperCamaraFrentesDetalhes(debug=False).raspar(id_frente=55703)["id_legislatura"].tolist() == [57]

    @responses.activate
    def test_frente_inexistente_levanta_com_a_explicacao_da_api(self):
        registrar_404_camara(f"{API}/1")
        with pytest.raises(APIError, match="HTTP 404"):
            ScraperCamaraFrentesDetalhes(debug=False).raspar(id_frente=1)


class TestFrentesMembros:
    """Não há busca vazia: frente inexistente responde 404, como nos detalhes."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_frentes(self, mocker):
        mocker.patch("time.sleep")
        registrar_api(f"{API}/55703/membros", "camara_frentes_membros/frente_01")
        registrar_api(f"{API}/52171/membros", "camara_frentes_membros/frente_02")

        df = ScraperCamaraFrentesMembros(debug=False).raspar(id_frente=[55703, 52171])

        assert list(df.columns) == ScraperCamaraFrentesMembros.schema_saida.colunas()
        assert df["id_frente"].value_counts().to_dict() == {55703: 197, 52171: 1}
        assert df.loc[0, "titulo"] == "Coordenador"
        # A frente da legislatura 52 só lista o coordenador, e a API o manda sem id e sem uri.
        antiga = df[df["id_frente"] == 52171].iloc[0]
        assert pd.isna(antiga["id"]) and pd.isna(antiga["uri"]) and antiga["nome"] == "Alexandre Cardoso"
        # A frente sem uri, juntada à com uri, não tira da coluna o dtype de texto.
        assert df["uri"].dtype == pd.Series(["texto"]).dtype

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_api(f"{API}/55703/membros", "camara_frentes_membros/frente_01")

        assert len(ScraperCamaraFrentesMembros(debug=False).raspar(id_frente=55703)) == 197
