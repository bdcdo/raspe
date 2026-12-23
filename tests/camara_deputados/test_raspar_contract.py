"""Contratos offline de ``raspe.camara_deputados()`` (``/deputados``).

Samples reais, de ``tests/fixtures/capture/camara_deputados.py``.
"""

import pytest
import responses
from responses import matchers

from raspe.exceptions import ValidationError
from raspe.schemas import OutputCamaraDeputados
from raspe.scrapers.camara_deputados import ScraperCamaraListaDeputados
from tests._helpers import load_sample_bytes

URL = "https://dadosabertos.camara.leg.br/api/v2/deputados"
COLUNAS = OutputCamaraDeputados.colunas()


def _registrar(amostra: str, total: int, pagina: int = 1, **params: str) -> None:
    """Registra a resposta com a query exata: os filtros, ``itens`` e ``pagina``."""
    responses.add(
        responses.GET, URL,
        body=load_sample_bytes("camara_deputados", f"camara_deputados/{amostra}.json"),
        headers={"X-Total-Count": str(total)},
        content_type="application/json",
        match=[matchers.query_param_matcher({**params, "itens": "100", "pagina": str(pagina)})],
    )


@pytest.fixture
def scraper():
    return ScraperCamaraListaDeputados(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper, mocker):
        """57ª legislatura em SP: 115 linhas em duas páginas, com uma pausa de 0,5 s entre elas."""
        dormir = mocker.patch("time.sleep")
        _registrar("page_01", 115, 1, idLegislatura="57", siglaUf="SP")
        _registrar("page_02", 115, 2, idLegislatura="57", siglaUf="SP")

        df = scraper.raspar(id_legislatura=57, sigla_uf="SP")

        assert list(df.columns) == COLUNAS
        assert len(df) == 115
        assert (df["sigla_uf"] == "SP").all() and (df["id_legislatura"] == 57).all()
        assert str(df["id"].dtype) == "Int64"
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar("single_page", 22, idLegislatura="57", siglaUf="PB")

        df = scraper.raspar(id_legislatura=57, sigla_uf="PB")

        assert list(df.columns) == COLUNAS
        assert len(df) == 22
        assert "Luiz Couto" in df["nome"].tolist()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("no_results", 0, idLegislatura="57", siglaUf="PB", siglaPartido="PSOL")

        df = scraper.raspar(id_legislatura=57, sigla_uf="PB", sigla_partido="PSOL")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_filtro_lista_os_em_exercicio(self, scraper):
        """Sem legislatura nem datas, a API lista só os deputados em exercício: a query vai sem filtro."""
        _registrar("single_page", 22)

        assert len(scraper.raspar()) == 22

    @responses.activate(assert_all_requests_are_fired=True)
    def test_periodo_e_demais_filtros_vao_na_query(self, scraper):
        _registrar(
            "single_page", 22, dataInicio="2024-01-01", dataFim="2024-12-31", siglaSexo="F", nome="Couto",
            siglaPartido="PT",
        )

        df = scraper.raspar(
            data_inicio="01/01/2024", data_fim="2024-12-31", sigla_sexo="F", nome="Couto", sigla_partido="PT"
        )

        assert len(df) == 22

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_legislaturas_faz_uma_consulta_por_item(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("single_page", 22, idLegislatura="56", siglaUf="PB")
        _registrar("single_page", 22, idLegislatura="57", siglaUf="PB")

        assert len(scraper.raspar(id_legislatura=[56, 57], sigla_uf="PB")) == 44


class TestRecusas:
    @responses.activate
    @pytest.mark.parametrize(
        ("parametros", "mensagem"),
        [
            ({"sigla_sexo": "X"}, "sigla_sexo"),
            ({"id_deputado": 74041}, "parâmetro desconhecido"),
            ({"data_inicio": "2024-12-31", "data_fim": "2024-01-01"}, "data_inicio"),
        ],
    )
    def test_recusa_antes_de_pedir(self, scraper, parametros, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**parametros)
