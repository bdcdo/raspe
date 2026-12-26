"""Contratos offline do suprimento de fundos (API administrativa do Senado).

Samples reais, de ``tests/fixtures/capture/senado_supridos.py``. O ano fora da série responde
404 sem corpo, simulado aqui; as movimentações de 2020 em diante, uma lista vazia.
"""

import pandas as pd
import pytest
import responses

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import ValidationError
from raspe.schemas import (
    OutputSenadoSupridos,
    OutputSenadoSupridosAtos,
    OutputSenadoSupridosEmpenhos,
    OutputSenadoSupridosMovimentacoes,
    OutputSenadoSupridosTransacoes,
)
from raspe.scrapers.senado_supridos import (
    ScraperSenadoSupridos,
    ScraperSenadoSupridosAtos,
    ScraperSenadoSupridosEmpenhos,
    ScraperSenadoSupridosMovimentacoes,
    ScraperSenadoSupridosTransacoes,
)
from tests._helpers import registrar_404_senado_adm, registrar_api, registrar_csv_api

RAIZ = f"{API_SENADO_ADM}/v1/supridos"

# Classe -> caminho depois de /supridos.
CAMINHOS = {
    ScraperSenadoSupridos: "",
    ScraperSenadoSupridosAtos: "/atosConcessao",
    ScraperSenadoSupridosEmpenhos: "/empenhos",
    ScraperSenadoSupridosTransacoes: "/transacoes",
    ScraperSenadoSupridosMovimentacoes: "/movimentacoes",
}
POR_TABELA = pytest.mark.parametrize("classe", list(CAMINHOS), ids=lambda classe: classe.nome.lower())


def _raspar(classe, amostra: str, ano: int, formato: str = "json") -> pd.DataFrame:
    """Registra o sample da tabela na rota do ano e faz a busca."""
    scraper = classe(debug=False)
    url, sample = f"{RAIZ}{CAMINHOS[classe]}/{ano}", f"{scraper.nome.lower()}/{amostra}"
    if formato == "csv":
        registrar_csv_api(f"{url}/csv", sample)
    else:
        registrar_api(url, sample)
    return scraper.raspar(ano=ano, formato=formato)


@pytest.mark.parametrize(
    ("classe", "saida", "ano", "fora_do_csv"),
    [
        (ScraperSenadoSupridos, OutputSenadoSupridos, 2025, {"orgao_arvore", "atos_concessao"}),
        (ScraperSenadoSupridosAtos, OutputSenadoSupridosAtos, 2025, {
            "data_publicacao_basf", "elemento_despesa", "empenhos", "transacoes", "movimentacoes",
        }),
        (ScraperSenadoSupridosEmpenhos, OutputSenadoSupridosEmpenhos, 2025, {"data", "data_processamento"}),
        (ScraperSenadoSupridosTransacoes, OutputSenadoSupridosTransacoes, 2025, set()),
        (ScraperSenadoSupridosMovimentacoes, OutputSenadoSupridosMovimentacoes, 2014, set()),
    ],
)
@responses.activate(assert_all_requests_are_fired=True)
def test_typical_no_json_e_no_csv(classe, saida, ano, fora_do_csv):
    """O CSV dá as linhas, os valores e os tipos do JSON, salvo nas colunas que ele não traz."""
    do_json = _raspar(classe, "typical", ano)
    do_csv = _raspar(classe, "typical", ano, formato="csv")

    assert list(do_json.columns) == list(do_csv.columns) == saida.colunas()
    assert (do_json["ano"] == ano).all() and len(do_json) >= 4
    assert do_csv[sorted(fora_do_csv)].isna().all().all()
    em_reais = [coluna for coluna, campo in saida.model_fields.items() if "em reais" in (campo.description or "")]
    assert em_reais == [coluna for coluna in saida.colunas() if "valor" in coluna]
    assert (do_json[em_reais].dtypes == "float64").all() and (do_csv[em_reais].dtypes == "float64").all()
    # A hora do processamento dos atos difere entre os dois formatos.
    difere = fora_do_csv | ({"data_processamento"} if classe is ScraperSenadoSupridosAtos else set())
    comuns = [coluna for coluna in saida.colunas() if coluna not in difere]
    pd.testing.assert_frame_equal(do_json[comuns], do_csv[comuns])


@POR_TABELA
@pytest.mark.parametrize("formato", ["json", "csv"])
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_ano_fora_da_serie(classe, formato):
    """O ano fora da série responde 404 sem corpo, nos dois formatos."""
    sufixo = "/csv" if formato == "csv" else ""
    registrar_404_senado_adm(f"{RAIZ}{CAMINHOS[classe]}/2012{sufixo}")

    df = classe(debug=False).raspar(ano=2012, formato=formato)

    assert df.empty and list(df.columns) == classe.schema_saida.colunas()


