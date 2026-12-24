"""Contratos offline de ``raspe.senado_blocos()`` e ``raspe.senado_blocos_detalhes()``.

Samples reais, de ``tests/fixtures/capture/senado_blocos.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoBlocos, OutputSenadoBlocosDetalhes
from raspe.scrapers.senado_blocos import ScraperSenadoBlocos, ScraperSenadoBlocosDetalhes
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/composicao"


class TestBlocos:
    """A rota não tem parâmetros: não há como pedir uma página só nem uma busca sem resultados."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_blocos_em_atividade(self):
        registrar_api(f"{API}/lista/blocos", "senado_blocos", "senado_blocos/typical")

        df = ScraperSenadoBlocos(debug=False).raspar()

        assert list(df.columns) == OutputSenadoBlocos.colunas()
        assert df["codigo_bloco"].tolist() == [346, 358, 359, 357, 335, 337]
        # A Minoria não tem partidos; a Resistência Democrática guarda os que saíram, com a data.
        assert df["membros"].map(len).tolist() == [2, 4, 2, 3, 6, 0]
        saidas = [membro for membro in df["membros"].iloc[4] if "DataDesligamento" in membro]
        assert len(saidas) == 4


class TestDetalhes:
    COLUNAS = OutputSenadoBlocosDetalhes.colunas()

    @staticmethod
    def _registrar(codigo: int, amostra: str | None = None) -> None:
        registrar_api(f"{API}/bloco/{codigo}", "senado_blocos", f"senado_blocos_detalhes/{amostra or codigo}")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_blocos_do_senado_e_da_camara(self, mocker):
        mocker.patch("time.sleep")
        for codigo in (346, 337, 239):
            self._registrar(codigo)

        df = ScraperSenadoBlocosDetalhes(debug=False).raspar(codigo_bloco=[346, 337, 239])

        assert list(df.columns) == self.COLUNAS
        assert df["codigo_bloco"].tolist() == [346, 337, 239] and (df["codigo_bloco"] == df["id_bloco"]).all()
        assert df["sigla_casa"].tolist() == ["SF", "SF", "CD"]
        # O bloco da Câmara traz sigla em vez de apelido; a Minoria e ele vêm sem composição.
        assert df["nome_apelido_bloco"].isna().tolist() == [False, False, True]
        assert df["sigla_bloco"].isna().tolist() == [True, True, False]
        assert df["composicao_bloco"].map(len).tolist() == [2, 0, 0]
        assert df["unidades_lideranca_bloco"].map(len).tolist() == [1, 1, 1]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_partidos_que_sairam(self):
        self._registrar(335)

        df = ScraperSenadoBlocosDetalhes(debug=False).raspar(codigo_bloco=335)

        assert list(df.columns) == self.COLUNAS
        composicao = df["composicao_bloco"].iloc[0]
        assert len(composicao) == 6 and sum("dataDesligamento" in parte for parte in composicao) == 4
        assert df["data_criacao"].tolist() == ["01/02/2023"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_bloco_inexistente(self):
        """O bloco inexistente vem como ``{"blocos": {}}``."""
        self._registrar(999999, "no_results")

        df = ScraperSenadoBlocosDetalhes(debug=False).raspar(codigo_bloco=999999)

        assert df.empty
        assert list(df.columns) == self.COLUNAS

    def test_sem_bloco_e_recusado(self):
        with pytest.raises(ValidationError, match="codigo_bloco"):
            ScraperSenadoBlocosDetalhes(debug=False).raspar()
