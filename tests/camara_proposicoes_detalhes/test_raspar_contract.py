"""Contratos offline das tabelas por proposição da Câmara.

Detalhes, autores, relacionadas, temas e tramitações respondem tudo de uma vez,
sem paginação; só as tramitações aceitam filtro de período. Samples reais de
``tests/fixtures/capture/camara_proposicoes_detalhes.py``.
"""

import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from tests._helpers import load_sample_bytes

API = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
PASTA = "camara_proposicoes_detalhes"

# Classe -> (pasta dos samples, sufixo da rota, linhas de proposicao_01 e proposicao_02).
TABELAS = {
    ScraperCamaraProposicoesDetalhes: ("camara_proposicoes_detalhes", "", 1, 1),
    ScraperCamaraProposicoesAutores: ("camara_proposicoes_autores", "/autores", 16, 1),
    ScraperCamaraProposicoesRelacionadas: ("camara_proposicoes_relacionadas", "/relacionadas", 7, 21),
    ScraperCamaraProposicoesTemas: ("camara_proposicoes_temas", "/temas", 1, 2),
    ScraperCamaraProposicoesTramitacoes: ("camara_proposicoes_tramitacoes", "/tramitacoes", 27, 27),
}


def _registrar(pasta: str, sufixo: str, proposicao: int, amostra: str, **query: str) -> None:
    # Rota sem paginação: a Câmara responde 400 a ``itens`` nesses sub-recursos.
    responses.add(
        responses.GET, f"{API}/{proposicao}{sufixo}",
        body=load_sample_bytes(PASTA, f"{pasta}/{amostra}.json"),
        content_type="application/json",
        match=[matchers.query_param_matcher(query)],
    )


@pytest.fixture(params=list(TABELAS), ids=lambda classe: classe.__name__)
def tabela(request):
    classe = request.param
    pasta, sufixo, *linhas = TABELAS[classe]
    return classe(debug=False), pasta, sufixo, linhas


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_proposicoes(self, tabela, mocker):
        raspador, pasta, sufixo, (linhas_1, linhas_2) = tabela
        dormir = mocker.patch("time.sleep")
        _registrar(pasta, sufixo, 2239462, "proposicao_01")
        _registrar(pasta, sufixo, 2350000, "proposicao_02")

        df = raspador.raspar(id_proposicao=[2239462, 2350000])

        assert list(df.columns) == raspador.schema_saida.colunas()
        assert df["id_proposicao"].tolist() == [2239462] * linhas_1 + [2350000] * linhas_2
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, tabela):
        raspador, pasta, sufixo, (linhas_1, _) = tabela
        _registrar(pasta, sufixo, 2239462, "proposicao_01")

        df = raspador.raspar(id_proposicao=2239462)

        assert list(df.columns) == raspador.schema_saida.colunas()
        assert len(df) == linhas_1

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self, tabela):
        raspador, *_ = tabela
        with pytest.raises(ValidationError, match="'id_proposicao': parâmetro obrigatório ausente"):
            raspador.raspar()

    @responses.activate
    def test_proposicao_inexistente_levanta_com_a_explicacao_da_api(self, tabela):
        raspador, _, sufixo, _ = tabela
        responses.add(
            responses.GET, f"{API}/1{sufixo}", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            raspador.raspar(id_proposicao=1)


# Proposição de cada vazio. Detalhes, autores e tramitações sempre têm linha: id inexistente responde 404,
# toda proposição tem autor e ao menos a tramitação de apresentação (o vazio das tramitações é por período).
SEM_LINHAS = {
    ScraperCamaraProposicoesRelacionadas: 2420000,
    ScraperCamaraProposicoesTemas: 2370000,
}


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize("classe", list(SEM_LINHAS), ids=lambda classe: classe.__name__)
def test_no_results(classe):
    pasta, sufixo, *_ = TABELAS[classe]
    _registrar(pasta, sufixo, SEM_LINHAS[classe], "no_results")

    df = classe(debug=False).raspar(id_proposicao=SEM_LINHAS[classe])

    assert df.empty
    assert list(df.columns) == classe.schema_saida.colunas()


class TestDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_status_aninhado_vira_colunas(self):
        _registrar("camara_proposicoes_detalhes", "", 2239462, "proposicao_01")

        linha = ScraperCamaraProposicoesDetalhes(debug=False).raspar(id_proposicao=2239462).iloc[0]

        assert linha["id"] == linha["id_proposicao"] == 2239462
        assert linha["status_proposicao_data_hora"]
        assert linha["status_proposicao_sigla_orgao"]


class TestTramitacoes:
    """Sem data vem o histórico inteiro; com data, as tramitações dos dias pedidos."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_periodo_vai_na_query(self):
        _registrar(
            "camara_proposicoes_tramitacoes", "/tramitacoes", 2239462, "single_page",
            dataInicio="2020-03-25", dataFim="2020-03-25",
        )

        df = ScraperCamaraProposicoesTramitacoes(debug=False).raspar(
            id_proposicao=2239462, data_inicio="2020-03-25", data_fim="2020-03-25"
        )

        assert list(df.columns) == ScraperCamaraProposicoesTramitacoes.schema_saida.colunas()
        assert len(df) == 22
        assert df["data_hora"].str.startswith("2020-03-25").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_periodo_antes_da_apresentacao(self):
        _registrar(
            "camara_proposicoes_tramitacoes", "/tramitacoes", 2239462, "no_results",
            dataInicio="2019-01-01", dataFim="2019-12-31",
        )

        df = ScraperCamaraProposicoesTramitacoes(debug=False).raspar(
            id_proposicao=2239462, data_inicio="2019-01-01", data_fim="2019-12-31"
        )

        assert df.empty
        assert list(df.columns) == ScraperCamaraProposicoesTramitacoes.schema_saida.colunas()
