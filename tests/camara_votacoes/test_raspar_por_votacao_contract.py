"""Contratos offline das tabelas por votação da Câmara: detalhes, votos e orientações.

``raspe.camara_votacoes_detalhes()``, ``raspe.camara_votos()`` e
``raspe.camara_orientacoes()`` pedem ``/votacoes/{id}``, ``/votacoes/{id}/votos``
e ``/votacoes/{id}/orientacoes``: uma resposta por votação, sem paginação.
Samples reais de ``tests/fixtures/capture/camara_votacoes.py``.
"""

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_votacoes import ScraperCamaraOrientacoes, ScraperCamaraVotacoesDetalhes, ScraperCamaraVotos
from tests._helpers import load_sample_bytes

API = "https://dadosabertos.camara.leg.br/api/v2/votacoes"

# Classe -> (pasta dos samples, sufixo da rota, linhas de votacao_01 e votacao_02).
TABELAS = {
    ScraperCamaraVotos: ("camara_votos", "/votos", 44, 53),
    ScraperCamaraOrientacoes: ("camara_orientacoes", "/orientacoes", 9, 11),
    ScraperCamaraVotacoesDetalhes: ("camara_votacoes_detalhes", "", 1, 1),
}
# Votações de votacao_01 e votacao_02 em cada pasta (os detalhes usam outra segunda votação).
VOTACOES = {
    "camara_votos": ("1713431-120", "1713431-127"),
    "camara_orientacoes": ("1713431-120", "1713431-127"),
    "camara_votacoes_detalhes": ("1713431-120", "2196833-395"),
}


def _registrar(pasta: str, sufixo: str, votacao: str, amostra: str) -> None:
    # Rota sem paginação: query vazia (a Câmara responde 400 a ``itens`` nos sub-recursos).
    responses.add(
        responses.GET, f"{API}/{votacao}{sufixo}",
        body=load_sample_bytes("camara_votacoes", f"{pasta}/{amostra}.json"),
        content_type="application/json",
        match=[matchers.query_param_matcher({})],
    )


@pytest.fixture(params=list(TABELAS), ids=lambda classe: classe.__name__)
def tabela(request):
    classe = request.param
    pasta, sufixo, *linhas = TABELAS[classe]
    return classe(debug=False), pasta, sufixo, linhas


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_votacoes(self, tabela, mocker):
        raspador, pasta, sufixo, (linhas_1, linhas_2) = tabela
        dormir = mocker.patch("time.sleep")
        primeira, segunda = VOTACOES[pasta]
        _registrar(pasta, sufixo, primeira, "votacao_01")
        _registrar(pasta, sufixo, segunda, "votacao_02")

        df = raspador.raspar(id_votacao=[primeira, segunda])

        assert list(df.columns) == raspador.schema_saida.colunas()
        assert df["id_votacao"].tolist() == [primeira] * linhas_1 + [segunda] * linhas_2
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, tabela):
        raspador, pasta, sufixo, (linhas_1, _) = tabela
        votacao = VOTACOES[pasta][0]
        _registrar(pasta, sufixo, votacao, "votacao_01")

        df = raspador.raspar(id_votacao=votacao)

        assert list(df.columns) == raspador.schema_saida.colunas()
        assert len(df) == linhas_1
        assert (df["id_votacao"] == votacao).all()

    @responses.activate
    def test_id_numerico_vira_texto(self, tabela):
        """O id da votação é texto ("1713431-120"); número solto passa como texto, sem erro."""
        raspador, pasta, sufixo, _ = tabela
        responses.add(responses.GET, f"{API}/123{sufixo}", json={"dados": []}, match=[matchers.query_param_matcher({})])
        assert raspador.raspar(id_votacao=123).empty

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self, tabela):
        raspador, *_ = tabela
        with pytest.raises(ValidationError, match="'id_votacao': parâmetro obrigatório ausente"):
            raspador.raspar()


class TestSemVotosRegistrados:
    """Votação simbólica: a API devolve ``dados`` vazio nos votos e nas orientações."""

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize("classe", [ScraperCamaraVotos, ScraperCamaraOrientacoes], ids=lambda c: c.__name__)
    def test_no_results(self, classe):
        pasta, sufixo, *_ = TABELAS[classe]
        _registrar(pasta, sufixo, "2196833-397", "no_results")

        df = classe(debug=False).raspar(id_votacao="2196833-397")

        assert df.empty
        assert list(df.columns) == classe.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_votacao_sem_votos_na_lista_nao_muda_os_tipos(self, mocker):
        mocker.patch("time.sleep")
        _registrar("camara_votos", "/votos", "2196833-397", "no_results")
        _registrar("camara_votos", "/votos", "1713431-120", "votacao_01")

        df = ScraperCamaraVotos(debug=False).raspar(id_votacao=["2196833-397", "1713431-120"])

        assert len(df) == 44
        assert str(df["deputado_id"].dtype) == "Int64"


class TestDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_listas_ficam_na_celula_e_objeto_aninhado_vira_colunas(self):
        _registrar("camara_votacoes_detalhes", "", "2196833-395", "votacao_02")

        linha = ScraperCamaraVotacoesDetalhes(debug=False).raspar(id_votacao="2196833-395").iloc[0]

        assert linha["id"] == linha["id_votacao"] == "2196833-395"
        assert [p["siglaTipo"] for p in linha["proposicoes_afetadas"]] == ["PEC"]
        assert linha["ultima_apresentacao_proposicao_uri_proposicao_citada"].endswith("/proposicoes/2372853")
        # A PEC 45/2019 na votação 395 não tem aprovação registrada: inteiro nulo, sem virar float.
        assert linha["aprovacao"] is pd.NA

    @responses.activate
    def test_votacao_inexistente_levanta(self, mocker):
        """A API responde 500 ao id que não existe; o raspador tenta de novo e desiste com erro."""
        mocker.patch("time.sleep")
        responses.add(responses.GET, f"{API}/xx-1", status=500, json={"detail": "Erro - Contate o Administrador"})
        raspador = ScraperCamaraVotacoesDetalhes(debug=False)
        raspador.max_retries = 2

        with pytest.raises(APIError, match="Erro de servidor após 2 tentativas"):
            raspador.raspar(id_votacao="xx-1")
