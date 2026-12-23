"""Contratos offline das tabelas por proposição da Câmara.

Detalhes, autores, relacionadas, temas e tramitações respondem tudo de uma vez,
sem paginação; só as tramitações aceitam filtro de período. Samples reais de
``tests/fixtures/capture/camara_proposicoes_detalhes.py``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from tests._helpers import registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"

# Classe -> (pasta dos samples, sufixo da rota, linhas de proposicao_01 e proposicao_02).
TABELAS = {
    ScraperCamaraProposicoesDetalhes: ("camara_proposicoes_detalhes", "", 1, 1),
    ScraperCamaraProposicoesAutores: ("camara_proposicoes_autores", "/autores", 16, 1),
    ScraperCamaraProposicoesRelacionadas: ("camara_proposicoes_relacionadas", "/relacionadas", 7, 21),
    ScraperCamaraProposicoesTemas: ("camara_proposicoes_temas", "/temas", 1, 2),
    ScraperCamaraProposicoesTramitacoes: ("camara_proposicoes_tramitacoes", "/tramitacoes", 27, 27),
}


def _registrar(classe: type, proposicao: int, amostra: str, **query: str) -> None:
    pasta, sufixo, *_ = TABELAS[classe]
    registrar_resposta_api(f"{API}/{proposicao}{sufixo}", "camara_proposicoes_detalhes", f"{pasta}/{amostra}", **query)


@pytest.fixture(params=list(TABELAS), ids=lambda classe: classe.__name__)
def classe(request):
    return request.param


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_proposicoes(self, classe, mocker):
        _, _, linhas_1, linhas_2 = TABELAS[classe]
        dormir = mocker.patch("time.sleep")
        _registrar(classe, 2239462, "proposicao_01")
        _registrar(classe, 2350000, "proposicao_02")

        df = classe(debug=False).raspar(id_proposicao=[2239462, 2350000])

        assert list(df.columns) == classe.schema_saida.colunas()
        assert df["id_proposicao"].tolist() == [2239462] * linhas_1 + [2350000] * linhas_2
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, classe):
        _registrar(classe, 2239462, "proposicao_01")

        df = classe(debug=False).raspar(id_proposicao=2239462)

        assert list(df.columns) == classe.schema_saida.colunas()
        assert len(df) == TABELAS[classe][2]

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self, classe):
        with pytest.raises(ValidationError, match="'id_proposicao': parâmetro obrigatório ausente"):
            classe(debug=False).raspar()

    @responses.activate
    def test_proposicao_inexistente_levanta_com_a_explicacao_da_api(self, classe):
        responses.add(
            responses.GET, f"{API}/1{TABELAS[classe][1]}", status=404,
            json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
        )
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            classe(debug=False).raspar(id_proposicao=1)


# Proposição de cada vazio. Detalhes, autores e tramitações sempre têm linha: id inexistente responde 404,
# toda proposição tem autor (18 sondadas em 23/12/2026, de 15000 a 2420000) e ao menos a tramitação de
# apresentação (o vazio das tramitações é por período, em test_tramitacoes_por_periodo).
SEM_LINHAS = {
    ScraperCamaraProposicoesRelacionadas: 2420000,
    ScraperCamaraProposicoesTemas: 2370000,
}


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize("classe", list(SEM_LINHAS), ids=lambda classe: classe.__name__)
def test_no_results(classe):
    _registrar(classe, SEM_LINHAS[classe], "no_results")

    df = classe(debug=False).raspar(id_proposicao=SEM_LINHAS[classe])

    assert df.empty
    assert list(df.columns) == classe.schema_saida.colunas()


@responses.activate(assert_all_requests_are_fired=True)
def test_detalhes_status_aninhado_vira_colunas():
    _registrar(ScraperCamaraProposicoesDetalhes, 2239462, "proposicao_01")

    linha = ScraperCamaraProposicoesDetalhes(debug=False).raspar(id_proposicao=2239462).iloc[0]

    assert linha["id"] == linha["id_proposicao"] == 2239462
    assert linha["status_proposicao_data_hora"]
    assert linha["status_proposicao_sigla_orgao"]


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize(("amostra", "inicio", "fim", "linhas"), [
    ("single_page", "2020-03-25", "2020-03-25", 22),
    ("no_results", "2019-01-01", "2019-12-31", 0),  # antes da apresentação
])
def test_tramitacoes_por_periodo(amostra, inicio, fim, linhas):
    """Sem data vem o histórico inteiro; com data, as tramitações dos dias pedidos, com as datas na query."""
    classe = ScraperCamaraProposicoesTramitacoes
    _registrar(classe, 2239462, amostra, dataInicio=inicio, dataFim=fim)

    df = classe(debug=False).raspar(id_proposicao=2239462, data_inicio=inicio, data_fim=fim)

    assert list(df.columns) == classe.schema_saida.colunas()
    assert len(df) == linhas
    assert df["data_hora"].str.startswith(inicio[:4]).all()
