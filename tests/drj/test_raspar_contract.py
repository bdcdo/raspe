"""Contratos offline de ``receita.decisoes_drj()``.

Os samples são respostas reais do portal, gravadas por ``python -m tests.fixtures.capture.drj``
em páginas de 100 atos, e com as ementas cortadas.
"""

import re

import pytest
import requests
import responses
from responses import matchers
from responses.registries import OrderedRegistry

from raspe.exceptions import APIError, CaptchaError, ScraperError, ValidationError
from raspe.schemas.drj import OutputDRJ
from raspe.scrapers.drj import ScraperDRJ
from tests._helpers import load_sample, load_sample_bytes

PORTAL = "https://atosdecisorios.receita.fazenda.gov.br/consultaweb/index.jsf"
COLUNAS = OutputDRJ.colunas()
TEXTO = '"stock options"'
FORMULARIO = load_sample("drj", "raspar/formulario.html")
ESTADO = re.findall(r'name="javax\.faces\.ViewState"[^>]*value="([^"]*)"', FORMULARIO)[0]


def _campos(pagina: int = 1, por_pagina: int = 1000, **filtros: str) -> dict[str, str]:
    """O formulário inteiro que o raspador deve enviar; na página 1, com o clique em pesquisar."""
    lista = "formPrincipal:list"
    return {
        "formPrincipal": "formPrincipal",
        **{f"formPrincipal:{campo}": valor for campo, valor in filtros.items()},
        "javax.faces.partial.ajax": "true",
        "javax.faces.ViewState": ESTADO,
        "javax.faces.source": lista,
        "javax.faces.partial.execute": "@all" if pagina == 1 else lista,
        "javax.faces.partial.render": f"{lista} formPrincipal:captchaPanel",
        "javax.faces.behavior.event": "page",
        "javax.faces.partial.event": "page",
        lista: lista,
        f"{lista}_pagination": "true",
        f"{lista}_first": str((pagina - 1) * por_pagina),
        f"{lista}_rows": str(por_pagina),
        f"{lista}_encodeFeature": "true",
        **({"formPrincipal:btnPesq": "formPrincipal:btnPesq"} if pagina == 1 else {}),
    }


def _formulario() -> None:
    responses.add(responses.GET, PORTAL, body=FORMULARIO, content_type="text/html; charset=UTF-8")


def _pagina(amostra: str, campos: dict[str, str]) -> None:
    """Registra uma página, que só casa com o formulário completo do pedido."""
    responses.add(
        responses.POST, PORTAL, body=load_sample_bytes("drj", f"raspar/{amostra}.xml"),
        content_type="text/xml; charset=UTF-8",
        match=[
            matchers.urlencoded_params_matcher(campos),
            matchers.header_matcher({
                "Faces-Request": "partial/ajax", "X-Requested-With": "XMLHttpRequest",
                # Sem o charset, o portal lê o acento errado e responde zero atos.
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            }),
        ],
    )


def _resposta(corpo: str, status: int = 200) -> None:
    responses.add(responses.POST, PORTAL, body=corpo, status=status, content_type="text/xml; charset=UTF-8")


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture
def scraper():
    return ScraperDRJ(debug=False)


@pytest.fixture
def de_100_em_100(monkeypatch):
    """O raspador com as páginas do tamanho das dos samples, também na busca inteira."""
    monkeypatch.setattr(ScraperDRJ, "ATOS_POR_PAGINA", 100)
    return ScraperDRJ(debug=False)


