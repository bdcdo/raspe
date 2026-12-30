"""Contrato offline para ``ScraperReceita.raspar``.

Os samples em ``tests/receita/samples/raspar/`` são respostas reais da API do
portal de normas da Receita Federal, gravadas por
``python -m tests.fixtures.capture.receita``.
"""

import json

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.receita import OutputReceita
from raspe.scrapers.receita import ScraperReceita
from tests._helpers import load_sample, load_sample_bytes

API = "https://normas.receita.fazenda.gov.br/api"
BUSCA = f"{API}/indexacao/ato/pesquisar"
COLUNAS = OutputReceita.colunas()
# O corpo da busca sem filtro nenhum; cada teste troca o que o seu filtro muda.
CORPO = {
    "tipoPesquisa": "formulario", "termo": "", "tipoData": "dataPublicacao", "dataInicio": "", "dataFim": "",
    "anoAto": "", "numeroAto": "", "apenasAtosVigentes": False, "apenasAtosInternos": False, "publicado": True,
    "internet": True, "tiposAtosSelecionados": "", "orgaosSelecionados": "", "refino": {},
    "ordenacaoColuna": "publicacao", "ordenacaoDirecao": "desc", "paginacaoQuantidadePorPagina": 1000,
    "skipAggregations": True,
}
# Itens reais dos catálogos do portal, só com os campos que o raspador lê.
TIPOS = [
    {"idTipoAto": 42, "nomeTipoAto": "Instrução Normativa", "siglaTipoAto": "IN"},
    {"idTipoAto": 79, "nomeTipoAto": "Instrução Normativa Conjunta", "siglaTipoAto": "IN Conj."},
]
ORGAOS = [
    {"idOrgao": 111, "nomeOrgao": "Coordenação-Geral de Tributação", "siglaOrgao": "Cosit"},
    {"idOrgao": 227, "nomeOrgao": "Secretaria da Receita Federal do Brasil", "siglaOrgao": "RFB"},
    {"idOrgao": 625, "nomeOrgao": "Secretaria Especial da Receita Federal do Brasil", "siglaOrgao": "RFB"},
]


# Com ``paginas``, a página continua com 200 atos, o tamanho com que os samples foram gravados.
COM_PAGINAS = {"paginacaoQuantidadePorPagina": 200}


def _registrar(filtros: dict, *amostras: str | bytes) -> None:
    """Registra as respostas de uma busca, uma por página; cada uma só casa com o corpo JSON completo."""
    for pagina, amostra in enumerate(amostras, start=1):
        responses.add(
            responses.POST, BUSCA,
            body=amostra if isinstance(amostra, bytes) else load_sample_bytes("receita", f"raspar/{amostra}.json"),
            status=200, content_type="application/json",
            match=[matchers.json_params_matcher({**CORPO, **filtros, "paginacaoPaginaAtual": pagina})],
        )


