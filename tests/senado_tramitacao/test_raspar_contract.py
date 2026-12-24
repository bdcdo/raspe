"""Contratos offline das contagens do que tramita hoje no Senado (autores, processos em
tramitação, distribuição de autoria e de relatoria).

Samples reais, de ``tests/fixtures/capture/senado_tramitacao.py``. ``senado_autores()`` não tem
parâmetro nem resposta vazia: um contrato só, com a lista de hoje.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import (
    OutputSenadoAutores,
    OutputSenadoDistribuicaoAutoria,
    OutputSenadoDistribuicaoRelatoria,
    OutputSenadoProcessosEmTramitacao,
)
from raspe.scrapers.senado_tramitacao import (
    ScraperSenadoAutores,
    ScraperSenadoDistribuicaoAutoria,
    ScraperSenadoDistribuicaoRelatoria,
    ScraperSenadoProcessosEmTramitacao,
)
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos"


def _registrar(caminho: str, tabela: str, amostra: str, **params: str) -> None:
    registrar_api(f"{API}/{caminho}", "senado_tramitacao", f"{tabela}/{amostra}", **params)


@responses.activate(assert_all_requests_are_fired=True)
def test_autores_um_por_forma_de_tratamento():
    _registrar("autor/lista/atual", "senado_autores", "typical")

    df = ScraperSenadoAutores(debug=False).raspar()

    assert list(df.columns) == OutputSenadoAutores.colunas()
    assert df.loc[0, ["codigo_parlamentar", "nome_parlamentar", "quantidade_materias"]].tolist() == [
        4981, "Acir Gurgacz", 30
    ]
    # O autor por mais de um mandato vem uma vez por forma de tratamento, às vezes vazia.
    alan = df[df["codigo_parlamentar"] == 5672]
    assert alan["forma_tratamento"].isna().tolist() == [True, False]
    assert alan["forma_tratamento"].iloc[1] == "Senador "
    assert alan["quantidade_materias"].tolist() == [5, 140]


class TestProcessosEmTramitacao:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoProcessosEmTramitacao(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_uma_linha_por_colegiado_tipo_e_ano(self, scraper):
        _registrar("materia/lista/tramitacao", "senado_processos_em_tramitacao", "typical")

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoProcessosEmTramitacao.colunas()
        assert len(df) == 439 and str(df["quantidade"].dtype) == "Int64"
        # Dois PLEN (Senado e Congresso) e um grupo fora de colegiado, sem código nem sigla.
        assert sorted(df.loc[df["sigla"] == "PLEN", "codigo"].unique().tolist()) == [1998, 1999]
        fora = df[df["codigo"].isna()]
        assert not fora.empty and fora["sigla"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_uma_comissao(self, scraper):
        _registrar("materia/lista/tramitacao", "senado_processos_em_tramitacao", "single_page", comissao="CCJ")

        df = scraper.raspar(sigla_comissao="CCJ")

        assert list(df.columns) == OutputSenadoProcessosEmTramitacao.colunas()
        assert (df["sigla"] == "CCJ").all() and len(df) == 30 and df["quantidade"].sum() == 701
        assert df.loc[0, ["sigla_tipo_proposicao", "ano", "quantidade"]].tolist() == ["CON", 2023, 1]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_filtros_de_tipo_e_ano(self, scraper):
        _registrar("materia/lista/tramitacao", "senado_processos_em_tramitacao", "filtros", sigla="PEC", ano="2023")

        df = scraper.raspar(sigla_tipo="PEC", ano=2023)

        assert (df["sigla_tipo_proposicao"] == "PEC").all() and (df["ano"] == 2023).all()
        assert df["sigla"].tolist()[:2] == ["CCJ", "PLEN"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("materia/lista/tramitacao", "senado_processos_em_tramitacao", "no_results", sigla="XYZ")

        df = scraper.raspar(sigla_tipo="XYZ")

        assert df.empty and list(df.columns) == OutputSenadoProcessosEmTramitacao.colunas()


class TestDistribuicaoAutoria:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoDistribuicaoAutoria(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_por_comissao(self, scraper):
        _registrar("materia/distribuicao/autoria/CCJ", "senado_distribuicao_autoria", "typical")

        # A sigla vai em maiúsculas: as variações de caixa são uma consulta só.
        df = scraper.raspar(sigla_comissao=["CCJ", " ccj"])

        assert list(df.columns) == OutputSenadoDistribuicaoAutoria.colunas()
        assert len(df) == 70 and (df["sigla"] == "CCJ").all() and (df["sigla_comissao"] == "CCJ").all()
        assert df["id_senador"].isna().all()
        assert df.loc[0, ["codigo", "nome", "uf", "quantidade"]].tolist() == [5672, "Alan Rick", "AC", 4]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_senador(self, scraper):
        _registrar("materia/distribuicao/autoria", "senado_distribuicao_autoria", "senador", codParlamentar="5012")

        df = scraper.raspar(id_senador=5012)

        assert list(df.columns) == OutputSenadoDistribuicaoAutoria.colunas()
        assert len(df) == 11 and (df["codigo"] == 5012).all() and (df["id_senador"] == 5012).all()
        assert df["sigla"].tolist()[:3] == ["CAE", "CAS", "CCJ"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("materia/distribuicao/autoria/XYZ", "senado_distribuicao_autoria", "no_results")

        df = scraper.raspar(sigla_comissao="XYZ")

        assert df.empty and list(df.columns) == OutputSenadoDistribuicaoAutoria.colunas()

    @responses.activate
    def test_sem_comissao_nem_senador_recusa(self, scraper):
        """Sem filtro, a API devolve a lista vazia: a tabela recusa antes de pedir."""
        with pytest.raises(ValidationError):
            scraper.raspar()


class TestDistribuicaoRelatoria:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoDistribuicaoRelatoria(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_uma_linha_por_senador_e_unidade(self, scraper):
        _registrar("materia/distribuicao/relatoria/CDH", "senado_distribuicao_relatoria", "typical")

        df = scraper.raspar(sigla_comissao="cdh")

        assert list(df.columns) == OutputSenadoDistribuicaoRelatoria.colunas()
        assert len(df) == 49 and (df["sigla_comissao"] == "CDH").all()
        # O mesmo senador vem uma vez por unidade, e a unidade às vezes falta.
        assert df["codigo_parlamentar"].duplicated().any()
        assert df["sigla_unidade_tramitacao_atual"].isna().sum() == 2
        assert df.loc[0, ["codigo_parlamentar", "sigla_unidade_tramitacao_atual"]].tolist() == [6340, "PLEN"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_um_senador_so(self, scraper):
        """Um senador só chega como objeto, e não lista."""
        _registrar("materia/distribuicao/relatoria/CCDD", "senado_distribuicao_relatoria", "single_page")

        df = scraper.raspar(sigla_comissao="CCDD")

        assert list(df.columns) == OutputSenadoDistribuicaoRelatoria.colunas()
        assert df.loc[0, ["codigo_parlamentar", "parlamentar", "quantidade"]].tolist() == [
            5953, "Senador Fabiano Contarato", 2
        ]
        assert df.loc[0, "uf"] == ["ES", "ES"] and len(df) == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        """A comissão sem relatoria responde ``Totais`` vazio."""
        _registrar("materia/distribuicao/relatoria/CMO", "senado_distribuicao_relatoria", "no_results")

        df = scraper.raspar(sigla_comissao="CMO")

        assert df.empty and list(df.columns) == OutputSenadoDistribuicaoRelatoria.colunas()
