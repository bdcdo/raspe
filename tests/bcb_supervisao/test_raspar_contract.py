"""Contratos offline das sanções e da supervisão do Banco Central, com respostas reais do Olinda."""

import json
import re

import pytest
import responses
from responses import registries

import raspe
from raspe import schemas
from raspe.exceptions import APIError, ValidationError
from raspe.utils import API_OLINDA
from tests._helpers import amostra_api, registrar_api

PENALIDADES = "Gepad_QuadroPenalidades/versao/v1/odata/QuadroGeralProcessoAdministrativoSancionador"
QUADROS = "Gepad_QuadrosGeraisInternet/versao/v1/odata"
AUTORIZACAO = "Processos_Autorizacao/versao/v1/odata"


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


def registrar(rota: str, amostra: str, filtro: str | None = None, **extra: str) -> None:
    """Registra uma resposta do Olinda, com a query exata: nenhuma destas tabelas é paginada."""
    query = {"$format": "json", **extra} | ({"$filter": filtro} if filtro else {})
    registrar_api(f"{API_OLINDA}/{rota}", amostra, **query)


def registrar_quadro(rota: str, amostra: str) -> None:
    """Registra o pedido de uma linha, sem filtro, que confirma a busca vazia nos quadros de sanções."""
    registrar(rota, amostra, **{"$top": "1"})


# método, parâmetros, rota, condição do $filter, amostra, número de linhas.
CENARIOS = [
    ("penalidades", {"cpf_cnpj": "00.360.305/0001-04"}, PENALIDADES, "CPF_CNPJ eq '00360305000104'",
     "bcb_penalidades/typical", 17),
    ("penalidades", {"pas": 63472}, PENALIDADES, "PAS eq '63472'", "bcb_penalidades/single_page", 14),
    ("penalidades", {"data_inicio": "01/01/1990", "data_fim": "1990-12-31"}, PENALIDADES,
     "Data_da_decisao_1_instancia ge 1990-01-01 and Data_da_decisao_1_instancia le 1990-12-31",
     "bcb_penalidades/no_results", 0),
    ("inabilitados", {"pas": ["58130", "57852"]}, f"{QUADROS}/QuadroGeralInabilitados",
     "(PAS eq '58130' or PAS eq '57852')", "bcb_inabilitados/typical", 23),
    ("inabilitados", {"nome": "conversano"}, f"{QUADROS}/QuadroGeralInabilitados",
     "contains(toupper(Nome),'CONVERSANO')", "bcb_inabilitados/single_page", 2),
    ("proibidos", {"pas": "133259"}, f"{QUADROS}/QuadroGeralProibidos", "PAS eq '133259'",
     "bcb_proibidos/single_page", 1),
    ("multas", {"ano": 2024}, "SGM/versao/v1/odata/ObterMultas", "anoMulta eq 2024", "bcb_multas/single_page", 13),
    ("processos_autorizacao", {"mes": "2022-01"},
     f"{AUTORIZACAO}/ProcessosAutorizacaoFuncionamentoEmAberto(dataBase='2022-01')", None,
     "bcb_processos_autorizacao/single_page", 185),
    ("processos_autorizacao_situacao", {"numero_pe": 319470},
     f"{AUTORIZACAO}/SituacaoProcessosAutorizacao(numeroPE=319470)", None,
     "bcb_processos_autorizacao_situacao/single_page", 1),
    ("inabilitados", {"pas": "0"}, f"{QUADROS}/QuadroGeralInabilitados", "PAS eq '0'",
     "bcb_inabilitados/no_results", 0),
    ("proibidos", {}, f"{QUADROS}/QuadroGeralProibidos", None, "bcb_proibidos/typical", 2),
    ("proibidos", {"pas": "0"}, f"{QUADROS}/QuadroGeralProibidos", "PAS eq '0'", "bcb_proibidos/no_results", 0),
    ("multas", {"ano": 2020}, "SGM/versao/v1/odata/ObterMultas", "anoMulta eq 2020", "bcb_multas/typical", 29),
    ("multas", {"ano": 1990}, "SGM/versao/v1/odata/ObterMultas", "anoMulta eq 1990", "bcb_multas/no_results", 0),
    ("regimes_resolucao", {}, "regimes_especiais/versao/v1/odata/Regimes", None,
     "bcb_regimes_resolucao/typical", 31),
    ("processos_autorizacao", {"mes": "06/2024"},
     f"{AUTORIZACAO}/ProcessosAutorizacaoFuncionamentoEmAberto(dataBase='2024-06')", None,
     "bcb_processos_autorizacao/typical", 212),
    ("processos_autorizacao", {"mes": "2015-01"},
     f"{AUTORIZACAO}/ProcessosAutorizacaoFuncionamentoEmAberto(dataBase='2015-01')", None,
     "bcb_processos_autorizacao/no_results", 0),
    ("processos_autorizacao_situacao", {"numero_pe": 319847},
     f"{AUTORIZACAO}/SituacaoProcessosAutorizacao(numeroPE=319847)", None,
     "bcb_processos_autorizacao_situacao/typical", 1),
    ("processos_autorizacao_situacao", {"numero_pe": 1},
     f"{AUTORIZACAO}/SituacaoProcessosAutorizacao(numeroPE=1)", None,
     "bcb_processos_autorizacao_situacao/no_results", 0),
]


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize(
    ("metodo", "parametros", "rota", "filtro", "amostra", "linhas"), CENARIOS, ids=[c[4] for c in CENARIOS]
)
def test_contrato(metodo, parametros, rota, filtro, amostra, linhas):
    """A condição exata num pedido só (três na sanção sem resultado), e as colunas do schema também na busca vazia."""
    registrar(rota, amostra, filtro)
    confirma = not linhas and "Gepad" in rota
    if confirma:
        registrar_quadro(rota, amostra.replace("no_results", "typical"))
    df = getattr(raspe.scraper("bcb"), metodo)(**parametros)
    saida = getattr(schemas, "OutputBcb" + "".join(parte.capitalize() for parte in metodo.split("_")))
    assert list(df.columns) == saida.colunas()
    assert len(df) == linhas
    if linhas > 1:
        assert not [coluna for coluna in df if df[coluna].isna().all()], "coluna sem valor: nome diferente do da API?"
    assert len(responses.calls) == 1 + 2 * confirma