class TestRasparContract:
    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, de_100_em_100):
        """168 atos: o formulário e uma requisição por página, a primeira já com a busca."""
        _formulario()
        for pagina in (1, 2):
            _pagina(f"page_0{pagina}", _campos(
                pagina, 100, inpTextoPesquisavel=TEXTO, dataAtoFinal_input="18/04/2023",
            ))

        df = de_100_em_100.raspar(pesquisa=TEXTO, data_fim="2023-04-18")

        assert list(df.columns) == COLUNAS
        assert len(df) == 168
        assert df["id"].is_unique
        assert df["data_ato"].str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()
        assert (df["data_ato"] <= "2023-04-18").all()
        assert (df["termo_busca"] == TEXTO).all()
        ato = df[df["id"] == 1697477].iloc[0]
        assert (ato["tipo"], ato["unidade"], ato["numero"], ato["data_ato"]) == (
            "Acórdão", "DRJ/FNS", "40528", "2017-09-12",
        )
        assert ato["ementa"].startswith("Assunto: Processo Administrativo Fiscal")
        assert not df["ementa"].str.contains("<").any()

    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_single_page_pede_mil_atos_de_uma_vez(self, scraper):
        _formulario()
        _pagina("single_page", _campos(
            inpTextoPesquisavel=TEXTO, dataAtoFinal_input="18/04/2023", selectUnidade=_valor("selectUnidade", "DRJ08"),
        ))

        df = scraper.raspar(pesquisa=TEXTO, data_fim="18/04/2023", unidade="drj08")

        assert list(df.columns) == COLUNAS
        assert len(df) == 7
        assert (df["unidade"] == "DRJ08").all()

    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _formulario()
        _pagina("no_results", _campos(inpTextoPesquisavel="xqzwvk"))

        df = scraper.raspar(pesquisa="xqzwvk")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_paginas_pede_as_paginas_de_100_atos_do_site(self, scraper):
        """Pedir só uma página não dispara o aviso de contagem."""
        _formulario()
        _pagina("page_01", _campos(1, 100, inpTextoPesquisavel=TEXTO))

        assert len(scraper.raspar(pesquisa=TEXTO, paginas=range(1, 2))) == 100

    @responses.activate
    def test_atos_a_menos_avisa(self, scraper):
        """O portal conta 168, e a página de 1.000 traz só 100."""
        _formulario()
        _resposta(load_sample("drj", "raspar/page_01.xml"))

        with pytest.warns(UserWarning, match="informou 168 atos, e vieram 100"):
            scraper.raspar(pesquisa=TEXTO)

    @pytest.mark.parametrize("vencida", [
        load_sample("drj", "raspar/single_page.xml").replace(
            'aria-live="polite"></div>', 'aria-live="polite">Sessão expirada. Favor refazer a operação.</div>',
        ),
        "<partial-response><error><error-name>ViewExpiredException</error-name></error></partial-response>",
    ], ids=["mensagem", "erro_do_jsf"])
    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_sessao_vencida_abre_outro_formulario(self, scraper, vencida):
        _formulario()
        _pagina("single_page", _campos(inpTextoPesquisavel=TEXTO))
        _resposta(vencida)
        _formulario()
        _pagina("single_page", _campos(inpTextoPesquisavel=TEXTO))

        scraper.raspar(pesquisa=TEXTO)

        assert len(scraper.raspar(pesquisa=TEXTO)) == 7

    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_varios_termos_abrem_o_formulario_uma_vez(self, scraper):
        _formulario()
        for termo, amostra in ((TEXTO, "single_page"), ("xqzwvk", "no_results")):
            _pagina(amostra, _campos(inpTextoPesquisavel=termo))

        df = scraper.raspar(pesquisa=[TEXTO, "xqzwvk"])

        assert set(df["termo_busca"]) == {TEXTO}
        assert len(df) == 7


def _valor(campo: str, rotulo: str) -> str:
    """O valor da opção do formulário cujo rótulo começa por ``rotulo``."""
    soup = ScraperDRJ(debug=False).soup_it(FORMULARIO)
    opcoes = soup.find_all("input", attrs={"name": f"formPrincipal:{campo}"})
    return next(o["value"] for o in opcoes if o.find_next("label").get_text(strip=True).startswith(rotulo))


