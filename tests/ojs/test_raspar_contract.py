"""Contrato offline para ``ojs.artigos()``.

Os samples são respostas reais do OAI-PMH, capturadas em 28/12/2026 com
``python -m tests.fixtures.capture.ojs`` (o que cada um traz está na docstring do script).
As duas páginas da UFRGS têm 12 registros cada, 6 deles de artigos excluídos.
"""

import re
from datetime import UTC, datetime
from urllib.parse import parse_qs, urlsplit

import pytest
import requests
import responses
from responses import matchers, registries

import raspe
from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.base import sem_caixa_nem_acento
from raspe.schemas.ojs import OutputOJS
from raspe.scrapers import ojs
from raspe.utils import avaliar_busca
from tests._helpers import load_sample, load_sample_bytes

UFRGS = "https://seer.ufrgs.br/index.php/redppc"
UERJ = "https://www.e-publicacoes.uerj.br/index.php/redpenal"
UERJ_DESTINO = "https://e-publicacoes.uerj.br/redpenal/pt_BR/oai"
COLUNAS = OutputOJS.colunas()
LISTA = {"verb": "ListRecords", "metadataPrefix": "oai_dc"}


@pytest.fixture
def scraper(mocker):
    mocker.patch("time.sleep")
    return raspe.scraper("ojs", debug=False)


def _token(sample: str) -> str:
    achado = re.search(r"<resumptionToken[^>]*>([^<]+)<", load_sample("ojs", f"raspar/{sample}"))
    assert achado
    return achado[1]


def _robots(site: str, corpo: bytes | str = "", status: int = 200) -> None:
    responses.add(responses.GET, f"{site}/robots.txt", body=corpo, status=status)


def _pagina(url: str, sample: str | None = None, query: dict[str, str] | None = None, **resposta) -> None:
    if sample:
        resposta["body"] = load_sample_bytes("ojs", f"raspar/{sample}")
    responses.add(
        responses.GET, url, content_type="text/xml", match=[matchers.query_param_matcher(query or LISTA)], **resposta
    )


def _ufrgs() -> None:
    _robots("https://seer.ufrgs.br", load_sample_bytes("ojs", "raspar/robots_ufrgs.txt"))
    _pagina(f"{UFRGS}/oai", "page_01.xml")
    _pagina(f"{UFRGS}/oai", "page_02.xml", {"verb": "ListRecords", "resumptionToken": _token("page_01.xml")})


def _uerj() -> None:
    for site in ("https://www.e-publicacoes.uerj.br", "https://e-publicacoes.uerj.br"):
        _robots(site, load_sample_bytes("ojs", "raspar/robots_uerj.txt"))
    _pagina(f"{UERJ}/oai", status=302, headers={"Location": f"{UERJ_DESTINO}?verb=ListRecords&metadataPrefix=oai_dc"})
    _pagina(UERJ_DESTINO, "single_page.xml")


