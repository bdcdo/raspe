"""Contratos offline dos órgãos da Câmara: lista, detalhes e membros.

Samples reais de ``tests/fixtures/capture/camara_orgaos.py``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_orgaos import ScraperCamaraOrgaos, ScraperCamaraOrgaosDetalhes, ScraperCamaraOrgaosMembros
from tests._helpers import registrar_pagina_api, registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2/orgaos"
POR_ID = {"ordenarPor": "id", "ordem": "ASC"}


def _orgaos(amostra: str, total: int, pagina: int = 1, **params: str) -> None:
    registrar_pagina_api(API, "camara_orgaos", f"camara_orgaos/{amostra}", total, pagina, **POR_ID, **params)


def _membros(orgao: int, amostra: str, total: int, pagina: int = 1, **datas: str) -> None:
    registrar_pagina_api(
        f"{API}/{orgao}/membros", "camara_orgaos", f"camara_orgaos_membros/{amostra}", total, pagina, **datas
    )


class TestOrgaos:
    """Sem data, os órgãos sem data de fim; com data, os criados no período."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        cpis = {"codTipoOrgao": "4", "dataInicio": "1900-01-01", "dataFim": "2026-12-23"}
        _orgaos("page_01", 142, 1, **cpis)
        _orgaos("page_02", 142, 2, **cpis)

        df = ScraperCamaraOrgaos(debug=False).raspar(cod_tipo_orgao=4, data_inicio="1900-01-01", data_fim="2026-12-23")

        assert list(df.columns) == ScraperCamaraOrgaos.schema_saida.colunas()
        assert len(df) == 142 and df["id"].is_unique
        assert (df["tipo_orgao"] == "Comissão Parlamentar de Inquérito").all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _orgaos("single_page", 30, codTipoOrgao="2")

        df = ScraperCamaraOrgaos(debug=False).raspar(cod_tipo_orgao=2)

        assert len(df) == 30
        assert "CCJC" in df["sigla"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _orgaos("no_results", 0, codTipoOrgao="4")

        df = ScraperCamaraOrgaos(debug=False).raspar(cod_tipo_orgao=4)

        assert df.empty
        assert list(df.columns) == ScraperCamaraOrgaos.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sigla_vai_na_query(self):
        _orgaos("single_page", 30, sigla="CCJC,CFT")

        assert len(ScraperCamaraOrgaos(debug=False).raspar(sigla="CCJC,CFT")) == 30

    @responses.activate
    @pytest.mark.parametrize("datas", [{"data_inicio": "2023-01-01"}, {"data_fim": "2023-12-31"}])
    def test_sigla_com_datas_recusa_antes_de_pedir(self, datas):
        with pytest.raises(ValidationError, match="passe 'sigla' ou as datas"):
            ScraperCamaraOrgaos(debug=False).raspar(sigla="CCJC", **datas)


class TestDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_orgaos(self, mocker):
        mocker.patch("time.sleep")
        registrar_resposta_api(f"{API}/2003", "camara_orgaos", "camara_orgaos_detalhes/orgao_01")
        registrar_resposta_api(f"{API}/535409", "camara_orgaos", "camara_orgaos_detalhes/orgao_02")

        df = ScraperCamaraOrgaosDetalhes(debug=False).raspar(id_orgao=[2003, 535409])

        assert list(df.columns) == ScraperCamaraOrgaosDetalhes.schema_saida.colunas()
        assert df["id_orgao"].tolist() == df["id"].tolist() == [2003, 535409]
        assert df["data_fim"].tolist() == [None, "2001-06-13T00:00"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar_resposta_api(f"{API}/2003", "camara_orgaos", "camara_orgaos_detalhes/orgao_01")

        assert ScraperCamaraOrgaosDetalhes(debug=False).raspar(id_orgao=2003)["sigla"].tolist() == ["CCJC"]

    @responses.activate
    def test_orgao_inexistente_levanta_com_a_explicacao_da_api(self):
        responses.add(
            responses.GET, f"{API}/1", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            ScraperCamaraOrgaosDetalhes(debug=False).raspar(id_orgao=1)

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self):
        with pytest.raises(ValidationError, match="'id_orgao': parâmetro obrigatório ausente"):
            ScraperCamaraOrgaosDetalhes(debug=False).raspar()


class TestMembros:
    """Sem data, a API lista só os membros de hoje: o raspador exige ``data_inicio``."""

    PERIODO_2023 = {"dataInicio": "2023-02-01", "dataFim": "2023-12-31"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        _membros(2003, "page_01", 195, 1, **self.PERIODO_2023)
        _membros(2003, "page_02", 195, 2, **self.PERIODO_2023)

        df = ScraperCamaraOrgaosMembros(debug=False).raspar(
            id_orgao=2003, data_inicio="2023-02-01", data_fim="2023-12-31"
        )

        assert list(df.columns) == ScraperCamaraOrgaosMembros.schema_saida.colunas()
        assert len(df) == 195
        assert (df["id_orgao"] == 2003).all()
        assert "Presidente" in df["titulo"].tolist()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _membros(4, "single_page", 7, **self.PERIODO_2023)

        df = ScraperCamaraOrgaosMembros(debug=False).raspar(id_orgao=4, data_inicio="2023-02-01", data_fim="2023-12-31")

        assert len(df) == 7

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _membros(535409, "no_results", 0, dataInicio="2000-01-01", dataFim="2026-12-23")

        df = ScraperCamaraOrgaosMembros(debug=False).raspar(
            id_orgao=535409, data_inicio="2000-01-01", data_fim="2026-12-23"
        )

        assert df.empty
        assert list(df.columns) == ScraperCamaraOrgaosMembros.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_a_api_vai_ate_hoje(self):
        _membros(4, "single_page", 7, dataInicio="2023-02-01")

        assert len(ScraperCamaraOrgaosMembros(debug=False).raspar(id_orgao=4, data_inicio="2023-02-01")) == 7

    @responses.activate
    @pytest.mark.parametrize("parametros", [{"id_orgao": 2003}, {"id_orgao": 2003, "data_fim": "2023-12-31"}])
    def test_sem_data_inicio_recusa(self, parametros):
        with pytest.raises(ValidationError, match="precisa de 'data_inicio'"):
            ScraperCamaraOrgaosMembros(debug=False).raspar(**parametros)
