"""Contratos offline dos docentes da pós-graduação (``capes.docentes()``).

Samples de ``tests/fixtures/capture/capes_docentes.py``: o catálogo e poucas linhas dos arquivos de 2015, 2016 e
2024, com os dados da pessoa trocados por valores fixos.
"""

import json

import pytest
import requests
import responses
from responses import matchers

from raspe.exceptions import ScraperError, ValidationError
from raspe.schemas import OutputCapesDocentes
from raspe.scrapers.capes_docentes import ScraperCapesDocentes
from tests._helpers import load_sample_bytes

CATALOGO = "https://dadosabertos.capes.gov.br/api/3/action/package_search"
SO_2016 = {"ano_inicio": 2016, "ano_fim": 2016}


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture
def raspador(tmp_path):
    return ScraperCapesDocentes(debug=False, pasta_cache=tmp_path)


def _amostra(nome: str) -> bytes:
    return load_sample_bytes("capes_docentes", f"raspar/{nome}")


def _url(ano: int) -> str:
    recursos = [r for c in json.loads(_amostra("catalogo.json"))["result"]["results"] for r in c["resources"]]
    return next(r["url"] for r in recursos if f"docente-{ano}-" in r["url"] and r["url"].endswith(".csv"))


def registrar(*anos: int, catalogo: bytes | None = None, amostra: str | None = None) -> None:
    """Registra o catálogo e, uma vez, o arquivo de cada ano."""
    responses.add(
        responses.GET, CATALOGO, body=catalogo or _amostra("catalogo.json"), content_type="application/json",
        match=[matchers.query_param_matcher({"q": "title:docentes", "rows": "100"})],
    )
    for ano in anos:
        responses.add(responses.GET, _url(ano), body=_amostra(amostra or f"{ano}.csv"), content_type="text/csv")


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_junta_os_anos(raspador):
    """2015 tem um espaço no cabeçalho, e 2016, a coluna que os anos de 2017 em diante não têm."""
    registrar(2015, 2016)

    df = raspador.raspar(ano_inicio=2015, ano_fim=2016)

    assert list(df.columns) == OutputCapesDocentes.colunas()
    assert df["an_base"].value_counts().to_dict() == {2016: 4, 2015: 2}
    assert df["cd_entidade_emec"].notna().any() and df["ds_clientela_quadrienal_2017"].notna().all()
    assert df["nm_docente"][0] == 'DOCENTE FICTÍCIO 1 "D\'ÁVILA"'


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_sem_ano_fim_vai_ate_o_ultimo_publicado(raspador):
    registrar(2024)

    df = raspador.raspar(ano_inicio=2024)

    assert list(df.columns) == OutputCapesDocentes.colunas()
    assert set(df["an_base"]) == {2024}
    assert df["ds_clientela_quadrienal_2017"].isna().all()
    assert df["nm_entidade_ensino"].str.contains("–").any()


@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_so_com_cabecalho(raspador):
    registrar(2016, amostra="no_results.csv")

    df = raspador.raspar(**SO_2016)

    assert df.empty and list(df.columns) == OutputCapesDocentes.colunas()


@responses.activate(assert_all_requests_are_fired=True)
def test_documento_do_docente_nao_sai_nem_fica_no_cache(raspador, tmp_path):
    registrar(2016)
    assert "DOCUMENTO FICTÍCIO" in _amostra("2016.csv").decode("cp1252")

    df = raspador.raspar(**SO_2016)

    assert not any("documento" in coluna for coluna in df.columns)
    assert not (df == "DOCUMENTO FICTÍCIO").any(axis=None)
    guardado, = tmp_path.rglob("*.csv")
    assert "DOCUMENTO" not in guardado.read_text("cp1252")


@responses.activate(assert_all_requests_are_fired=True)
def test_filtros(raspador):
    registrar(2016)
    responses.add(responses.GET, CATALOGO, body=_amostra("catalogo.json"), content_type="application/json")
    todos = raspador.raspar(**SO_2016)
    visitante = todos[todos["ds_categoria_docente"] == "VISITANTE"].iloc[0]

    def ids(**filtros) -> set[int]:
        return set(raspador.raspar(**SO_2016, **filtros)["id_pessoa"])

    def esperado(linhas) -> set[int]:
        return set(todos[linhas]["id_pessoa"])

    assert ids(categoria="visitante") == {visitante["id_pessoa"]}
    assert ids(area_avaliacao="Direito") == esperado(todos["nm_area_avaliacao"] == "DIREITO")
    assert ids(uf="ma") == esperado(todos["sg_uf_programa"] == "MA") != set()
    sigla, nome = visitante["sg_entidade_ensino"], visitante["nm_entidade_ensino"]
    da_instituicao = esperado(todos["sg_entidade_ensino"] == sigla)
    assert ids(instituicao=sigla.lower()) == ids(instituicao=nome) == da_instituicao
    # A sigla não casa com um pedaço dela nem com o meio de uma palavra do nome ("ITA" em "Itajubá").
    assert ids(instituicao="FMA") == ids(instituicao="IVERSI") == set()