class TestRasparContract:
    @responses.activate(registry=registries.OrderedRegistry)
    def test_typical_paginacao(self, scraper):
        """robots.txt, página 1 e página 2 pelo token; os excluídos não viram linha nem aviso de total."""
        _ufrgs()
        df = scraper.artigos(revista=UFRGS)

        assert list(df.columns) == COLUNAS
        assert len(df) == 18
        assert df["id_artigo"].is_unique
        assert (df["termo_busca"] == "").all()
        assert df["pdf"].iloc[0] == f"{UFRGS}/article/download/43911/28974"
        assert len(responses.calls) == 3

    @responses.activate
    def test_buscas_seguintes_na_mesma_revista_nao_pedem_nada(self, scraper):
        _ufrgs()
        df = scraper.artigos(revista=UFRGS, pesquisa=["bitcoin", "termoimprovavelxyz"])
        assert df["termo_busca"].tolist() == ["bitcoin"]
        # Barra, /index e /oai no fim são a mesma revista.
        for endereco in (f"{UFRGS}/", f"{UFRGS}/index", f"{UFRGS}/oai?verb=Identify"):
            assert len(scraper.artigos(revista=endereco, data_inicio="2019-01-01", data_fim="2019-12-31")) == 8
        assert len(responses.calls) == 3

    @responses.activate
    def test_single_page_segue_o_redirecionamento_e_confere_o_robots_do_destino(self, scraper):
        _uerj()
        df = scraper.artigos(revista=UERJ)
        assert len(df) == 36
        assert list(df.columns) == COLUNAS
        assert scraper._raspador("artigos").api_base == UERJ_DESTINO
        assert [c.request.url.split("?")[0] for c in responses.calls] == [
            "https://www.e-publicacoes.uerj.br/robots.txt", f"{UERJ}/oai",
            "https://e-publicacoes.uerj.br/robots.txt", UERJ_DESTINO,
        ]

    @responses.activate
    def test_total_de_uma_revista_nao_vale_para_a_seguinte(self, scraper):
        """A UERJ não informa o total: o da UFRGS não pode sobrar e gerar aviso."""
        _ufrgs()
        _uerj()
        scraper.artigos(revista=UFRGS)
        assert len(scraper.artigos(revista=UERJ)) == 36

    @responses.activate
    def test_no_results(self, scraper):
        """Revista sem artigos."""
        _robots("https://seer.ufrgs.br", status=404)
        _pagina(f"{UFRGS}/oai", "no_results.xml")
        df = scraper.artigos(revista=UFRGS, pesquisa="x", data_inicio="2020-01-01")
        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate
    def test_termo_sem_resultado(self, scraper):
        _ufrgs()
        df = scraper.artigos(revista=UFRGS, pesquisa="termoimprovavelxyz", data_inicio="2000-01-01")
        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate
    def test_avisa_quando_a_edicao_e_a_data_discordam(self, scraper):
        """Os números de 2015 a 2017 da UERJ entraram no site em 2019."""
        _uerj()
        with pytest.warns(UserWarning, match=r"6 artigos .*0 ficaram de fora e 6 entraram") as avisos:
            df = scraper.artigos(revista=UERJ, data_inicio="2019-01-01", data_fim="2019-12-31")
        assert avisos[0].filename == __file__
        assert len(df) == 6
        assert set(df["ano_edicao"]) <= {2015, 2016, 2017}

    @responses.activate
    def test_total_diferente_avisa(self, scraper):
        _robots("https://seer.ufrgs.br")
        _pagina(f"{UFRGS}/oai", body=load_sample("ojs", "raspar/page_01.xml").replace(_token("page_01.xml"), ""))
        # A segunda busca usa o que veio, e avisa de novo.
        for _ in range(2):
            with pytest.warns(UserWarning, match="informou 18 artigos, e vieram 6") as avisos:
                scraper.artigos(revista=UFRGS)
            assert [aviso.filename for aviso in avisos] == [__file__]

    @responses.activate
    def test_periodo_dentro_do_ano_nao_acusa_divergencia(self, scraper):
        _ufrgs()
        assert scraper.artigos(revista=UFRGS, data_inicio="2019-01-01", data_fim="2019-06-30").empty

    @responses.activate
    def test_artigo_fora_do_periodo_nao_entra_na_divergencia(self, scraper):
        """Os números antigos da UERJ entraram no site em 2019, mas não nestes dois dias."""
        _uerj()
        assert scraper.artigos(revista=UERJ, data_inicio="2019-01-01", data_fim="2019-01-02").empty

    @responses.activate
    def test_data_em_branco_vale_como_ausente(self, scraper):
        _uerj()
        assert len(scraper.artigos(revista=UERJ, data_inicio=" ", data_fim="")) == 36

    @responses.activate
    def test_lista_vazia_nao_faz_pedido(self, scraper):
        assert list(scraper.artigos(revista=UFRGS, pesquisa=[]).columns) == COLUNAS
        assert not responses.calls

    @responses.activate
    def test_frase_nao_atravessa_campos_nem_palavras_chave(self, scraper):
        """O artigo tem as palavras-chave "Bitcoin; Lavagem de dinheiro; Regulação"."""
        _ufrgs()
        assert len(scraper.artigos(revista=UFRGS, pesquisa='"lavagem de dinheiro" bitcoin')) == 1
        assert scraper.artigos(revista=UFRGS, pesquisa='"dinheiro regulação"').empty


