"""Contratos offline de ``camara.proposicoes_busca()``.

Os samples são respostas reais do site da Câmara, gravadas por
``python -m tests.fixtures.capture.camara_proposicoes_busca``.
"""

import json

import pytest
import responses
from responses import matchers
from responses.registries import OrderedRegistry

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.camara_proposicoes_busca import OutputCamaraProposicoesBusca
from raspe.scrapers.camara_proposicoes_busca import ScraperCamaraProposicoesBusca
from tests._helpers import load_sample, load_sample_bytes

URL = "https://www.camara.leg.br/api/v1/busca/proposicoes/_search"
COLUNAS = OutputCamaraProposicoesBusca.colunas()
ABORTO = {"q": "(aborto)", "tiposDeProposicao": "PL", "ano": 2019}


def _registrar(pedido: dict, amostra: str | dict, pagina: int = 1, size: int = 500) -> None:
    """Registra uma resposta, que só casa com o corpo JSON completo do pedido."""
    corpo = (
        json.dumps(amostra) if isinstance(amostra, dict)
        else load_sample_bytes("camara_proposicoes_busca", f"raspar/{amostra}.json")
    )
    esperado = {"order": "data", "size": size, "pagina": pagina, **pedido}
    responses.add(
        responses.POST, URL, body=corpo, content_type="application/json",
        match=[matchers.json_params_matcher(esperado)],
    )


def _amostra(nome: str) -> dict:
    return json.loads(load_sample("camara_proposicoes_busca", f"raspar/{nome}.json"))


@pytest.fixture
def scraper():
    return ScraperCamaraProposicoesBusca(debug=False)


