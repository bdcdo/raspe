"""Contratos offline das listas de senadores do Senado.

Cobre ``raspe.senado_senadores()``, ``senado_senadores_afastados()`` e
``senado_senadores_legislatura()``. Samples reais, de
``tests/fixtures/capture/senado_senadores.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoSenadores, OutputSenadoSenadoresLegislatura
from raspe.scrapers.senado_senadores import (
    ScraperSenadoSenadores,
    ScraperSenadoSenadoresAfastados,
    ScraperSenadoSenadoresLegislatura,
)
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/senador"
COLUNAS = OutputSenadoSenadores.colunas()
COLUNAS_LEGISLATURA = OutputSenadoSenadoresLegislatura.colunas()


def _registrar(caminho: str, amostra: str, **params: str) -> None:
    registrar_api(API + caminho, amostra, **params)


class TestSenadores:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_em_exercicio(self):
        """81 em exercício, com os campos de ``IdentificacaoParlamentar`` sem prefixo e o mandato com prefixo."""
        _registrar("/lista/atual", "senado_senadores/single_page")

        df = ScraperSenadoSenadores(debug=False).raspar()

        assert list(df.columns) == COLUNAS
        assert len(df) == 81 and df["codigo_parlamentar"].is_unique
        assert str(df["codigo_parlamentar"].dtype) == "Int64"
        alan = df[df["codigo_parlamentar"] == 5672].iloc[0]
        assert alan["nome_parlamentar"] == "Alan Rick" and alan["mandato_codigo_mandato"] == 596
        assert alan["mandato_segunda_legislatura_do_mandato_numero_legislatura"] == 58
        assert alan["telefones"] == [{"NumeroTelefone": "33036333", "OrdemPublicacao": "1", "IndicadorFax": "Não"}]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_uf(self):
        _registrar("/lista/atual", "senado_senadores/uf", uf="SP")

        df = ScraperSenadoSenadores(debug=False).raspar(uf="SP")

        assert list(df.columns) == COLUNAS
        assert len(df) == 3 and (df["mandato_uf_parlamentar"] == "SP").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_suplentes_trazem_o_titular(self):
        _registrar("/lista/atual", "senado_senadores/suplentes", participacao="S")

        df = ScraperSenadoSenadores(debug=False).raspar(participacao="S")

        assert len(df) == 10
        assert df["mandato_titular_codigo_parlamentar"].notna().all()
        ana = df[df["codigo_parlamentar"] == 6358].iloc[0]
        assert (ana["mandato_titular_nome_parlamentar"], ana["mandato_descricao_participacao"]) == (
            "Flávio Dino", "1º Suplente"
        )

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        """A resposta sem senadores traz só os metadados."""
        _registrar("/lista/atual", "senado_senadores/no_results", uf="XX")

        df = ScraperSenadoSenadores(debug=False).raspar(uf="XX")

        assert df.empty and list(df.columns) == COLUNAS

    def test_participacao_fora_do_dominio_e_recusada(self):
        with pytest.raises(ValidationError):
            ScraperSenadoSenadores(debug=False).raspar(participacao="X")


class TestAfastados:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self):
        """Raiz ``AfastamentoAtual``, com as colunas da lista de senadores; quase todos sem UF nem bloco."""
        _registrar("/afastados", "senado_senadores_afastados/single_page")

        df = ScraperSenadoSenadoresAfastados(debug=False).raspar()

        assert list(df.columns) == COLUNAS
        assert len(df) == 45
        assert df["bloco_codigo_bloco"].isna().all() and df["mandato_uf_parlamentar"].notna().all()
        assert df["telefones"].map(lambda telefones: telefones == []).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        """Sem afastados, a API mandaria só os metadados, como na lista vazia de senadores."""
        _registrar("/afastados", "senado_senadores/no_results")

        df = ScraperSenadoSenadoresAfastados(debug=False).raspar()

        assert df.empty and list(df.columns) == COLUNAS

    def test_nao_aceita_parametro(self):
        with pytest.raises(ValidationError):
            ScraperSenadoSenadoresAfastados(debug=False).raspar(uf="SP")


class TestLegislatura:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_legislaturas(self):
        """Uma consulta por legislatura; quem tem mandato nas duas aparece uma vez em cada."""
        _registrar("/lista/legislatura/56", "senado_senadores_legislatura/leg_56", uf="AC")
        _registrar("/lista/legislatura/57", "senado_senadores_legislatura/leg_57", uf="AC")

        df = ScraperSenadoSenadoresLegislatura(debug=False).raspar(legislatura=[56, 57], uf="AC")

        assert list(df.columns) == COLUNAS_LEGISLATURA
        assert df["legislatura"].value_counts().sort_index().tolist() == [9, 9]
        duas = df.groupby("codigo_parlamentar")["legislatura"].nunique()
        assert (duas == 2).any()
        assert all(isinstance(mandatos, list) and mandatos for mandatos in df["mandatos"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_filtros(self):
        _registrar("/lista/legislatura/57", "senado_senadores_legislatura/single_page", uf="SP")

        df = ScraperSenadoSenadoresLegislatura(debug=False).raspar(legislatura=57, uf="SP")

        assert list(df.columns) == COLUNAS_LEGISLATURA
        assert len(df) == 8 and (df["legislatura"] == 57).all()
        assert {mandato["UfParlamentar"] for mandatos in df["mandatos"] for mandato in mandatos} == {"SP"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        _registrar("/lista/legislatura/99", "senado_senadores_legislatura/no_results")

        df = ScraperSenadoSenadoresLegislatura(debug=False).raspar(legislatura=99)

        assert df.empty and list(df.columns) == COLUNAS_LEGISLATURA

    @responses.activate(assert_all_requests_are_fired=True)
    def test_intervalo_numa_consulta_um_registro_por_senador(self):
        """O intervalo vai inteiro no caminho: cada senador uma vez, com os mandatos das duas legislaturas."""
        _registrar("/lista/legislatura/56/57", "senado_senadores_legislatura/intervalo", uf="AC")

        df = ScraperSenadoSenadoresLegislatura(debug=False).raspar(legislatura_inicio=56, legislatura_fim=57, uf="AC")

        assert list(df.columns) == COLUNAS_LEGISLATURA
        assert df["codigo_parlamentar"].is_unique and df["legislatura"].isna().all()
        numeros = {
            mandato[chave]["NumeroLegislatura"]
            for mandatos in df["mandatos"] for mandato in mandatos
            for chave in ("PrimeiraLegislaturaDoMandato", "SegundaLegislaturaDoMandato")
        }
        assert {"56", "57"} <= numeros

    @pytest.mark.parametrize(("params", "mensagem"), [
        ({"uf": "SP"}, "informe 'legislatura' ou o intervalo"),
        ({"legislatura_inicio": 55}, "informe 'legislatura' ou o intervalo"),
        ({"legislatura": 57, "legislatura_inicio": 55}, "não os dois"),
        ({"legislatura_inicio": 0, "legislatura_fim": 57}, "legislatura_inicio"),
    ])
    def test_legislatura_ou_intervalo_inteiro(self, params, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            ScraperSenadoSenadoresLegislatura(debug=False).raspar(**params)

    def test_intervalo_invertido_recusa(self):
        with pytest.raises(ValidationError, match="não pode ser posterior"):
            ScraperSenadoSenadoresLegislatura(debug=False).raspar(legislatura_inicio=57, legislatura_fim=56)

    def test_filtro_exercicio_vai_na_query(self):
        consulta = ScraperSenadoSenadoresLegislatura(debug=False)._set_query_base(legislatura=57, exercicio="S")
        assert consulta == {"exercicio": "S"}