class TestRegistroComDefeito:
    """Em 28/12/2026, a RBCCRIM respondia 500 à página que trouxesse certos registros alterados em 24/12."""

    DEFEITO = "2026-12-24T18:00:07Z"
    DATAS = ["2024-06-18T10:00:00Z", "2026-12-24T18:00:09Z", "2025-01-01T00:00:00Z", "2026-12-24T18:00:06Z",
             DEFEITO, "2026-08-22T17:29:28Z", "2024-06-18T10:00:00Z"]

    def _servidor(self, datas: list[str], defeitos: set[str], limite_no_pedido: int = 0) -> list[dict[str, str]]:
        """Um OAI-PMH falso, de dois registros por página, que dá erro na página com um registro defeituoso.

        Args:
            datas: Data de alteração de cada registro, que é o do sample com outro id.
            defeitos: Datas dos registros com defeito.
            limite_no_pedido: Pedido que recebe um 429; 0, nenhum.

        Returns:
            A query de cada pedido de lista, que cresce durante a coleta.
        """
        modelo = re.search(r"<record>.*?</record>", load_sample("ojs", "raspar/com_doi.xml"), re.S)
        assert modelo
        pedidos: list[dict[str, str]] = []

        def responder(pedido):
            query = {chave: valores[0] for chave, valores in parse_qs(urlsplit(pedido.url).query).items()}
            if query["verb"] == "Identify":
                return 200, {}, "<x/>"
            pedidos.append(query)
            if len(pedidos) == limite_no_pedido:
                return 429, {"Retry-After": "5"}, ""
            padrao = f"{query.get('from', '')}|{query.get('until', '9999')}|0"
            inicio, fim, posicao = query.get("resumptionToken", padrao).split("|")
            lista = [(i, data) for i, data in enumerate(datas) if inicio <= data <= fim]
            pagina = lista[int(posicao):int(posicao) + 2]
            if any(data in defeitos for _, data in pagina):
                return 500, {}, ""
            corpo = "".join(
                modelo[0].replace("article/30<", f"article/{i}<").replace("2017-06-08T17:40:57Z", data)
                for i, data in pagina
            ) or '<error code="noRecordsMatch"/>'
            if len(lista) > 2:
                proxima = f"{inicio}|{fim}|{int(posicao) + 2}" if int(posicao) + 2 < len(lista) else ""
                corpo += f'<resumptionToken completeListSize="{len(lista)}">{proxima}</resumptionToken>'
            return 200, {}, f'<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">{corpo}</OAI-PMH>'

        _robots("https://seer.ufrgs.br")
        responses.add_callback(responses.GET, f"{UFRGS}/oai", callback=responder)
        return pedidos

    @responses.activate
    @pytest.mark.parametrize("limite_no_pedido", [0, 12])
    def test_so_o_segundo_do_defeito_fica_de_fora(self, scraper, limite_no_pedido):
        """Também com um 429 no meio da divisão, que espera e continua."""
        pedidos = self._servidor(self.DATAS, {self.DEFEITO}, limite_no_pedido)
        with pytest.warns(UserWarning, match=f"informou 7 artigos, e vieram 6.*alterados em {self.DEFEITO}") as avisos:
            df = scraper.artigos(revista=UFRGS)
        assert [aviso.filename for aviso in avisos] == [__file__]
        assert sorted(df["id_artigo"].str[-1]) == ["0", "1", "2", "3", "5", "6"]
        assert len(pedidos) < 70

    @responses.activate
    def test_janela_que_ja_veio_inteira_para_na_primeira_pagina(self, scraper):
        """Os cinco primeiros já vieram quando a última página falha: a janela deles não é paginada de novo."""
        antigos = [f"2024-06-18T10:00:0{i}Z" for i in range(6)]
        pedidos = self._servidor([*antigos, self.DEFEITO], {self.DEFEITO})
        with pytest.warns(UserWarning, match="vieram 6"):
            scraper.artigos(revista=UFRGS)
        # A janela sem o defeito termina antes dele; nenhuma delas segue o token.
        seguidos = [query["resumptionToken"].split("|") for query in pedidos if "resumptionToken" in query]
        assert [fim for _, fim, _ in seguidos if fim < self.DEFEITO] == []
        assert any(query.get("until", "9999") < self.DEFEITO for query in pedidos)

    @responses.activate
    def test_varios_defeitos_distantes(self, scraper):
        """O limite de erros vale para cada defeito, e não para a revista."""
        datas = [f"20{10 + i // 12}-{i % 12 + 1:02}-01T00:00:00Z" for i in range(60)]
        self._servidor(datas, set(datas[5::12]))
        with pytest.warns(UserWarning, match="informou 60 artigos, e vieram 55"):
            assert len(scraper.artigos(revista=UFRGS)) == 55

    @responses.activate
    def test_defeito_na_primeira_pagina_diz_que_o_total_e_desconhecido(self, scraper):
        self._servidor([self.DEFEITO, "2024-06-18T10:00:00Z"], {self.DEFEITO})
        with pytest.warns(UserWarning, match="Não dá para saber quantos são"):
            assert len(scraper.artigos(revista=UFRGS)) == 1

    @responses.activate
    def test_defeitos_demais_encerram_a_coleta(self, scraper):
        defeitos = [f"2026-12-24T18:{i // 60:02}:{i % 60:02}Z" for i in range(0, 200, 2)]
        self._servidor(defeitos, set(defeitos))
        with pytest.raises(APIError):
            scraper.artigos(revista=UFRGS)

    @responses.activate
    def test_servidor_fora_do_ar_nao_divide(self, scraper):
        _robots("https://seer.ufrgs.br")
        responses.add(responses.GET, f"{UFRGS}/oai", status=503)
        with pytest.raises(APIError):
            scraper.artigos(revista=UFRGS)
        # robots.txt, três tentativas da lista e três do Identify.
        assert len(responses.calls) == 7

    def test_divide_na_mediana_do_que_ja_veio(self):
        inicio, fim = datetime(2024, 1, 1, tzinfo=UTC), datetime(2024, 1, 3, tzinfo=UTC)
        segunda, primeira = ojs._dividir_janela((inicio, fim), [])
        assert primeira == (inicio, datetime(2024, 1, 2, tzinfo=UTC))
        assert segunda == (datetime(2024, 1, 2, 0, 0, 1, tzinfo=UTC), fim)
        segunda, _ = ojs._dividir_janela((inicio, fim), ["2024-01-03T00:00:00Z"] * 3)
        assert segunda == (fim, fim)