class TestPenalidades:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_base_inteira_vai_num_pedido_sem_filtro(self):
        registrar(PENALIDADES, "bcb_penalidades/typical")
        raspe.scraper("bcb").penalidades()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_valores_das_duas_instancias(self):
        registrar(PENALIDADES, "bcb_penalidades/typical", "CPF_CNPJ eq '00360305000104'")
        df = raspe.scraper("bcb").penalidades(cpf_cnpj="00360305000104")
        linha = df[df["pas"] == "63472"].iloc[0]
        assert linha["data_da_decisao_1_instancia"] == "2015-06-30"
        assert linha["valor_da_multa_1_instancia"] == linha["valor_da_multa_2_instancia"] == 100000.0
        assert linha["situacao"] == "MULTA PAGA"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cpf_vai_com_a_mascara_da_api_e_o_nome_em_maiusculas(self):
        registrar(
            PENALIDADES, "bcb_penalidades/no_results",
            "(CPF_CNPJ eq '***.456.789-**' or CPF_CNPJ eq '***.111.222-**' or CPF_CNPJ eq '12ABC34501DE35') "
            "and contains(toupper(Nome),'D''ÁVILA')",
        )
        registrar_quadro(PENALIDADES, "bcb_penalidades/typical")
        raspe.scraper("bcb").penalidades(
            cpf_cnpj=["123.456.789-09", "***.111.222-**", "12.abc.345/01de-35"], nome="d'ávila"
        )

    @responses.activate
    @pytest.mark.parametrize("documento", [
        "00360305", "360305000104", "***.45.789-**", "abc", 74569000100, "00360305000140",
    ])
    def test_documento_incompleto_para_antes_do_pedido(self, documento):
        """A API o compararia por igualdade e responderia vazio, como se a pessoa não tivesse penalidade."""
        with pytest.raises(ValidationError, match="não é CNPJ"):
            raspe.scraper("bcb").penalidades(cpf_cnpj=documento)


class TestInabilitados:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_cpf_filtra_a_coluna_cpf(self):
        """O quadro de inabilitados chama de ``CPF`` a coluna que os outros chamam de ``CPF_CNPJ``."""
        registrar(f"{QUADROS}/QuadroGeralInabilitados", "bcb_inabilitados/no_results", "CPF eq '***.456.789-**'")
        registrar_quadro(f"{QUADROS}/QuadroGeralInabilitados", "bcb_inabilitados/typical")
        raspe.scraper("bcb").inabilitados(cpf="12345678909")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_prazo_final_guarda_o_texto_consolidado(self):
        registrar(f"{QUADROS}/QuadroGeralInabilitados", "bcb_inabilitados/typical")
        prazos = raspe.scraper("bcb").inabilitados()["prazo_final_penalidade"]
        assert {"2028-05-08", "Consolidado"} <= set(prazos)


