"""Contratos offline do cadastro de servidores do Senado (API administrativa).

Samples reais, de ``tests/fixtures/capture/senado_servidores.py``, com os nomes de pessoas
trocados por fictícios. O filtro que não acha nada e a matrícula fora da lista respondem 404
sem corpo, simulado aqui; as listas sem filtro vazias também são simuladas, menos a do
exercício provisório, que veio vazia de verdade.
"""

import pandas as pd
import pytest
import responses

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import ScraperError, ValidationError
from raspe.scrapers.senado_servidores import (
    ScraperSenadoEstagiarios,
    ScraperSenadoServidores,
    ScraperSenadoServidoresAposentados,
    ScraperSenadoServidoresAtivos,
    ScraperSenadoServidoresCedidosAoSenado,
    ScraperSenadoServidoresCedidosPeloSenado,
    ScraperSenadoServidoresExonerados,
    ScraperSenadoServidoresPensionistas,
    ScraperSenadoServidoresReferencias,
)
from tests._helpers import registrar_api, registrar_csv_api

SERVIDORES = f"{API_SENADO_ADM}/v1/servidores"
CADASTRO = f"{SERVIDORES}/servidores"
DATA_VAZIA = {"statusCode": 200, "data": []}


def _registrar(url: str, amostra: str, **params: str) -> None:
    registrar_api(url, "senado_servidores", amostra, **params)


def _registrar_csv(url: str, amostra: str) -> None:
    registrar_csv_api(url, "senado_servidores", amostra)


def _registrar_404_sem_corpo(url: str) -> None:
    responses.add(responses.GET, url, status=404, body=b"")


