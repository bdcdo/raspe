"""Contratos offline das taxas de juros do Banco Central (``bcb.juros_*()``), com respostas reais do Olinda.

Os samples têm páginas de ``ITENS_NO_SAMPLE`` registros, e a fixture põe a base nesse tamanho.
"""

import json
import re
from typing import get_args

import pytest
import responses
from responses import matchers, registries

import raspe
from raspe.exceptions import APIError, ValidationError
from raspe.olinda_scraper import TAMANHO_DO_ENDERECO, OlindaAPIScraper
from raspe.schemas import (
    OutputBcbJurosDiarios,
    OutputBcbJurosMensais,
    OutputBcbJurosModalidades,
    OutputBcbJurosPeriodos,
)
from raspe.schemas.bcb_juros import ModalidadeMensal
from raspe.utils import API_OLINDA
from tests._helpers import amostra_api
from tests.fixtures.capture.bcb_juros import CARTAO, ITENS_NO_SAMPLE, JANEIRO, MAIO_E_JUNHO

RAIZ = f"{API_OLINDA}/taxaJuros/versao/v2/odata"
DIARIOS = f"{RAIZ}/ConsultaUnificada"
SEM_MENSAIS = "not startswith(codigoModalidade,'90')"
ORDENS = {
    "ConsultaUnificada": "InicioPeriodo,codigoModalidade,codigoSegmento,Posicao,cnpj8",
    "TaxasJurosMensalPorMes": "anoMes,Modalidade,Posicao,cnpj8",
    "ConsultaDatas": "inicioPeriodo,tipoModalidade",
}
FILTRO_CARTAO = (
    f"{SEM_MENSAIS} and InicioPeriodo ge '2017-06-01' and InicioPeriodo le '2017-06-01' "
    "and codigoModalidade eq '204101'"
)


@pytest.fixture(autouse=True)
def _paginas_do_sample(mocker):
    mocker.patch("time.sleep")
    mocker.patch.object(OlindaAPIScraper, "ITENS_POR_PAGINA", ITENS_NO_SAMPLE)


def registrar(rota: str, amostra: str | bytes, filtro: str | None, pagina: int = 1) -> None:
    """Registra uma página do Olinda, com a query exata."""
    query = {"$format": "json"}
    if filtro:
        query["$filter"] = filtro
    if rota in ORDENS:
        query |= {
            "$orderby": ORDENS[rota], "$top": str(ITENS_NO_SAMPLE), "$skip": str((pagina - 1) * (ITENS_NO_SAMPLE - 1)),
        }
    responses.add(
        responses.GET, f"{RAIZ}/{rota}",
        body=amostra if isinstance(amostra, bytes) else amostra_api(f"{amostra}.json"),
        content_type="application/json;charset=UTF-8;odata.metadata=minimal",
        match=[matchers.query_param_matcher(query)],
    )


