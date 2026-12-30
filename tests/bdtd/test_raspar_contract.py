"""Contratos offline de ``bdtd.teses()``.

Os samples são respostas reais da API da BDTD, gravadas por ``python -m tests.fixtures.capture.bdtd``.
"""

import json

import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ValidationError
from raspe.schemas.bdtd import OutputBDTD
from raspe.scrapers.bdtd import ScraperBDTD
from tests._helpers import load_sample, load_sample_bytes

API = "https://bdtd.ibict.br/vufind/api/v1/search"
COLUNAS = OutputBDTD.colunas()
TEXTO = '"ensino jurídico"'


def _registrar(amostra: str | dict, pagina: int = 1, **query) -> None:
    """Registra uma resposta, que só casa com a query completa do pedido."""
    responses.add(
        responses.GET, API,
        body=json.dumps(amostra) if isinstance(amostra, dict) else load_sample_bytes("bdtd", f"raspar/{amostra}.json"),
        content_type="application/json",
        match=[matchers.query_param_matcher({"limit": "100", "field[]": "rawData", "page": str(pagina), **query})],
    )


@pytest.fixture
def scraper():
    return ScraperBDTD(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        """147 trabalhos em páginas de 100."""
        mocker.patch("time.sleep")
        for pagina in (1, 2):
            _registrar(f"page_0{pagina}", pagina, lookfor=TEXTO, type="Title")

        df = scraper.raspar(pesquisa=TEXTO, campo="titulo")

        assert list(df.columns) == COLUNAS
        assert len(df) == 147
        assert df["id"].is_unique
        assert set(df["tipo"]) == {"Tese", "Dissertação"}
        assert df["ano"].dtype == "Int64"
        assert (df["termo_busca"] == TEXTO).all()
        moura = df.set_index("id").loc["PUC_MINS_e572c6e973f3a6d5a2f95e9e26d03d54"]
        assert (moura["autor"], moura["ano"], moura["tipo"]) == ("Moura, Marcelo de Souza", 2009, "Tese")
        assert moura["assuntos"] == "Estado de direito; Direito -; Democratização"
        assert moura["link"] == "http://bib.pucminas.br/teses/Direito_MouraMS_1.pdf"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_filtros(self, scraper, mocker):
        mocker.patch("time.sleep")
        filtros = ['format:"doctoralThesis"', 'publishDate:"[2004 TO 2014]"']
        _registrar("single_page", lookfor=TEXTO, type="Title", **{"filter[]": filtros})

        df = scraper.raspar(pesquisa=TEXTO, campo="titulo", tipo="tese", ano_inicio=2004, ano_fim=2014)

        assert list(df.columns) == COLUNAS
        assert len(df) == json.loads(load_sample("bdtd", "raspar/single_page.json"))["resultCount"]
        assert set(df["tipo"]) == {"Tese"}
        assert df["ano"].between(2004, 2014).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        """Palavra solta e frase vão ligadas por ``AND``."""
        _registrar("no_results", lookfor='pretuguês AND "pesquisa em direito"', type="AllFields")

        df = scraper.raspar(pesquisa='pretuguês "pesquisa em direito"')

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate
    def test_consulta_recusada_levanta_o_motivo(self, scraper):
        responses.add(responses.GET, API, json={"status": "ERROR", "statusMessage": "Invalid limit"}, status=400)
        with pytest.raises(APIError, match="Invalid limit"):
            scraper.raspar(pesquisa="direito")

    @responses.activate
    def test_recusa_fora_do_formato_mostra_o_corpo(self, scraper):
        responses.add(responses.GET, API, body="Forbidden", status=403)
        with pytest.raises(APIError, match="Forbidden"):
            scraper.raspar(pesquisa="direito")

    @responses.activate
    def test_503_intermitente(self, scraper, mocker):
        """O servidor responde 503 de vez em quando; quatro seguidos não derrubam a busca."""
        mocker.patch("time.sleep")
        for _ in range(4):
            responses.add(responses.GET, API, body="<h1>503 Service Unavailable</h1>", status=503)
        _registrar("no_results", lookfor="direito", type="AllFields")
        assert scraper.raspar(pesquisa="direito").empty
        assert len(responses.calls) == 5


@pytest.mark.parametrize(("parametros", "lookfor", "filtros"), [
    ({"pesquisa": "ensino jurídico OR drawback"}, "(ensino AND jurídico) OR drawback", None),
    ({"pesquisa": "“ensino jurídico”"}, '"ensino jurídico"', None),
    ({"ano_inicio": 2004}, "", ['publishDate:"[2004 TO *]"']),
    ({"ano_fim": 2003, "tipo": "dissertacao"}, "", ['format:"masterThesis"', 'publishDate:"[* TO 2003]"']),
])
def test_query(scraper, parametros, lookfor, filtros):
    query = scraper._set_query_base(**scraper._validar_parametros(**parametros))
    assert (query["lookfor"], query.get("filter[]")) == (lookfor, filtros)


@pytest.mark.parametrize("parametros", [
    {}, {"campo": "titulo"}, {"pesquisa": '"ensino jurídico'}, {"pesquisa": "ensino AND"},
    {"pesquisa": "-"}, {"pesquisa": ["ensino", "."]}, {"pesquisa": "*"}, {"pesquisa": '""'},
    {"pesquisa": "x", "tipo": "monografia"}, {"pesquisa": "x", "ano_inicio": 2014, "ano_fim": 2004},
])
@responses.activate
def test_recusa_antes_do_pedido(scraper, parametros):
    with pytest.raises(ValidationError):
        scraper.raspar(**parametros)
    assert not responses.calls


@responses.activate
def test_documentos_nao_vao_para_o_disco(tmp_path):
    amostra = json.loads(load_sample("bdtd", "raspar/single_page.json"))
    amostra["records"][0]["rawData"]["dc.contributor.advisor1ID.fl_str_mv"] = ["DOCUMENTO"]
    _registrar(amostra, lookfor=TEXTO, type="Title")
    scraper = ScraperBDTD()
    scraper.download_path = str(tmp_path)
    assert len(scraper.raspar(pesquisa=TEXTO, campo="titulo")) == 14
    pagina, = tmp_path.rglob("*.json")
    assert "DOCUMENTO" not in pagina.read_text("utf-8")


@responses.activate
def test_registro_sem_dados_sai_com_aviso():
    """Um registro defeituoso não pode derrubar a coleta das demais páginas."""
    amostra = json.loads(load_sample("bdtd", "raspar/single_page.json"))
    del amostra["records"][0]["rawData"]
    _registrar(amostra, lookfor=TEXTO, type="Title")
    with pytest.warns(UserWarning) as avisos:
        df = ScraperBDTD(debug=False).raspar(pesquisa=TEXTO, campo="titulo")
    assert len(df) == 13
    assert any("1 de 14 itens não puderam ser lidos" in str(aviso.message) for aviso in avisos)


class TestTrabalho:
    """Casos raros, montados: o registro real de base é o primeiro do sample."""

    @staticmethod
    def _ler(**trocas) -> dict:
        dados = json.loads(load_sample("bdtd", "raspar/page_01.json"))["records"][0]["rawData"]
        return ScraperBDTD(debug=False)._parse_trabalho({**dados, **trocas})

    def test_documento_do_orientador_nao_sai(self):
        linha = self._ler(**{
            "dc.contributor.advisor1.fl_str_mv": ["Silva, Ana"],
            "dc.contributor.advisor2.fl_str_mv": ["Souza, Rui", "Silva, Ana"],
            "dc.contributor.advisor-co1.fl_str_mv": ["Lima, Eva"],
            "dc.contributor.advisorco.pt_BR.fl_str_mv": ["Reis, Leo"],
            "dc.contributor.advisor1ID.fl_str_mv": ["documento"],
            "dc.contributor.advisor1Lattes.fl_str_mv": ["lattes"],
            "dc.contributor.advisorORCID.pt_BR.fl_str_mv": ["orcid"],
        })
        assert (linha["orientador"], linha["coorientador"]) == ("Silva, Ana; Souza, Rui", "Lima, Eva; Reis, Leo")

    def test_campos_ausentes_saem_nulos(self):
        linha = self._ler(url=None, topic=None, publishDate=["s.d."], description=None, title=None)
        assert [linha[c] for c in ("link", "outros_links", "assuntos", "ano", "resumo", "titulo")] == [None] * 6

    def test_mais_de_um_link(self):
        linha = self._ler(url=["", "http://a", "http://b", "http://a", "http://c"])
        assert (linha["link"], linha["outros_links"]) == ("http://a", "http://b http://c")
