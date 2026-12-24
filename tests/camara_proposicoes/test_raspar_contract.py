"""Contrato offline para ``ScraperCamaraProposicoes.raspar``.

Os samples em ``tests/camara_proposicoes/samples/raspar/`` são respostas
reais da API de Dados Abertos da Câmara
(``https://dadosabertos.camara.leg.br/api/v2/proposicoes``), gravadas por
``python -m tests.fixtures.capture.camara_proposicoes``. O sample guarda só
o corpo; o header ``X-Total-Count``, de onde sai a contagem, é repetido aqui
com o valor que a API devolveu na captura.
"""

import json
import re

import pytest
import responses
from responses import matchers

from raspe.api_scraper import ORDEM_POR_ID
from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.camara_proposicoes import OutputCamaraProposicoes
from raspe.scrapers.camara_proposicoes import ScraperCamaraProposicoes
from tests._helpers import load_sample, load_sample_bytes

API_URL = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
COLUNAS = OutputCamaraProposicoes.colunas()
# O que toda requisição leva, seja qual for a busca.
QUERY_FIXA = {"itens": "100", **ORDEM_POR_ID}


def _registrar(filtros: dict[str, str], total: int, *amostras: str | bytes) -> None:
    """Registra as respostas de uma busca, uma por página.

    Cada resposta só casa com a query completa daquela requisição (o matcher é
    estrito). Cada amostra é o nome de um sample (``str``) ou o próprio corpo
    da resposta (``bytes``).
    """
    for pagina, amostra in enumerate(amostras, start=1):
        responses.add(
            responses.GET, API_URL,
            body=(
                amostra if isinstance(amostra, bytes)
                else load_sample_bytes("camara_proposicoes", f"raspar/{amostra}.json")
            ),
            status=200,
            content_type="application/json",
            headers={"X-Total-Count": str(total)},
            match=[matchers.query_param_matcher({**QUERY_FIXA, **filtros, "pagina": str(pagina)})],
        )


@pytest.fixture
def scraper():
    return ScraperCamaraProposicoes()


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        """178 resultados em páginas de 100 → 2 páginas; sem filtro de tempo, a busca cobre a base inteira."""
        mocker.patch("time.sleep")
        _registrar({"keywords": "doença rara", "dataApresentacaoInicio": "1900-01-01"}, 178, "page_01", "page_02")

        df = scraper.raspar(pesquisa="doença rara")

        assert list(df.columns) == COLUNAS
        assert len(df) == 178
        assert df["id"].is_unique
        assert (df["uri"] == API_URL + "/" + df["id"].astype(str)).all()
        assert (df["termo_busca"] == "doença rara").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper, mocker):
        """Com ``ano``, a data inicial de reserva não vai; 9 resultados numa página."""
        mocker.patch("time.sleep")
        _registrar({"keywords": "telemedicina", "ano": "2020"}, 9, "single_page")

        df = scraper.raspar(pesquisa="telemedicina", ano=2020)

        assert list(df.columns) == COLUNAS
        assert len(df) == 9
        assert set(df["ano"]) == {2020}
        primeira = df.iloc[0]
        assert (primeira["id"], primeira["sigla_tipo"], primeira["cod_tipo"], primeira["numero"]) == (
            2239462, "PL", 139, 696,
        )
        assert primeira["ementa"].startswith("Dispõe sobre o uso da telemedicina")
        assert primeira["data_apresentacao"] == "2020-03-18T10:54"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper, mocker):
        """``X-Total-Count: 0`` → DataFrame vazio com as colunas do schema."""
        mocker.patch("time.sleep")
        _registrar({"keywords": "termoinexistentexyz123", "dataApresentacaoInicio": "1900-01-01"}, 0, "no_results")

        df = scraper.raspar(pesquisa="termoinexistentexyz123")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_paginas_limita_a_coleta(self, scraper, mocker):
        """paginas=range(1, 2) baixa só a página 1 de 2; um pedido da página 2 não casaria com nenhum mock."""
        mocker.patch("time.sleep")
        _registrar({"keywords": "doença rara", "dataApresentacaoInicio": "1900-01-01"}, 178, "page_01")

        df = scraper.raspar(pesquisa="doença rara", paginas=range(1, 2))

        assert len(df) == 100


