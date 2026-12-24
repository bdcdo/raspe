"""Contratos offline das tabelas por deputado da Câmara.

Detalhes (``/deputados/{id}``), frentes, histórico, mandatos externos, ocupações
e profissões respondem tudo de uma vez, sem paginação. Os órgãos
(``/deputados/{id}/orgaos``) paginam e exigem ``data_inicio``. Samples reais de
``tests/fixtures/capture/camara_deputados.py``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.scrapers.camara_deputados import (
    ScraperCamaraDeputadosDetalhes,
    ScraperCamaraDeputadosFrentes,
    ScraperCamaraDeputadosHistorico,
    ScraperCamaraDeputadosMandatosExternos,
    ScraperCamaraDeputadosOcupacoes,
    ScraperCamaraDeputadosOrgaos,
    ScraperCamaraDeputadosProfissoes,
)
from tests._helpers import registrar_404_api, registrar_api, registrar_pagina_api
from tests.test_samples_guardas import CPF_FICTICIO

API = "https://dadosabertos.camara.leg.br/api/v2/deputados"

# Classe -> (pasta dos samples, sufixo da rota, linhas de deputado_01 e deputado_02).
TABELAS = {
    ScraperCamaraDeputadosDetalhes: ("camara_deputados_detalhes", "", 1, 1),
    ScraperCamaraDeputadosFrentes: ("camara_deputados_frentes", "/frentes", 361, 208),
    ScraperCamaraDeputadosHistorico: ("camara_deputados_historico", "/historico", 14, 6),
    ScraperCamaraDeputadosMandatosExternos: ("camara_deputados_mandatos_externos", "/mandatosExternos", 2, 2),
    ScraperCamaraDeputadosOcupacoes: ("camara_deputados_ocupacoes", "/ocupacoes", 25, 1),
    ScraperCamaraDeputadosProfissoes: ("camara_deputados_profissoes", "/profissoes", 2, 1),
}


def _registrar(pasta: str, sufixo: str, deputado: int, amostra: str) -> None:
    registrar_api(f"{API}/{deputado}{sufixo}", "camara_deputados", f"{pasta}/{amostra}")


@pytest.fixture(params=list(TABELAS), ids=lambda classe: classe.__name__)
def tabela(request):
    classe = request.param
    pasta, sufixo, *linhas = TABELAS[classe]
    return classe(debug=False), pasta, sufixo, linhas


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_deputados(self, tabela, mocker):
        raspador, pasta, sufixo, (linhas_1, linhas_2) = tabela
        dormir = mocker.patch("time.sleep")
        _registrar(pasta, sufixo, 74041, "deputado_01")
        _registrar(pasta, sufixo, 204379, "deputado_02")

        df = raspador.raspar(id_deputado=[74041, 204379])

        assert list(df.columns) == raspador.schema_saida.colunas()
        assert df["id_deputado"].tolist() == [74041] * linhas_1 + [204379] * linhas_2
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, tabela):
        raspador, pasta, sufixo, (linhas_1, _) = tabela
        _registrar(pasta, sufixo, 74041, "deputado_01")

        df = raspador.raspar(id_deputado=74041)

        assert list(df.columns) == raspador.schema_saida.colunas()
        assert len(df) == linhas_1

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self, tabela):
        raspador, *_ = tabela
        with pytest.raises(ValidationError, match="'id_deputado': parâmetro obrigatório ausente"):
            raspador.raspar()


# Deputado de cada vazio (o 1 é do Império). Detalhes e histórico não têm vazio: o id inexistente responde 404,
# e todo deputado tem ao menos a linha de início de legislatura no histórico.
SEM_LINHAS = {
    ScraperCamaraDeputadosFrentes: 1,
    ScraperCamaraDeputadosMandatosExternos: 221328,
    ScraperCamaraDeputadosOcupacoes: 1,
    ScraperCamaraDeputadosProfissoes: 1,
}


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize("classe", list(SEM_LINHAS), ids=lambda classe: classe.__name__)
def test_no_results(classe):
    pasta, sufixo, *_ = TABELAS[classe]
    _registrar(pasta, sufixo, SEM_LINHAS[classe], "no_results")

    df = classe(debug=False).raspar(id_deputado=SEM_LINHAS[classe])

    assert df.empty
    assert list(df.columns) == classe.schema_saida.colunas()


class TestDetalhes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_objeto_aninhado_vira_colunas_e_lista_fica_na_celula(self):
        _registrar("camara_deputados_detalhes", "", 204379, "deputado_02")

        linha = ScraperCamaraDeputadosDetalhes(debug=False).raspar(id_deputado=204379).iloc[0]

        assert linha["id"] == linha["id_deputado"] == 204379
        assert linha["ultimo_status_gabinete_sala"] and linha["ultimo_status_id_legislatura"] == 57
        assert linha["rede_social"][0] == "https://twitter.com/acaciofavacho"
        assert linha["cpf"] == CPF_FICTICIO

    @responses.activate
    def test_deputado_inexistente_levanta_com_a_explicacao_da_api(self):
        registrar_404_api(f"{API}/1")
        with pytest.raises(APIError, match="HTTP 404.*não existe no sistema"):
            ScraperCamaraDeputadosDetalhes(debug=False).raspar(id_deputado=1)


def _orgaos(deputado: int, amostra: str, total: int, pagina: int = 1, **datas: str) -> None:
    registrar_pagina_api(
        f"{API}/{deputado}/orgaos", "camara_deputados", f"camara_deputados_orgaos/{amostra}", total, pagina, **datas
    )


class TestOrgaos:
    """Sem data, a API lista só os órgãos de hoje: o raspador exige ``data_inicio``.

    Só com ``dataInicio``, a API filtra pelo início da participação e corta a que começou antes:
    sem ``data_fim``, o raspador manda a de hoje (``Rota.ate_hoje``).
    """

    @pytest.fixture(autouse=True)
    def _hoje(self, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2026-12-23")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, mocker):
        dormir = mocker.patch("time.sleep")
        _orgaos(74041, "page_01", 125, 1, dataInicio="2000-01-01", dataFim="2026-12-23")
        _orgaos(74041, "page_02", 125, 2, dataInicio="2000-01-01", dataFim="2026-12-23")

        df = ScraperCamaraDeputadosOrgaos(debug=False).raspar(id_deputado=74041, data_inicio="2000-01-01")

        assert list(df.columns) == ScraperCamaraDeputadosOrgaos.schema_saida.colunas()
        assert len(df) == 125
        assert (df["id_deputado"] == 74041).all()
        assert "CCJC" in df["sigla_orgao"].tolist()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_as_duas_datas(self):
        _orgaos(74041, "single_page", 14, dataInicio="2023-02-01", dataFim="2026-12-23")

        df = ScraperCamaraDeputadosOrgaos(debug=False).raspar(
            id_deputado=74041, data_inicio="2023-02-01", data_fim="2026-12-23"
        )

        assert len(df) == 14

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _orgaos(1, "no_results", 0, dataInicio="2000-01-01", dataFim="2026-12-23")

        df = ScraperCamaraDeputadosOrgaos(debug=False).raspar(id_deputado=1, data_inicio="2000-01-01")

        assert df.empty
        assert list(df.columns) == ScraperCamaraDeputadosOrgaos.schema_saida.colunas()

    @responses.activate
    @pytest.mark.parametrize("parametros", [{"id_deputado": 74041}, {"id_deputado": 74041, "data_fim": "2024-01-01"}])
    def test_sem_data_inicio_recusa(self, parametros):
        with pytest.raises(ValidationError, match="precisa de 'data_inicio' com id"):
            ScraperCamaraDeputadosOrgaos(debug=False).raspar(**parametros)

    @responses.activate
    def test_data_inicio_futura_sem_data_fim_recusa(self):
        """Sem ``data_fim``, a busca vai até hoje: o período que começa depois dele é vazio."""
        with pytest.raises(ValidationError, match="não pode ser posterior a hoje"):
            ScraperCamaraDeputadosOrgaos(debug=False).raspar(id_deputado=74041, data_inicio="2027-03-01")