class TestRasparContract:
    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        """37 PLs em páginas de 20, o tamanho dos samples."""
        mocker.patch("time.sleep")
        scraper.ITENS_POR_PAGINA = 20
        for pagina in (1, 2):
            _registrar(ABORTO, f"page_0{pagina}", pagina, size=20)

        df = scraper.raspar(pesquisa="aborto", sigla_tipo="pl", ano=2019)

        assert list(df.columns) == COLUNAS
        assert len(df) == 37 and df["id"].is_unique
        assert set(df["sigla_tipo"]) == {"PL"} and set(df["ano"]) == {2019}
        assert (df["termo_busca"] == "aborto").all()
        assert df["data_apresentacao"].str.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d").all()
        so_no_teor = df[df["encontrado_em"].map(lambda campos: campos == ["inteiro_teor"])]
        assert not so_no_teor.empty
        assert so_no_teor["trechos"].map(lambda trechos: "aborto" in " ".join(trechos).lower()).any()
        assert not df["trechos"].map(lambda trechos: "<span" in " ".join(trechos)).any()
        assert df["em_tramitacao"].dtype == "boolean" and df["em_tramitacao"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        dia = "2020-03-18"
        _registrar(
            {"q": "(telemedicina)", "tiposDeProposicao": "PL", "dataInicial": dia, "dataFinal": dia}, "single_page"
        )

        df = scraper.raspar(pesquisa="telemedicina", sigla_tipo="PL", data_inicio=dia, data_fim=dia)

        assert len(df) == 1
        linha = df.loc[0]
        assert (linha["id"], linha["titulo"], linha["situacao"]) == (
            2239462, "PL 696/2020", "Transformado em Norma Jurídica"
        )
        assert not linha["em_tramitacao"]
        assert linha["encontrado_em"] == ["ementa", "palavras_chave", "inteiro_teor"]
        assert linha["url_inteiro_teor"].endswith("?codteor=1867127")
        assert linha["autores"][0] == {
            "id": 204528, "nome": "Adriana Ventura", "tipo": "Deputado(a)", "sigla_partido": "NOVO",
            "sigla_uf": "SP",
        }

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar({"q": "(termoinexistentexyz123)"}, "no_results")

        df = scraper.raspar(pesquisa="termoinexistentexyz123")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestConsulta:
    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize("pesquisa, q", [
        ("jogos de azar", "(jogos de azar)"),
        # Sem os parênteses, o site perde um lado do OR ao juntar o filtro de tipo.
        ('“jogos de azar” OR loteria', '("jogos de azar" OR loteria)'),
        ("jogos azar OR loteria", "((jogos azar) OR loteria)"),
        ("-bingo (jogos OR azar)", "(-bingo (jogos OR azar))"),
        # Fora das aspas, a barra e os dois-pontos são operadores do site.
        ("lei 11.340/2006", r"(lei 11.340\/2006)"),
        ("quem pode loteria?", r"(quem pode loteria\?)"),
        ('"11.340/2006" ementa: loter*', r'("11.340/2006" ementa\: loter*)'),
    ])
    def test_texto_da_busca(self, scraper, pesquisa, q):
        _registrar({"q": q}, "no_results")
        assert scraper.raspar(pesquisa=pesquisa).empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_filtros_sem_pesquisa(self, scraper):
        _registrar(
            {"q": "", "tiposDeProposicao": "PL,PDL", "dataInicial": "2019-02-01", "dataFinal": "2019-02-28"},
            "no_results",
        )
        assert scraper.raspar(sigla_tipo="pl, pdl", data_inicio="01/02/2019", data_fim="28/02/2019").empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_em_branco_nao_filtra(self, scraper):
        _registrar({"q": "(aborto)"}, "no_results")
        assert scraper.raspar(pesquisa="aborto", data_inicio=" ", data_fim="").empty

    @pytest.mark.parametrize("parametros", [
        {}, {"pesquisa": '"jogos de azar'}, {"pesquisa": "jogos OR"}, {"pesquisa": " - "},
        {"pesquisa": "aborto", "sigla_tipo": " , "},
    ])
    def test_busca_malformada_ou_sem_criterio_recusa(self, scraper, parametros):
        with pytest.raises(ValidationError):
            scraper.raspar(**parametros)

    @responses.activate
    def test_acima_do_teto_avisa(self, scraper, mocker):
        mocker.patch("time.sleep")
        corpo = _amostra("single_page")
        corpo["hits"]["total"]["value"] = 149_116
        _registrar({"q": "", "tiposDeProposicao": "PL"}, corpo)

        with pytest.warns(UserWarning, match="limite é 10,000"):
            df = scraper.raspar(sigla_tipo="PL", paginas=range(1, 2))

        assert len(df) == 1

    @responses.activate
    @pytest.mark.parametrize("falha", [{"timed_out": True}, {"_shards": {"total": 1, "failed": 1}}])
    @pytest.mark.parametrize("amostra", ["single_page", "no_results"])
    def test_resposta_parcial_avisa(self, scraper, falha, amostra):
        _registrar({"q": "(aborto)"}, {**_amostra(amostra), **falha})

        with pytest.warns(UserWarning, match="não procurou na base inteira"):
            scraper.raspar(pesquisa="aborto")


class TestErros:
    @responses.activate
    def test_firewall_explica_a_saida(self, scraper):
        responses.add(responses.POST, URL, status=403, body="<!DOCTYPE html><title>Erro 403</title>")
        with pytest.raises(APIError, match="firewall.*negação no começo"):
            scraper.raspar(pesquisa="(jogos OR azar) -bingo")

    @responses.activate
    def test_firewall_na_pagina_2_tambem_explica(self, scraper, mocker):
        mocker.patch("time.sleep")
        scraper.ITENS_POR_PAGINA = 20
        _registrar(ABORTO, "page_01", 1, size=20)
        responses.add(responses.POST, URL, status=403, body="<!DOCTYPE html>")
        with pytest.raises(APIError, match="firewall"):
            scraper.raspar(pesquisa="aborto", sigla_tipo="PL", ano=2019)

    @responses.activate
    def test_recusa_traz_o_corpo(self, scraper):
        responses.add(responses.POST, URL, status=400, body="ErrorCause: Failed to parse query")
        with pytest.raises(APIError, match="Failed to parse query"):
            scraper.raspar(pesquisa="aborto")

    @responses.activate
    def test_resposta_sem_contagem_levanta(self, scraper):
        responses.add(responses.POST, URL, json={"hits": {}})
        with pytest.raises(APIError, match="contagem"):
            scraper.raspar(pesquisa="aborto")

    @responses.activate
    @pytest.mark.parametrize("corpo", ["null", "[]"])
    def test_resposta_que_nao_e_objeto_levanta(self, scraper, corpo):
        responses.add(responses.POST, URL, body=corpo, content_type="application/json")
        with pytest.raises(APIError, match="não é um objeto JSON"):
            scraper.raspar(pesquisa="aborto")

    @responses.activate
    def test_proposicao_ilegivel_nao_derruba_as_demais(self, scraper):
        corpo = _amostra("page_01")
        itens = corpo["hits"]["hits"]
        del itens[0]["_source"]["titulo"]
        corpo["hits"]["total"]["value"] = len(itens)
        _registrar({"q": "(aborto)"}, corpo)

        with pytest.warns(UserWarning) as avisos:
            df = scraper.raspar(pesquisa="aborto")

        assert any(f"1 de {len(itens)} itens não puderam ser lidos" in str(aviso.message) for aviso in avisos)
        assert len(df) == len(itens) - 1

    @responses.activate
    def test_campo_descritivo_ausente_sai_nulo(self, scraper):
        corpo = _amostra("single_page")
        fonte = corpo["hits"]["hits"][0]["_source"]
        for campo in ("situacaoAtual", "txtRegime", "emTramitacao", "autores", "codArquivoTeor"):
            del fonte[campo]
        _registrar({"q": "(aborto)"}, corpo)

        linha = scraper.raspar(pesquisa="aborto").loc[0]

        assert linha[["situacao", "regime", "em_tramitacao", "url_inteiro_teor"]].isna().all()
        assert linha["autores"] == []

    @responses.activate
    def test_proposicao_sem_campo_de_identificacao_levanta(self, scraper):
        corpo = _amostra("single_page")
        del corpo["hits"]["hits"][0]["_source"]["titulo"]
        _registrar({"q": "(aborto)"}, corpo)
        with pytest.raises(ScraperError):
            scraper.raspar(pesquisa="aborto")
