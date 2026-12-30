"""Contrato offline para ``ScraperCamaraDeputados.raspar``.

Os samples são buscas reais por "doenças raras", gravadas por
``python -m tests.fixtures.capture.camara``.
"""

import pandas as pd
import pytest
import responses
from responses import matchers, registries

from raspe.exceptions import RateLimitError, ScraperError, ValidationError
from raspe.schemas import OutputCamara
from raspe.scrapers.camara import ScraperCamaraDeputados
from tests._helpers import load_sample_bytes

API_URL = "https://www.camara.leg.br/legislacao/busca"
EXPORTACAO_URL = f"{API_URL}/exportar"
HTML = "text/html; charset=utf-8"


@pytest.fixture
def scraper():
    return ScraperCamaraDeputados()


class TestRasparContract:
    @responses.activate(registry=registries.OrderedRegistry)
    def test_typical_paginacao(self, scraper, mocker):
        mocker.patch("time.sleep")
        # A página 1 vai duas vezes: a primeira resposta dá a contagem.
        for sample in ("page_01", "page_02"):
            responses.add(
                responses.GET, API_URL,
                body=load_sample_bytes("camara", f"raspar/{sample}.html"),
                status=200, content_type="text/html; charset=utf-8",
            )

        df = scraper.raspar(pesquisa="doenças raras", paginas=range(1, 3))
        assert list(df.columns) == OutputCamara.colunas()
        assert len(df) == 40

        norma = df.set_index("titulo").loc["Decreto nº 8.332, de 3 de Novembro de 1910"]
        assert norma["ementa"] == "Approva o Codigo do Processo Civil e Commercial do Distrito Federal"
        assert norma["situacao"] == "Revogada"
        # O portal mostra "Situação:" sem valor numa das normas.
        assert df["situacao"].isna().sum() == 1

    @responses.activate
    def test_single_page(self, scraper, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("camara", "raspar/single_page.html"),
            status=200, content_type="text/html; charset=utf-8",
        )

        df = scraper.raspar(pesquisa="doenças raras", ano=2023)
        assert list(df.columns) == OutputCamara.colunas()
        assert len(df) == 4
        assert not df["ementa"].str.startswith("Ementa").any()
        assert set(df["situacao"]) == {"Não consta revogação expressa"}

    @pytest.mark.parametrize("bloco", ["Ementa:", "Situação:"])
    @responses.activate
    def test_item_sem_o_bloco_esperado_levanta_erro(self, scraper, mocker, bloco):
        """Marcação mudada não vira coluna vazia."""
        mocker.patch("time.sleep")
        body = load_sample_bytes("camara", "raspar/single_page.html").replace(bloco.encode(), b"Outro:")
        responses.add(
            responses.GET, API_URL, body=body, status=200, content_type="text/html; charset=utf-8",
        )
        with pytest.raises(ScraperError, match=bloco):
            scraper.raspar(pesquisa="doenças raras")

    @responses.activate
    def test_pagina_sem_a_lista_levanta_erro(self, scraper):
        """A contagem diz que há resultados: sem o bloco deles, a busca não sai vazia."""
        body = load_sample_bytes("camara", "raspar/single_page.html").replace(b"impressaoPDF", b"outro-id")
        responses.add(responses.GET, API_URL, body=body, content_type=HTML)
        with pytest.raises(ScraperError, match="não traz os resultados"):
            scraper.raspar(pesquisa="doenças raras")

    @responses.activate
    def test_entrada_invalida_nao_faz_requisicoes(self, scraper):
        with pytest.raises(ValidationError, match="ano"):
            scraper.raspar(pesquisa="x", ano=0)
        assert not responses.calls

    @responses.activate
    def test_no_results(self, scraper, mocker):
        """Busca real sem resultados: a contagem vem como "de 0"."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("camara", "raspar/no_results.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        df = scraper.raspar(pesquisa="xxxxxx_inexistente")
        assert df.empty
        assert list(df.columns) == OutputCamara.colunas()

    @responses.activate
    def test_pagina_que_nao_e_de_resultados_levanta_erro(self, scraper, mocker):
        """Sem a contagem e sem o aviso de busca vazia (manutenção, anti-robô), não vira 0 resultados."""
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("presidencia", "raspar/manutencao.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        with pytest.raises(ScraperError, match="indispon"):
            scraper.raspar(pesquisa="educação")


def _registrar_pagina(pagina: int, sample: str = "page_02", total: int = 59) -> None:
    corpo = load_sample_bytes("camara", f"raspar/{sample}.html")
    assert b" de 59</i>" in corpo
    responses.add(
        responses.GET, API_URL, body=corpo.replace(b" de 59</i>", f" de {total}</i>".encode()), content_type=HTML,
        match=[matchers.query_param_matcher({"pagina": str(pagina)}, strict_match=False)],
    )


class TestExportacao:
    """A busca com mais de duas páginas e até 300 resultados sai pela exportação, com as mesmas linhas."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_traz_todos_os_resultados_numa_requisicao(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar_pagina(1, "page_01")
        filtros = {"ordenacao": "data:ASC", "abrangencia": "Legislação Federal", "geral": "doenças raras"}
        responses.add(
            responses.GET, EXPORTACAO_URL, body=load_sample_bytes("camara", "raspar/exportacao.html"),
            content_type=HTML, match=[matchers.query_param_matcher(filtros)],
        )

        df = scraper.raspar(pesquisa="doenças raras")

        assert len(responses.calls) == 2
        assert len(df) == 59
        assert list(df.columns) == OutputCamara.colunas()
        _registrar_pagina(2)
        paginas = scraper.raspar(pesquisa="doenças raras", paginas=range(1, 3))
        pd.testing.assert_frame_equal(df.head(40), paginas)

    @pytest.mark.parametrize("falha", [
        {"status": 500}, {"status": 404}, {"body": responses.ConnectionError("caiu")},
        {"body": load_sample_bytes("camara", "raspar/exportacao.html").replace(b"<li>", b"<div>", 1)},
    ])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_exportacao_que_falha_ou_vem_incompleta_cai_nas_paginas(self, scraper, mocker, falha):
        mocker.patch("time.sleep")
        _registrar_pagina(1, "page_01")
        exportacao = responses.add(responses.GET, EXPORTACAO_URL, **falha)
        _registrar_pagina(2)
        _registrar_pagina(3)

        assert len(scraper.raspar(pesquisa="doenças raras")) == 60
        assert exportacao.call_count == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_rate_limit_na_exportacao_interrompe(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar_pagina(1, "page_01")
        responses.add(responses.GET, EXPORTACAO_URL, status=429)
        with pytest.raises(RateLimitError):
            scraper.raspar(pesquisa="doenças raras")

    @pytest.mark.parametrize("total, paginas", [(40, 2), (301, 16)])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_fora_da_faixa_segue_pelas_paginas(self, scraper, mocker, total, paginas):
        """Com duas páginas, a exportação não poupa requisição; acima de 300 resultados, ela vem cortada."""
        mocker.patch("time.sleep")
        for pagina in range(1, paginas + 1):
            _registrar_pagina(pagina, total=total)

        assert len(scraper.raspar(pesquisa="doenças raras")) == 20 * paginas

    @pytest.mark.parametrize("rotulo", ["Ementa:", "Situação:"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_rotulo_mudado_levanta_erro(self, scraper, mocker, rotulo):
        mocker.patch("time.sleep")
        _registrar_pagina(1, "page_01")
        corpo = load_sample_bytes("camara", "raspar/exportacao.html").replace(rotulo.encode(), b"Outro:")
        responses.add(responses.GET, EXPORTACAO_URL, body=corpo, content_type=HTML)
        with pytest.raises(ScraperError, match=rotulo):
            scraper.raspar(pesquisa="doenças raras")


class TestFindNPags:
    def test_busca_acima_do_teto_do_portal_para_na_pagina_500(self, scraper, mocker):
        """O portal só exibe 10.000 resultados (500 páginas de 20); a página 501 dá HTTP 500."""
        r0 = mocker.Mock(status_code=200, content=(
            b'<div class="busca-info__resultado busca-info__resultado--informado">'
            b'<i>Exibindo resultados de 1 a 20 de 59889</i></div>'
        ))
        with pytest.warns(UserWarning, match="59,889 resultados, mas o limite é 10,000"):
            assert scraper._find_n_pags(r0) == 500


class TestConfiguracao:
    def test_propriedades(self, scraper):
        assert scraper.api_method == 'GET'
        assert scraper.type == 'HTML'
        assert scraper.query_page_name == 'pagina'

    @responses.activate
    def test_query_inclui_filtros_opcionais(self, scraper, mocker):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("camara", "raspar/no_results.html"),
            status=200, content_type="text/html; charset=utf-8",
        )
        scraper.raspar(pesquisa="x", ano=2024, tipo_materia="Decreto")
        url = responses.calls[0].request.url
        assert "ano=2024" in url
        assert "tipo=Decreto" in url
        assert "geral=x" in url


class TestTipoMateria:
    """O portal diferencia a caixa e não avisa do tipo que não conhece (visto ao vivo em 2026-12-25)."""

    @responses.activate
    @pytest.mark.parametrize(
        ("tipo_materia", "no_portal"),
        [
            # tipo=lei ordinária, tipo=LEI ORDINÁRIA e tipo=Lei Ordinaria voltam vazias; tipo=Lei Ordinária, não.
            (" lei ordinária ", "Lei Ordinária"),
            ("LEI ORDINÁRIA", "Lei Ordinária"),
            ("Lei Ordinaria", "Lei Ordinária"),
            # O portal escreve este com minúsculas: tipo=Manifesto Sem Número volta vazia.
            ("Manifesto Sem Número", "Manifesto sem número"),
            # Vários tipos vão juntos, separados por vírgula, como o portal aceita.
            ("lei ordinária, DECRETO", "Lei Ordinária,Decreto"),
        ],
    )
    def test_tipo_em_outra_grafia_vai_na_grafia_do_portal(self, scraper, mocker, tipo_materia, no_portal):
        mocker.patch("time.sleep")
        responses.add(
            responses.GET, API_URL,
            body=load_sample_bytes("camara", "raspar/single_page.html"),
            status=200, content_type="text/html; charset=utf-8",
            match=[matchers.query_param_matcher({"tipo": no_portal}, strict_match=False)],
        )

        df = scraper.raspar(pesquisa="doenças raras", tipo_materia=tipo_materia)

        assert len(df) == 4

    @responses.activate
    @pytest.mark.parametrize(
        "tipo_materia",
        # "Ato da Mesa" é tipo da legislação interna da Câmara, fora da federal que o raspador busca.
        ["PL", "Tipo Inexistente", "Ato da Mesa", "Lei Ordinária,PL", " , "],
    )
    def test_tipo_fora_das_opcoes_do_portal_levanta(self, scraper, tipo_materia):
        """``tipo=PL`` e ``tipo=Tipo Inexistente`` voltam a busca vazia, sem aviso."""
        with pytest.raises(ValidationError, match="tipo_materia"):
            scraper.raspar(pesquisa="doenças raras", tipo_materia=tipo_materia)

    @responses.activate
    @pytest.mark.parametrize(
        ("tipo_materia", "parecido"), [("Lei Ordinaira", "Lei Ordinária"), ("LEI COMPLEMENTA", "Lei Complementar")]
    )
    def test_erro_sugere_o_tipo_parecido(self, scraper, tipo_materia, parecido):
        with pytest.raises(ValidationError, match=f"você quis dizer '{parecido}'"):
            scraper.raspar(pesquisa="doenças raras", tipo_materia=tipo_materia)