class TestFiltros:
    @pytest.mark.parametrize(
        ("parametros", "campos"),
        [
            ({"pesquisa": "stock options"}, {"inpTextoPesquisavel": "stock AND options"}),
            ({"pesquisa": "“stock options” renda"}, {"inpTextoPesquisavel": '"stock options" AND renda'}),
            ({"numero": " 36883 "}, {"numeroAto": "36883"}),
            ({"ano": 2023}, {"anoAto": "2023"}),
            ({"data_inicio": "2024-01-02"}, {"dataAtoInicial_input": "02/01/2024"}),
            ({"tipo": "solucao de divergencia"}, {"selectTipoAto": _valor("selectTipoAto", "Solução de Divergência")}),
            ({"unidade": "DRJ/SPO"}, {"selectUnidade": _valor("selectUnidade", "DRJ/SPO")}),
            ({"assunto": "irpf"}, {"selectAssunto": _valor("selectAssunto", "Imposto sobre a Renda de Pessoa Física")}),
        ],
        ids=lambda valor: next(iter(valor)),
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_parametro_vira_campo_do_formulario(self, scraper, parametros, campos):
        _formulario()
        _pagina("single_page", _campos(**campos))

        assert len(scraper.raspar(**parametros)) == 7

    @responses.activate
    def test_opcao_que_o_portal_nao_tem(self, scraper):
        _formulario()

        with pytest.raises(ValidationError, match="'unidade' 'DRJ99' não existe no portal"):
            scraper.raspar(pesquisa=["a", "b"], unidade="DRJ99")

        assert len(responses.calls) == 1

    @pytest.mark.parametrize("parametros", [{}, {"pesquisa": " "}, {"pesquisa": [TEXTO, ""]}, {"numero": " "}])
    @responses.activate
    def test_sem_criterio_nao_vai_ao_portal(self, scraper, parametros):
        """O portal responde zero atos à busca sem critério."""
        with pytest.raises(ValidationError, match="informe 'pesquisa' ou ao menos um filtro"):
            scraper.raspar(**parametros)

        assert not responses.calls


    @pytest.mark.parametrize(
        ("busca", "mensagem"),
        [
            ('"stock options', "aspas"), ("imposto: renda", "':' na busca"),
            ("renda OR -stock", "só com negação"), ("stock [options]", "'\\[' na busca"),
        ],
    )
    @responses.activate
    def test_busca_que_o_portal_nao_entende(self, scraper, busca, mensagem):
        """O portal responde zero atos, sem acusar o erro."""
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(pesquisa=["renda", busca])

        assert not responses.calls


class TestRespostasInesperadas:
    MENSAGEM = "Informe um valor para o captcha."

    @pytest.mark.parametrize(
        ("original", "novo"),
        [
            ('aria-live="polite"></div>', f'aria-live="polite">{MENSAGEM}</div>'),
            ('class="styleAtualizar"></span>', 'class="styleAtualizar"><img src="captcha"/></span>'),
        ],
        ids=["mensagem", "painel"],
    )
    @responses.activate
    def test_captcha_para_a_coleta_sem_tentar_os_outros_termos(self, scraper, original, novo):
        _formulario()
        corpo = load_sample("drj", "raspar/no_results.xml")
        assert original in corpo
        _resposta(corpo.replace(original, novo))

        with pytest.raises(CaptchaError, match="pediu captcha"):
            scraper.raspar(pesquisa=[TEXTO, "outro"])

        assert len(responses.calls) == 2

    @responses.activate
    def test_mensagem_do_portal_nao_vira_resultado(self, scraper):
        """Com um campo inválido, o portal manda a mensagem e repete a lista da busca anterior."""
        _formulario()
        _resposta(load_sample("drj", "raspar/single_page.xml").replace(
            'aria-live="polite"></div>', 'aria-live="polite">Número de ato inválido.</div>',
        ))

        with pytest.raises(ScraperError, match="recusou a busca: Número de ato inválido"):
            scraper.raspar(numero="36.883")

    @responses.activate
    def test_resposta_sem_a_lista(self, scraper):
        """O JSF responde 200 também quando falha, com um erro no lugar da tabela."""
        _formulario()
        _resposta("<partial-response><error><error-name>FacesException</error-name></error></partial-response>")

        with pytest.raises(APIError, match="não traz a lista de atos.*FacesException"):
            scraper.raspar(pesquisa=TEXTO)

    @responses.activate
    def test_resposta_sem_a_contagem(self, scraper):
        _formulario()
        _resposta(load_sample("drj", "raspar/no_results.xml").replace("totalRecords", "outro"))

        with pytest.raises(ScraperError, match="não traz a contagem"):
            scraper.raspar(pesquisa=TEXTO)

    @responses.activate
    def test_pagina_de_manutencao_no_lugar_do_formulario(self, scraper):
        responses.add(responses.GET, PORTAL, body="<html>Em manutenção</html>")

        with pytest.raises(APIError, match="não abriu o formulário.*Em manutenção"):
            scraper.raspar(pesquisa=TEXTO)

    @responses.activate
    def test_queda_da_rede_no_formulario(self, scraper):
        responses.add(responses.GET, PORTAL, body=requests.ConnectionError("caiu"))

        with pytest.raises(requests.ConnectionError):
            scraper.raspar(pesquisa=TEXTO)


@pytest.mark.parametrize(
    "ementa_nova", ["Primeira</br>Segunda", "<table><tr><td>Primeira Segunda</td></tr></table>"],
    ids=["quebra", "tabela"],
)
def test_marcas_de_html_na_ementa(scraper, tmp_path, ementa_nova):
    """As ementas novas têm ``</br>``, e as linhas não podem sair coladas; a tabela não muda as colunas."""
    corpo = load_sample("drj", "raspar/single_page.xml")
    ementa = re.search(r'text-align: justify; ">(.*?)</span>', corpo, re.DOTALL)
    assert ementa
    pagina = tmp_path / "pagina.xml"
    pagina.write_text(corpo.replace(ementa[1], ementa_nova), encoding="utf-8")

    assert scraper._parse_page(str(pagina))["ementa"][0].split() == ["Primeira", "Segunda"]
