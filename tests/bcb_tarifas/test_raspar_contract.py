"""Contratos offline das tarifas bancárias e das ouvidorias do Banco Central, com respostas reais do Olinda."""

import pytest
import responses

import raspe
from raspe import schemas
from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.utils import API_OLINDA
from tests._helpers import registrar_api

INSTITUICAO = "Informes_ListaTarifasPorInstituicaoFinanceira/versao/v1/odata"
POR_SERVICO = "Informes_ListaTarifaPorValores/versao/v1/odata"
VALORES = "Informes_ListaValoresDeServicoBancario/versao/v1/odata/ListaValoresServicoBancario"
OUVIDORIAS = "Informes_Ouvidorias/versao/v1/odata/Ouvidorias"
RANKING = "RankingOuvidorias/versao/v1/odata"


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


def registrar(rota: str, amostra: str, filtro: str | None = None) -> None:
    """Registra uma resposta do Olinda, com a query exata: nenhuma destas tabelas é paginada."""
    registrar_api(f"{API_OLINDA}/{rota}", amostra, **{"$format": "json"}, **({"$filter": filtro} if filtro else {}))


def _tarifas(pessoa: str, cnpj8: str) -> str:
    return f"{INSTITUICAO}/ListaTarifasPorInstituicaoFinanceira(PessoaFisicaOuJuridica='{pessoa}',CNPJ='{cnpj8}')"


def _por_servico(grupo: str, servico: str) -> str:
    return f"{POR_SERVICO}/ListaTarifasPorValores(CodigoGrupoConsolidado='{grupo}',CodigoServico='{servico}')"


def _valores(pessoa: str, grupo: str) -> str:
    return f"{VALORES}(PessoaFisicaOuJuridica='{pessoa}',CodigoGrupoConsolidado='{grupo}')"


def _instituicoes(grupo: str) -> str:
    return f"{INSTITUICAO}/ListaInstituicoesDeGrupoConsolidado(CodigoGrupoConsolidado='{grupo}')"


def _ranking(ano: int, periodo: int, tipo: str) -> str:
    return f"{RANKING}/Relatorios(Ano={ano},Periodo={periodo},TipoPeriodo='{tipo}')"


# método, parâmetros, rota, condição do $filter, cenário, número de linhas.
CENARIOS = [
    ("tarifas", {"cnpj8": "00360305", "pessoa": "F"}, _tarifas("F", "00360305"), None, "typical", 35),
    ("tarifas", {"cnpj8": "00360305", "pessoa": "J"}, _tarifas("J", "00360305"), None, "single_page", 67),
    ("tarifas", {"cnpj8": "99999999", "pessoa": "F"}, _tarifas("F", "99999999"), None, "no_results", 0),
    ("tarifas_valores", {"codigo_grupo": "01", "pessoa": "F"}, _valores("F", "01"), None, "typical", 50),
    ("tarifas_valores", {"codigo_grupo": "02", "pessoa": "J"}, _valores("J", "02"), None, "single_page", 79),
    ("tarifas_valores", {"codigo_grupo": "99", "pessoa": "F"}, _valores("F", "99"), None, "no_results", 0),
    ("tarifas_por_servico", {"codigo_servico": "1101", "codigo_grupo": "01"}, _por_servico("01", "1101"), None,
     "typical", 116),
    ("tarifas_por_servico", {"codigo_servico": "1101", "codigo_grupo": "02"}, _por_servico("02", "1101"), None,
     "single_page", 9),
    ("tarifas_por_servico", {"codigo_servico": "0100", "codigo_grupo": "01"}, _por_servico("01", "0100"), None,
     "no_results", 0),
    ("tarifas_servicos", {}, f"{POR_SERVICO}/ServicosBancarios", None, "typical", 153),
    ("tarifas_grupos", {}, f"{INSTITUICAO}/GruposConsolidados", None, "typical", 15),
    ("tarifas_grupos_instituicoes", {"codigo_grupo": "01"}, _instituicoes("01"), None, "typical", 144),
    ("tarifas_grupos_instituicoes", {"codigo_grupo": "02"}, _instituicoes("02"), None, "single_page", 9),
    ("tarifas_grupos_instituicoes", {"codigo_grupo": "99"}, _instituicoes("99"), None, "no_results", 0),
    ("ouvidorias", {"nome": "caixa"}, OUVIDORIAS, "contains(toupper(Nome),'CAIXA')", "typical", 3),
    ("ouvidorias", {"cnpj8": "00360305"}, OUVIDORIAS, "CNPJ eq '00360305'", "single_page", 1),
    ("ouvidorias", {"cnpj8": "99999999"}, OUVIDORIAS, "CNPJ eq '99999999'", "no_results", 0),
    ("ouvidorias_ranking", {"ano": 2021, "periodo": 4}, _ranking(2021, 4, "T"), None, "typical", 205),
    ("ouvidorias_ranking", {"ano": 2017, "periodo": 1, "tipo_periodo": "S"}, _ranking(2017, 1, "S"), None,
     "single_page", 162),
    ("ouvidorias_ranking", {"ano": 2016, "periodo": 1}, _ranking(2016, 1, "T"), None, "no_results", 0),
    ("ouvidorias_ranking_periodos", {}, f"{RANKING}/Periodos", None, "typical", 19),
]


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize(
    ("metodo", "parametros", "rota", "filtro", "cenario", "linhas"), CENARIOS, ids=[f"{c[0]}-{c[4]}" for c in CENARIOS]
)
def test_contrato(metodo, parametros, rota, filtro, cenario, linhas):
    """O endereço e a condição exatos num pedido só (três na ouvidoria não achada), e as colunas do schema."""
    registrar(rota, f"bcb_{metodo}/{cenario}", filtro)
    confirma = metodo == "ouvidorias" and not linhas
    if confirma:
        registrar_api(f"{API_OLINDA}/{rota}", "bcb_ouvidorias/typical", **{"$format": "json", "$top": "1"})
    df = getattr(raspe.scraper("bcb"), metodo)(**parametros)
    saida = getattr(schemas, "OutputBcb" + "".join(parte.capitalize() for parte in metodo.split("_")))
    assert list(df.columns) == saida.colunas()
    assert len(df) == linhas
    assert len(responses.calls) == 1 + 2 * confirma
    if linhas:
        assert not [coluna for coluna in df if df[coluna].isna().all()], "coluna sem valor: nome diferente do da API?"
        for nome in saida.colunas():
            if nome in parametros and nome != "nome":
                assert (df[nome] == parametros[nome]).all()


