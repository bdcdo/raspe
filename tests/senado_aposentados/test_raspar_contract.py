"""Contratos offline dos ex-senadores aposentados e dos pensionistas (API administrativa do Senado).

Samples reais, de ``tests/fixtures/capture/senado_aposentados.py``, com o nome dos pensionistas
trocado. As listas vêm inteiras, numa resposta só: a vazia é simulada aqui.
"""

import pytest
import responses

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import ValidationError
from raspe.schemas import (
    OutputSenadoSenadoresAposentados,
    OutputSenadoSenadoresAposentadosRegime,
    OutputSenadoSenadoresPensionistas,
)
from raspe.scrapers.senado_aposentados import (
    ScraperSenadoSenadoresAposentados,
    ScraperSenadoSenadoresAposentadosRegime,
    ScraperSenadoSenadoresPensionistas,
)
from tests._helpers import registrar_api, registrar_csv_api

API = f"{API_SENADO_ADM}/v1/senadores"
PASTA = "senado_aposentados"


class TestAposentados:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSenadoresAposentados(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        registrar_api(f"{API}/aposentados", PASTA, "senado_senadores_aposentados/typical")

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoSenadoresAposentados.colunas()
        assert len(df) == 5 and df["sequencial"].is_unique
        # A API manda a remuneração em texto ("30.416,22").
        assert df["remuneracao"].dtype == "float64"
        assert df.loc[0].tolist() == [
            2411601, "NABOR TELES DA ROCHA JÚNIOR", "EX-SENADOR IPC", "1983-02-01", 30416.22
        ]
        assert set(df["tipo"]) == {"EX-SENADOR IPC", "EX-SENADOR PSSC"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_igual_ao_json(self, scraper, mocker):
        """O CSV traz as mesmas linhas, com a remuneração também em número."""
        mocker.patch("time.sleep")
        registrar_api(f"{API}/aposentados", PASTA, "senado_senadores_aposentados/typical")
        registrar_csv_api(f"{API}/aposentados/csv", PASTA, "senado_senadores_aposentados/typical")

        do_csv = scraper.raspar(formato="csv")

        assert list(do_csv.columns) == OutputSenadoSenadoresAposentados.colunas()
        assert do_csv.equals(scraper.raspar())


class TestAposentadosRegime:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSenadoresAposentadosRegime(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_regimes(self, scraper, mocker):
        """Cada regime tem a sua rota, e as linhas dizem de qual vieram."""
        mocker.patch("time.sleep")
        for regime in ("ipc", "pssc"):
            registrar_api(f"{API}/aposentados-{regime}", PASTA, f"senado_senadores_aposentados_regime/{regime}")

        df = scraper.raspar(regime=["ipc", "pssc"])

        assert list(df.columns) == OutputSenadoSenadoresAposentadosRegime.colunas()
        assert df["regime"].tolist() == ["ipc"] * 4 + ["pssc"] * 4
        assert (df["tipo"] == "EX-SENADOR " + df["regime"].str.upper()).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_um_regime(self, scraper):
        registrar_api(f"{API}/aposentados-ipc", PASTA, "senado_senadores_aposentados_regime/ipc")

        df = scraper.raspar(regime="ipc")

        assert list(df.columns) == OutputSenadoSenadoresAposentadosRegime.colunas()
        assert df.loc[0].tolist() == ["ipc", "ADEMIR GALVÃO ANDRADE", "EX-SENADOR IPC", "01/02/2003"]

    @pytest.mark.parametrize("parametros", [{}, {"regime": "inss"}, {"regime": "ipc", "formato": "csv"}])
    def test_sem_regime_ou_fora_das_rotas_levanta_erro(self, scraper, parametros):
        with pytest.raises(ValidationError, match="regime|formato"):
            scraper.raspar(**parametros)


@responses.activate(assert_all_requests_are_fired=True)
def test_pensionistas_typical():
    registrar_api(f"{API}/pensionistas-ipc", PASTA, "senado_senadores_pensionistas/typical")

    df = ScraperSenadoSenadoresPensionistas(debug=False).raspar()

    assert list(df.columns) == OutputSenadoSenadoresPensionistas.colunas()
    assert len(df) == 5 and set(df["tipo"]) == {"PENSIONISTA-SENADOR"}
    assert df.loc[0, "data_inicio"] == "25/12/2010"
    # A pensão sem data para acabar sai com o texto da API; só uma tem data de fim.
    assert (df["data_fim"] == "---").sum() == 4
    assert df["data_fim"].str.fullmatch(r"\d{2}/\d{2}/\d{4}").sum() == 1


@pytest.mark.parametrize(
    ("scraper_cls", "parametros", "caminho", "corpo", "saida"),
    [
        (ScraperSenadoSenadoresAposentados, {}, "aposentados", [], OutputSenadoSenadoresAposentados),
        (ScraperSenadoSenadoresAposentadosRegime, {"regime": "pssc"}, "aposentados-pssc",
         {"statusCode": 200, "data": []}, OutputSenadoSenadoresAposentadosRegime),
        (ScraperSenadoSenadoresPensionistas, {}, "pensionistas-ipc", {"statusCode": 200, "data": []},
         OutputSenadoSenadoresPensionistas),
    ],
)
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results(scraper_cls, parametros, caminho, corpo, saida):
    """A lista vazia sai sem linhas, com as colunas do schema."""
    responses.add(responses.GET, f"{API}/{caminho}", json=corpo)

    df = scraper_cls(debug=False).raspar(**parametros)

    assert df.empty and list(df.columns) == saida.colunas()