@pytest.fixture
def scraper():
    return ScraperReceita()


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        """258 atos em páginas de 200 → 2 páginas; as datas vão à API em DD/MM/YYYY."""
        mocker.patch("time.sleep")
        filtros = {"termo": "repetro", "dataInicio": "01/01/2018", "dataFim": "30/06/2019"}
        _registrar({**filtros, **COM_PAGINAS}, "page_01", "page_02")

        df = scraper.raspar(
            pesquisa="repetro", data_inicio="2018-01-01", data_fim="30/06/2019", paginas=range(1, 10)
        )

        assert list(df.columns) == COLUNAS
        assert len(df) == 258
        assert df["id"].is_unique
        assert df["data_publicacao"].between("2018-01-01", "2019-06-30").all()
        assert not df["ementa"].str.contains(r"<br|&[A-Za-z]+;").any()
        assert (df["termo_busca"] == "repetro").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_busca_inteira_sai_em_paginas_de_mil(self, scraper, mocker):
        """Os 258 atos cabem num pedido só, com as mesmas linhas da coleta em páginas de 200."""
        mocker.patch("time.sleep")
        paginas = [json.loads(load_sample("receita", f"raspar/{nome}.json")) for nome in ("page_01", "page_02")]
        inteira = {**paginas[0], "atos": paginas[0]["atos"] + paginas[1]["atos"]}
        _registrar({"termo": "repetro"}, json.dumps(inteira).encode())
        _registrar({"termo": "repetro", **COM_PAGINAS}, "page_01", "page_02")

        df = scraper.raspar(pesquisa="repetro")

        assert len(responses.calls) == 1
        assert len(df) == 258
        pd.testing.assert_frame_equal(df, scraper.raspar(pesquisa="repetro", paginas=range(1, 10)))

    @pytest.mark.parametrize("total, paginas", [(1000, 1), (1001, 2)])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_conta_as_paginas_de_mil(self, scraper, mocker, total, paginas):
        mocker.patch("time.sleep")
        pagina = json.loads(load_sample("receita", "raspar/single_page.json"))
        _registrar({"termo": "x"}, *[json.dumps({**pagina, "quantidadeTotal": total}).encode()] * paginas)

        scraper.raspar(pesquisa="x")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar({"termo": "drawback", "anoAto": "2020"}, "single_page")

        df = scraper.raspar(pesquisa="drawback", ano=2020)

        assert list(df.columns) == COLUNAS
        assert len(df) == 6
        in_1982 = df.set_index("id").loc[113050]
        assert (in_1982["tipo"], in_1982["sigla_tipo"], in_1982["numero"], in_1982["ano"], in_1982["orgao"]) == (
            "Instrução Normativa", "IN", "1982", 2020, "RFB",
        )
        assert (in_1982["data_ato"], in_1982["data_publicacao"]) == ("2020-10-09", "2020-10-13")
        assert df.set_index("id")["vigente"].to_dict() == {
            114645: False, 114445: True, 113050: True, 112741: True, 111500: False, 110848: True,
        }
        # No portal, a ementa vem com entidades e marcas de HTML.
        assert "MERCADORIA NACIONALIZADA. AQUISIÇÃO" in df.set_index("id").loc[110848, "ementa"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar({"termo": "termoinexistentexyz123"}, "no_results")

        df = scraper.raspar(pesquisa="termoinexistentexyz123")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_paginas_limita_a_coleta(self, scraper):
        """paginas=range(1, 2) baixa só a página 1 de 2; um pedido da página 2 não casaria com nenhum mock."""
        _registrar({"termo": "repetro", **COM_PAGINAS}, "page_01")

        assert len(scraper.raspar(pesquisa="repetro", paginas=range(1, 2))) == 200

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ato_conjunto_traz_as_siglas_de_todos_os_orgaos(self, scraper):
        pagina = json.loads(load_sample("receita", "raspar/single_page.json"))
        pagina["atos"][0]["orgaos"].append({**pagina["atos"][0]["orgaos"][0], "siglaOrgao": "PGFN"})
        _registrar({"termo": "drawback"}, json.dumps(pagina).encode())

        assert scraper.raspar(pesquisa="drawback").loc[0, "orgao"] == "RFB; PGFN"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ato_que_volta_na_pagina_seguinte_sai_uma_vez(self, scraper, mocker):
        """Ato publicado no meio da coleta empurra a lista, e a página 2 repete atos da 1."""
        mocker.patch("time.sleep")
        _registrar({"termo": "repetro", **COM_PAGINAS}, "page_01", "page_01")

        df = scraper.raspar(pesquisa="repetro", paginas=range(1, 10))

        assert len(df) == 200
        assert df["id"].is_unique

    @responses.activate(assert_all_requests_are_fired=True)
    def test_marca_no_meio_da_palavra_nao_vira_espaco(self, scraper):
        pagina = json.loads(load_sample("receita", "raspar/single_page.json"))
        pagina["atos"][0]["ementa"] = "<p>Revoga a NE n<strike>º</strike> 18.</p><p>Assunto:<br/>IPI</p>"
        _registrar({"termo": "drawback"}, json.dumps(pagina).encode())

        assert scraper.raspar(pesquisa="drawback").loc[0, "ementa"] == "Revoga a NE nº 18. Assunto: IPI"


class TestFiltros:
    """Cada parâmetro de ``raspar()`` vira o campo certo do corpo (o matcher exige o corpo inteiro)."""

    @pytest.mark.parametrize(
        ("parametros", "filtros"),
        [
            pytest.param({}, {}, id="sem_filtro"),
            pytest.param({"numero": 2121}, {"numeroAto": "2121"}, id="numero"),
            pytest.param({"tipo": " ", "orgao": ""}, {}, id="tipo_e_orgao_em_branco"),
            pytest.param({"apenas_vigentes": True}, {"apenasAtosVigentes": True}, id="apenas_vigentes"),
            pytest.param({"data_inicio": "2020-03-01"}, {"dataInicio": "01/03/2020"}, id="so_data_inicio"),
            pytest.param({"data_inicio": "2020-03-01", "data_fim": " "}, {"dataInicio": "01/03/2020"}, id="fim_vazio"),
        ],
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_parametro_vira_filtro_da_api(self, scraper, parametros, filtros):
        _registrar(filtros, "single_page")

        assert len(scraper.raspar(**parametros)) == 6

    @pytest.mark.parametrize("tipo", ["Instrução Normativa", "instrução normativa", "IN"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_tipo_pelo_nome_ou_pela_sigla(self, scraper, tipo):
        responses.add(responses.GET, f"{API}/tipoAto", json=TIPOS)
        _registrar({"tiposAtosSelecionados": "42"}, "single_page")

        assert len(scraper.raspar(tipo=tipo)) == 6

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sigla_com_mais_de_um_orgao_busca_todos(self, scraper):
        responses.add(responses.GET, f"{API}/orgao", json=ORGAOS)
        _registrar({"orgaosSelecionados": "227,625"}, "single_page")

        assert len(scraper.raspar(orgao="rfb")) == 6

    @responses.activate(assert_all_requests_are_fired=True)
    def test_catalogo_repete_apos_503_e_serve_a_todos_os_termos(self, scraper, mocker):
        """Um GET com 503, outro com o catálogo, e nenhum a mais para o segundo termo da lista."""
        mocker.patch("time.sleep")
        responses.add(responses.GET, f"{API}/tipoAto", status=503)
        responses.add(responses.GET, f"{API}/tipoAto", json=TIPOS)
        for termo in ("drawback", "repetro"):
            _registrar({"termo": termo, "tiposAtosSelecionados": "42"}, "single_page")

        assert len(scraper.raspar(pesquisa=["drawback", "repetro"], tipo="IN")) == 12
        assert len(responses.calls) == 4

    @pytest.mark.parametrize(
        ("filtro", "caminho", "catalogo"), [("tipo", "tipoAto", TIPOS), ("orgao", "orgao", ORGAOS)]
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_tipo_ou_orgao_que_nao_existe_levanta_antes_da_busca(self, scraper, filtro, caminho, catalogo):
        """Sem o erro, a API ignoraria o engano ou devolveria zero atos."""
        responses.add(responses.GET, f"{API}/{caminho}", json=catalogo)

        with pytest.raises(ValidationError, match=f"'{filtro}' 'XYZ' não existe no portal"):
            scraper.raspar(**{filtro: "XYZ"})

    def test_parametro_desconhecido_levanta_antes_da_busca(self, scraper):
        with pytest.raises(ValidationError, match="'tipo_ato': parâmetro desconhecido"):
            scraper.raspar(tipo_ato="IN")


class TestErros:
    @pytest.mark.parametrize(
        ("corpo", "mensagem"),
        [
            ("<html>manutenção</html>", "tipoAto .* não é JSON"),
            ("{}", "o catálogo 'tipoAto' do portal não veio como lista"),
        ],
    )
    @responses.activate
    def test_catalogo_fora_do_formato_levanta_erro(self, scraper, corpo, mensagem):
        responses.add(responses.GET, f"{API}/tipoAto", status=200, body=corpo)

        with pytest.raises(APIError, match=mensagem):
            scraper.raspar(tipo="IN")

    @responses.activate
    def test_consulta_recusada_leva_a_explicacao_da_api(self, scraper):
        responses.add(
            responses.POST, BUSCA, status=400,
            json={"detail": "Failed to read request", "status": 400, "title": "Bad Request"},
        )

        with pytest.raises(APIError, match=r"RECEITA: a API recusou a consulta \(HTTP 400\): Failed to read request"):
            scraper.raspar(pesquisa="drawback")

    @pytest.mark.parametrize(
        ("corpo", "mensagem"),
        [
            ("<html>manutenção</html>", "não é JSON"),
            ("{}", "sem a contagem de resultados"),
            ('{"quantidadeTotal": null}', "sem a contagem de resultados"),
        ],
    )
    @responses.activate
    def test_resposta_sem_contagem_levanta_erro(self, scraper, corpo, mensagem):
        responses.add(responses.POST, BUSCA, status=200, body=corpo)

        with pytest.raises(APIError, match=mensagem):
            scraper.raspar(pesquisa="drawback")

    @responses.activate
    def test_ato_sem_campo_esperado_levanta_erro(self, scraper):
        pagina = json.loads(load_sample("receita", "raspar/single_page.json"))
        del pagina["atos"][0]["ementa"]
        _registrar({"termo": "drawback"}, json.dumps(pagina).encode())

        with pytest.raises(ScraperError, match="KeyError: 'ementa'"):
            scraper.raspar(pesquisa="drawback")
