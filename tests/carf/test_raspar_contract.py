"""Contratos offline de ``raspe.carf()`` e ``raspe.carf_inteiro_teor()``.

Os samples são respostas reais do portal do CARF, gravadas por
``python -m tests.fixtures.capture.carf``.
"""

import json

import pytest
import responses
from responses import matchers
from responses.registries import OrderedRegistry

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.carf import OutputCarf, OutputCarfInteiroTeor
from raspe.scrapers.carf import ScraperCarf, ScraperCarfInteiroTeor
from tests._helpers import load_sample, load_sample_bytes

PORTAL = "https://acordaos.economia.gov.br"
COLUNAS = OutputCarf.colunas()
TEXTO = '"stock options"'
ATE_2023 = {"dt_publicacao": {"ate": "2023-04-20"}}
PDF = "10925723207201149_6489966.pdf"

# O aviso sobre os acórdãos sem data sai em toda busca com data; test_filtro_de_data_avisa o confere.
pytestmark = pytest.mark.filterwarnings("ignore:CARF. a busca filtra pela data:UserWarning")


def _registrar(corpo: dict, amostra: str | dict, rota: str = "busca") -> None:
    """Registra uma resposta, que só casa com o corpo JSON completo do pedido."""
    responses.add(
        responses.POST, f"{PORTAL}/api/{rota}",
        body=json.dumps(amostra) if isinstance(amostra, dict) else load_sample_bytes("carf", f"raspar/{amostra}.json"),
        content_type="application/json", match=[matchers.json_params_matcher(corpo)],
    )


def _pagina(numero: int, **corpo) -> dict:
    return {**corpo, "tamanho": 100, "pagina": numero}


def _amostra(nome: str) -> dict:
    return json.loads(load_sample("carf", f"raspar/{nome}.json"))


@pytest.fixture
def scraper():
    return ScraperCarf(debug=False)


@pytest.fixture
def inteiro_teor():
    return ScraperCarfInteiroTeor(debug=False)