@responses.activate(assert_all_requests_are_fired=True)
def test_versao_nova_substitui_a_do_cache(raspador, tmp_path):
    """O nome do arquivo leva a data: o novo, mesmo listado antes do antigo, entra no lugar dele."""
    registrar(2016)
    raspador.raspar(**SO_2016)
    raspador.raspar(**SO_2016)
    assert [c.request.url for c in responses.calls].count(_url(2016)) == 1

    novo = json.loads(_amostra("catalogo.json"))
    for conjunto in novo["result"]["results"]:
        for recurso in conjunto["resources"]:
            if recurso["url"] == _url(2016):
                url = recurso["url"].replace("2023-08-01", "2027-01-05")
                conjunto["resources"].insert(0, {**recurso, "url": url, "last_modified": "2027-01-05T00:00:00"})
                break
    responses.reset()
    registrar(catalogo=json.dumps(novo).encode())
    responses.add(responses.GET, url, body=_amostra("no_results.csv"), content_type="text/csv")

    assert raspador.raspar(**SO_2016).empty
    assert len(list(tmp_path.rglob("*.csv"))) == 1


@responses.activate(assert_all_requests_are_fired=True)
def test_repete_o_pedido_sem_resposta(raspador):
    responses.add(responses.GET, CATALOGO, body=requests.ReadTimeout("20 s"))
    registrar(2016)
    assert len(raspador.raspar(**SO_2016)) == 4


@pytest.mark.parametrize(("corpo", "erro"), [
    pytest.param(b"\x81", "UnicodeDecodeError", id="codificacao"),
    pytest.param(_amostra("2016.csv").replace(b"NR_DOCUMENTO", b"DOCUMENTO"), "o cabeçalho mudou", id="coluna-nova"),
    pytest.param(_amostra("no_results.csv") + b"2016;1\r\n", "tem 2 campos", id="linha-cortada"),
    # O campo a mais empurraria o documento para uma coluna que fica no cache.
    pytest.param(_amostra("2016.csv").replace(b"DIREITO", b"DIREITO;", 1), "campos, e n", id="linha-deslocada"),
])
@responses.activate
def test_arquivo_estranho_nao_entra_no_cache(raspador, tmp_path, corpo, erro):
    registrar()
    responses.add(responses.GET, _url(2016), body=corpo, content_type="text/csv")
    with pytest.raises(ScraperError, match=erro):
        raspador.raspar(**SO_2016)
    assert not list(tmp_path.rglob("*.csv"))


@pytest.mark.parametrize("anos", [{"ano_inicio": 2025}, {"ano_inicio": 2025, "ano_fim": 2_000_000_000}])
@responses.activate
def test_ano_ainda_nao_publicado(raspador, anos):
    registrar()
    with pytest.raises(ScraperError, match="2013 a 2024"):
        raspador.raspar(**anos)


@responses.activate
def test_catalogo_recusado(raspador):
    responses.add(responses.GET, CATALOGO, status=403)
    with pytest.raises(ScraperError, match="403"):
        raspador.raspar(**SO_2016)


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_em_dois_conjuntos_vale_o_mais_novo(raspador):
    catalogo = json.loads(_amostra("catalogo.json"))
    novo = _url(2016).replace("2023-08-01", "2027-01-05")
    recurso = {"name": "2016", "url": novo, "last_modified": "2027-01-05T00:00:00"}
    catalogo["result"]["results"].insert(0, {"title": "Novo", "resources": [recurso]})
    registrar(catalogo=json.dumps(catalogo).encode())
    responses.add(responses.GET, novo, body=_amostra("2016.csv"), content_type="text/csv")
    assert len(raspador.raspar(**SO_2016)) == 4


@responses.activate
def test_catalogo_sem_arquivo_anual(raspador):
    registrar(catalogo=b'{"result": {"results": []}}')
    with pytest.raises(ScraperError, match="nenhum arquivo anual"):
        raspador.raspar(**SO_2016)


@pytest.mark.parametrize("parametros", [
    {}, {"ano_inicio": 2012}, {"ano_inicio": 2016, "ano_fim": 2015}, {"ano_inicio": 2016, "uf": "XX"},
    {"ano_inicio": 2016, "categoria": "titular"},
])
@responses.activate
def test_recusa_antes_do_pedido(raspador, parametros):
    with pytest.raises(ValidationError):
        raspador.raspar(**parametros)
    assert not responses.calls