class TestDiarios:
    @responses.activate(registry=registries.OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical_pagina_ate_a_incompleta(self):
        registrar("ConsultaUnificada", "bcb_juros_diarios/page_01", FILTRO_CARTAO)
        registrar("ConsultaUnificada", "bcb_juros_diarios/page_02", FILTRO_CARTAO, pagina=2)

        df = raspe.scraper("bcb").juros_diarios(**CARTAO)

        assert list(df.columns) == OutputBcbJurosDiarios.colunas()
        assert len(df) == 48
        # Os valores da linha 14 da Tabela 1 do artigo S1808-24322023000100214.
        taxas = df.set_index("cnpj8")[["taxa_juros_ao_mes", "taxa_juros_ao_ano"]]
        assert taxas.loc["27098060"].tolist() == [10.73, 239.70]
        assert taxas.loc["00000000"].tolist() == [11.73, 278.55]
        assert taxas.loc["60746948"].tolist() == [18.44, 662.23]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar(
            "ConsultaUnificada", "bcb_juros_diarios/single_page",
            f"{SEM_MENSAIS} and codigoModalidade eq '211204' and codigoSegmento eq '2'",
        )
        df = raspe.scraper("bcb").juros_diarios(codigo_modalidade=211204, codigo_segmento=2)
        assert len(df) == 24
        assert list(df.columns) == OutputBcbJurosDiarios.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar(
            "ConsultaUnificada", "bcb_juros_diarios/no_results",
            f"{SEM_MENSAIS} and InicioPeriodo ge '1990-01-01' and InicioPeriodo le '1990-12-31'",
        )
        df = raspe.scraper("bcb").juros_diarios(data_inicio="01/01/1990", data_fim="31/12/1990")
        assert df.empty
        assert list(df.columns) == OutputBcbJurosDiarios.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_listas_vao_numa_consulta_so(self):
        """Duas listas ao mesmo tempo, o nome em maiúsculas e a aspa simples dobrada."""
        registrar(
            "ConsultaUnificada", "bcb_juros_diarios/no_results",
            f"{SEM_MENSAIS} and (codigoModalidade eq '204101' or codigoModalidade eq '215101') "
            "and (contains(toupper(InstituicaoFinanceira),'ITAÚ') "
            "or contains(toupper(InstituicaoFinanceira),'D''OURO'))",
        )
        raspe.scraper("bcb").juros_diarios(
            codigo_modalidade=["204101", "215101", "204101"], instituicao_financeira=["itaú", "d'ouro"]
        )

    @responses.activate
    def test_espaco_vai_como_porcento_20(self):
        """Com o ``+``, o Olinda responde 400 ("Edm.Boolean and Edm.String are not compatible")."""
        responses.add(responses.GET, DIARIOS, body=amostra_api("bcb_juros_diarios/no_results.json"))
        raspe.scraper("bcb").juros_diarios(cnpj8="27098060")
        assert "+" not in responses.calls[0].request.url
        assert "%20and%20cnpj8%20eq%20%2727098060%27" in responses.calls[0].request.url

    @responses.activate
    def test_lista_vazia_nao_faz_pedido(self):
        df = raspe.scraper("bcb").juros_diarios(cnpj8=[])
        assert df.empty
        assert list(df.columns) == OutputBcbJurosDiarios.colunas()

    @responses.activate
    @pytest.mark.parametrize(("parametros", "motivo"), [
        ({}, "base inteira"),
        ({"codigo_segmento": "1"}, "base inteira"),
        ({"data_fim": "2026-12-31"}, "base inteira"),
        ({"codigo_modalidade": "903101"}, r"bcb\.juros_mensais"),
        ({"codigo_modalidade": "903202"}, r"bcb\.juros_mensais"),
        ({"codigo_modalidade": "cartão"}, "não é código de modalidade"),
        ({"cnpj8": "27.098.060/0001-45"}, "raiz do CNPJ"),
        ({"cnpj8": ["27098060", "0"]}, "raiz do CNPJ"),
        ({"codigo_segmento": "3"}, "codigo_segmento"),
        ({"modalidade": "204101"}, "codigo_modalidade"),
    ])
    def test_parametro_invalido_para_antes_do_pedido(self, parametros, motivo):
        with pytest.raises(ValidationError, match=motivo):
            raspe.scraper("bcb").juros_diarios(**parametros)

    @responses.activate(registry=registries.OrderedRegistry, assert_all_requests_are_fired=True)
    def test_pagina_final_so_com_o_registro_comum(self):
        ultimo = json.loads(amostra_api("bcb_juros_diarios/page_01.json"))["value"][-1:]
        registrar("ConsultaUnificada", "bcb_juros_diarios/page_01", FILTRO_CARTAO)
        registrar("ConsultaUnificada", json.dumps({"value": ultimo}).encode(), FILTRO_CARTAO, pagina=2)
        assert len(raspe.scraper("bcb").juros_diarios(**CARTAO)) == ITENS_NO_SAMPLE

    @responses.activate(registry=registries.OrderedRegistry, assert_all_requests_are_fired=True)
    @pytest.mark.parametrize("movimento", ["entrou", "saiu"])
    def test_base_que_muda_entre_as_paginas_avisa(self, movimento):
        """A página 2 que não começa no último registro da 1 mostra que as posições andaram."""
        pagina_1, pagina_2 = (
            json.loads(amostra_api(f"bcb_juros_diarios/{nome}.json"))["value"] for nome in ("page_01", "page_02")
        )
        itens = pagina_1[-2:-1] + pagina_2 if movimento == "entrou" else pagina_2[1:]
        registrar("ConsultaUnificada", "bcb_juros_diarios/page_01", FILTRO_CARTAO)
        registrar("ConsultaUnificada", json.dumps({"value": itens}).encode(), FILTRO_CARTAO, pagina=2)
        with pytest.warns(UserWarning, match="mudou durante a coleta"):
            raspe.scraper("bcb").juros_diarios(**CARTAO)

    @responses.activate
    def test_lista_que_nao_cabe_no_endereco_vai_em_partes(self):
        """O servidor responde 414 acima de cerca de 8 KB. Cada CNPJ vai uma vez só."""
        responses.add(responses.GET, DIARIOS, body=amostra_api("bcb_juros_diarios/no_results.json"))
        cnpjs = [f"{numero:08d}" for numero in range(500)]
        raspe.scraper("bcb").juros_diarios(cnpj8=cnpjs, codigo_modalidade=["204101", "215101"])
        enderecos = [chamada.request.url for chamada in responses.calls]
        assert len(enderecos) > 1
        assert max(map(len, enderecos)) <= TAMANHO_DO_ENDERECO + 1  # o "?"
        assert [c for url in enderecos for c in re.findall(r"cnpj8%20eq%20%27(\d{8})%27", url)] == cnpjs
        assert all("204101" in url and "215101" in url for url in enderecos)

    @responses.activate
    @pytest.mark.parametrize("debug", [True, False])
    def test_falha_na_pagina_2_interrompe(self, debug, tmp_path):
        """A página que falha não some do resultado, e sem ``debug`` a pasta sai."""
        registrar("ConsultaUnificada", "bcb_juros_diarios/page_01", FILTRO_CARTAO)
        responses.add(responses.GET, DIARIOS, status=500, body='/*{"codigo": 500, "mensagem": "Erro"}*/')
        with pytest.raises(APIError):
            raspe.scraper("bcb", debug=debug, download_path=str(tmp_path)).juros_diarios(**CARTAO)
        assert bool(list(tmp_path.rglob("*.json"))) == debug

    @responses.activate
    @pytest.mark.parametrize(("corpo", "status", "motivo"), [
        ('/*{\n  "codigo" : 400,\n  "mensagem" : "The types are not compatible."\n}*/', 400, "The types are not"),
        ("<html>Bad Request</html>", 400, "Bad Request"),
        ('{"valores": []}', 200, "não traz a lista 'value'"),
        ("<html>Manutenção</html>", 200, "não é JSON"),
    ])
    def test_resposta_inesperada_levanta_apierror(self, corpo, status, motivo):
        responses.add(responses.GET, DIARIOS, body=corpo, status=status)
        with pytest.raises(APIError, match=motivo):
            raspe.scraper("bcb").juros_diarios(cnpj8="27098060")


class TestMensais:
    @responses.activate(registry=registries.OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical_filtra_por_mes(self):
        filtro = "anoMes ge '2024-01' and anoMes le '2024-01'"
        registrar("TaxasJurosMensalPorMes", "bcb_juros_mensais/page_01", filtro)
        registrar("TaxasJurosMensalPorMes", "bcb_juros_mensais/page_02", filtro, pagina=2)
        df = raspe.scraper("bcb").juros_mensais(**JANEIRO)
        assert list(df.columns) == OutputBcbJurosMensais.colunas()
        assert len(df) == 39
        assert set(df["ano_mes"]) == {"2024-01"}
        assert set(df["modalidade"]) <= set(get_args(ModalidadeMensal))

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        nome = get_args(ModalidadeMensal)[0]
        registrar(
            "TaxasJurosMensalPorMes", "bcb_juros_mensais/single_page",
            f"Modalidade eq '{nome}' and cnpj8 eq '00360305'",
        )
        df = raspe.scraper("bcb").juros_mensais(cnpj8="00360305", modalidade=nome)
        assert set(df["instituicao_financeira"]) == {"CAIXA ECONOMICA FEDERAL"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar("TaxasJurosMensalPorMes", "bcb_juros_mensais/no_results", "anoMes le '1990-12'")
        df = raspe.scraper("bcb").juros_mensais(data_fim="1990-12-15")
        assert df.empty
        assert list(df.columns) == OutputBcbJurosMensais.colunas()


class TestModalidades:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self):
        registrar("ParametrosConsulta", "bcb_juros_modalidades/typical", None)
        df = raspe.scraper("bcb").juros_modalidades()
        assert list(df.columns) == OutputBcbJurosModalidades.colunas()
        assert len(df) == 29
        # As mensais do schema, que as taxas diárias recusam, são as da API.
        mensais = df[df["tipo_modalidade"] == "M"]
        assert set(mensais["modalidade"]) == set(get_args(ModalidadeMensal))
        assert set(mensais["codigo_modalidade"]) == set(df["codigo_modalidade"][
            df["codigo_modalidade"].str.startswith("90")])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar("ParametrosConsulta", "bcb_juros_modalidades/single_page", "codigoSegmento eq '2'")
        df = raspe.scraper("bcb").juros_modalidades(codigo_segmento="2")
        assert set(df["segmento"]) == {"Pessoa Jurídica"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar(
            "ParametrosConsulta", "bcb_juros_modalidades/no_results", "codigoSegmento eq '2' and tipoModalidade eq 'M'"
        )
        df = raspe.scraper("bcb").juros_modalidades(codigo_segmento="2", tipo_modalidade="M")
        assert df.empty
        assert list(df.columns) == OutputBcbJurosModalidades.colunas()


class TestPeriodos:
    @responses.activate(registry=registries.OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical(self):
        filtro = "inicioPeriodo ge '2017-05-01' and inicioPeriodo le '2017-06-30'"
        registrar("ConsultaDatas", "bcb_juros_periodos/page_01", filtro)
        registrar("ConsultaDatas", "bcb_juros_periodos/page_02", filtro, pagina=2)
        df = raspe.scraper("bcb").juros_periodos(**MAIO_E_JUNHO)
        assert list(df.columns) == OutputBcbJurosPeriodos.colunas()
        assert (df["tipo_modalidade"] == "M").sum() == 2
        assert not df.duplicated().any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        registrar("ConsultaDatas", "bcb_juros_periodos/single_page", "tipoModalidade eq 'D'")
        assert set(raspe.scraper("bcb").juros_periodos(tipo_modalidade="D")["tipo_modalidade"]) == {"D"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        registrar("ConsultaDatas", "bcb_juros_periodos/no_results", "inicioPeriodo le '1990-12-31'")
        df = raspe.scraper("bcb").juros_periodos(data_fim="1990-12-31")
        assert df.empty
        assert list(df.columns) == OutputBcbJurosPeriodos.colunas()


@pytest.mark.parametrize("falta", ["ordem", "id"])
def test_rota_paginada_sem_ordem_ou_sem_id_e_recusada(falta):
    """Sem ordenação estável, as páginas repetiriam e pulariam linhas; sem id, o registro comum sairia repetido."""
    from raspe.api_scraper import Rota

    with pytest.raises(TypeError, match="orderby"):
        type("Solta", (OlindaAPIScraper,), {
            "servico": "x", "versao": "v1", "coluna_id": None if falta == "id" else "x",
            "rotas": {None: Rota("/X", paginada=True, fixos={} if falta == "ordem" else {"$orderby": "x"})},
        })
