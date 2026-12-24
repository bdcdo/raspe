"""Contratos offline das normas federais e do catálogo de termos (pesquisa, detalhe e termos).

Samples reais, de ``tests/fixtures/capture/senado_normas.py``. As três respondem 200 sem
registro quando não há o que devolver: a tabela sai vazia, sem erro.
"""

import pandas as pd
import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoNormas, OutputSenadoNormasDetalhes, OutputSenadoTermos
from raspe.scrapers.senado_normas import ScraperSenadoNormas, ScraperSenadoNormasDetalhes, ScraperSenadoTermos
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos"


def _registrar(caminho: str, tabela: str, amostra: str, **query) -> None:
    registrar_api(f"{API}/{caminho}", "senado_normas", f"{tabela}/{amostra}", **{k: str(v) for k, v in query.items()})


class TestNormas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoNormas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_leis_do_ano(self, scraper):
        _registrar("legislacao/lista", "senado_normas", "typical", tipo="LEI", ano=2024)

        df = scraper.raspar(tipo="LEI", ano=2024)

        assert list(df.columns) == OutputSenadoNormas.colunas()
        assert df["numero"].tolist() == [15081, 15082, 15080] and (df["tipo"] == "LEI-n").all()
        assert df.loc[0, ["id", "dataassinatura", "anoassinatura"]].tolist() == [40035193, "30/12/2024", 2024]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_numero(self, scraper):
        _registrar("legislacao/lista", "senado_normas", "single_page", tipo="LEI", numero=14133)

        df = scraper.raspar(tipo="LEI", numero=14133)

        assert list(df.columns) == OutputSenadoNormas.colunas()
        assert df["norma"].tolist() == ["LEI-14133-2021-04-01"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_dia_vai_em_aaaammdd(self, scraper):
        _registrar("legislacao/lista", "senado_normas", "data", data="20241230")

        df = scraper.raspar(data="30/12/2024")

        assert (df["dataassinatura"] == "30/12/2024").all() and len(df) == 3

    def test_dia_impossivel_e_recusado(self, scraper):
        with pytest.raises(ValidationError):
            scraper.raspar(data="2024-02-30")

    @pytest.mark.parametrize("parametros", [{}, {"tipo": "LEI"}, {"tipo": "LEI", "numero": 0}])
    def test_sem_numero_ano_nem_dia_e_recusada(self, scraper, parametros):
        """Sem número, ano nem dia, a API cortaria o resultado no ano corrente sem avisar."""
        with pytest.raises(ValidationError):
            scraper.raspar(**parametros)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_norma_sem_numero_e_repetida_sai_uma_vez(self, scraper):
        """Os atos internacionais vêm sem número, com sequencial, e a API repete cada um."""
        _registrar("legislacao/lista", "senado_normas", "sem_numero", tipo="AILEI", ano=2024)

        df = scraper.raspar(tipo="AILEI", ano=2024)

        assert df["id"].tolist() == [40387802, 42763481]
        assert df["numero"].isna().all() and df["sequencia"].tolist() == [0, 1]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("legislacao/lista", "senado_normas", "no_results", ano=1800)

        df = scraper.raspar(ano=1800)

        assert df.empty and list(df.columns) == OutputSenadoNormas.colunas()


class TestDetalhes:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoNormasDetalhes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_por_codigo(self, scraper):
        """O decreto sem vides, dispositivos nem catalogação dá listas vazias."""
        _registrar("legislacao/35577651", "senado_normas_detalhes", "typical")

        df = scraper.raspar(codigo=35577651)

        assert list(df.columns) == OutputSenadoNormasDetalhes.colunas()
        linha = df.iloc[0]
        assert linha[["codigo", "id", "tipo", "numero"]].tolist() == [35577651, 35577651, "DEC-n", 11000]
        assert linha["vides"] == [] and linha["disps"] == [] and linha["catalogo"] == []
        assert len(linha["edivs"]) == 2 and linha["classes"] == [
            "Economia e Desenvolvimento / Tributos / Desoneração Fiscal"
        ]
        assert df["urn"].isna().all() and df["identificacao"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_identificacao_no_caminho(self, scraper):
        _registrar("legislacao/LEI/14133/2021", "senado_normas_detalhes", "identificacao")

        df = scraper.raspar(identificacao="LEI/14133/2021")

        linha = df.iloc[0]
        assert linha[["identificacao", "id", "norma"]].tolist() == ["LEI/14133/2021", 33382036, "LEI-14133-2021-04-01"]
        assert linha["publicacoes"][0]["tipo"] == "VEP" and "itens" in linha["vides"][0]
        assert linha["url_documento"] == "https://normas.leg.br/?urn=urn:lex:br:federal:lei:2021-04-01;14133"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_urn_na_query(self, scraper):
        urn = "urn:lex:br:federal:lei:2024-12-30;15082"
        _registrar("legislacao/urn", "senado_normas_detalhes", "urn", urn=urn)

        df = scraper.raspar(urn=urn)

        assert df.loc[0, "urn"] == urn and df.loc[0, "id"] == 40035256
        assert len(df.loc[0, "classes"]) == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_norma_sem_numero_e_com_observacao(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("legislacao/AILEI/20240715/0", "senado_normas_detalhes", "sem_numero")
        _registrar("legislacao/527942", "senado_normas_detalhes", "observacao")

        sem_numero = scraper.raspar(identificacao="AILEI/20240715/0")
        codigo_penal = scraper.raspar(codigo=527942)

        assert sem_numero.loc[0, "sequencia"] == 0 and pd.isna(sem_numero.loc[0, "numero"])
        assert codigo_penal.loc[0, "observacao"].startswith("1 - A LEI 7209")
        assert codigo_penal.loc[0, "catalogo"] == [" CODIGO PENAL ."]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_identificacao_nao_diferencia_maiusculas(self, scraper):
        """A identificação vai em maiúsculas: a mesma norma escrita de dois jeitos é uma consulta só."""
        _registrar("legislacao/LEI/14133/2021", "senado_normas_detalhes", "identificacao")

        df = scraper.raspar(identificacao=["lei/14133/2021", "LEI/14133/2021"])

        assert df["identificacao"].tolist() == ["LEI/14133/2021"]

    def test_identificacao_fora_do_formato_e_recusada(self, scraper):
        with pytest.raises(ValidationError):
            scraper.raspar(identificacao="LEI 14133/2021")

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(
        "caminho, amostra, parametros, query",
        [
            ("legislacao/99999999", "no_results", {"codigo": 99999999}, {}),
            ("legislacao/urn", "urn_inexistente", {"urn": "urn:lex:br:federal:lei:1900-01-01;1"},
             {"urn": "urn:lex:br:federal:lei:1900-01-01;1"}),
            ("legislacao/LEI/99999/2021", "identificacao_inexistente", {"identificacao": "LEI/99999/2021"}, {}),
        ],
    )
    def test_no_results_norma_inexistente(self, scraper, caminho, amostra, parametros, query):
        """Nas três rotas, a norma inexistente responde 200 sem registro."""
        _registrar(caminho, "senado_normas_detalhes", amostra, **query)

        df = scraper.raspar(**parametros)

        assert df.empty and list(df.columns) == OutputSenadoNormasDetalhes.colunas()


class TestTermos:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoTermos(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_um_termo_por_linha_com_o_tipo(self, scraper):
        _registrar("legislacao/termos", "senado_termos", "typical", termo="saude")

        df = scraper.raspar(pesquisa="saude")

        assert list(df.columns) == OutputSenadoTermos.colunas()
        assert df.loc[0, ["codigo_tipo", "nome_tipo", "codigo", "descricao"]].tolist() == [
            9, "Conceito", 255320, "AGENTE COMUNITARIO DE SAUDE"
        ]
        assert df["codigo_tipo"].nunique() > 1 and (df["termo_busca"] == "saude").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_por_tipo(self, scraper):
        _registrar("legislacao/termos", "senado_termos", "tipo", tipo=31)

        df = scraper.raspar(tipo=31)

        assert (df["nome_tipo"] == "Partido Político").all() and len(df) == 3

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _registrar("legislacao/termos", "senado_termos", "single_page", termo="aborto")

        df = scraper.raspar(pesquisa="aborto")

        assert list(df.columns) == OutputSenadoTermos.colunas()
        assert df["descricao"].tolist() == ["ABORTO"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("legislacao/termos", "senado_termos", "no_results", termo="zzzzqqq")

        df = scraper.raspar(pesquisa="zzzzqqq")

        assert df.empty and list(df.columns) == OutputSenadoTermos.colunas()