class TestRasparContract:
    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        """152 acórdãos em páginas de 100."""
        mocker.patch("time.sleep")
        for pagina in (1, 2):
            _registrar(_pagina(pagina, texto=TEXTO, datas=ATE_2023), f"page_0{pagina}")

        df = scraper.raspar(pesquisa=TEXTO, data_fim="20/04/2023")

        assert list(df.columns) == COLUNAS
        assert len(df) == 152
        assert df["id"].is_unique
        assert (df["data_publicacao"] <= "2023-04-20").all()
        assert (df["termo_busca"] == TEXTO).all()
        primeiro = df.loc[0]
        assert (primeiro["processo"], primeiro["acordao"]) == ("10925.723207/2011-49", "9202-009.783")
        assert df["secao"].isna()[0]
        assert primeiro["texto_indexado"] and not primeiro["sem_conteudo"]
        assert primeiro["url_pdf"] == f"{PORTAL}/documentos/{PDF}"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_todas_as_grafias_do_relator(self, scraper, mocker):
        """O filtro do portal é exato: vão as grafias que só mudam em caixa, acento e espaço, e não os outros nomes."""
        mocker.patch("time.sleep")
        grafias = ["MARIA HELENA COTTA CARDOZO", "Maria Helena Cotta Cardozo "]
        _registrar(
            {"campo": "relator", "termo": "maria helena cotta cardozo"},
            {"sugestoes": [{"valor": v, "total": 1} for v in (*grafias, "Maria Helena Cotta Cardozo-Relatora Ad Hoc")]},
            "sugestoes",
        )
        _registrar(_pagina(1, texto=TEXTO, filtros={"relator": grafias}, datas=ATE_2023), "single_page")

        df = scraper.raspar(pesquisa=TEXTO, data_fim="2023-04-20", relator="maria helena cotta cardozo")

        assert list(df.columns) == COLUNAS
        assert len(df) == 8

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar(_pagina(1, texto="termoinexistentexyz123"), "no_results")

        df = scraper.raspar(pesquisa="termoinexistentexyz123")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_exportacao_num_pedido_so_e_sem_o_pdf(self, scraper):
        """As linhas da exportação não têm id, e nenhuma pode sair como repetida."""
        sessao = {"de": "2021-01-01", "ate": "2021-12-31"}
        _registrar({"texto": TEXTO, "datas": {**ATE_2023, "dt_sessao": sessao}, "formato": "json"},
                   "exportacao", "exportar")

        df = scraper.raspar(pesquisa=TEXTO, data_fim="2023-04-20", data_sessao_inicio="2021-01-01",
                            data_sessao_fim="2021-12-31", exportacao=True)

        assert list(df.columns) == COLUNAS
        assert len(df) == _amostra("exportacao")["total"] > 1
        assert df[["id", "arquivo_pdf", "url_pdf"]].isna().all(axis=None)
        assert df["processo"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_paginas_limita_a_coleta(self, scraper):
        _registrar(_pagina(1, texto=TEXTO), "page_01")

        assert len(scraper.raspar(pesquisa=TEXTO, paginas=range(1, 2))) == 100

    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_pagina_deslocada_avisa_e_nao_repete(self, scraper, mocker):
        mocker.patch("time.sleep")
        for pagina in (1, 2):
            _registrar(_pagina(pagina, texto=TEXTO), "page_01")

        with pytest.warns(UserWarning, match="informou 152 acórdãos, e vieram 100"):
            df = scraper.raspar(pesquisa=TEXTO)

        assert len(df) == 100


class TestFiltros:
    @pytest.mark.parametrize(
        ("parametros", "corpo"),
        [
            ({"processo": " 10925723207201149 "}, {"filtros": {"processo": ["10925723207201149"]}}),
            ({"acordao": "9202-009.783"}, {"filtros": {"decisao": ["9202-009.783"]}}),
            ({"secao": "terceira secao de julgamento"}, {"filtros": {"secao": ["Terceira Seção De Julgamento"]}}),
            ({"texto_decisao": "stock options"}, {"filtros": {"decisao_texto": ["stock AND options"]}}),
            ({"texto_decisao": "“negar provimento” voto"},
             {"filtros": {"decisao_texto": ['"negar provimento" AND voto']}}),
            ({"ano_sessao": 2021}, {"filtros": {"ano_sessao": ["2021"]}}),
            ({"ano_publicacao": 2021}, {"filtros": {"ano_publicacao": ["2021"]}}),
            ({"mes_publicacao": 202110}, {"filtros": {"anomes_publicacao": ["202110"]}}),
            ({"data_sessao_inicio": "01/02/2021"}, {"datas": {"dt_sessao": {"de": "2021-02-01"}}}),
        ],
        ids=lambda valor: next(iter(valor)),
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_parametro_vira_filtro_da_api(self, scraper, parametros, corpo):
        _registrar(_pagina(1, **corpo), "single_page")

        assert len(scraper.raspar(**parametros)) == 8

    @pytest.mark.parametrize("campo", ["camara", "turma"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_grafia_e_pedida_uma_vez_para_todos_os_termos(self, scraper, mocker, campo):
        mocker.patch("time.sleep")
        _registrar({"campo": campo, "termo": "quarta camara"}, {"sugestoes": [{"valor": "Quarta Câmara"}]}, "sugestoes")
        for termo in ("a", "b"):
            _registrar(_pagina(1, texto=termo, filtros={campo: ["Quarta Câmara"]}), "single_page")

        assert len(scraper.raspar(pesquisa=["a", "b"], **{campo: "quarta camara"})) == 16
        assert len(responses.calls) == 3

    @responses.activate(assert_all_requests_are_fired=True)
    def test_nome_que_o_portal_nao_tem_levanta_com_os_parecidos(self, scraper):
        _registrar({"campo": "relator", "termo": "Cotta"}, {"sugestoes": [{"valor": "MAGDA COTTA CARDOZO"}]},
                   "sugestoes")

        with pytest.raises(ValidationError, match=r"'relator' 'Cotta' não existe.*\['MAGDA COTTA CARDOZO'\]"):
            scraper.raspar(relator="Cotta")

    @responses.activate
    def test_nome_errado_e_pedido_uma_vez_para_todos_os_termos(self, scraper):
        _registrar({"campo": "relator", "termo": "Cotta"}, {"sugestoes": []}, "sugestoes")

        with pytest.raises(ValidationError, match="'relator' 'Cotta' não existe"):
            scraper.raspar(pesquisa=["a", "b"], relator="Cotta")

        assert len(responses.calls) == 1

    @responses.activate
    @pytest.mark.parametrize(
        ("filtro", "datas"),
        [
            ({"data_fim": "2023-04-20"}, "de publicação,"),
            ({"mes_publicacao": "202110"}, "de publicação,"),
            ({"data_sessao_inicio": "2021-01-01"}, "de sessão,"),
            ({"ano_sessao": 2021, "ano_publicacao": 2021}, "de publicação e pela de sessão,"),
        ],
    )
    def test_filtro_de_data_avisa(self, scraper, filtro, datas):
        """O portal deixa de fora os acórdãos cadastrados sem a data, e o aviso sai uma vez, também na lista."""
        responses.add(responses.POST, f"{PORTAL}/api/busca", body=load_sample("carf", "raspar/no_results.json"))

        with pytest.warns(UserWarning, match=f"filtra pela data {datas}") as avisos:
            scraper.raspar(pesquisa=["xqzwvk", "xqzwvj"], **filtro)

        assert len(avisos) == 1

    @responses.activate
    def test_sem_filtro_de_data_nao_avisa(self, scraper, recwarn):
        _registrar(_pagina(1, texto=TEXTO), "single_page")

        scraper.raspar(pesquisa="“stock options”", data_fim=" ")

        assert not recwarn.list

    @responses.activate
    def test_sugestoes_cortadas_pelo_portal(self, scraper, mocker):
        """O portal para em 20 nomes: uma grafia pode ter ficado de fora, e o nome ausente pode existir."""
        mocker.patch("time.sleep")
        sugestoes = {"sugestoes": [{"valor": f"Maria {n}"} for n in range(20)]}
        _registrar({"campo": "relator", "termo": "maria 1"}, sugestoes, "sugestoes")
        _registrar({"campo": "relator", "termo": "maria"}, sugestoes, "sugestoes")
        _registrar(_pagina(1, filtros={"relator": ["Maria 1"]}), "single_page")

        with pytest.warns(UserWarning, match="só sugere 20 nomes, e pode haver outras grafias"):
            assert len(scraper.raspar(relator="maria 1")) == 8
        with pytest.raises(ValidationError, match="não está entre os 20 nomes que o portal do CARF sugere"):
            scraper.raspar(relator="maria")

    @pytest.mark.parametrize(
        ("parametros", "mensagem"),
        [
            ({}, "informe 'pesquisa' ou ao menos um filtro"),
            ({"pesquisa": ["multa", " "]}, "informe 'pesquisa' ou ao menos um filtro"),
            ({"pesquisa": ["multa", '"stock options']}, "aspas .* não fecham"),
            ({"texto_decisao": "(negar"}, "parênteses .* não fecham"),
            ({"mes_publicacao": "2021-10"}, "vai em AAAAMM"),
            ({"ano_sessao": 21}, "ano_sessao"),
            ({"data_sessao_inicio": "2021-02-01", "data_sessao_fim": "2021-01-01"}, "não pode ser posterior"),
            ({"pesquisa": "x", "exportacao": True}, "exige 'data_sessao_inicio' e 'data_sessao_fim'"),
            ({"exportacao": True, "data_sessao_inicio": "2021-01-01", "data_sessao_fim": "2021-02-01",
              "paginas": range(1, 2)}, "'paginas' não vale com 'exportacao'"),
            ({"secao": "Quarta Seção"}, "'secao': valor 'Quarta Seção' inválido"),
        ],
    )
    def test_busca_invalida_levanta_antes_do_pedido(self, scraper, parametros, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**parametros)


class TestErros:
    @responses.activate
    def test_consulta_recusada_leva_o_motivo_da_api(self, scraper):
        responses.add(responses.POST, f"{PORTAL}/api/busca", status=400, json={"erro": {
            "codigo": "requisicao_invalida", "mensagem": "Requisição inválida.",
            "detalhes": [{"campo": "texto", "motivo": "o curinga precisa de 3 letras"}],
        }})

        with pytest.raises(APIError, match=r"HTTP 400\): Requisição inválida.; texto: o curinga precisa de 3 letras"):
            scraper.raspar(pesquisa="ab*")

    @responses.activate
    def test_exportacao_acima_do_limite_leva_a_contagem_do_portal(self, scraper):
        responses.add(responses.POST, f"{PORTAL}/api/exportar", status=422, json={"erro": {
            "codigo": "resultado_grande", "mensagem": "A busca tem 472293 acórdãos e a exportação vai até 100000.",
        }})

        with pytest.raises(APIError, match=r"HTTP 422\): A busca tem 472293 acórdãos"):
            scraper.raspar(exportacao=True, data_sessao_inicio="2000-01-01", data_sessao_fim="2025-12-31")

    @pytest.mark.parametrize("corpo", ["[]", "{}", '{"total": null}'])
    @responses.activate
    def test_resposta_sem_contagem_levanta_erro(self, scraper, corpo):
        responses.add(responses.POST, f"{PORTAL}/api/busca", body=corpo)

        with pytest.raises(APIError, match="sem a contagem de resultados"):
            scraper.raspar(pesquisa="x")

    @responses.activate
    def test_403_sem_json_e_sugestoes_fora_do_formato(self, scraper):
        responses.add(responses.POST, f"{PORTAL}/api/busca", status=403, body="<html>bloqueado</html>")
        responses.add(responses.POST, f"{PORTAL}/api/sugestoes", json={})

        with pytest.raises(APIError, match=r"HTTP 403\): <html>bloqueado"):
            scraper.raspar(pesquisa="x")
        with pytest.raises(APIError, match="não traz as sugestões de 'turma'"):
            scraper.raspar(turma="x")

    @pytest.mark.parametrize("nome", ["single_page", "no_results"])
    @responses.activate
    def test_resposta_parcial_avisa(self, scraper, nome):
        _registrar(_pagina(1, texto="x"), {**_amostra(nome), "parcial": True})

        with pytest.warns(UserWarning, match="a resposta é parcial"):
            scraper.raspar(pesquisa="x")

    @responses.activate
    def test_teto_do_portal_avisa(self, scraper):
        _registrar(_pagina(1, texto="x"), {**_amostra("page_01"), "total": 20_001})

        with pytest.warns(UserWarning, match="o limite é 20,000.*exportacao=True"):
            scraper.raspar(pesquisa="x", paginas=range(1, 2))

    @responses.activate
    def test_acordao_sem_campo_esperado_levanta_erro(self, scraper):
        pagina = _amostra("single_page")
        del pagina["resultados"][0]["arquivo_pdf"]
        _registrar(_pagina(1, texto="x"), pagina)

        with pytest.raises(ScraperError, match="KeyError: 'arquivo_pdf'"):
            scraper.raspar(pesquisa="x")


class TestInteiroTeor:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_pdf_sai_do_involucro_e_o_que_falta_sai_nulo(self, inteiro_teor, mocker):
        mocker.patch("time.sleep")
        corpo = load_sample_bytes("carf", f"carf_inteiro_teor/{PDF}")
        responses.add(responses.GET, f"{PORTAL}/documentos/{PDF}", body=corpo, content_type="application/pdf")
        responses.add(responses.GET, f"{PORTAL}/documentos/0_0.pdf", status=404)

        with pytest.warns(UserWarning, match=r"não tem 1 de 2 arquivos.*\['0_0.pdf'\]"):
            df = inteiro_teor.raspar(arquivo_pdf=[PDF, "0_0.pdf"])

        assert list(df.columns) == OutputCarfInteiroTeor.colunas()
        assert df["arquivo_pdf"].tolist() == [PDF, "0_0.pdf"]
        assert corpo.startswith(b"PGCOPY")
        assert df.loc[0, "conteudo"] == corpo[25:-2]
        assert df.loc[0, "conteudo"].startswith(b"%PDF-")
        assert df["conteudo"].isna().tolist() == [False, True]

    @pytest.mark.parametrize("corpo", [b"%PDF-1.4 x", b"\r\n%PDF-1.4 x"], ids=["direto", "com_quebra_antes"])
    @responses.activate
    def test_pdf_sem_involucro_passa_como_veio(self, inteiro_teor, corpo):
        responses.add(responses.GET, f"{PORTAL}/documentos/{PDF}", body=corpo)

        assert inteiro_teor.raspar(arquivo_pdf=PDF).loc[0, "conteudo"] == corpo

    @responses.activate
    def test_recusa_leva_o_motivo_do_portal(self, inteiro_teor):
        responses.add(responses.GET, f"{PORTAL}/documentos/{PDF}", status=400,
                      json={"erro": {"mensagem": "Requisição inválida."}})

        with pytest.raises(APIError, match=r"HTTP 400\): Requisição inválida\.$"):
            inteiro_teor.raspar(arquivo_pdf=PDF)

    @pytest.mark.parametrize("corte", [12, 22, 500])
    @responses.activate
    def test_arquivo_cortado_levanta_erro(self, inteiro_teor, corte):
        corpo = load_sample_bytes("carf", f"carf_inteiro_teor/{PDF}")[:corte]
        responses.add(responses.GET, f"{PORTAL}/documentos/{PDF}", body=corpo)

        with pytest.raises(APIError, match="não é um PDF inteiro"):
            inteiro_teor.raspar(arquivo_pdf=PDF)