@responses.activate(assert_all_requests_are_fired=True)
def test_sem_grupo_a_tarifa_do_servico_vem_de_todas_as_instituicoes_com_os_zeros_do_cnpj():
    registrar(_por_servico("15", "1101"), "bcb_tarifas_por_servico/typical")
    df = raspe.scraper("bcb").tarifas_por_servico(codigo_servico="1101")
    assert df["cnpj8"].str.fullmatch(r"\d{8}").all()
    assert df.loc[0, ["codigo_grupo", "cnpj8"]].tolist() == ["15", "00556603"]


@responses.activate(assert_all_requests_are_fired=True)
def test_lista_de_instituicoes_vai_num_pedido_por_cnpj():
    registrar(_tarifas("F", "00360305"), "bcb_tarifas/typical")
    registrar(_tarifas("F", "99999999"), "bcb_tarifas/no_results")
    df = raspe.scraper("bcb").tarifas(cnpj8=["00360305", "99999999"], pessoa="F")
    assert len(df) == 35


@responses.activate(assert_all_requests_are_fired=True)
def test_ranking_traz_notas_como_numero_e_o_conglomerado_sem_cnpj():
    registrar(_ranking(2021, 4, "T"), "bcb_ouvidorias_ranking/typical")
    df = raspe.scraper("bcb").ouvidorias_ranking(ano=2021, periodo=4)
    midway = df[df["cnpj8"] == "09464032"].iloc[0]
    assert midway[["tempo_medio_respostas", "nota_prazo", "nota_final"]].tolist() == [3.535135, 4.232432, 4.716216]
    assert df.loc[df["tipo"] == "Conglomerado", "cnpj8"].isna().all()


@responses.activate(assert_all_requests_are_fired=True)
def test_media_que_o_banco_central_nao_calcula_vem_nula():
    registrar(_valores("J", "02"), "bcb_tarifas_valores/single_page")
    df = raspe.scraper("bcb").tarifas_valores(codigo_grupo="02", pessoa="J").set_index("codigo_servico")
    assert df.loc["0102", "valor_minimo"] == 36.0
    assert df["valor_medio"].isna().sum() == 11
    assert set(df.loc[df["valor_medio"].isna(), "periodicidade_valor_maximo"]) == {"A cada 30 dias", "A cada 360 dias"}


@responses.activate
@pytest.mark.parametrize(("metodo", "rota", "amostra"), [
    ("ouvidorias", OUVIDORIAS, "bcb_ouvidorias/no_results"),
    ("tarifas_servicos", f"{POR_SERVICO}/ServicosBancarios", "bcb_tarifas_por_servico/no_results"),
])
def test_lista_inteira_vazia_e_falha_do_servico(metodo, rota, amostra):
    registrar(rota, amostra)
    with pytest.raises(APIError, match="lista inteira vazia"):
        getattr(raspe.scraper("bcb"), metodo)()


@responses.activate
def test_campo_que_a_api_renomeou_e_erro_explicado_e_texto_vazio_e_nulo():
    url = f"{API_OLINDA}/{_por_servico('15', '1101')}"
    linha = {"RazaoSocial": "BANCO", "ValorMaximo": 1.0, "Periodicidade": ""}
    responses.get(url, json={"value": [{**linha, "Cnpj": 1}]})
    responses.get(url, json={"value": [{**linha, "CNPJ_Novo": 1}]})
    bcb = raspe.scraper("bcb")
    assert bcb.tarifas_por_servico(codigo_servico="1101")["periodicidade"].isna().all()
    with pytest.raises(ScraperError, match="cnpj8"):
        bcb.tarifas_por_servico(codigo_servico="1101")


@responses.activate
@pytest.mark.parametrize(("metodo", "parametros", "mensagem"), [
    ("tarifas", {"cnpj8": "360305", "pessoa": "F"}, "raiz do CNPJ"),
    ("tarifas", {"cnpj8": "00360305"}, "pessoa"),
    ("tarifas_por_servico", {"codigo_servico": 101}, "4 dígitos"),
    ("tarifas_valores", {"codigo_grupo": 1, "pessoa": "F"}, "2 dígitos"),
    ("ouvidorias_ranking", {"ano": 2021, "periodo": 5}, "periodo"),
    ("ouvidorias_ranking", {"periodo": 4}, "ano"),
    ("ouvidorias_ranking", {"ano": 2017, "periodo": [1, 3]}, "tipo_periodo='S'"),
    ("ouvidorias_ranking", {"ano": 2021, "periodo": 4, "tipo_periodo": "S"}, "1 ou 2"),
])
def test_parametro_que_a_api_responderia_vazio_para_antes_do_pedido(metodo, parametros, mensagem):
    with pytest.raises(ValidationError, match=mensagem):
        getattr(raspe.scraper("bcb"), metodo)(**parametros)
