"""Contratos offline dos quadros de pessoal e da gestão do Senado (API administrativa).

Samples reais, de ``tests/fixtures/capture/senado_gestao.py``. As listas vêm inteiras, sem filtro; a
vazia é simulada aqui.
"""

import json

import pytest
import responses
from pandas.testing import assert_frame_equal

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import APIError, ScraperError
from raspe.scrapers.senado_gestao import (
    ScraperSenadoDiretoresCoordenadores,
    ScraperSenadoPrevisaoAposentadoria,
    ScraperSenadoQuadroCargosEfetivos,
    ScraperSenadoQuadroCargosEfetivosCategorias,
    ScraperSenadoQuadroEstabilidade,
    ScraperSenadoQuadroFuncoesComissionadas,
    ScraperSenadoQuantitativosCargosFuncoes,
    ScraperSenadoQuantitativosPessoal,
)
from tests._helpers import load_sample_bytes, registrar_api, registrar_csv_api

CAMINHOS = {
    ScraperSenadoQuantitativosPessoal: "servidores/quantitativos/pessoal",
    ScraperSenadoQuantitativosCargosFuncoes: "servidores/quantitativos/cargos-funcoes",
    ScraperSenadoPrevisaoAposentadoria: "servidores/previsao-aposentadoria",
    ScraperSenadoQuadroEstabilidade: "servidores/quadro-servidores-estaveis-e-nao-estaveis",
    ScraperSenadoDiretoresCoordenadores: "gestao/diretores-e-coordenadores",
    ScraperSenadoQuadroCargosEfetivos: "gestao/quadro-cargos-efetivos",
    ScraperSenadoQuadroCargosEfetivosCategorias: "gestao/quadro-cargos-efetivos/agrupado",
    ScraperSenadoQuadroFuncoesComissionadas: "gestao/quadro-funcoes-comissionadas",
}
# Os diretores e as categorias de cargos têm teste próprio.
PRIMEIRA_LINHA = {
    ScraperSenadoQuantitativosPessoal: [
        "A", "Cargos: Consultor Legislativo, Advogado do Senado Federal", "S45", "Nível III", "ESPECIAL",
        253, 1, 254, 61, 317, 165, 31, 196, 40,
    ],
    ScraperSenadoQuantitativosCargosFuncoes: ["FC-5", "FUNCAO COMISSIONADA", 2, 0, 0, 2, 0, 2],
    # O ano e o mês vêm como texto na API.
    ScraperSenadoPrevisaoAposentadoria: ["ADVOGADO", "ADVOGADO", 2014, 2, 1],
    ScraperSenadoQuadroEstabilidade: ["ANALISTA LEGISLATIVO", 717, 846, 18.0, 528, 452, -14.4],
    ScraperSenadoQuadroCargosEfetivos: ["ADVOGADO", "III", "ADVOGADO", 49, 44, 48, 5, 1, 9.1, -80.0],
    ScraperSenadoQuadroFuncoesComissionadas: ["FC-1", 638, 563, 359, 204],
}
COM_CSV = (ScraperSenadoQuantitativosPessoal, ScraperSenadoQuantitativosCargosFuncoes)


AGRUPADO = f"{API_SENADO_ADM}/v1/gestao/diretores-e-coordenadores/agrupado"


def _registrar(classe: type) -> None:
    registrar_api(f"{API_SENADO_ADM}/v1/{CAMINHOS[classe]}", f"{classe.nome.lower()}/typical")


@pytest.mark.parametrize("classe", PRIMEIRA_LINHA)
@responses.activate(assert_all_requests_are_fired=True)
def test_typical(classe):
    _registrar(classe)

    df = classe(debug=False).raspar()

    assert list(df.columns) == classe.schema_saida.colunas()
    assert len(df) == 4 and df.iloc[0].tolist() == PRIMEIRA_LINHA[classe]


@responses.activate(assert_all_requests_are_fired=True)
def test_diretores_typical():
    _registrar(ScraperSenadoDiretoresCoordenadores)

    df = ScraperSenadoDiretoresCoordenadores(debug=False).raspar()

    assert list(df.columns) == ScraperSenadoDiretoresCoordenadores.schema_saida.colunas()
    assert df.loc[0, ["setor_sigla_setor_superior", "setor_sigla", "titular_matricula"]].tolist() == [
        "SF", "TRSECR", 400583
    ]
    # Sem substituição em curso, o objeto vem nulo, e as colunas dele também.
    com_substituto = df[df["substituto_nome"].notna()]
    assert len(com_substituto) == 1 and com_substituto["substituto_data_inicio"].tolist() == ["14/12/2026"]
    assert str(df["substituto_matricula"].dtype) == "Int64" and df["setor_telefone"].isna().any()


