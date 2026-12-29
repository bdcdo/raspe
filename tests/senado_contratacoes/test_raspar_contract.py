"""Contratos offline das listas de contratações do Senado (API administrativa).

Samples reais, de ``tests/fixtures/capture/senado_contratacoes.py``. A busca sem
resultado responde 404 sem corpo (412 nas contratações diretas), simulada aqui.
"""

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import APIError, ValidationError
from raspe.schemas import (
    OutputSenadoAtasNotas,
    OutputSenadoContratacoesDiretas,
    OutputSenadoContratos,
    OutputSenadoEmpresasContratadas,
    OutputSenadoLicitacoes,
    OutputSenadoLicitacoesConvocacoes,
    OutputSenadoLicitacoesCredenciamentos,
)
from raspe.scrapers.senado_contratacoes import (
    ScraperSenadoAtasRegistroPreco,
    ScraperSenadoContratacoesDiretas,
    ScraperSenadoContratos,
    ScraperSenadoEmpresasContratadas,
    ScraperSenadoLicitacoes,
    ScraperSenadoLicitacoesConvocacoes,
    ScraperSenadoLicitacoesCredenciamentos,
    ScraperSenadoNotasEmpenho,
)
from tests._helpers import registrar_404_senado_adm, registrar_api, registrar_csv_api

RAIZ = f"{API_SENADO_ADM}/v1"

# (tabela, lista na API) das duas com os mesmos campos.
ATAS_E_NOTAS = [
    (ScraperSenadoAtasRegistroPreco, "atas_registro_preco"),
    (ScraperSenadoNotasEmpenho, "notas_empenho"),
]


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


def _registrar(caminho: str, amostra: str, **params: str) -> None:
    registrar_api(f"{RAIZ}/{caminho}", amostra, **params)


def _registrar_vazia(caminho: str, **params: str) -> None:
    registrar_404_senado_adm(f"{RAIZ}/{caminho}", **params)


def _registrar_recusa(caminho: str, http: int, **params: str) -> None:
    """A resposta HTTP ``http`` sem corpo, só para a query ``params``."""
    responses.add(responses.GET, f"{RAIZ}/{caminho}", status=http, body=b"",
                  match=[matchers.query_param_matcher(params)])


def _registrar_csv(caminho: str, tabela: str, **params: str) -> None:
    registrar_csv_api(f"{RAIZ}/{caminho}/csv", f"{tabela}/typical", **params)


def _comparar_csv(df_csv, df_json, so_no_json: set[str]) -> None:
    """O CSV traz as mesmas linhas e valores do JSON, com ``so_no_json`` nulas."""
    assert list(df_csv.columns) == list(df_json.columns) and len(df_csv) == len(df_json) > 0
    assert {coluna for coluna in df_csv if df_csv[coluna].isna().all() and df_json[coluna].notna().any()} == so_no_json
    comuns = [coluna for coluna in df_csv if coluna not in so_no_json]
    nulo = "(nulo)"
    assert df_csv[comuns].astype(object).fillna(nulo).equals(df_json[comuns].astype(object).fillna(nulo))


