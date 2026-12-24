"""Contratos offline das tabelas de vetos presidenciais (vetos, dispositivos e votações).

Samples reais, de ``tests/fixtures/capture/senado_vetos.py``. Só o ano da série sem vetos
tem resposta vazia; o ano fora da série, o veto e o dispositivo inexistentes respondem 404.
"""

import pytest
import responses

from raspe.exceptions import APIError
from raspe.schemas import OutputSenadoVetos, OutputSenadoVetosDispositivos, OutputSenadoVetosVotacoes
from raspe.scrapers.senado_vetos import ScraperSenadoVetos, ScraperSenadoVetosDispositivos, ScraperSenadoVetosVotacoes
from tests._helpers import registrar_404_api, registrar_api

API = "https://legis.senado.leg.br/dadosabertos"


def _registrar(caminho: str, tabela: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", "senado_vetos", f"{tabela}/{amostra}")


class TestVetos:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoVetos(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_por_ano(self, scraper):
        _registrar("materia/vetos/2024", "senado_vetos", "typical")

        df = scraper.raspar(ano=2024)

        assert list(df.columns) == OutputSenadoVetos.colunas()
        assert df["codigo"].tolist()[:3] == [17011, 17010, 17009] and (df["ano"] == 2024).all()
        assert df["situacao"].isna().all()
        # O projeto vetado, a norma gerada e a mensagem viram colunas com prefixo.
        colunas = ["materia_sigla", "materia_numero", "materia_vetada_sigla", "materia_vetada_numero"]
        assert df.loc[0, colunas].tolist() == ["VET", 50, "PL", 3149]
        assert df.loc[0, "materia_vetada_norma_gerada_numero_norma"] == 15082

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_veto_unico(self, scraper):
        """O ano com um veto só manda o veto como objeto."""
        _registrar("materia/vetos/1994", "senado_vetos", "single_page")

        df = scraper.raspar(ano=1994)

        assert list(df.columns) == OutputSenadoVetos.colunas()
        assert df["codigo"].tolist() == [3153]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_numero_da_mensagem_sem_ponto_de_milhar(self, scraper):
        """Os vetos de 2000 misturam ``"2.114"`` e ``"2088"`` no número da mensagem."""
        _registrar("materia/vetos/2000", "senado_vetos", "milhar")

        df = scraper.raspar(ano=2000)

        assert df["mensagem_numero"].tolist() == [2114, 2113, 2112, 2099, 2088, 2007]
        assert str(df["mensagem_numero"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_ano_sem_vetos(self, scraper):
        """O ano da série sem vetos (1996) responde 200 com ``Vetos`` nulo."""
        _registrar("materia/vetos/1996", "senado_vetos", "no_results")

        df = scraper.raspar(ano=1996)

        assert df.empty and list(df.columns) == OutputSenadoVetos.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_situacoes(self, scraper, mocker):
        mocker.patch("time.sleep")
        for situacao in ("encerrados", "aposrcn", "antesrcn"):
            _registrar(f"materia/vetos/{situacao}", "senado_vetos", situacao)

        df = scraper.raspar(situacao=["encerrados", "aposrcn", "antesrcn"])

        assert list(df.columns) == OutputSenadoVetos.colunas()
        assert df["situacao"].value_counts().to_dict() == {"encerrados": 6, "aposrcn": 6, "antesrcn": 6}
        assert df["ano"].isna().all() and df["codigo"].is_unique

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ano_fora_da_serie_levanta_erro(self, scraper):
        registrar_404_api(f"{API}/materia/vetos/1990")

        with pytest.raises(APIError):
            scraper.raspar(ano=1990)


class TestDispositivos:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoVetosDispositivos(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_veto_parcial(self, scraper):
        _registrar("plenario/resultado/veto/17011", "senado_vetos_dispositivos", "typical")

        df = scraper.raspar(id_veto=17011)

        assert list(df.columns) == OutputSenadoVetosDispositivos.colunas()
        assert df["codigo"].tolist() == [45256, 45257, 45258] and (df["id_veto"] == 17011).all()
        assert df["identificador"].tolist()[0] == "50.24.001" and (df["situacao"] == "Não Apreciado").all()
        assert df["razao_veto"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_veto_total_sem_codigo(self, scraper):
        _registrar("plenario/resultado/veto/12987", "senado_vetos_dispositivos", "veto_total")

        df = scraper.raspar(id_veto=12987)

        assert list(df.columns) == OutputSenadoVetosDispositivos.colunas()
        assert len(df) == 1 and df["codigo"].isna().all()
        assert df.loc[0, ["descricao", "situacao", "possui_votos", "data_sessao"]].tolist() == [
            "Veto total", "Rejeitado", "Sim", "2020-08-12"
        ]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_pela_materia_vem_o_mesmo_veto(self, scraper):
        _registrar("plenario/resultado/veto/materia/166968", "senado_vetos_dispositivos", "materia")

        df = scraper.raspar(codigo_materia=166968)

        assert df["codigo"].tolist() == [45256, 45257, 45258]
        assert (df["codigo_materia"] == 166968).all() and df["id_veto"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_veto_inexistente_levanta_erro(self, scraper):
        registrar_404_api(f"{API}/plenario/resultado/veto/1")

        with pytest.raises(APIError):
            scraper.raspar(id_veto=1)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_materia_inexistente_levanta_erro(self, scraper):
        registrar_404_api(f"{API}/plenario/resultado/veto/materia/1")

        with pytest.raises(APIError):
            scraper.raspar(codigo_materia=1)


class TestVotacoes:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoVetosVotacoes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_votos_da_camara(self, scraper):
        _registrar("plenario/resultado/veto/dispositivo/32549", "senado_vetos_votacoes", "typical")

        df = scraper.raspar(id_dispositivo=32549)

        assert list(df.columns) == OutputSenadoVetosVotacoes.colunas()
        assert df.loc[0, ["id_dispositivo", "tipo_votacao", "sessao"]].tolist() == [
            32549, "Painel", "SESSÃO CONJUNTA Nº 014"
        ]
        assert len(df.loc[0, "camara"]) == 442 and df.loc[0, "senado"] == []
        assert set(df.loc[0, "camara"][0]) == {"NomeParlamentar", "PartidoParlamentar", "UfParlamentar", "TipoVoto"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_cedula_so_com_o_senado(self, scraper):
        _registrar("plenario/resultado/veto/dispositivo/32486", "senado_vetos_votacoes", "cedula")

        df = scraper.raspar(id_dispositivo=32486)

        assert list(df.columns) == OutputSenadoVetosVotacoes.colunas()
        assert df.loc[0, "tipo_votacao"] == "Cédula" and df.loc[0, "camara"] == [] and len(df.loc[0, "senado"]) == 71

    @responses.activate(assert_all_requests_are_fired=True)
    def test_dispositivo_ainda_nao_votado(self, scraper):
        _registrar("plenario/resultado/veto/dispositivo/45256", "senado_vetos_votacoes", "sem_votos")

        df = scraper.raspar(id_dispositivo=45256)

        assert list(df.columns) == OutputSenadoVetosVotacoes.colunas()
        assert df.loc[0, "camara"] == [] and df.loc[0, "senado"] == [] and df["tipo_votacao"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_dispositivo_inexistente_levanta_erro(self, scraper):
        registrar_404_api(f"{API}/plenario/resultado/veto/dispositivo/1")

        with pytest.raises(APIError):
            scraper.raspar(id_dispositivo=1)
