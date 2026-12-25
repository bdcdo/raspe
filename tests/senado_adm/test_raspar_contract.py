"""Contratos offline dos gastos e benefícios dos senadores (API administrativa do Senado).

Samples reais, de ``tests/fixtures/capture/senado_adm.py``. O ano sem despesas da CEAPS
responde 404 sem corpo e o senador fora de exercício, 404 com a explicação: os dois são
simulados aqui. O auxílio-moradia e os escritórios vêm inteiros, sem filtro.
"""

import pytest
import responses

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import APIError, ValidationError
from raspe.schemas import (
    OutputSenadoAuxilioMoradia,
    OutputSenadoCeaps,
    OutputSenadoEscritoriosApoio,
    OutputSenadoRecursosUtilizados,
)
from raspe.scrapers.senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoRecursosUtilizados,
)
from tests._helpers import registrar_api, registrar_csv_api


def _registrar(caminho: str, tabela: str, amostra: str, **params: str) -> None:
    registrar_api(f"{API_SENADO_ADM}/v1/{caminho}", "senado_adm", f"{tabela}/{amostra}", **params)


class TestCeaps:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoCeaps(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        _registrar("senadores/despesas_ceaps/2025", "senado_ceaps", "typical")

        df = scraper.raspar(ano=2025)

        assert list(df.columns) == OutputSenadoCeaps.colunas()
        assert (df["ano"] == 2025).all() and df["id"].is_unique and len(df) == 5
        assert df.loc[0, ["nome_senador", "cpf_cnpj", "valor_reembolsado"]].tolist() == [
            "GIORDANO", "05.120.923/0001-09", 102.0
        ]
        assert str(df["valor_reembolsado"].dtype) == "float64"
        assert df["detalhamento"].notna().sum() == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_ano_antigo_sem_fornecedor(self, scraper):
        """Em 2008, a despesa só traz o tipo e o valor."""
        _registrar("senadores/despesas_ceaps/2008", "senado_ceaps", "antigo")

        df = scraper.raspar(ano=2008)

        assert list(df.columns) == OutputSenadoCeaps.colunas()
        assert df[["cpf_cnpj", "fornecedor", "tipo_documento", "data"]].isna().all().all()
        assert df.loc[0, "valor_reembolsado"] == 686.66

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_ano_sem_despesas(self, scraper):
        """O ano sem despesas responde 404 sem corpo."""
        responses.add(responses.GET, f"{API_SENADO_ADM}/v1/senadores/despesas_ceaps/2007", status=404, body=b"")

        df = scraper.raspar(ano=2007)

        assert df.empty and list(df.columns) == OutputSenadoCeaps.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv_tem_as_colunas_e_os_tipos_do_json(self, scraper):
        """O CSV traz os mesmos campos, com o valor em vírgula decimal e o vazio no lugar do nulo."""
        registrar_csv_api(f"{API_SENADO_ADM}/v1/senadores/despesas_ceaps/2025/csv", "senado_adm",
                          "senado_ceaps/typical")

        df = scraper.raspar(ano=2025, formato="csv")

        assert list(df.columns) == OutputSenadoCeaps.colunas()
        assert (df["ano"] == 2025).all() and df["id"].is_unique and len(df) == 5
        assert str(df["valor_reembolsado"].dtype) == "float64" and str(df["mes"].dtype) == "Int64"
        assert df["cpf_cnpj"].str.fullmatch(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}").all()
        assert df["detalhamento"].notna().sum() == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_csv_ano_sem_despesas(self, scraper):
        """No CSV, o ano sem despesas também responde 404 sem corpo."""
        responses.add(responses.GET, f"{API_SENADO_ADM}/v1/senadores/despesas_ceaps/2007/csv", status=404, body=b"")

        df = scraper.raspar(ano=2007, formato="csv")

        assert df.empty and list(df.columns) == OutputSenadoCeaps.colunas()

    def test_sem_ano_levanta_erro(self, scraper):
        with pytest.raises(ValidationError, match="ano"):
            scraper.raspar()


class TestRecursosUtilizados:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoRecursosUtilizados(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_com_ano(self, scraper):
        _registrar("senadores/5012/recursos-utilizados", "senado_recursos_utilizados", "typical", ano="2024")

        df = scraper.raspar(id_senador=5012, ano=2024)

        assert list(df.columns) == OutputSenadoRecursosUtilizados.colunas()
        assert df[["id_senador", "ano", "parlamentar_nome"]].values.tolist() == [[5012, 2024, "Randolfe Rodrigues"]]
        cotas = df.loc[0, "cotas_despesas"]
        assert round(sum(item["valor"] for item in cotas), 2) == df.loc[0, "cotas_total_valor"]
        assert {item["beneficio"] for item in df.loc[0, "beneficios"]} == {"Auxílio-Moradia", "Imóvel Funcional"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_ano_corrente(self, scraper):
        """Sem ``ano``, a API manda o ano corrente."""
        _registrar("senadores/5012/recursos-utilizados", "senado_recursos_utilizados", "ano_corrente")

        df = scraper.raspar(id_senador=5012)

        assert list(df.columns) == OutputSenadoRecursosUtilizados.colunas()
        assert df["ano"].tolist() == [2026]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_senador_fora_de_exercicio_levanta_erro(self, scraper):
        responses.add(
            responses.GET, f"{API_SENADO_ADM}/v1/senadores/4981/recursos-utilizados", status=404,
            body='{"statusCode":404,"msg":"Senador não encontrado para o código: 4981","data":[]}'.encode(),
            content_type="application/json",
        )

        with pytest.raises(APIError, match=r"HTTP 404.*Senador não encontrado"):
            scraper.raspar(id_senador=4981)


@responses.activate(assert_all_requests_are_fired=True)
def test_auxilio_moradia_typical():
    _registrar("senadores/auxilio-moradia-imoveis-funcionais", "senado_auxilio_moradia", "typical")

    df = ScraperSenadoAuxilioMoradia(debug=False).raspar()

    assert list(df.columns) == OutputSenadoAuxilioMoradia.colunas()
    assert df.loc[0].tolist() == ["ALAN RICK", "AC", "REPUBLICANOS", "N", "S"]
    assert (df["auxilio_moradia"] == "S").sum() == 1


@responses.activate(assert_all_requests_are_fired=True)
def test_escritorios_apoio_typical():
    _registrar("senadores/escritorios-apoio", "senado_escritorios_apoio", "typical")

    df = ScraperSenadoEscritoriosApoio(debug=False).raspar()

    assert list(df.columns) == OutputSenadoEscritoriosApoio.colunas()
    # O senador e o escritório vêm em objetos, que viram colunas com prefixo.
    assert df.loc[0, ["parlamentar_nome", "parlamentar_estado"]].tolist() == ["ALAN RICK", "AC"]
    assert df["setor_telefone"].notna().any() and df["setor_nome"].str.startswith("Escritório de Apoio").all()


@pytest.mark.parametrize(
    ("scraper_cls", "caminho", "saida"),
    [
        (ScraperSenadoAuxilioMoradia, "auxilio-moradia-imoveis-funcionais", OutputSenadoAuxilioMoradia),
        (ScraperSenadoEscritoriosApoio, "escritorios-apoio", OutputSenadoEscritoriosApoio),
    ],
)
@responses.activate(assert_all_requests_are_fired=True)
def test_lista_sem_filtro_vazia(scraper_cls, caminho, saida):
    """A lista sem nenhum senador sai vazia, com as colunas do schema."""
    responses.add(responses.GET, f"{API_SENADO_ADM}/v1/senadores/{caminho}", json={"statusCode": 200, "data": []})

    df = scraper_cls(debug=False).raspar()

    assert df.empty and list(df.columns) == saida.colunas()