@POR_TABELA
def test_sem_ano_levanta_erro(classe):
    with pytest.raises(ValidationError, match="ano"):
        classe(debug=False).raspar()


@pytest.mark.parametrize("formato", ["json", "csv"])
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_movimentacoes_desde_2020(formato):
    """De 2020 em diante, a rota das movimentações responde a lista vazia, ou o CSV só com o cabeçalho."""
    df = _raspar(ScraperSenadoSupridosMovimentacoes, "no_results", 2025, formato)

    assert df.empty and list(df.columns) == OutputSenadoSupridosMovimentacoes.colunas()


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_supridos_do_primeiro_ano():
    """O órgão vem em objeto, que vira colunas com prefixo; o ato, numa lista de um."""
    df = _raspar(ScraperSenadoSupridos, "antigo", 2013)

    assert df.loc[0, ["codigo", "orgao_codigo", "orgao_sigla"]].tolist() == ["29748", 10671, "NUSP"]
    assert [len(atos) for atos in df["atos_concessao"]] == [1, 1]
    assert df.loc[0, "atos_concessao"][0]["codigo_suprido"] == "29748"


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_atos_do_primeiro_ano():
    df = _raspar(ScraperSenadoSupridosAtos, "antigo", 2013)

    assert list(df.columns) == OutputSenadoSupridosAtos.colunas()
    assert df["codigo_ato_concessao"].tolist() == ["00142013", "00022013"]
    assert df["transacoes"].isna().all() and df["movimentacoes"].map(len).tolist() == [1, 1]
    assert str(df["regime_especial"].dtype) == "boolean" and str(df["valor_total_empenhos"].dtype) == "float64"


@responses.activate(assert_all_requests_are_fired=True)
def test_ato_de_que_a_api_nao_publica_os_empenhos():
    """A lista nula fica nula, e não vazia: o ato tem empenhos, pelo total, e a API não os traz."""
    df = _raspar(ScraperSenadoSupridosAtos, "sem_empenhos", 2026)

    sem_empenhos = df[df["empenhos"].isna()]
    assert sem_empenhos[["codigo_ato_concessao", "valor_total_empenhos"]].values.tolist() == [["01692026", 20000.0]]


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_empenhos_do_primeiro_ano():
    df = _raspar(ScraperSenadoSupridosEmpenhos, "antigo", 2013)

    assert list(df.columns) == OutputSenadoSupridosEmpenhos.colunas()
    assert len(df) == 2 and df["codigo_ato_concessao"].str.endswith("2013").all()


@responses.activate(assert_all_requests_are_fired=True)
def test_transacao_com_varios_objetos_da_uma_linha_por_objeto():
    """A transação se repete em cada objeto; os valores dos objetos somam o dela."""
    df = _raspar(ScraperSenadoSupridosTransacoes, "typical", 2025)

    compra = df[df["id"] == 42443]
    assert len(compra) == 4 and compra["objeto_id"].is_unique
    assert compra["valor"].tolist() == [1515.0] * 4 and compra["objeto_valor_total"].sum() == 1515


@pytest.mark.parametrize("formato", ["json", "csv"])
@responses.activate(assert_all_requests_are_fired=True)
def test_transacao_sem_objetos_fica_com_uma_linha(formato):
    """No CSV, a linha dela acaba antes das colunas do objeto. O ``NULL`` escrito pela API fica como veio."""
    df = _raspar(ScraperSenadoSupridosTransacoes, "sem_objetos", 2023, formato)

    assert df["id"].tolist() == [20701, 29321]
    sem_objetos = df.loc[1]
    assert sem_objetos[[coluna for coluna in df.columns if coluna.startswith("objeto_")]].isna().all()
    assert sem_objetos[["valor", "tipo"]].tolist() == [900.0, "NULL"] and pd.isna(sem_objetos["fornecedor"])


@responses.activate(assert_all_requests_are_fired=True)
def test_movimentacao_de_codigo_repetido_traz_os_subtipos_das_duas():
    """A API junta os subtipos pelo código, que reusa: a soma deles passa do valor da movimentação."""
    df = _raspar(ScraperSenadoSupridosMovimentacoes, "typical", 2014)

    repetida = df[df["id"] == 107]
    assert repetida["valor"].tolist() == [91.7, 91.7]
    assert repetida["subtipo_valor"].tolist() == [91.7, 168.9]


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_movimentacoes_do_primeiro_ano():
    df = _raspar(ScraperSenadoSupridosMovimentacoes, "antigo", 2013)

    assert list(df.columns) == OutputSenadoSupridosMovimentacoes.colunas()
    assert df[["id", "valor", "subtipo_valor"]].values.tolist()[0] == [1, 58.0, 58.0]
