"""Contratos offline dos gastos, benefícios e gabinetes dos senadores (API administrativa do Senado).

Samples reais, de ``tests/fixtures/capture/senado_adm.py``. O ano sem despesas da CEAPS
responde 404 sem corpo e o senador fora de exercício, 404 com a explicação nos recursos
utilizados e sem corpo nos gabinetes: os três são simulados aqui. O auxílio-moradia e os
escritórios vêm inteiros, sem filtro.
"""

import json

import pandas as pd
import pytest
import responses

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import APIError, ValidationError
from raspe.schemas import (
    OutputSenadoAuxilioMoradia,
    OutputSenadoCeaps,
    OutputSenadoEscritoriosApoio,
    OutputSenadoGabinetes,
    OutputSenadoQuantitativosSenadores,
    OutputSenadoRecursosUtilizados,
)
from raspe.scrapers.senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoGabinetes,
    ScraperSenadoQuantitativosSenadores,
    ScraperSenadoRecursosUtilizados,
)
from tests._helpers import load_sample, registrar_api, registrar_csv_api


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


class TestGabinetes:
    LINKS = [coluna for coluna in OutputSenadoGabinetes.colunas() if coluna.startswith("link_")]

    @pytest.fixture
    def scraper(self):
        return ScraperSenadoGabinetes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_completa(self, scraper):
        """Sem id, vêm todos; a coluna do id pedido e os links, que o JSON não traz, saem nulos."""
        _registrar("senadores", "senado_gabinetes", "typical")

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoGabinetes.colunas()
        assert len(df) == 5 and df["codigo_parlamentar"].is_unique
        assert df.loc[0, ["codigo_parlamentar", "nome_parlamentar", "uf", "email", "mandato"]].tolist() == [
            5672, "ALAN RICK", "AC", "sen.alanrick@senado.leg.br", "2023 / 2031"
        ]
        assert df[["id_senador", *self.LINKS]].isna().all().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_hal_traz_a_mesma_lista_com_os_links(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("senadores", "senado_gabinetes", "typical")
        registrar_api(f"{API_SENADO_ADM}/v2/senadores", "senado_adm", "senado_gabinetes/hal")
        lista = scraper.raspar()

        df = scraper.raspar(formato="hal")

        assert list(df.columns) == OutputSenadoGabinetes.colunas()
        campos = [coluna for coluna in df.columns if coluna not in self.LINKS]
        pd.testing.assert_frame_equal(df[campos], lista[campos])
        assert len(self.LINKS) == 8 and df[self.LINKS].notna().all().all()
        assert df.loc[0, "link_self"] == f"{API_SENADO_ADM}/v1/senadores/5672"
        assert df.loc[0, "link_perfil_legis"] == "https://legis.senado.leg.br/dadosabertos/senador/5672"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_um_senador(self, scraper):
        _registrar("senadores/5012", "senado_gabinetes", "single_page")

        df = scraper.raspar(id_senador=5012)

        assert list(df.columns) == OutputSenadoGabinetes.colunas()
        assert df[["id_senador", "codigo_parlamentar", "nome_parlamentar"]].values.tolist() == [
            [5012, 5012, "RANDOLFE RODRIGUES"]
        ]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_senador_fora_de_exercicio(self, scraper):
        """O código de quem não está em exercício responde 404 sem corpo, como o inexistente."""
        responses.add(responses.GET, f"{API_SENADO_ADM}/v1/senadores/4981", status=404, body=b"")

        df = scraper.raspar(id_senador=4981)

        assert df.empty and list(df.columns) == OutputSenadoGabinetes.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_hal_sem_a_lista_levanta_erro(self, scraper):
        """A resposta HAL sem ``_embedded`` não passa por lista vazia: sempre há senadores em exercício."""
        responses.add(responses.GET, f"{API_SENADO_ADM}/v2/senadores", json={"_links": {"self": {"href": "x"}}})

        with pytest.raises(APIError, match="_embedded > senadorDtoList"):
            scraper.raspar(formato="hal")

    @staticmethod
    def _hal_com(alterar) -> dict:
        """O sample HAL com os links do primeiro senador alterados, e sem os links da raiz, que são opcionais."""
        corpo = json.loads(load_sample("senado_adm", "senado_gabinetes/hal.json"))
        del corpo["_links"]
        alterar(corpo["_embedded"]["senadorDtoList"][0])
        return corpo

    @pytest.mark.parametrize(
        "alterar",
        [
            lambda senador: senador.pop("_links"),
            lambda senador: senador.update(_links=None),
            lambda senador: senador["_links"].pop("perfil-legis"),
            lambda senador: senador["_links"].update({"perfil-legis": [{"href": "x"}]}),
            lambda senador: senador["_links"].update({"perfil-legis": {"url": "x"}}),
        ],
        ids=["sem_links", "links_nulo", "link_ausente", "link_em_lista", "link_sem_href"],
    )
    @responses.activate(assert_all_requests_are_fired=True)
    def test_hal_sem_um_link_declarado_levanta_erro(self, scraper, alterar):
        responses.add(responses.GET, f"{API_SENADO_ADM}/v2/senadores", json=self._hal_com(alterar))

        with pytest.raises(APIError, match="não traz em '_links'"):
            scraper.raspar(formato="hal")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_hal_ignora_link_que_o_schema_nao_declara(self, scraper):
        corpo = self._hal_com(lambda senador: senador["_links"].update(curies=[{"href": "x"}], novo={"href": "x"}))
        responses.add(responses.GET, f"{API_SENADO_ADM}/v2/senadores", json=corpo)

        df = scraper.raspar(formato="hal")

        assert list(df.columns) == OutputSenadoGabinetes.colunas() and len(df) == 5

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_ids_deixa_de_fora_quem_nao_esta_em_exercicio(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("senadores/5012", "senado_gabinetes", "single_page")
        responses.add(responses.GET, f"{API_SENADO_ADM}/v1/senadores/4981", status=404, body=b"")

        df = scraper.raspar(id_senador=[4981, 5012])

        assert df["id_senador"].tolist() == [5012]

    @pytest.mark.parametrize(
        ("params", "mensagem"),
        [({"id_senador": 5012, "formato": "hal"}, "não tem o formato 'hal'"), ({"formato": "csv"}, "formato")],
    )
    def test_formato_que_a_rota_nao_tem_levanta_erro(self, scraper, params, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**params)


class TestQuantitativosSenadores:
    ROTA = f"{API_SENADO_ADM}/v1/senadores/quantitativos/senadores"

    @pytest.fixture
    def scraper(self):
        return ScraperSenadoQuantitativosSenadores(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        _registrar("senadores/quantitativos/senadores", "senado_quantitativos_senadores", "typical")

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoQuantitativosSenadores.colunas()
        assert len(df) == 13 and df["data"].is_unique
        assert (df["data"].min(), df["data"].max()) == ("2017-12-01", "2021-12-01")
        assert (df["ocupados_ativo"] + df["vagos_ativo"] == df["total_ativo"]).all()
        assert (df["aposentados"] + df["instituidores_pensao"] == df["total_inativo"]).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv_igual_ao_json(self, scraper, mocker):
        """O CSV traz as mesmas linhas e campos, com as colunas em outra ordem."""
        mocker.patch("time.sleep")
        _registrar("senadores/quantitativos/senadores", "senado_quantitativos_senadores", "typical")
        registrar_csv_api(f"{self.ROTA}/csv", "senado_adm", "senado_quantitativos_senadores/typical")

        pd.testing.assert_frame_equal(scraper.raspar(formato="csv"), scraper.raspar())

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        responses.add(responses.GET, self.ROTA, json=[])

        df = scraper.raspar()

        assert df.empty and list(df.columns) == OutputSenadoQuantitativosSenadores.colunas()