class TestServidores:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoServidores(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_cadastro_inteiro(self, scraper):
        _registrar(CADASTRO, "senado_servidores/typical")

        df = scraper.raspar()

        assert list(df.columns) == scraper.schema_saida.colunas()
        assert len(df) == 8 and df["sequencial"].is_unique and df["recorte"].isna().all()
        assert df.loc[0, ["vinculo", "situacao", "ano_admissao"]].tolist() == ["COMISSIONADO", "DESLIGADO", 2011]
        # O cargo e a função nulos chegam como nulo, e não como objeto.
        assert pd.isna(df.loc[0, "cargo_nome"]) and pd.isna(df.loc[0, "funcao_codigo"])
        assert {"para SF", "pelo SF"} <= set(df["cedido_tipo_cessao"].dropna())
        assert str(df["funcao_codigo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_filtros(self, scraper):
        _registrar(
            CADASTRO, "senado_servidores/filtrado",
            tipoVinculoEquals="EFETIVO", situacaoEquals="ATIVO", cargoEquals="ADVOGADO", lotacaoEquals="NASSEM",
        )

        df = scraper.raspar(vinculo="EFETIVO", situacao="ATIVO", cargo=" ADVOGADO ", lotacao="NASSEM")

        assert (df[["cargo_nome", "situacao", "lotacao_sigla"]] == ["ADVOGADO", "ATIVO", "NASSEM"]).all().all()
        assert len(df) == 4

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(("caminho", "formato"), [("", "json"), ("/csv", "csv")])
    def test_no_results_filtro_sem_registro(self, scraper, caminho, formato):
        _registrar_404_sem_corpo(CADASTRO + caminho)

        df = scraper.raspar(situacao="INATIVO", formato=formato)

        assert df.empty and list(df.columns) == scraper.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(
        ("params", "caminho", "amostra"), [({}, "", "typical"), ({"recorte": "ativos"}, "/ativos", "ativos")]
    )
    def test_csv_igual_ao_json_menos_o_codigo_da_funcao(self, scraper, params, caminho, amostra):
        _registrar(CADASTRO + caminho, f"senado_servidores/{amostra}")
        _registrar_csv(f"{CADASTRO}{caminho}/csv", f"senado_servidores/{amostra}")

        em_json = scraper.raspar(**params)
        em_csv = scraper.raspar(**params, formato="csv")

        assert em_json["funcao_codigo"].notna().any() and em_csv["funcao_codigo"].isna().all()
        pd.testing.assert_frame_equal(em_csv.drop(columns="funcao_codigo"), em_json.drop(columns="funcao_codigo"))

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_recortes_faz_uma_consulta_por_recorte(self, scraper, mocker):
        mocker.patch("time.sleep")
        for recorte in ("ativos", "inativos"):
            _registrar(f"{CADASTRO}/{recorte}", "senado_servidores/ativos")

        df = scraper.raspar(recorte=["ativos", "inativos"])

        assert df["recorte"].unique().tolist() == ["ativos", "inativos"]

    def test_recorte_recusa_filtro_que_a_api_ignoraria(self, scraper):
        with pytest.raises(ValidationError, match="cargo"):
            scraper.raspar(recorte="ativos", cargo="ADVOGADO")

    @pytest.mark.parametrize("params", [{"recorte": "aposentados"}, {"situacao": "ativo"}, {"cargo": " "}])
    def test_valor_invalido_levanta_erro(self, scraper, params):
        with pytest.raises(ValidationError, match=next(iter(params))):
            scraper.raspar(**params)


class TestAposentados:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoServidoresAposentados(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_os_dois_vinculos(self, scraper, mocker):
        mocker.patch("time.sleep")
        for vinculo in ("efetivos", "comissionados"):
            _registrar(f"{SERVIDORES}/aposentados-{vinculo}", f"senado_servidores_aposentados/{vinculo}")

        df = scraper.raspar(vinculo=["efetivos", "comissionados"])

        assert list(df.columns) == scraper.schema_saida.colunas()
        assert df["vinculo"].value_counts().to_dict() == {"efetivos": 4, "comissionados": 4}
        assert df[["matricula_efetivo", "matricula_comissionado"]].isna().all().all()

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(("vinculo", "matricula"), [("efetivo", 38511), ("comissionado", 141796)])
    def test_single_page_por_matricula(self, scraper, vinculo, matricula):
        parametro = f"matricula_{vinculo}"
        _registrar(f"{SERVIDORES}/aposentados-{vinculo}s/{matricula}", f"senado_servidores_aposentados/{parametro}")

        df = scraper.raspar(**{parametro: matricula})

        assert df[[parametro, "matricula"]].values.tolist() == [[matricula, matricula]]
        assert df["vinculo"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_matricula_fora_da_lista(self, scraper):
        _registrar_404_sem_corpo(f"{SERVIDORES}/aposentados-comissionados/38511")

        df = scraper.raspar(matricula_comissionado=38511)

        assert df.empty and list(df.columns) == scraper.schema_saida.colunas()

    def test_sem_parametro_levanta_erro(self, scraper):
        with pytest.raises(ValidationError, match="vinculo"):
            scraper.raspar()


class TestCedidosAoSenado:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoServidoresCedidosAoSenado(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_so_para_senado_traz_o_orgao_de_origem(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(f"{SERVIDORES}/cedidos/para-senado", "senado_servidores_cedidos_ao_senado/para_senado")
        _registrar(f"{SERVIDORES}/cedidos/infraero-para-senado", "senado_servidores_cedidos_ao_senado/infraero")

        df = scraper.raspar(grupo=["cedidos/para-senado", "cedidos/infraero-para-senado"])

        assert list(df.columns) == scraper.schema_saida.colunas()
        com_origem = df["orgao_origem"].notna()
        assert com_origem.tolist() == (df["grupo"] == "cedidos/para-senado").tolist()
        assert com_origem.sum() == 4 and len(df) == 8

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_exercicio_provisorio(self, scraper):
        _registrar(f"{SERVIDORES}/exercicio-provisorio", "senado_servidores_cedidos_ao_senado/exercicio_provisorio")

        df = scraper.raspar(grupo="exercicio-provisorio")

        assert df.empty and list(df.columns) == scraper.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_exercicio_provisorio_sem_um_campo_levanta_erro(self, scraper):
        """Os campos dele vêm do cabeçalho do CSV: se faltar um no JSON, a coleta não passa calada."""
        responses.add(
            responses.GET, f"{SERVIDORES}/exercicio-provisorio",
            json={"statusCode": 200, "data": [{"nome": "PESSOA FICTÍCIA 1", "matricula": 1, "inicio": "01/01/2027"}]},
        )

        with pytest.raises(ScraperError, match="data_exercicio"):
            scraper.raspar(grupo="exercicio-provisorio")

    def test_sem_grupo_levanta_erro(self, scraper):
        with pytest.raises(ValidationError, match="grupo"):
            scraper.raspar()


class TestPensionistas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoServidoresPensionistas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv_igual_ao_json(self, scraper):
        url = f"{SERVIDORES}/pensionistas"
        _registrar(url, "senado_servidores_pensionistas/typical")
        _registrar_csv(f"{url}/csv", "senado_servidores_pensionistas/typical")

        em_json = scraper.raspar()
        em_csv = scraper.raspar(formato="csv")

        assert list(em_json.columns) == scraper.schema_saida.colunas()
        assert len(em_json) == 5 and em_json["funcao_codigo"].notna().sum() == 1
        pd.testing.assert_frame_equal(em_csv, em_json)


class TestReferencias:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoServidoresReferencias(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_as_duas_listas(self, scraper, mocker):
        mocker.patch("time.sleep")
        for tabela in ("cargos", "lotacoes"):
            _registrar(f"{SERVIDORES}/{tabela}", f"senado_servidores_referencias/{tabela}")

        df = scraper.raspar(tabela=["cargos", "lotacoes"])

        assert list(df.columns) == scraper.schema_saida.colunas()
        assert df["sigla"].notna().tolist() == (df["tabela"] == "lotacoes").tolist()

    def test_sem_tabela_levanta_erro(self, scraper):
        with pytest.raises(ValidationError, match="tabela"):
            scraper.raspar()


@responses.activate(assert_all_requests_are_fired=True)
def test_ativos_typical():
    _registrar(SERVIDORES, "senado_servidores_ativos/typical")
    scraper = ScraperSenadoServidoresAtivos(debug=False)

    df = scraper.raspar()

    assert list(df.columns) == scraper.schema_saida.colunas()
    assert "SERVIDOR EM FÉRIAS" in df["afastamento"].tolist()
    # A hierarquia fica na célula, do Senado (nível 1) até a unidade.
    for hierarquia in df["hierarquia_completa"]:
        assert [degrau["nivel"] for degrau in hierarquia] == list(range(1, len(hierarquia) + 1))


@responses.activate(assert_all_requests_are_fired=True)
def test_cedidos_pelo_senado_typical():
    _registrar(f"{SERVIDORES}/cedidos/pelo-senado", "senado_servidores_cedidos_pelo_senado/typical")
    scraper = ScraperSenadoServidoresCedidosPeloSenado(debug=False)

    df = scraper.raspar()

    assert list(df.columns) == scraper.schema_saida.colunas()
    assert df.loc[0, ["matricula", "orgao"]].tolist() == [105081, "CÂMARA DOS DEPUTADOS"]


@responses.activate(assert_all_requests_are_fired=True)
def test_exonerados_typical():
    _registrar(f"{SERVIDORES}/exonerados", "senado_servidores_exonerados/typical")
    scraper = ScraperSenadoServidoresExonerados(debug=False)

    df = scraper.raspar()

    assert list(df.columns) == scraper.schema_saida.colunas()
    assert set(df["forma_vacancia"]) == {"EXONERAÇÃO", "EXONERAÇÃO A PEDIDO"}
    assert df["data_vacancia"].str.fullmatch(r"\d{2}/\d{2}/\d{4}").all()


@responses.activate(assert_all_requests_are_fired=True)
def test_estagiarios_typical():
    _registrar(f"{API_SENADO_ADM}/v1/colaboradores/estagiarios", "senado_estagiarios/typical")
    scraper = ScraperSenadoEstagiarios(debug=False)

    df = scraper.raspar()

    assert list(df.columns) == scraper.schema_saida.colunas()
    assert df.loc[0, ["curso", "sigla_orgao"]].tolist() == ["Processos Gerenciais", "NGCTI"]


@pytest.mark.parametrize(
    ("classe", "caminho", "params", "corpo"),
    [
        (ScraperSenadoServidoresAtivos, "servidores", {}, DATA_VAZIA),
        (ScraperSenadoServidoresCedidosPeloSenado, "servidores/cedidos/pelo-senado", {}, DATA_VAZIA),
        (ScraperSenadoServidoresExonerados, "servidores/exonerados", {}, DATA_VAZIA),
        (ScraperSenadoEstagiarios, "colaboradores/estagiarios", {}, DATA_VAZIA),
        (ScraperSenadoServidoresPensionistas, "servidores/pensionistas", {}, []),
        (ScraperSenadoServidoresReferencias, "servidores/cargos", {"tabela": "cargos"}, []),
    ],
    ids=lambda valor: valor.__name__ if isinstance(valor, type) else "",
)
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_lista_vazia(classe, caminho, params, corpo):
    responses.add(responses.GET, f"{API_SENADO_ADM}/v1/{caminho}", json=corpo)
    scraper = classe(debug=False)

    df = scraper.raspar(**params)

    assert df.empty and list(df.columns) == scraper.schema_saida.colunas()
