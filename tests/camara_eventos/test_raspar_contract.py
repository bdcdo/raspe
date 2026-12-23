"""Contratos offline dos eventos da Câmara: lista, detalhes, deputados, órgãos e pauta.

Samples reais de ``tests/fixtures/capture/camara_eventos.py``.
"""

import json

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_eventos import (
    ScraperCamaraEventos,
    ScraperCamaraEventosDeputados,
    ScraperCamaraEventosDetalhes,
    ScraperCamaraEventosOrgaos,
    ScraperCamaraEventosPauta,
)
from tests._helpers import load_sample, registrar_pagina_api, registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2"
POR_ID = {"ordenarPor": "id", "ordem": "ASC"}
JUNHO = {"dataInicio": "2024-06-01", "dataFim": "2024-06-30"}
COMISSOES = {"codTipoOrgao": "2", "dataInicio": "2024-06-01", "dataFim": "2024-06-15"}
CMULHER = 537870


def _eventos(caminho: str, amostra: str, total: int, pagina: int = 1, **params: str) -> None:
    registrar_pagina_api(
        f"{API}{caminho}", "camara_eventos", f"camara_eventos/{amostra}", total, pagina, **POR_ID, **params
    )


def _por_evento(evento: int, tabela: str, amostra: str) -> None:
    sufixo = f"/{tabela}" if tabela != "detalhes" else ""
    registrar_resposta_api(f"{API}/eventos/{evento}{sufixo}", "camara_eventos", f"camara_eventos_{tabela}/{amostra}")


