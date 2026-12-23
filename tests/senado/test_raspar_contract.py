"""Contrato offline para ``ScraperSenadoFederal.raspar``.

``page_01``, ``page_02``, ``single_page`` e ``no_results`` são buscas reais,
gravadas por ``python -m tests.fixtures.capture.senado``. ``anti_robo.html`` é
a verificação anti-robô real (2026-11-14), servida com HTTP 200, que o
raspador resolve sozinho; o IP do cliente foi trocado por um IP de documentação.
"""

import hashlib
from urllib.parse import parse_qs

import pytest
import requests
import responses
from responses import registries

from raspe.exceptions import ScraperError
from raspe.schemas import OutputSenado
from raspe.scrapers.senado import ScraperSenadoFederal
from tests._helpers import load_sample_bytes

API_URL = "https://www6g.senado.leg.br/busca"
DESAFIO_URL = "https://www6g.senado.leg.br/_challenge"


@pytest.fixture
def scraper():
    return ScraperSenadoFederal()


class TestRasparContract:
    @responses.activate(registry=registries.OrderedRegistry)
    def test_typical_paginacao(self, scraper, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/page_01.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/page_02.html"),
            status=200, content_type="text/html; charset=utf-8",
        )

        df = scraper.raspar(pesquisa="doenças raras", paginas=range(1, 3))
        assert list(df.columns) == OutputSenado.colunas()
        assert len(df) == 20

        norma = df.set_index("titulo").loc["Decreto nº 10.558 de 03/12/2020 (Publicação Original)"]
        assert norma["ementa"] == "Institui o Comitê Interministerial de Doenças Raras."
        assert norma["data_norma"] == "03/12/2020"
        assert norma["trecho"].startswith("Institui o Comitê Interministerial")

    @responses.activate
    def test_single_page(self, scraper, mocker):
        """A ementa cortada na tela sai inteira, do ``title`` do parágrafo."""
        mocker.patch("time.sleep")
        body = load_sample_bytes("senado", "raspar/single_page.html")
        assert "Lei Orgâ...".encode() in body, "o sample perdeu a ementa cortada"
        responses.add(
            responses.GET, API_URL,
            body=body,
            status=200, content_type="text/html; charset=utf-8",
        )

        df = scraper.raspar(pesquisa="doenças raras", ano=2023)
        assert list(df.columns) == OutputSenado.colunas()
        assert len(df) == 4
        ementa = df.set_index("titulo").loc["Lei nº 14.758 de 19/12/2023 (Publicação Original)", "ementa"]
        assert ementa.endswith("(Lei Orgânica da Saúde).")

    @responses.activate
    def test_resultado_sem_botao_da_ficha_tem_link_detalhes_nulo(self, scraper, mocker):
        mocker.patch("time.sleep")
        body = load_sample_bytes("senado", "raspar/single_page.html").replace(b"<a class=\"btn", b"<span class=\"btn")
        responses.add(
            responses.GET, API_URL, body=body, status=200, content_type="text/html; charset=utf-8",
        )
        df = scraper.raspar(pesquisa="doenças raras")
        assert df["link_detalhes"].isna().all()

    @responses.activate
    def test_ementa_em_branco_e_nula_e_sem_title_levanta_erro(self, scraper, mocker):
        mocker.patch("time.sleep")
        abertura = '<p class="sf-busca-resultados-item-ementa"'
        pagina = '<a data-click-type="dynnav.colecao.Legislação Federal">1</a>{}'
        item = (
            '<div class="col-xs-12 col-md-12 sf-busca-resultados"><div class="sf-busca-resultados-item">'
            '<h3><a href="https://legis.senado.leg.br/norma/1">Lei nº 1</a></h3>' + abertura + '>{}</p>'
            '<p class="sf-busca-resultados-item-snippet"><span>01/01/1900 - </span><span>Art. 1º</span></p>'
            '</div></div>'
        )
        for texto in ("  ", "Ementa cortada..."):
            responses.add(responses.GET, API_URL, body=pagina.format(item.format(texto)))
            if texto.strip():
                with pytest.raises(ScraperError, match="sem o atributo 'title'"):
                    scraper.raspar(pesquisa="x")
            else:
                assert scraper.raspar(pesquisa="x")["ementa"].isna().all()
            responses.reset()

    @pytest.mark.parametrize("bloco, erro", [
        ("sf-busca-resultados-item-ementa", "Ementa não encontrada"),
        ("sf-busca-resultados-item-snippet", "data e o trecho"),
    ])
    @responses.activate
    def test_item_sem_o_bloco_esperado_levanta_erro(self, scraper, mocker, bloco, erro):
        """Marcação mudada não vira coluna vazia."""
        mocker.patch("time.sleep")
        body = load_sample_bytes("senado", "raspar/single_page.html").replace(bloco.encode(), b"outra-classe")
        responses.add(
            responses.GET, API_URL, body=body, status=200, content_type="text/html; charset=utf-8",
        )
        with pytest.raises(ScraperError, match=erro):
            scraper.raspar(pesquisa="doenças raras")

    @responses.activate
    def test_no_results(self, scraper, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/no_results.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        df = scraper.raspar(pesquisa="xxxxxx_inexistente")
        assert df.empty
        assert list(df.columns) == OutputSenado.colunas()

    @responses.activate(registry=registries.OrderedRegistry)
    def test_resolve_a_verificacao_anti_robo_e_segue(self, scraper, mocker):
        """Resolve a prova de trabalho, envia a resposta e repete a busca da página 1."""
        mocker.patch("time.sleep")
        respostas_ao_desafio = []

        def _desafio(request):
            respostas_ao_desafio.append({k: v[0] for k, v in parse_qs(request.body).items()})
            return (200, {}, "<!doctype html><html><body>OK</body></html>")

        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/anti_robo.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        responses.add_callback(responses.POST, DESAFIO_URL, callback=_desafio)
        for sample in ("page_01", "page_02"):
            responses.add(
                responses.GET, API_URL,
                body=load_sample_bytes("senado", f"raspar/{sample}.html"),
                status=200, content_type="text/html; charset=utf-8",
            )

        df = scraper.raspar(pesquisa="doenças raras", paginas=range(1, 3))
        assert len(df) == 20

        (campos,) = respostas_ao_desafio
        assert campos["ip"] == "203.0.113.10"
        entrada = f"{campos['ip']};www6g.senado.leg.br;{campos['ts']};{campos['tries']}"
        assert hashlib.sha256(entrada.encode()).hexdigest().startswith("0" * int(campos["diff"]))

    @responses.activate(registry=registries.OrderedRegistry)
    def test_verificacao_anti_robo_persistente_levanta_erro(self, scraper, mocker):
        """Se a verificação volta depois de resolvida, não pode virar 0 resultados."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/anti_robo.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        responses.add(responses.POST, DESAFIO_URL, body="OK", status=200)
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/anti_robo.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        with pytest.raises(ScraperError, match="Verificação de segurança"):
            scraper.raspar(pesquisa="meio ambiente")

    @pytest.mark.parametrize("inputs, erro", [
        ('<input name="ip" value="203.0.113.10"><input name="ts" value="1">', "mudou de formato"),
        ('<input name="ip" value="203.0.113.10"><input name="ts" value="1"><input name="diff" value="64">',
         "não teve solução"),
    ])
    def test_desafio_fora_do_formato_ou_sem_solucao_levanta_erro(self, scraper, inputs, erro):
        """Formulário mudado ou desafio impossível viram ``ScraperError``, sem POST nem nova busca."""
        scraper.MAX_TENTATIVAS_DESAFIO = 100
        form = scraper.soup_it(f'<form name="challenge" action="/_challenge">{inputs}</form>').form
        with pytest.raises(ScraperError, match=erro):
            scraper._resolver_desafio(form, API_URL)

    def test_contagem_com_separador_de_milhar(self, scraper):
        """O site mostra a contagem como "8.950" (markup real de 2026-11-14)."""
        r0 = requests.Response()
        r0.status_code = 200
        r0._content = (
            '<a href="/busca/?q=meio+ambiente" data-click-type="dynnav.colecao.Legislação Federal">'
            '<span>Legislação</span>&nbsp;<span class="badge">8.950</span></a>'
        ).encode("utf-8")
        assert scraper._find_n_pags(r0) == 895

    @responses.activate
    def test_query_inclui_filtros_opcionais(self, scraper, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("senado", "raspar/no_results.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        scraper.raspar(pesquisa="x", ano=2024, tipo_materia="Lei")
        # Verifica que ano e tipo-materia foram incluídos na query
        call_url = responses.calls[0].request.url
        assert "ano=2024" in call_url
        assert "tipo-materia=Lei" in call_url
