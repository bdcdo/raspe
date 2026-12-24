"""Contratos offline de ``raspe.senado_comissoes_membros()`` e ``raspe.senado_comissoes_mistas_membros()``.

Samples reais, de ``tests/fixtures/capture/senado_comissoes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoComissoesMembros, OutputSenadoComissoesMistasMembros
from raspe.scrapers.senado_comissoes import ScraperSenadoComissoesMembros, ScraperSenadoComissoesMistasMembros
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/composicao/comissao"


class TestMembros:
    COLUNAS = OutputSenadoComissoesMembros.colunas()

    @staticmethod
    def _registrar(codigo: int, amostra: str | None = None) -> None:
        registrar_api(
            f"{API}/{codigo}", "senado_comissoes", f"senado_comissoes_membros/{amostra or codigo}", ativas="S"
        )

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_comissoes(self, mocker):
        mocker.patch("time.sleep")
        self._registrar(34)
        self._registrar(38)

        df = ScraperSenadoComissoesMembros(debug=False).raspar(id_colegiado=[34, 38])

        assert list(df.columns) == self.COLUNAS
        assert df["id_colegiado"].value_counts().to_dict() == {34: 53, 38: 52}
        assert set(df["tipo_vaga"]) == {"Titular", "Suplente"} and (df["indicador_vaga_ativa"] == "Sim").all()
        assert str(df["codigo_membro"].dtype) == "Int64" and df["codigo_membro"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_vaga_sem_ninguem(self):
        """A vaga vazia vem como VAGO, sem código; há vaga ativa com data de fim, como a API a manda."""
        self._registrar(1363)

        df = ScraperSenadoComissoesMembros(debug=False).raspar(id_colegiado=1363)

        assert list(df.columns) == self.COLUNAS
        assert len(df) == 34
        assert df.loc[df["codigo_membro"].isna(), "nome_membro"].tolist() == ["VAGO"]
        assert df["data_fim_membro_vaga"].notna().sum() == 3

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_colegiado_sem_composicao(self):
        """O Plenário do Senado está na lista de colegiados, mas não tem composição."""
        self._registrar(1998, "no_results")

        df = ScraperSenadoComissoesMembros(debug=False).raspar(id_colegiado=1998)

        assert df.empty
        assert list(df.columns) == self.COLUNAS


class TestMistasMembros:
    COLUNAS = OutputSenadoComissoesMistasMembros.colunas()

    @staticmethod
    def _registrar(codigo: int, inicio: str, fim: str, amostra: str) -> None:
        registrar_api(
            f"{API}/resumida/mista/{codigo}/{inicio}/{fim}", "senado_comissoes",
            f"senado_comissoes_mistas_membros/{amostra}",
        )

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_periodo_no_caminho(self):
        self._registrar(449, "20250101", "20251231", "449")

        df = ScraperSenadoComissoesMistasMembros(debug=False).raspar(
            id_colegiado=449, data_inicio="2025-01-01", data_fim="2025-12-31"
        )

        assert list(df.columns) == self.COLUNAS
        assert len(df) == 24 and (df["id_colegiado"] == 449).all()
        assert df["sigla_casa_membro"].value_counts().to_dict() == {"CD": 14, "SF": 10}
        # Quem continua na vaga vem sem data de fim; o deputado traz também o código na Câmara.
        assert df["data_fim_membro_vaga"].isna().sum() == 8
        assert df.loc[df["sigla_casa_membro"] == "CD", "codigo_deputado_na_camara"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_sem_data_fim_vai_ate_hoje(self, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2026-12-24")
        self._registrar(1664, "20240101", "20261224", "1664")

        df = ScraperSenadoComissoesMistasMembros(debug=False).raspar(id_colegiado=1664, data_inicio="2024-01-01")

        assert list(df.columns) == self.COLUNAS
        assert len(df) == 370

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_antes_da_legislatura_atual(self):
        """A API só tem a legislatura atual: o período anterior sai vazio."""
        self._registrar(449, "19900101", "19901231", "no_results")

        df = ScraperSenadoComissoesMistasMembros(debug=False).raspar(
            id_colegiado=449, data_inicio="1990-01-01", data_fim="1990-12-31"
        )

        assert df.empty
        assert list(df.columns) == self.COLUNAS

    def test_sem_data_inicio_e_recusado(self):
        with pytest.raises(ValidationError, match="data_inicio"):
            ScraperSenadoComissoesMistasMembros(debug=False).raspar(id_colegiado=449)
