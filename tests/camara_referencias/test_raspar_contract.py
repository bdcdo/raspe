"""Contratos offline das tabelas de referência da Câmara.

Samples reais de ``tests/fixtures/capture/camara_referencias.py``. Não há busca
vazia: a ``tabela`` é uma das que existem (13 tabelas, 4 áreas, 10 endereços curtos), e o
schema recusa as demais.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_referencias import ScraperCamaraReferencias
from tests._helpers import registrar_api

API = "https://dadosabertos.camara.leg.br/api/v2/referencias"


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_lista_de_tabelas(mocker):
    mocker.patch("time.sleep")
    registrar_api(f"{API}/eventos/codTipoEvento", "camara_referencias/tipos_evento")
    registrar_api(f"{API}/deputados/codSituacao", "camara_referencias/situacoes_deputado")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela=["eventos/codTipoEvento", "deputados/codSituacao"])

    assert list(df.columns) == ScraperCamaraReferencias.schema_saida.colunas()
    assert df["tabela"].value_counts().to_dict() == {"eventos/codTipoEvento": 41, "deputados/codSituacao": 8}
    # A barra da tabela fica no caminho: ``%2F`` a API recusa com 400.
    assert [c.request.url.split("?")[0] for c in responses.calls] == [
        f"{API}/eventos/codTipoEvento", f"{API}/deputados/codSituacao"
    ]
    # Os códigos são texto, e a tabela que se identifica pela sigla deixa ``cod`` vazio.
    situacoes = df[df["tabela"] == "deputados/codSituacao"]
    assert (situacoes["cod"] == "").all() and "A" in situacoes["sigla"].tolist()


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page():
    registrar_api(f"{API}/eventos/codTipoEvento", "camara_referencias/tipos_evento")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela="eventos/codTipoEvento")

    assert len(df) == 41 and df.loc[0, ["cod", "nome"]].tolist() == ["110", "Sessão Deliberativa"]


@responses.activate(assert_all_requests_are_fired=True)
def test_endereco_curto_vai_ao_proprio_caminho():
    registrar_api(f"{API}/uf", "camara_referencias/uf")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela="uf")

    assert len(df) == 27 and df.loc[0, ["cod", "sigla", "nome"]].tolist() == ["6", "AC", "ACRE"]
    assert df["tabela"].eq("uf").all() and df["lista"].isna().all()


@responses.activate(assert_all_requests_are_fired=True)
def test_area_da_uma_linha_por_item_com_a_lista():
    """A área junta as listas num objeto: cada item vira linha, com o nome da lista na API."""
    registrar_api(f"{API}/deputados", "camara_referencias/area_deputados")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela="deputados")

    assert list(df.columns) == ScraperCamaraReferencias.schema_saida.colunas()
    assert df["lista"].tolist() == ["siglaUF"] * 2 + ["siglaSituacao"] * 2 + ["codTipoProfissao"] * 2
    assert df["tabela"].eq("deputados").all()
    assert df.loc[2, ["cod", "sigla", "nome"]].tolist() == ["", "A", "Afastado"]


@responses.activate(assert_all_requests_are_fired=True)
def test_area_com_nome_de_lista_diferente_do_da_tabela():
    registrar_api(f"{API}/proposicoes", "camara_referencias/area_proposicoes")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela="proposicoes")

    assert df["lista"].unique().tolist() == ["siglaTipo", "codSituacao", "tiposTramitacao", "codTema", "codTipoAutor"]
    assert len(df) == 10


@responses.activate(assert_all_requests_are_fired=True)
def test_area_com_lista_nula_sai_sem_ela_e_lista_fora_do_formato_levanta():
    responses.add(responses.GET, f"{API}/deputados", json={"dados": {
        "siglaUF": [{"cod": "6", "sigla": "AC", "nome": "ACRE", "descricao": ""}], "siglaSituacao": None,
    }})
    responses.add(responses.GET, f"{API}/eventos", json={"dados": {"codTipoEvento": {"cod": "110"}}})
    scraper = ScraperCamaraReferencias(debug=False)

    assert scraper.raspar(tabela="deputados")["lista"].tolist() == ["siglaUF"]
    with pytest.raises(APIError, match="codTipoEvento"):
        scraper.raspar(tabela="eventos")


@responses.activate
def test_tabela_fora_da_lista_recusa():
    with pytest.raises(ValidationError, match="tabela"):
        ScraperCamaraReferencias(debug=False).raspar(tabela="referencias/uf")