@responses.activate(assert_all_requests_are_fired=True)
def test_diretores_agrupado_da_as_linhas_da_lista():
    """A rota agrupada traz os mesmos setores, numa chave por setor superior."""
    _registrar(ScraperSenadoDiretoresCoordenadores)
    registrar_api(AGRUPADO, "senado_diretores_coordenadores/agrupado")
    scraper = ScraperSenadoDiretoresCoordenadores(debug=False)

    df = scraper.raspar(formato="agrupado")

    assert_frame_equal(df, scraper.raspar())
    assert df["setor_sigla_setor_superior"].nunique() > 1


@pytest.mark.parametrize(
    ("corpo", "erro"),
    [
        ({}, "não traz os registros"),
        ({"erros": []}, "não traz os registros"),
        ({"SF - SENADO FEDERAL": "erro"}, "não traz os registros"),
        ({"statusCode": 500, "msg": "falhou"}, "falhou"),
    ],
)
@responses.activate(assert_all_requests_are_fired=True)
def test_diretores_agrupado_fora_do_formato_levanta(corpo, erro):
    responses.add(responses.GET, AGRUPADO, json=corpo)

    with pytest.raises(APIError, match=erro):
        ScraperSenadoDiretoresCoordenadores(debug=False).raspar(formato="agrupado")


@responses.activate(assert_all_requests_are_fired=True)
def test_categorias_typical_com_o_total_geral_na_ultima_linha():
    _registrar(ScraperSenadoQuadroCargosEfetivosCategorias)

    df = ScraperSenadoQuadroCargosEfetivosCategorias(debug=False).raspar()

    assert list(df.columns) == ScraperSenadoQuadroCargosEfetivosCategorias.schema_saida.colunas()
    categorias, geral = df.iloc[:-1], df.iloc[-1]
    assert len(categorias) == 6 and categorias["categoria"].notna().all()
    assert geral["categoria"] is None or geral.isna()["categoria"]
    assert geral["cargos"] == [] and geral["total_cargos_hoje"] == categorias["total_cargos_hoje"].sum() == 3305
    assert categorias["cargos"].map(len).sum() == 43
    assert (df[["variacao_ocupados", "variacao_vagos"]].dtypes == "float64").all()


@responses.activate(assert_all_requests_are_fired=True)
def test_categorias_com_cargos_nulos_sai_com_lista_vazia():
    corpo = json.loads(load_sample_bytes("senado_gestao", "senado_quadro_cargos_efetivos_categorias/typical.json"))
    corpo["gruposCategoria"][0]["cargos"] = None
    responses.add(responses.GET, f"{API_SENADO_ADM}/v1/{CAMINHOS[ScraperSenadoQuadroCargosEfetivosCategorias]}",
                  json=corpo)

    df = ScraperSenadoQuadroCargosEfetivosCategorias(debug=False).raspar()

    assert df.loc[0, "cargos"] == []


@responses.activate(assert_all_requests_are_fired=True)
def test_categorias_sem_total_geral_levanta():
    responses.add(responses.GET, f"{API_SENADO_ADM}/v1/{CAMINHOS[ScraperSenadoQuadroCargosEfetivosCategorias]}",
                  json={"gruposCategoria": [{"categoria": "A", "cargos": [], "total": {}}]})

    with pytest.raises(ScraperError, match="não traz os registros"):
        ScraperSenadoQuadroCargosEfetivosCategorias(debug=False).raspar()


@pytest.mark.parametrize("classe", COM_CSV)
@responses.activate(assert_all_requests_are_fired=True)
def test_typical_csv_da_as_linhas_do_json(classe):
    _registrar(classe)
    registrar_csv_api(f"{API_SENADO_ADM}/v1/{CAMINHOS[classe]}/csv", f"{classe.nome.lower()}/typical")

    df = classe(debug=False).raspar(formato="csv")

    assert_frame_equal(df, classe(debug=False).raspar())


@pytest.mark.parametrize("classe", CAMINHOS)
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_lista_vazia(classe):
    corpo = {classe.registros[0]: []} if classe.registros else []
    responses.add(responses.GET, f"{API_SENADO_ADM}/v1/{CAMINHOS[classe]}", json=corpo)

    df = classe(debug=False).raspar()

    assert df.empty and list(df.columns) == classe.schema_saida.colunas()
