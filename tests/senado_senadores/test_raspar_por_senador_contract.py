"""Contratos offline das tabelas por senador do Senado.

Cobre ``raspe.senado_senadores_detalhes()``, ``senado_senadores_profissoes()``,
``senado_senadores_mandatos()``, ``senado_senadores_licencas()``,
``senado_senadores_historico_academico()``, ``senado_senadores_filiacoes()``,
``senado_senadores_comissoes()`` e ``senado_senadores_cargos()``. Samples reais, de
``tests/fixtures/capture/senado_senadores.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.scrapers.senado_senadores import (
    ScraperSenadoSenadoresCargos,
    ScraperSenadoSenadoresComissoes,
    ScraperSenadoSenadoresDetalhes,
    ScraperSenadoSenadoresFiliacoes,
    ScraperSenadoSenadoresHistoricoAcademico,
    ScraperSenadoSenadoresLicencas,
    ScraperSenadoSenadoresMandatos,
    ScraperSenadoSenadoresProfissoes,
)
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/senador"
INEXISTENTE = 99999999


def _registrar(classe: type, caminho: str, amostra: str, **params: str) -> None:
    registrar_api(API + caminho, "senado_senadores", f"{classe.nome.lower()}/{amostra}", **params)


# Raspador, sufixo do caminho, (dois senadores da typical e as linhas de cada), senador da single_page e
# o da no_results.
SEM_FILTRO = [
    (ScraperSenadoSenadoresDetalhes, "", ((5672, 1), (5012, 1)), 4981, INEXISTENTE),
    (ScraperSenadoSenadoresProfissoes, "/profissao", ((4981, 1), (5012, 1)), 4981, 5672),
    (ScraperSenadoSenadoresMandatos, "/mandatos", ((4981, 2), (5672, 1)), 6358, INEXISTENTE),
    (ScraperSenadoSenadoresHistoricoAcademico, "/historicoAcademico", ((5012, 5), (5672, 0)), 35, 5672),
    (ScraperSenadoSenadoresFiliacoes, "/filiacoes", ((5672, 4), (4981, 1)), 4981, INEXISTENTE),
]
_IDS = [caso[0].nome.lower() for caso in SEM_FILTRO]


def _amostra(senador: int, vazio: int) -> str:
    """O sample de um senador; o do senador sem itens se chama no_results."""
    return "no_results" if senador == vazio else str(senador)


@pytest.mark.parametrize(("classe", "sufixo", "typical", "unico", "vazio"), SEM_FILTRO, ids=_IDS)
class TestSemFiltro:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_senadores(self, classe, sufixo, typical, unico, vazio):
        """Uma consulta por senador; ``id_senador`` diz de qual veio cada linha."""
        for senador, _ in typical:
            _registrar(classe, f"/{senador}{sufixo}", _amostra(senador, vazio))

        df = classe(debug=False).raspar(id_senador=[senador for senador, _ in typical])

        assert list(df.columns) == classe.schema_saida.colunas()
        contagem = df["id_senador"].value_counts()
        assert [int(contagem.get(senador, 0)) for senador, _ in typical] == [linhas for _, linhas in typical]
        assert str(df["id_senador"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, classe, sufixo, typical, unico, vazio):
        _registrar(classe, f"/{unico}{sufixo}", _amostra(unico, vazio))

        df = classe(debug=False).raspar(id_senador=unico)

        assert list(df.columns) == classe.schema_saida.colunas()
        assert len(df) > 0 and (df["id_senador"] == unico).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, classe, sufixo, typical, unico, vazio):
        """Senador inexistente, ou sem itens: a resposta traz só os metadados e o código."""
        _registrar(classe, f"/{vazio}{sufixo}", "no_results")

        df = classe(debug=False).raspar(id_senador=vazio)

        assert df.empty and list(df.columns) == classe.schema_saida.colunas()

    def test_id_senador_e_obrigatorio(self, classe, sufixo, typical, unico, vazio):
        with pytest.raises(ValidationError):
            classe(debug=False).raspar()


class TestFormatos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_detalhes_sobem_identificacao_e_dados_basicos(self):
        _registrar(ScraperSenadoSenadoresDetalhes, "/5672", "5672")

        linha = ScraperSenadoSenadoresDetalhes(debug=False).raspar(id_senador=5672).iloc[0]

        assert (linha["codigo_parlamentar"], linha["nome_parlamentar"]) == (5672, "Alan Rick")
        assert (linha["data_nascimento"], linha["naturalidade"]) == ("1976-10-23", "Rio Branco")
        assert linha["telefones"] == [{"NumeroTelefone": "33036333", "OrdemPublicacao": "1", "IndicadorFax": "Não"}]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_mandato_de_suplente_e_registro_avulso(self):
        """6358 é suplente de Flávio Dino; a API manda ao lado um registro sem código, que fica."""
        _registrar(ScraperSenadoSenadoresMandatos, "/6358/mandatos", "6358")

        df = ScraperSenadoSenadoresMandatos(debug=False).raspar(id_senador=6358)

        assert df["codigo_mandato"].isna().tolist() == [True, False]
        suplente = df.iloc[1]
        assert (suplente["titular_codigo_parlamentar"], suplente["titular_nome_parlamentar"]) == (4605, "Flávio Dino")
        assert [len(suplente[campo]) for campo in ("suplentes", "exercicios", "partidos")] == [1, 3, 3]
        assert df.iloc[0][["suplentes", "exercicios", "partidos"]].tolist() == [[], [], []]


    @responses.activate(assert_all_requests_are_fired=True)
    def test_filiacoes_antigas_com_ano_e_sem_codigo(self):
        """Filiação antiga traz o ano em vez da data, e às vezes nem o código do partido."""
        _registrar(ScraperSenadoSenadoresFiliacoes, "/1569/filiacoes", "1569")

        df = ScraperSenadoSenadoresFiliacoes(debug=False).raspar(id_senador=1569)

        assert df["data_filiacao"].isna().all()
        assert df["ano_filiacao"].tolist()[:1] == [1930] and str(df["ano_filiacao"].dtype) == "Int64"
        assert df["partido_codigo_partido"].isna().tolist() == [True, False, False, False]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_detalhes_de_senador_falecido(self):
        _registrar(ScraperSenadoSenadoresDetalhes, "/5666", "5666")

        df = ScraperSenadoSenadoresDetalhes(debug=False).raspar(id_senador=5666)

        assert df["data_falecimento"].tolist() == ["2021-03-19"]


class TestLicencas:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_sem_datas_vem_todas(self):
        _registrar(ScraperSenadoSenadoresLicencas, "/5672/licencas", "5672")

        df = ScraperSenadoSenadoresLicencas(debug=False).raspar(id_senador=5672)

        assert list(df.columns) == ScraperSenadoSenadoresLicencas.schema_saida.colunas()
        assert len(df) == 16 and str(df["codigo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_datas_em_aaaammdd(self):
        """As datas vão em AAAAMMDD, com as duas pontas incluídas (sem dia seguinte)."""
        _registrar(
            ScraperSenadoSenadoresLicencas, "/4981/licencas", "4981_2020", dataInicio="20200101", dataFim="20201231"
        )

        df = ScraperSenadoSenadoresLicencas(debug=False).raspar(
            id_senador=4981, data_inicio="2020-01-01", data_fim="2020-12-31"
        )

        assert df["data_inicio"].tolist() == ["2020-09-01", "2020-03-03"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _registrar(
            ScraperSenadoSenadoresLicencas, "/4981/licencas", "no_results", dataInicio="20150301", dataFim="20150331"
        )

        df = ScraperSenadoSenadoresLicencas(debug=False).raspar(
            id_senador=4981, data_inicio="2015-03-01", data_fim="2015-03-31"
        )

        assert df.empty and list(df.columns) == ScraperSenadoSenadoresLicencas.schema_saida.colunas()


class TestComissoesECargos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_comissoes_atuais(self):
        """``ativo`` vai como está; ``IdentificacaoComissao`` sobe sem prefixo."""
        _registrar(ScraperSenadoSenadoresComissoes, "/5672/comissoes", "ativas", ativo="S")

        df = ScraperSenadoSenadoresComissoes(debug=False).raspar(id_senador=5672, ativo="S")

        assert list(df.columns) == ScraperSenadoSenadoresComissoes.schema_saida.colunas()
        assert len(df) == 27 and df["data_fim"].isna().all()
        assert str(df["codigo_comissao"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_sigla_comissao_vai_como_comissao(self):
        _registrar(ScraperSenadoSenadoresComissoes, "/5672/comissoes", "ccj", comissao="CCJ")

        df = ScraperSenadoSenadoresComissoes(debug=False).raspar(id_senador=5672, sigla_comissao="CCJ")

        assert len(df) == 12 and (df["sigla_comissao"] == "CCJ").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_comissoes(self):
        _registrar(ScraperSenadoSenadoresComissoes, "/5672/comissoes", "no_results", comissao="XYZ")

        df = ScraperSenadoSenadoresComissoes(debug=False).raspar(id_senador=5672, sigla_comissao="XYZ")

        assert df.empty and list(df.columns) == ScraperSenadoSenadoresComissoes.schema_saida.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_cargos_de_dois_senadores(self):
        _registrar(ScraperSenadoSenadoresCargos, "/5672/cargos", "5672")
        _registrar(ScraperSenadoSenadoresCargos, "/5012/cargos", "5012")

        df = ScraperSenadoSenadoresCargos(debug=False).raspar(id_senador=[5672, 5012])

        assert list(df.columns) == ScraperSenadoSenadoresCargos.schema_saida.colunas()
        assert df["id_senador"].value_counts().sort_index().tolist() == [21, 4]
        assert df["data_fim"].notna().any() and df["data_fim"].isna().any()
        assert str(df["codigo_cargo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_cargos(self):
        _registrar(ScraperSenadoSenadoresCargos, "/5672/cargos", "5672")

        df = ScraperSenadoSenadoresCargos(debug=False).raspar(id_senador=5672)

        assert df["descricao_cargo"].tolist()[:1] == ["Secretário"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_cargos(self):
        _registrar(ScraperSenadoSenadoresCargos, "/4981/cargos", "no_results", comissao="CCJ")

        df = ScraperSenadoSenadoresCargos(debug=False).raspar(id_senador=4981, sigla_comissao="CCJ")

        assert df.empty and list(df.columns) == ScraperSenadoSenadoresCargos.schema_saida.colunas()

    def test_ativo_fora_do_dominio_e_recusado(self):
        """A API ignoraria o valor e mandaria tudo; o raspador recusa antes."""
        with pytest.raises(ValidationError):
            ScraperSenadoSenadoresComissoes(debug=False).raspar(id_senador=5672, ativo="X")