class TestEventos:
    """O total da API conta vínculos entre evento e órgão; a tabela sai em pares (evento, órgão) sem repetição."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao_um_par_por_orgao(self, mocker):
        dormir = mocker.patch("time.sleep")
        _eventos("/eventos", "page_01", 160, 1, **COMISSOES)
        _eventos("/eventos", "page_02", 160, 2, **COMISSOES)

        df = ScraperCamaraEventos(debug=False).raspar(cod_tipo_orgao=2, data_inicio="2024-06-01", data_fim="2024-06-15")

        assert list(df.columns) == ScraperCamaraEventos.schema_saida.colunas()
        # 160 vínculos, com 2 repetidos pelo cadastro: 158 pares, de 146 eventos.
        assert len(df) == 158 and df["id"].nunique() == 146
        assert not df.duplicated(["id", "orgao_id"]).any()
        conjunta = df[df["id"] == 73293]
        assert sorted(conjunta["orgao_sigla"]) == ["CDE", "CLP", "CMADS", "CSAUDE"]
        assert (df.loc[df["id"] == 73020, "orgao_sigla"] == "CMULHER").sum() == 1
        assert df["id_deputado"].isna().all() and df["id_orgao"].isna().all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_total_diferente_dos_vinculos_avisa(self, mocker):
        mocker.patch("time.sleep")
        _eventos("/eventos", "page_01", 161, 1, **COMISSOES)
        _eventos("/eventos", "page_02", 161, 2, **COMISSOES)

        with pytest.warns(UserWarning, match="informou 161 registros.*trouxeram 160"):
            ScraperCamaraEventos(debug=False).raspar(cod_tipo_orgao=2, data_inicio="2024-06-01", data_fim="2024-06-15")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_orgao_so_o_orgao_pedido(self):
        # 14 linhas, 9 eventos: os 4 conjuntos vêm duas vezes, com os dois órgãos em cada vez, e a 73020 também.
        _eventos(f"/orgaos/{CMULHER}/eventos", "orgao", 14, **JUNHO)

        df = ScraperCamaraEventos(debug=False).raspar(id_orgao=CMULHER, data_inicio="2024-06-01", data_fim="2024-06-30")

        assert len(df) == 9 and df["id"].is_unique
        assert (df["id_orgao"] == CMULHER).all() and (df["orgao_id"] == CMULHER).all()
        assert 73136 in df["id"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_orgao_sem_o_orgao_pedido_na_lista_fica_o_id_dele(self):
        # Caso não visto ao vivo: o evento que a API liga ao órgão sem listá-lo em `orgaos`.
        evento = json.loads(load_sample("camara_eventos", "camara_eventos/orgao.json"))["dados"][0]
        responses.add(
            responses.GET, f"{API}/orgaos/999/eventos", headers={"X-Total-Count": "1"},
            json={"dados": [evento]},
        )

        df = ScraperCamaraEventos(debug=False).raspar(id_orgao=999, data_inicio="2024-06-01")

        assert df["orgao_id"].tolist() == [999] and df["orgao_sigla"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_orgao_o_tipo_de_evento_vai_como_id_tipo_evento(self):
        _eventos(f"/orgaos/{CMULHER}/eventos", "orgao", 14, idTipoEvento="120", **JUNHO)

        df = ScraperCamaraEventos(debug=False).raspar(
            id_orgao=CMULHER, cod_tipo_evento=120, data_inicio="2024-06-01", data_fim="2024-06-30"
        )

        assert len(df) == 9

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_deputado(self):
        _eventos("/deputados/74041/eventos", "deputado", 34, **JUNHO)

        df = ScraperCamaraEventos(debug=False).raspar(
            id_deputado=74041, data_inicio="2024-06-01", data_fim="2024-06-30"
        )

        assert len(df) == 29
        assert (df["id_deputado"] == 74041).all() and df["id_orgao"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _eventos("/eventos", "no_results", 0, codSituacao="3", **JUNHO)

        df = ScraperCamaraEventos(debug=False).raspar(cod_situacao=3, data_inicio="2024-06-01", data_fim="2024-06-30")

        assert df.empty
        assert list(df.columns) == ScraperCamaraEventos.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_data_fim_vai_sem_data_fim(self):
        _eventos("/deputados/74041/eventos", "deputado", 34, dataInicio="2024-06-01")

        assert len(ScraperCamaraEventos(debug=False).raspar(id_deputado=74041, data_inicio="2024-06-01")) == 29

    @responses.activate
    @pytest.mark.parametrize("parametros", [{}, {"data_fim": "2024-06-30"}, {"id_orgao": 2003}])
    def test_sem_data_inicio_recusa(self, parametros):
        with pytest.raises(ValidationError, match="precisa de 'data_inicio'"):
            ScraperCamaraEventos(debug=False).raspar(**parametros)

    @responses.activate
    @pytest.mark.parametrize("parametros", [
        {"id_deputado": 74041, "cod_tipo_evento": 120},
        {"id_orgao": 2003, "cod_situacao": 8},
        {"id_orgao": 2003, "cod_tipo_orgao": 2},
    ])
    def test_filtro_que_a_rota_nao_aceita_recusa(self, parametros):
        with pytest.raises(ValidationError, match="não aceita"):
            ScraperCamaraEventos(debug=False).raspar(data_inicio="2024-06-01", **parametros)


class TestDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_eventos(self, mocker):
        mocker.patch("time.sleep")
        _por_evento(73020, "detalhes", "evento_01")
        _por_evento(73166, "detalhes", "evento_02")

        df = ScraperCamaraEventosDetalhes(debug=False).raspar(id_evento=[73020, 73166])

        assert list(df.columns) == ScraperCamaraEventosDetalhes.schema_saida.colunas()
        assert df["id_evento"].tolist() == df["id"].tolist() == [73020, 73166]
        assert [o["sigla"] for o in df.loc[0, "orgaos"]] == ["CMULHER"]
        assert df.loc[1, "local_externo"] == "Câmara Municipal de São Paulo"
        assert df.loc[1, "requerimentos"][0]["titulo"] == "REQ 123/2024 CE"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _por_evento(73020, "detalhes", "evento_01")

        df = ScraperCamaraEventosDetalhes(debug=False).raspar(id_evento=73020)

        assert df["data_hora_inicio"].tolist() == ["2024-06-03T14:00"]

    @responses.activate
    def test_evento_inexistente_levanta_com_a_explicacao_da_api(self):
        responses.add(
            responses.GET, f"{API}/eventos/1", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            ScraperCamaraEventosDetalhes(debug=False).raspar(id_evento=1)

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self):
        with pytest.raises(ValidationError, match="'id_evento': parâmetro obrigatório ausente"):
            ScraperCamaraEventosDetalhes(debug=False).raspar()


class TestDeputados:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_eventos(self, mocker):
        mocker.patch("time.sleep")
        _por_evento(72163, "deputados", "evento")
        _por_evento(72293, "deputados", "no_results")

        df = ScraperCamaraEventosDeputados(debug=False).raspar(id_evento=[72163, 72293])

        assert list(df.columns) == ScraperCamaraEventosDeputados.schema_saida.colunas()
        assert len(df) == 104 and df["id"].is_unique
        assert (df["id_evento"] == 72163).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _por_evento(72163, "deputados", "evento")

        assert len(ScraperCamaraEventosDeputados(debug=False).raspar(id_evento=72163)) == 104

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _por_evento(72293, "deputados", "no_results")

        df = ScraperCamaraEventosDeputados(debug=False).raspar(id_evento=72293)

        assert df.empty
        assert list(df.columns) == ScraperCamaraEventosDeputados.schema_saida.colunas()


class TestOrgaos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_eventos(self, mocker):
        mocker.patch("time.sleep")
        _por_evento(72163, "orgaos", "evento_01")
        _por_evento(73293, "orgaos", "evento_02")

        df = ScraperCamaraEventosOrgaos(debug=False).raspar(id_evento=[72163, 73293])

        assert list(df.columns) == ScraperCamaraEventosOrgaos.schema_saida.colunas()
        assert df["id_evento"].tolist() == [72163] + [73293] * 4
        assert df["sigla"].tolist() == ["CCJC", "CLP", "CMADS", "CSAUDE", "CDE"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _por_evento(72163, "orgaos", "evento_01")

        assert ScraperCamaraEventosOrgaos(debug=False).raspar(id_evento=72163)["id"].tolist() == [2003]


class TestPauta:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_eventos(self, mocker):
        mocker.patch("time.sleep")
        _por_evento(72163, "pauta", "evento")
        _por_evento(73020, "pauta", "no_results")

        df = ScraperCamaraEventosPauta(debug=False).raspar(id_evento=[72163, 73020])

        assert len(df) == 17 and (df["id_evento"] == 72163).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        _por_evento(72163, "pauta", "evento")

        df = ScraperCamaraEventosPauta(debug=False).raspar(id_evento=72163)

        assert list(df.columns) == ScraperCamaraEventosPauta.schema_saida.colunas()
        # A ordem não é chave: a pauta tem dois itens 5.
        assert len(df) == 17 and df["ordem"].tolist()[4:6] == [5, 5]
        primeiro = df.iloc[0]
        assert (primeiro["proposicao_id"], primeiro["relator_nome"]) == (2357149, "Covatti Filho")
        # A API manda o número do projeto relacionado como texto; a coluna é inteira.
        assert primeiro["proposicao_relacionada_numero"] == 1366
        assert str(df["proposicao_relacionada_numero"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _por_evento(73020, "pauta", "no_results")

        df = ScraperCamaraEventosPauta(debug=False).raspar(id_evento=73020)

        assert df.empty
        assert list(df.columns) == ScraperCamaraEventosPauta.schema_saida.colunas()
