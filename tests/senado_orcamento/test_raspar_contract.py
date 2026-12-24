"""Contratos offline das emendas ao orçamento (lotes e ofícios de apoio).

Samples reais, de ``tests/fixtures/capture/senado_orcamento.py``. As duas listas vêm
inteiras, sem filtro, e por isso não há cenário sem resultados; o protocolo ou código de
ofício inexistente responde 404, e o ofício com protocolo também, pelo código.
"""

import pytest
import responses

from raspe.exceptions import APIError
from raspe.schemas import OutputSenadoOrcamentoLotes, OutputSenadoOrcamentoOficios
from raspe.scrapers.senado_orcamento import ScraperSenadoOrcamentoLotes, ScraperSenadoOrcamentoOficios
from tests._helpers import registrar_404_api, registrar_api

API = "https://legis.senado.leg.br/dadosabertos"
PROTOCOLO = "CD261249149000"
INEXISTENTE = "CD000000000000"


def _registrar(caminho: str, tabela: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", "senado_orcamento", f"{tabela}/{amostra}")


@responses.activate(assert_all_requests_are_fired=True)
def test_lotes_typical():
    _registrar("orcamento/lista", "senado_orcamento_lotes", "typical")

    df = ScraperSenadoOrcamentoLotes(debug=False).raspar()

    assert list(df.columns) == OutputSenadoOrcamentoLotes.colunas()
    # Os números vêm como texto no XML convertido e saem inteiros.
    primeiro = df.loc[0, ["sigla_tipo_pl_orcamento", "numero_materia", "ano_materia", "ano_execucao"]]
    assert primeiro.tolist() == ["LOA", 29, 2023, 2024]
    assert str(df["quantidade_emendas"].dtype) == "Int64"
    assert df["email_autor_orcamento"].isna().sum() == 1


class TestOficios:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoOrcamentoOficios(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_completa(self, scraper):
        _registrar("orcamento/oficios", "senado_orcamento_oficios", "typical")

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoOrcamentoOficios.colunas()
        assert df[["protocolo", "codigo"]].isna().all().all() and df["id"].is_unique
        assert df["numero_protocolo_apresentacao"].isna().sum() == 1
        assert df["numero_protocolo_retirada"].notna().sum() == 1
        # O ofício sem emendas fica com a lista vazia; a emenda incompleta vem como a API a escreve.
        emendas = df.set_index("id")["emendas"]
        assert emendas[8105] == []
        assert emendas[1322][0]["nomeFavorecido"] == "ENGEFORT CONSTRUTORA E EMPREENDIMENTOS LTDA"
        assert "numero" not in emendas[1322][0]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_por_protocolo(self, scraper):
        """O detalhe vai pelo protocolo de apresentação e manda o ofício como objeto."""
        _registrar(f"orcamento/oficios/{PROTOCOLO}", "senado_orcamento_oficios", "single_page")

        df = scraper.raspar(protocolo=PROTOCOLO)

        assert list(df.columns) == OutputSenadoOrcamentoOficios.colunas()
        colunas = ["protocolo", "id", "numero_protocolo_apresentacao"]
        assert df[colunas].values.tolist() == [[PROTOCOLO, 9085, PROTOCOLO]]
        assert [emenda["cnpjFavorecido"] for emenda in df.loc[0, "emendas"]] == ["17963083000117"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_codigo_do_oficio_sem_protocolo(self, scraper):
        """O ofício sem protocolo vai pelo ``id``, no mesmo caminho do protocolo."""
        _registrar("orcamento/oficios/1322", "senado_orcamento_oficios", "codigo")

        df = scraper.raspar(codigo=1322)

        assert list(df.columns) == OutputSenadoOrcamentoOficios.colunas()
        assert df[["codigo", "id"]].values.tolist() == [[1322, 1322]]
        assert df["protocolo"].isna().all() and df["numero_protocolo_apresentacao"].isna().all()

    @pytest.mark.parametrize("kwargs", [{"protocolo": INEXISTENTE}, {"codigo": 9085}], ids=["protocolo", "codigo"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_inexistente_levanta_erro(self, scraper, kwargs):
        """O protocolo inexistente e o código de ofício com protocolo (9085) respondem 404."""
        registrar_404_api(f"{API}/orcamento/oficios/{next(iter(kwargs.values()))}")

        with pytest.raises(APIError):
            scraper.raspar(**kwargs)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_protocolos_pula_o_inexistente(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(f"orcamento/oficios/{PROTOCOLO}", "senado_orcamento_oficios", "single_page")
        registrar_404_api(f"{API}/orcamento/oficios/{INEXISTENTE}")

        with pytest.warns(UserWarning, match=INEXISTENTE):
            df = scraper.raspar(protocolo=[PROTOCOLO, INEXISTENTE])

        assert df["protocolo"].tolist() == [PROTOCOLO]