class TestContratos:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoContratos(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_sem_status_pede_tambem_os_encerrados(self, scraper):
        """Sem o filtro, a API omitiria os encerrados: o padrão faz uma consulta por situação."""
        for status, amostra in (("VIGENTE", "typical"), ("EM_RENOVACAO", "em_renovacao"), ("ENCERRADO", "encerrado")):
            _registrar("contratacoes/contratos", f"senado_contratos/{amostra}", statusContratoParam=status)

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoContratos.colunas()
        assert df["status"].drop_duplicates().tolist() == ["VIGENTE", "EM_RENOVACAO", "ENCERRADO"]
        assert df["id"].is_unique and str(df["ind_mao_de_obra"].dtype) == "boolean"
        tim = df[df["id"] == 541].iloc[0]
        assert tim[["empresa_nome", "sub_especie_sigla", "unidade_gestora_sigla"]].tolist() == [
            "TIM CELULAR S/A", "CT", "SF"
        ]
        assert tim["orgaos_gestores"][0]["sigla"] == "COPEGE" and pd.isna(tim["licitacao_numero"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_todos_os_filtros(self, scraper):
        _registrar(
            "contratacoes/contratos", "senado_contratos/em_renovacao", statusContratoParam="EM_RENOVACAO",
            anoEquals="2021", numeroContains="0104", nomeFornecedorContains="SOS", cnpjCpfEquals="04744134000178",
            subEspecieSiglaEquals="CT", objetoDescricaoContains="Plataforma", maoDeObraEquals="False",
            obraEngenhariaEquals="False",
        )

        df = scraper.raspar(
            status="EM_RENOVACAO", ano=2021, numero="0104", fornecedor="SOS", cnpj_cpf="04.744.134/0001-78",
            sub_especie="ct", objeto="Plataforma", mao_de_obra=False, obra_engenharia=False,
        )

        assert df[["status", "id"]].values.tolist() == [["EM_RENOVACAO", 5779]]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv(self, scraper):
        _registrar("contratacoes/contratos", "senado_contratos/typical", statusContratoParam="VIGENTE")
        _registrar_csv("contratacoes/contratos", "senado_contratos", statusContratoParam="VIGENTE")

        _comparar_csv(
            scraper.raspar(status="VIGENTE", formato="csv"), scraper.raspar(status="VIGENTE"),
            {"licitacao_modalidade", "empresa_cpf_cnpj", "processo_principal", "sub_especie_sigla",
             "unidade_gestora_sigla", "orgaos_gestores"},
        )

    @pytest.mark.parametrize("formato", ["json", "csv"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper, formato):
        """Sem contrato, cada situação responde 404 sem corpo."""
        final = "/csv" if formato == "csv" else ""
        for status in ("VIGENTE", "EM_RENOVACAO", "ENCERRADO"):
            _registrar_vazia(f"contratacoes/contratos{final}", statusContratoParam=status, anoEquals="1900")

        df = scraper.raspar(ano=1900, formato=formato)

        assert df.empty and list(df.columns) == OutputSenadoContratos.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_situacao_que_falha_interrompe_a_busca_sem_status(self, scraper):
        """Seguir sem os encerrados devolveria a lista cortada que a API daria sem o filtro."""
        _registrar("contratacoes/contratos", "senado_contratos/typical", statusContratoParam="VIGENTE")
        _registrar("contratacoes/contratos", "senado_contratos/em_renovacao", statusContratoParam="EM_RENOVACAO")
        _registrar_recusa("contratacoes/contratos", 400, statusContratoParam="ENCERRADO")

        with pytest.raises(APIError, match="HTTP 400"):
            scraper.raspar()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cnpj_com_letras_vai_em_maiusculas_e_sem_pontuacao(self, scraper):
        _registrar_vazia("contratacoes/contratos", statusContratoParam="VIGENTE", cnpjCpfEquals="12ABC34501DE35")

        assert scraper.raspar(status="VIGENTE", cnpj_cpf="12.abc.345/01de-35").empty

    @pytest.mark.parametrize("cnpj_cpf", ["123.***.***-45", "33736327", "4744134000178", 4744134000178, "."])
    def test_cnpj_cpf_incompleto_levanta(self, scraper, cnpj_cpf):
        """A API responderia com uma busca vazia, como se o fornecedor não tivesse contrato."""
        with pytest.raises(ValidationError, match="cnpj_cpf"):
            scraper.raspar(cnpj_cpf=cnpj_cpf)

    def test_status_desconhecido_levanta(self, scraper):
        with pytest.raises(ValidationError, match="status"):
            scraper.raspar(status="VENCIDO")


class TestAtasENotas:
    @pytest.mark.parametrize(("classe", "lista"), ATAS_E_NOTAS)
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_com_as_duas_situacoes(self, classe, lista):
        tabela = classe.nome.lower()
        _registrar(f"contratacoes/{lista}", f"{tabela}/vigente", status="VIGENTE")
        _registrar(f"contratacoes/{lista}", f"{tabela}/typical", status="ENCERRADO")

        df = classe(debug=False).raspar()

        assert list(df.columns) == OutputSenadoAtasNotas.colunas()
        assert df["status"].drop_duplicates().tolist() == ["VIGENTE", "ENCERRADO"]
        assert df["id"].is_unique and df["empresa_nome"].notna().all()

    @pytest.mark.parametrize(("classe", "lista"), ATAS_E_NOTAS)
    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_todos_os_filtros(self, classe, lista):
        _registrar(
            f"contratacoes/{lista}", f"{classe.nome.lower()}/vigente", status="VIGENTE", anoEquals="2023",
            numeroEquals="4254", nomeFornecedorContains="BRASIL", cnpjCpfEquals="08920924000118",
            objetoDescricaoContains="cadeiras", obraEngenhariaEquals="True",
        )

        df = classe(debug=False).raspar(
            status="VIGENTE", ano=2023, numero="4254", fornecedor="BRASIL", cnpj_cpf="08.920.924/0001-18",
            objeto="cadeiras", obra_engenharia=True,
        )

        assert len(df) == 1 and list(df.columns) == OutputSenadoAtasNotas.colunas()

    @pytest.mark.parametrize(("classe", "lista"), ATAS_E_NOTAS)
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv(self, classe, lista):
        """Os órgãos gestores, que o CSV traz só como siglas em texto, saem nulos."""
        tabela = classe.nome.lower()
        _registrar(f"contratacoes/{lista}", f"{tabela}/typical", status="ENCERRADO")
        _registrar_csv(f"contratacoes/{lista}", tabela, status="ENCERRADO")
        scraper = classe(debug=False)

        _comparar_csv(
            scraper.raspar(status="ENCERRADO", formato="csv"), scraper.raspar(status="ENCERRADO"),
            {"licitacao_modalidade", "empresa_cpf_cnpj", "processo_principal", "sub_especie_sigla",
             "orgaos_gestores"},
        )

    @pytest.mark.parametrize(("classe", "lista"), ATAS_E_NOTAS)
    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, classe, lista):
        for status in ("VIGENTE", "ENCERRADO"):
            _registrar_vazia(f"contratacoes/{lista}", status=status, anoEquals="1900")

        df = classe(debug=False).raspar(ano=1900)

        assert df.empty and list(df.columns) == OutputSenadoAtasNotas.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ata_esta_tambem_nos_contratos_com_o_id_mais_dez_milhoes(self):
        _registrar("contratacoes/contratos", "senado_contratos/encerrado", statusContratoParam="ENCERRADO")
        _registrar("contratacoes/atas_registro_preco", "senado_atas_registro_preco/typical", status="ENCERRADO")
        contratos = ScraperSenadoContratos(debug=False).raspar(status="ENCERRADO").set_index("id")
        atas = ScraperSenadoAtasRegistroPreco(debug=False).raspar(status="ENCERRADO").set_index("id")

        iguais = [coluna for coluna in atas.columns if coluna != "orgaos_gestores"]
        assert contratos.loc[10_000_423, iguais].tolist() == atas.loc[423, iguais].tolist()

    def test_em_renovacao_e_so_dos_contratos(self):
        with pytest.raises(ValidationError, match="status"):
            ScraperSenadoAtasRegistroPreco(debug=False).raspar(status="EM_RENOVACAO")


class TestEmpresas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoEmpresasContratadas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        """A lista vem inteira, sem ``pagina``; os contratos ficam na célula, vazia para quem não tem."""
        _registrar("contratacoes/empresas", "senado_empresas_contratadas/typical")

        with pytest.warns(UserWarning, match="a API omite algumas empresas"):
            df = scraper.raspar()

        assert list(df.columns) == OutputSenadoEmpresasContratadas.colunas()
        assert df[["id", "nome"]].values.tolist()[0] == [1401, "ZURICH MINAS BRASIL S.A."]
        assert df["contratos"].map(len).tolist() == [1, 0]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_empresa_que_a_api_repete_sai_uma_vez(self, scraper):
        _registrar("contratacoes/empresas", "senado_empresas_contratadas/repetida")

        with pytest.warns(UserWarning, match="a API omite algumas empresas"):
            df = scraper.raspar()

        assert df["id"].tolist() == [3098]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_todos_os_filtros(self, scraper):
        """A busca pelo CNPJ não avisa de empresas omitidas."""
        _registrar("contratacoes/empresas", "senado_empresas_contratadas/single_page", nomeContains="zurich",
                   cnpjCpfEquals="17197385000121", status="ENCERRADO", maoDeObraEquals="False")

        df = scraper.raspar(nome="zurich", cnpj_cpf="17.197.385/0001-21", status="ENCERRADO", mao_de_obra=False)

        assert df["id"].tolist() == [1401]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv_rotulado_como_json(self, scraper):
        """A API manda este CSV com ``Content-Type: application/json``: o nome do arquivo diz o que é."""
        _registrar("contratacoes/empresas", "senado_empresas_contratadas/typical")
        _registrar_csv("contratacoes/empresas", "senado_empresas_contratadas", tipo="application/json;charset=UTF-8")

        with pytest.warns(UserWarning, match="a API omite algumas empresas"):
            _comparar_csv(scraper.raspar(formato="csv"), scraper.raspar(), {"contratos"})

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        """A busca vazia por nome também avisa: a empresa pode ser uma das omitidas."""
        _registrar_vazia("contratacoes/empresas", nomeContains="xptoxpto")

        with pytest.warns(UserWarning, match="a API omite algumas empresas"):
            df = scraper.raspar(nome="xptoxpto")

        assert df.empty and list(df.columns) == OutputSenadoEmpresasContratadas.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cnpj_nao_achado_avisa(self, scraper):
        """A lista não traz todo fornecedor com contrato: o vazio pelo CNPJ não prova que não há contratação."""
        _registrar_vazia("contratacoes/empresas", cnpjCpfEquals="58295213000178")

        with pytest.warns(UserWarning, match=r"senado\.contratos\(\)"):
            assert scraper.raspar(cnpj_cpf="58.295.213/0001-78").empty


class TestLicitacoes:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoLicitacoes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        _registrar("contratacoes/licitacoes", "senado_licitacoes/typical")

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoLicitacoes.colunas()
        assert df["id"].is_unique and df["situacao"].isna().any()
        assert str(df["registro_preco"].dtype) == "boolean" and df["registro_preco"].any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_filtros(self, scraper):
        _registrar("contratacoes/licitacoes", "senado_licitacoes/single_page", numeroEquals="16/2018",
                   objetoContains="redes")

        df = scraper.raspar(numero="16/2018", objeto="redes")

        assert df[["id", "abertura"]].values.tolist() == [[202, "2018-03-06"]]
        assert df.loc[0, "detalhamentos"][0]["tipo"] == "Comunicado"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv(self, scraper):
        _registrar("contratacoes/licitacoes", "senado_licitacoes/typical")
        _registrar_csv("contratacoes/licitacoes", "senado_licitacoes")

        _comparar_csv(scraper.raspar(formato="csv"), scraper.raspar(), {"detalhamentos"})

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar_vazia("contratacoes/licitacoes", numeroEquals="999/1999")

        df = scraper.raspar(numero="999/1999")

        assert df.empty and list(df.columns) == OutputSenadoLicitacoes.colunas()

    def test_periodo_e_recusado(self, scraper):
        """O filtro de abertura da API não funciona: o raspador não o oferece."""
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar(data_inicio="2024-01-01")


class TestContratacoesDiretas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoContratacoesDiretas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        _registrar("contratacoes/contratacoes-diretas", "senado_contratacoes_diretas/typical", ano="2024")

        df = scraper.raspar(ano=2024)

        assert list(df.columns) == OutputSenadoContratacoesDiretas.colunas()
        nota = df[df["numero_contratacao"].str.startswith("NE ")].iloc[0]
        assert "/notas-de-empenho/" in nota["links"][0]["href"] and pd.isna(nota["termino_vigencia"])
        assert df["valor"].dtype == "float64" and df["valor"].tolist() == [16277.1, 240000.0, 2300.0]
        assert set(df["moeda"]) == {"BRL"}

    @staticmethod
    def _registrar_valores(*valores: str | float) -> None:
        item = {
            "status": "Encerrado", "nomeFornecedor": "X", "modalidade": "Inexigibilidade", "objeto": "Y", "links": [],
        }
        responses.add(responses.GET, f"{RAIZ}/contratacoes/contratacoes-diretas", json={"statusCode": 200, "data": [
            {**item, "idContratacao": i, "numeroContratacao": f"CT {i}/2024", "valorFormatado": valor}
            for i, valor in enumerate(valores)
        ]})

    @responses.activate(assert_all_requests_are_fired=True)
    def test_valor_sai_numero_e_a_moeda_em_coluna_propria(self, scraper):
        self._registrar_valores("-1.234.567,89 BRL", "15.100,00 USD", " - ")

        df = scraper.raspar()

        assert df["valor"].dtype == "float64" and df["valor"].tolist()[:2] == [-1234567.89, 15100.0]
        assert df["moeda"].tolist()[:2] == ["BRL", "USD"] and df.loc[2, ["valor", "moeda"]].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize("valor", ["R$ 10,00", "1,234.50 USD", 16277.1])
    def test_valor_em_outro_formato_levanta(self, scraper, valor):
        self._registrar_valores(valor)

        with pytest.raises(APIError, match="valorFormatado"):
            scraper.raspar()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_resposta_sem_o_campo_do_valor_levanta(self, scraper):
        """Sem isso, a API que renomeasse o campo daria uma tabela com todos os valores nulos."""
        responses.add(responses.GET, f"{RAIZ}/contratacoes/contratacoes-diretas",
                      json={"statusCode": 200, "data": [{"idContratacao": 1, "valor": 16277.1}]})

        with pytest.raises(APIError, match="valorFormatado"):
            scraper.raspar()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_vigentes(self, scraper):
        _registrar("contratacoes/contratacoes-diretas", "senado_contratacoes_diretas/single_page", ano="2024",
                   vigentes="True")

        df = scraper.raspar(ano=2024, vigentes=True)

        assert df[["id_contratacao", "status"]].values.tolist() == [[7985, "Vigente"]]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_linha_repetida_sai_uma_vez_e_o_mesmo_codigo_de_outra_lista_fica(self, scraper):
        """O código do contrato e o da nota de empenho podem coincidir: só a linha igual é repetição."""
        nota = {
            "idContratacao": 6575, "numeroContratacao": "NE 004101/2025", "status": "Encerrado",
            "cnpjCpfFornecedor": None, "nomeFornecedor": "ZÊNITE", "modalidade": "Inexigibilidade de Licitação",
            "valorFormatado": "9.936,00 BRL", "objeto": "Treinamento", "links": [],
        }
        contrato = {**nota, "numeroContratacao": "CT 0001/2023"}
        responses.add(responses.GET, f"{RAIZ}/contratacoes/contratacoes-diretas",
                      json={"statusCode": 200, "data": [nota, nota, contrato]})

        df = scraper.raspar()

        assert df["numero_contratacao"].tolist() == ["NE 004101/2025", "CT 0001/2023"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_ano_sem_contratacao(self, scraper):
        """O ano sem contratação responde 412 sem corpo."""
        _registrar_recusa("contratacoes/contratacoes-diretas", 412, ano="1900")

        df = scraper.raspar(ano=1900)

        assert df.empty and list(df.columns) == OutputSenadoContratacoesDiretas.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_412_sem_ano_levanta(self, scraper):
        """A lista inteira nunca é vazia: o 412 sem ``ano`` é recusa, e não falta de dados."""
        _registrar_recusa("contratacoes/contratacoes-diretas", 412)

        with pytest.raises(APIError, match="HTTP 412"):
            scraper.raspar()


SEM_FILTRO = [
    (ScraperSenadoLicitacoesConvocacoes, "convocacoes", OutputSenadoLicitacoesConvocacoes),
    (ScraperSenadoLicitacoesCredenciamentos, "credenciamentos", OutputSenadoLicitacoesCredenciamentos),
]


@pytest.mark.parametrize(("classe", "lista", "saida"), SEM_FILTRO)
@responses.activate(assert_all_requests_are_fired=True)
def test_lista_sem_filtro_typical(classe, lista, saida):
    _registrar(f"licitacoes/{lista}", f"{classe.nome.lower()}/typical")

    df = classe(debug=False).raspar()

    assert list(df.columns) == saida.colunas()
    assert df["id"].is_unique and len(df) > 1
    assert all([link["rel"] for link in links] == ["detalhes", "edital"] for links in df["links"])


@pytest.mark.parametrize(("classe", "lista", "saida"), SEM_FILTRO)
@responses.activate(assert_all_requests_are_fired=True)
def test_lista_sem_filtro_no_results(classe, lista, saida):
    responses.add(responses.GET, f"{RAIZ}/licitacoes/{lista}", json={"statusCode": 200, "data": []})

    df = classe(debug=False).raspar()

    assert df.empty and list(df.columns) == saida.colunas()