class TestErros:
    @responses.activate
    def test_robots_que_veda_para_antes_da_coleta(self, scraper):
        _robots("https://seer.ufrgs.br", "User-agent: *\nDisallow: /")
        with pytest.raises(ScraperError, match="robots.txt"):
            scraper.artigos(revista=UFRGS)
        assert len(responses.calls) == 1

    @responses.activate
    def test_robots_do_destino_e_lido_antes_do_redirecionamento(self, scraper):
        _robots("https://www.e-publicacoes.uerj.br")
        _robots("https://e-publicacoes.uerj.br", "User-agent: *\nDisallow: /")
        _pagina(f"{UERJ}/oai", status=302, headers={"Location": f"{UERJ_DESTINO}?verb=ListRecords"})
        with pytest.raises(ScraperError, match="não permite"):
            scraper.artigos(revista=UERJ)
        assert len(responses.calls) == 3

    @responses.activate
    def test_pausa_do_robots_vale_so_para_a_coleta_do_site(self, scraper, mocker):
        _robots("https://seer.ufrgs.br", "User-agent: *\nCrawl-delay: 5")
        _pagina(f"{UFRGS}/oai", "no_results.xml")
        dormir = mocker.patch("time.sleep")
        scraper.artigos(revista=UFRGS)
        assert 4 < dormir.call_args.args[0] <= 5
        assert scraper._raspador("artigos").sleep_time == 1

    @responses.activate
    def test_robots_do_destino_fora_do_ar_nao_vira_registro_com_defeito(self, scraper):
        _robots("https://www.e-publicacoes.uerj.br")
        _robots("https://e-publicacoes.uerj.br", status=503)
        _pagina(f"{UERJ}/oai", status=302,
                headers={"Location": f"{UERJ_DESTINO}?verb=ListRecords&metadataPrefix=oai_dc"})
        _pagina(UERJ_DESTINO, "single_page.xml")
        with pytest.raises(ScraperError, match="não pôde ser lido"):
            scraper.artigos(revista=UERJ)
        # O robots.txt da origem, a lista, e três tentativas do robots.txt do destino.
        assert len(responses.calls) == 5

    @responses.activate
    @pytest.mark.parametrize("resposta, erro, mensagem", [
        ({"status": 404, "body": "x"}, APIError, "HTTP 404"),
        ({"body": "<!doctype html><p>Manutenção<br></html>"}, ScraperError, "não respondeu em OAI-PMH"),
        ({"body": "<html/>"}, ScraperError, "não respondeu em OAI-PMH"),
        ({"body": '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><error code="badVerb">x</error></OAI-PMH>'},
         APIError, "badVerb"),
    ])
    def test_resposta_que_nao_e_a_lista(self, scraper, resposta, erro, mensagem):
        _robots("https://seer.ufrgs.br")
        _pagina(f"{UFRGS}/oai", **resposta)
        with pytest.raises(erro, match=mensagem):
            scraper.artigos(revista=UFRGS, pesquisa=["a", "b"])
        # A coleta que falha não se repete a cada termo.
        assert len(responses.calls) == 2

    @responses.activate
    def test_erro_no_meio_nao_devolve_revista_pela_metade(self, scraper):
        _robots("https://seer.ufrgs.br")
        _pagina(f"{UFRGS}/oai", "page_01.xml")
        _pagina(f"{UFRGS}/oai", query={"verb": "ListRecords", "resumptionToken": _token("page_01.xml")},
                body=requests.ReadTimeout())
        with pytest.raises(requests.ReadTimeout):
            scraper.artigos(revista=UFRGS)
        assert not scraper._raspador("artigos")._revistas

    @responses.activate
    def test_token_repetido_nao_vira_laco_sem_fim(self, scraper):
        _robots("https://seer.ufrgs.br")
        _pagina(f"{UFRGS}/oai", "page_01.xml")
        _pagina(f"{UFRGS}/oai", "page_01.xml", {"verb": "ListRecords", "resumptionToken": _token("page_01.xml")})
        with pytest.raises(ScraperError, match="repetiu o token"):
            scraper.artigos(revista=UFRGS)

    @pytest.mark.parametrize("parametros, mensagem", [
        ({}, "revista"),
        ({"revista": "RBCCRIM"}, "endereço completo"),
        ({"revista": UFRGS, "pesquisa": '"aberta'}, "aspas"),
        ({"revista": UFRGS, "pesquisa": "droga AND §"}, "não tem letra nem número"),
        ({"revista": UFRGS, "pesquisa": ["droga", "-"]}, "não tem letra nem número"),
        ({"revista": UFRGS, "pesquisa": "_"}, "não tem letra nem número"),
        ({"revista": UFRGS, "data_inicio": "2020-01-01", "data_fim": "2019-01-01"}, "posterior"),
    ])
    def test_entrada_invalida(self, scraper, parametros, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.artigos(**parametros)


@pytest.mark.parametrize("busca, esperado", [
    ("", True),
    ("trafico", True),
    ("TRÁFICO drogas", True),
    ("tráfico armas", False),
    ("traf", False),
    ("traf*", True),
    ('"tráfico de drogas"', True),
    ('"drogas tráfico"', False),
    ("armas OR drogas", True),
    ("armas OR contrabando", False),
    ("tráfico AND NOT armas", True),
    ("tráfico -drogas", False),
    ("tráfico -(armas OR contrabando)", True),
    ("(armas OR drogas) AND (prisão OR pena)", True),
    ("(armas AND x) OR tráfico", True),
    ("NOT (armas OR drogas)", False),
    ("11.343", True),
    ("lei-11343", False),
])
def test_busca_local(busca, esperado):
    texto = sem_caixa_nem_acento("O tráfico de drogas\ne a pena na Lei 11.343/2006")
    assert avaliar_busca(busca, lambda termo: bool(ojs._padrao(termo).search(texto))) is esperado


@pytest.mark.parametrize("edicao, ano", [
    ("JURIS; v. 11 (2005); 17-23", 2005),
    ("JURIS; v. 12 (2006): 2006 e 2007; 71-82", 2006),
    ("Revista do Direito; Nº 28 jul/dez 2007; 1-5", 2007),
    ("Revista; v. 188 n. 188 (30): RBCCrim - Fevereiro de 2022; 163-194", 2022),
    ("Revista; v. 189 n. 189 (30): Dossiê; 1990-2010", None),
    ("Direito 2000; v. 3", None),
    ("", None),
])
def test_ano_da_edicao(edicao, ano):
    assert ojs._ano_da_edicao(edicao) == ano


def test_link_do_pdf():
    ver, baixar = f"{UFRGS}/article/view/1", f"{UFRGS}/article/download/1"
    assert ojs._link_do_pdf(["text/html", "application/pdf"], [f"{ver}/2", f"{ver}/3"]) == f"{baixar}/3"
    assert ojs._link_do_pdf(["text/html"], [f"{ver}/2"]) is None
    assert ojs._link_do_pdf([], [f"{ver}/2"]) is None


@pytest.mark.parametrize("proibido", ["\x02", "\ufffe", "&#2;", "&#x1F;", "&#65535;", "&#xD800;", "&#9999999;"])
def test_caractere_proibido_no_resumo_nao_derruba_a_pagina(scraper, tmp_path, proibido):
    pagina = tmp_path / "p.xml"
    original = load_sample("ojs", "raspar/com_doi.xml")
    pagina.write_text(original.replace("Depois de", f"Depois{proibido} de"), encoding="utf-8")
    df = scraper._raspador("artigos")._parse_page(str(pagina))
    assert df["resumo"].iloc[0].startswith("Depois de esclarecer")
    assert df["doi"].tolist() == ["10.22197/rbdpp.v3i1.30"]