class TestSampleFiltrado:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_uf_do_autor_e_tema(self, scraper):
        _registrar({"keywords": "telemedicina", "ano": "2020", "siglaUfAutor": "SP", "codTema": "56"}, 4, "filtros")

        df = scraper.raspar(pesquisa="telemedicina", ano=2020, sigla_uf_autor="SP", cod_tema=56)

        assert list(df.columns) == COLUNAS
        assert len(df) == 4


class TestFiltrosNoPeriodoLongo:
    """Período de 6 meses: autor tenta a consulta só com ``data_inicio``; partido vai direto às janelas."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_autor_sai_numa_requisicao(self, scraper):
        _registrar({"autor": "Adriana Ventura", "dataApresentacaoInicio": "2020-01-01"}, 9, "single_page")

        scraper.raspar(autor=" Adriana Ventura ", data_inicio="2020-01-01", data_fim="2020-06-30")

        assert len(responses.calls) == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_partido_vai_direto_as_janelas(self, scraper, mocker):
        mocker.patch("time.sleep")
        for inicio, fim in (("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-06-30")):
            _registrar(
                {"siglaPartidoAutor": "PT", "dataApresentacaoInicio": inicio, "dataApresentacaoFim": fim},
                0, "no_results",
            )

        df = scraper.raspar(sigla_partido_autor="PT", data_inicio="2020-01-01", data_fim="2020-06-30")

        assert df.empty


class TestFiltros:
    """Cada parâmetro de ``raspar()`` vira o parâmetro certo da API (o matcher é estrito)."""

    @pytest.mark.parametrize(
        ("parametros", "filtros"),
        [
            pytest.param({"sigla_tipo": "PL", "ano": 2020}, {"siglaTipo": "PL", "ano": "2020"}, id="sigla_tipo_e_ano"),
            pytest.param(
                {"data_inicio": "01/03/2020", "data_fim": "31/03/2020"},
                {"dataApresentacaoInicio": "2020-03-01", "dataApresentacaoFim": "2020-03-31"},
                id="periodo",
            ),
            pytest.param({"data_inicio": "2020-03-01"}, {"dataApresentacaoInicio": "2020-03-01"}, id="so_data_inicio"),
            # Com a data inicial de reserva, a API recusaria o período por passar de 3 meses.
            pytest.param({"data_fim": "2020-03-31"}, {"dataApresentacaoFim": "2020-03-31"}, id="so_data_fim"),
            pytest.param(
                {"ano": 2020, "data_fim": "2020-03-31"},
                {"ano": "2020", "dataApresentacaoFim": "2020-03-31"},
                id="ano_e_data_fim",
            ),
            pytest.param(
                {"numero": 696},
                {"dataApresentacaoInicio": "1900-01-01", "numero": "696"},
                id="numero_sozinho",
            ),
            pytest.param(
                {"autor": "Adriana Ventura"},
                {"dataApresentacaoInicio": "1900-01-01", "autor": "Adriana Ventura"},
                id="autor_sozinho",
            ),
            pytest.param(
                {"id_autor": 204528},
                {"dataApresentacaoInicio": "1900-01-01", "idDeputadoAutor": "204528"},
                id="id_autor_sozinho",
            ),
            pytest.param(
                {"sigla_partido_autor": "PT,PSOL"},
                {"dataApresentacaoInicio": "1900-01-01", "siglaPartidoAutor": "PT,PSOL"},
                id="sigla_partido_autor_sozinho",
            ),
            pytest.param(
                {"sigla_uf_autor": "SP"},
                {"dataApresentacaoInicio": "1900-01-01", "siglaUfAutor": "SP"},
                id="sigla_uf_autor_sozinho",
            ),
            pytest.param(
                {"cod_tema": 56},
                {"dataApresentacaoInicio": "1900-01-01", "codTema": "56"},
                id="cod_tema_sozinho",
            ),
        ],
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_parametro_vira_filtro_da_api(self, scraper, parametros, filtros):
        _registrar(filtros, 9, "single_page")

        df = scraper.raspar(**parametros)

        assert len(df) == 9
        assert (df["termo_busca"] == "").all()

    @pytest.mark.parametrize("parametros", [{}, {"sigla_tipo": "PL"}, {"pesquisa": ""}], ids=str)
    def test_sem_pesquisa_e_sem_filtro_de_tempo_levanta_antes_da_busca(self, scraper, parametros):
        """A API responde 504 à base inteira sem termo (visto ao vivo em 2026-11-16); o erro vem antes, e explica."""
        with pytest.raises(ValidationError, match="precisa de um destes filtros: 'pesquisa'"):
            scraper.raspar(**parametros)

    def test_parametro_desconhecido_levanta_antes_da_busca(self, scraper):
        with pytest.raises(ValidationError, match="'tipo_materia': parâmetro desconhecido"):
            scraper.raspar(pesquisa="telemedicina", tipo_materia="PL")


# A query de ``raspar(pesquisa="telemedicina")``, página 1.
_QUERY_TELEMEDICINA = matchers.query_param_matcher(
    {**QUERY_FIXA, "keywords": "telemedicina", "dataApresentacaoInicio": "1900-01-01", "pagina": "1"}
)


class TestPeriodoDividido:
    """``data_inicio`` + ``data_fim`` com mais de 3 meses: a API responde 400, e o raspador divide o período.

    Sem ``pesquisa``, a busca vai direto às janelas (a consulta só com a data inicial não é tentada).
    """

    @responses.activate(assert_all_requests_are_fired=True)
    def test_periodo_longo_sai_em_janelas_de_ate_3_meses(self, scraper, mocker):
        dormir = mocker.patch("time.sleep")
        janelas = [("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-06-30"), ("2020-07-01", "2020-07-15")]
        amostras = ["page_01", "page_02", "no_results"]
        for (inicio, fim), amostra in zip(janelas, amostras):
            _registrar(
                {"siglaTipo": "PL", "dataApresentacaoInicio": inicio, "dataApresentacaoFim": fim},
                0 if amostra == "no_results" else 78, amostra,
            )

        df = scraper.raspar(sigla_tipo="PL", data_inicio="2020-01-01", data_fim="2020-07-15")

        assert list(df.columns) == COLUNAS
        assert len(df) == 178
        assert df["id"].is_unique
        assert df["id"].dtype == "int64"
        assert (df["termo_busca"] == "").all()
        assert len(responses.calls) == 3
        assert dormir.call_args_list == [mocker.call(scraper.sleep_time)] * 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_proposicao_repetida_entre_janelas_sai_uma_vez(self, scraper, mocker):
        mocker.patch("time.sleep")
        for inicio, fim in [("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-04-30")]:
            _registrar({"dataApresentacaoInicio": inicio, "dataApresentacaoFim": fim}, 9, "single_page")

        df = scraper.raspar(data_inicio="2020-01-01", data_fim="2020-04-30")

        assert len(df) == 9
        assert df["id"].is_unique

    @responses.activate(assert_all_requests_are_fired=True)
    def test_janela_paginada_baixa_todas_as_paginas(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(
            {"dataApresentacaoInicio": "2020-01-01", "dataApresentacaoFim": "2020-03-31"}, 178, "page_01", "page_02"
        )
        _registrar({"dataApresentacaoInicio": "2020-04-01", "dataApresentacaoFim": "2020-04-30"}, 0, "no_results")

        df = scraper.raspar(data_inicio="2020-01-01", data_fim="2020-04-30")

        assert len(df) == 178

    @responses.activate(assert_all_requests_are_fired=True)
    def test_tres_meses_exatos_seguem_numa_consulta_e_aceitam_paginas(self, scraper):
        """A API aceita 3 meses exatos (visto ao vivo em 2026-11-16): a busca não se divide, e ``paginas`` vale."""
        _registrar(
            {"keywords": "telemedicina", "dataApresentacaoInicio": "2020-01-01", "dataApresentacaoFim": "2020-04-01"},
            9, "single_page",
        )

        df = scraper.raspar(
            pesquisa="telemedicina", data_inicio="2020-01-01", data_fim="2020-04-01", paginas=range(1, 2)
        )

        assert len(df) == 9
        assert len(responses.calls) == 1

    def test_paginas_em_periodo_dividido_levanta_antes_da_busca(self, scraper):
        with pytest.raises(ValidationError, match="não aceita 'paginas' nesta busca.*4 consultas"):
            scraper.raspar(
                pesquisa="telemedicina", data_inicio="2020-01-01", data_fim="2020-12-31", paginas=range(1, 2)
            )


class TestPeriodoLongoComPesquisa:
    """Com ``pesquisa``, o período de mais de 3 meses tenta antes a consulta só com a data inicial.

    Ela vale quando cabe em até tantas páginas quantas seriam as janelas; o raspador
    tira do resultado o que foi apresentado depois de ``data_fim``.
    """

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sai_numa_requisicao_e_corta_em_data_fim(self, scraper, mocker):
        """8 janelas viram 1 requisição; o dia de ``data_fim`` entra, e o que vem depois sai."""
        dormir = mocker.patch("time.sleep")
        _registrar({"keywords": "telemedicina", "dataApresentacaoInicio": "2019-01-01"}, 9, "single_page")

        df = scraper.raspar(pesquisa="telemedicina", data_inicio="2019-01-01", data_fim="2020-05-25")

        assert len(responses.calls) == 1
        dormir.assert_not_called()
        assert list(df.columns) == COLUNAS
        # A amostra tem 9 proposições: 8 até 2020-05-25T10:39 e uma de 2022-12-07.
        assert len(df) == 8
        assert df["data_apresentacao"].max() == "2020-05-25T10:39"
        assert list(df.index) == list(range(8))
        assert df["id"].dtype == "int64"
        assert (df["termo_busca"] == "telemedicina").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_consulta_paginada_que_cabe_nas_janelas_baixa_as_paginas(self, scraper, mocker):
        """178 resultados = 2 páginas, contra 3 janelas: 2 requisições."""
        mocker.patch("time.sleep")
        _registrar({"keywords": "doença rara", "dataApresentacaoInicio": "2008-01-01"}, 178, "page_01", "page_02")

        df = scraper.raspar(pesquisa="doença rara", data_inicio="2008-01-01", data_fim="2008-07-15")

        assert len(responses.calls) == 2
        assert list(df["data_apresentacao"]) == ["2008-04-02T17:52"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_consulta_que_passa_das_janelas_volta_para_elas(self, scraper, mocker):
        """250 resultados = 3 páginas, contra 2 janelas: a página 1 pedida é descartada, e a busca sai por janelas."""
        dormir = mocker.patch("time.sleep")
        _registrar({"keywords": "telemedicina", "dataApresentacaoInicio": "2020-01-01"}, 250, "page_01")
        for inicio, fim in [("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-05-31")]:
            _registrar({"keywords": "telemedicina", "dataApresentacaoInicio": inicio, "dataApresentacaoFim": fim},
                       9, "single_page")

        df = scraper.raspar(pesquisa="telemedicina", data_inicio="2020-01-01", data_fim="2020-05-31")

        assert len(responses.calls) == 3
        assert list(df.columns) == COLUNAS
        assert len(df) == 9
        assert df["id"].is_unique
        assert (df["termo_busca"] == "telemedicina").all()
        assert dormir.call_args_list == [mocker.call(scraper.sleep_time)] * 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_consulta_que_falha_volta_para_as_janelas(self, scraper, mocker):
        """Erro da API na consulta só com a data inicial não derruba a busca, que as janelas ainda atendem."""
        mocker.patch("time.sleep")
        scraper.max_retries = 1
        responses.add(
            responses.GET, API_URL, status=504,
            match=[matchers.query_param_matcher(
                {**QUERY_FIXA, "keywords": "telemedicina", "dataApresentacaoInicio": "2020-01-01", "pagina": "1"}
            )],
        )
        for inicio, fim in [("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-05-31")]:
            _registrar({"keywords": "telemedicina", "dataApresentacaoInicio": inicio, "dataApresentacaoFim": fim},
                       9, "single_page")

        df = scraper.raspar(pesquisa="telemedicina", data_inicio="2020-01-01", data_fim="2020-05-31")

        assert len(responses.calls) == 3
        assert len(df) == 9

    @responses.activate
    def test_os_dois_caminhos_devolvem_a_mesma_ordem(self, scraper, mocker):
        """Por janelas ou pela consulta só com a data inicial, as proposições vêm em ordem de ``id``."""
        mocker.patch("time.sleep")
        pagina = json.loads(load_sample("camara_proposicoes", "raspar/single_page.json"))
        # Numa janela mais antiga, uma proposição de ``id`` maior que as da janela seguinte.
        antiga = {**pagina["dados"][-1], "id": 9999999, "dataApresentacao": "2020-01-15T10:00"}
        _registrar({"dataApresentacaoInicio": "2020-01-01", "dataApresentacaoFim": "2020-03-31"},
                   1, json.dumps({"dados": [antiga]}).encode())
        _registrar({"dataApresentacaoInicio": "2020-04-01", "dataApresentacaoFim": "2020-05-31"}, 9, "single_page")

        df = scraper.raspar(data_inicio="2020-01-01", data_fim="2020-05-31")

        assert len(df) == 10
        assert df["id"].is_monotonic_increasing

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_resultados_devolve_as_colunas(self, scraper):
        _registrar({"keywords": "termoinexistentexyz123", "dataApresentacaoInicio": "2015-01-01"}, 0, "no_results")

        df = scraper.raspar(pesquisa="termoinexistentexyz123", data_inicio="2015-01-01", data_fim="2020-12-31")

        assert len(responses.calls) == 1
        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_tudo_depois_de_data_fim_devolve_as_colunas(self, scraper):
        _registrar({"keywords": "telemedicina", "dataApresentacaoInicio": "2019-01-01"}, 9, "single_page")

        df = scraper.raspar(pesquisa="telemedicina", data_inicio="2019-01-01", data_fim="2019-12-31")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_termos_tenta_a_consulta_unica_em_cada_termo(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar({"keywords": "telemedicina", "dataApresentacaoInicio": "2019-01-01"}, 9, "single_page")
        _registrar({"keywords": "termoinexistentexyz123", "dataApresentacaoInicio": "2019-01-01"}, 0, "no_results")

        df = scraper.raspar(
            pesquisa=["telemedicina", "termoinexistentexyz123"], data_inicio="2019-01-01", data_fim="2020-12-31"
        )

        assert len(responses.calls) == 2
        assert len(df) == 8


class TestErros:
    @responses.activate
    def test_consulta_recusada_pela_api_leva_a_explicacao_dela(self, scraper):
        """A API responde 400 com a razão em ``detail``; a explicação dela chega a quem chamou."""
        detalhe = "Parâmetro(s) inválido(s)."
        responses.add(
            responses.GET, API_URL, status=400, content_type="application/json",
            json={"title": "Bad Request", "status": 400, "detail": detalhe, "instance": "/api/v2/proposicoes"},
            match=[_QUERY_TELEMEDICINA],
        )

        padrao = rf"CAMARA_PROPOSICOES: a API recusou a consulta \(HTTP 400\): {re.escape(detalhe)}"
        with pytest.raises(APIError, match=padrao) as erro:
            scraper.raspar(pesquisa="telemedicina")
        assert erro.value.status_code == 400

    @responses.activate
    def test_4xx_sem_json_leva_o_corpo_da_resposta(self, scraper):
        """Outro 4xx (bloqueio do gateway, por exemplo) também sai como ``APIError``, com o corpo da resposta."""
        responses.add(responses.GET, API_URL, status=403, body="acesso negado", match=[_QUERY_TELEMEDICINA])

        with pytest.raises(APIError, match=r"a API recusou a consulta \(HTTP 403\): acesso negado"):
            scraper.raspar(pesquisa="telemedicina")

    @responses.activate
    @pytest.mark.parametrize("headers", [{}, {"X-Total-Count": "muitos"}], ids=["ausente", "nao_numerico"])
    def test_resposta_sem_contagem_levanta_erro(self, scraper, headers):
        """Sem o ``X-Total-Count`` não dá para saber se a busca coube numa página: erro, não uma página só."""
        responses.add(
            responses.GET, API_URL, status=200, content_type="application/json", headers=headers,
            body=load_sample_bytes("camara_proposicoes", "raspar/single_page.json"),
            match=[_QUERY_TELEMEDICINA],
        )

        with pytest.raises(APIError, match="sem a contagem de resultados"):
            scraper.raspar(pesquisa="telemedicina")

    @responses.activate
    def test_item_sem_campo_esperado_levanta_erro(self, scraper):
        """Mudança de formato da API (campo que sumiu) não vira coluna vazia: vira erro com a causa."""
        pagina = json.loads(load_sample("camara_proposicoes", "raspar/single_page.json"))
        del pagina["dados"][0]["siglaTipo"]
        _registrar({"keywords": "telemedicina", "ano": "2020"}, 9, json.dumps(pagina).encode())

        with pytest.raises(ScraperError, match=r"KeyError: 'siglaTipo'"):
            scraper.raspar(pesquisa="telemedicina", ano=2020)