class TestProcessosAutorizacao:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_meses_faz_um_pedido_por_mes(self):
        for mes, amostra in (("2024-06", "typical"), ("2015-01", "no_results")):
            registrar(
                f"{AUTORIZACAO}/ProcessosAutorizacaoFuncionamentoEmAberto(dataBase='{mes}')",
                f"bcb_processos_autorizacao/{amostra}",
            )
        df = raspe.scraper("bcb").processos_autorizacao(mes=["2024-06", "2015-01"])
        assert set(df["mes"]) == {"2024-06"}
        assert set(df["data_base"]) == {"30/06/2024"}
        linha = df[df["numero_pe"] == 271208].iloc[0]
        assert linha["cnpj_interessado"] == "36.656.138"
        assert not df["cnpj_interessado"].str.contains("#", na=False).any()
        assert df["cpf_interessado"].str.contains("***", regex=False).any()

    @responses.activate
    @pytest.mark.parametrize("mes", ["2024-06-30", "2024-13", "00/2024", "junho"])
    def test_mes_invalido_para_antes_do_pedido(self, mes):
        with pytest.raises(ValidationError, match="não é um mês"):
            raspe.scraper("bcb").processos_autorizacao(mes=mes)


@responses.activate
@pytest.mark.parametrize(("metodo", "parametros", "pedidos"), [
    ("penalidades", {"pas": "133259"}, 2), ("inabilitados", {"pas": "133259"}, 2), ("inabilitados", {}, 1),
    ("regimes_resolucao", {}, 1),
])
def test_lista_inteira_vazia_levanta_erro(metodo, parametros, pedidos):
    """O serviço já respondeu 200 com a lista vazia a quem tinha penalidade."""
    responses.add(responses.GET, re.compile(".*"), json={"value": []})
    with pytest.raises(APIError, match="lista inteira vazia"):
        getattr(raspe.scraper("bcb"), metodo)(**parametros)
    assert len(responses.calls) == pedidos


@responses.activate
@pytest.mark.parametrize("parametros", [{}, {"pas": "133259"}])
def test_proibidos_pode_esvaziar_de_fato(parametros):
    responses.add(responses.GET, re.compile(".*"), json={"value": []})
    with pytest.warns(UserWarning, match="lista inteira vazia"):
        assert raspe.scraper("bcb").proibidos(**parametros).empty


@responses.activate(registry=registries.OrderedRegistry, assert_all_requests_are_fired=True)
def test_vazio_passageiro_e_refeito():
    """O filtro que veio vazio por instantes traz a pessoa na segunda vez."""
    rota = f"{QUADROS}/QuadroGeralProibidos"
    registrar(rota, "bcb_proibidos/no_results", "PAS eq '133259'")
    registrar_quadro(rota, "bcb_proibidos/typical")
    registrar(rota, "bcb_proibidos/single_page", "PAS eq '133259'")
    assert len(raspe.scraper("bcb").proibidos(pas="133259")) == 1


@responses.activate
def test_cnpj_nos_inabilitados_e_recusado():
    with pytest.raises(ValidationError, match="só tem pessoas físicas"):
        raspe.scraper("bcb").inabilitados(cpf="00360305000104")


@responses.activate
def test_lista_em_partes_nao_repete_a_linha_que_casa_com_as_duas():
    """As linhas iguais que a API manda numa mesma resposta ficam."""
    itens = json.loads(amostra_api("bcb_proibidos/typical.json"))["value"]
    responses.add(responses.GET, f"{API_OLINDA}/{QUADROS}/QuadroGeralProibidos", json={"value": [*itens, itens[0]]})
    df = raspe.scraper("bcb").proibidos(nome=[f"EMPRESA NUMERO {numero}" for numero in range(200)])
    assert len(responses.calls) > 1
    assert len(df) == 3


@responses.activate
def test_recusa_da_api_traz_a_mensagem():
    responses.add(
        responses.GET, f"{API_OLINDA}/{PENALIDADES}", status=400,
        body='/*{\n  "codigo" : 400,\n  "mensagem" : "The types are not compatible."\n}*/',
    )
    with pytest.raises(APIError, match="The types are not"):
        raspe.scraper("bcb").penalidades()
