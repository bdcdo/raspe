"""Contratos offline de ``raspe.senado_comissoes()`` e ``raspe.senado_comissoes_detalhes()``.

Samples reais, de ``tests/fixtures/capture/senado_comissoes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoComissoes, OutputSenadoComissoesDetalhes
from raspe.scrapers.senado_comissoes import ScraperSenadoComissoes, ScraperSenadoComissoesDetalhes
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos"


class TestComissoes:
    """A rota não tem parâmetros: não há como pedir uma página só nem uma busca sem resultados."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_colegiados_em_atividade(self):
        registrar_api(f"{API}/comissao/lista/colegiados", "senado_comissoes", "senado_comissoes/typical")

        df = ScraperSenadoComissoes(debug=False).raspar()

        assert list(df.columns) == OutputSenadoComissoes.colunas()
        assert len(df) == 219 and df["codigo"].is_unique
        assert df["sigla_casa"].value_counts().to_dict() == {"CN": 142, "SF": 77}
        assert df.loc[df["codigo"] == 34, "sigla"].tolist() == ["CCJ"]
        assert df["finalidade"].isna().sum() == 21


class TestDetalhes:
    COLUNAS = OutputSenadoComissoesDetalhes.colunas()

    @staticmethod
    def _registrar(codigo: int, amostra: str | None = None) -> None:
        registrar_api(
            f"{API}/comissao/{codigo}", "senado_comissoes", f"senado_comissoes_detalhes/{amostra or codigo}"
        )

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_colegiados(self, mocker):
        """Uma comissão do Senado e uma do Congresso, com quantidades e composição em formatos diferentes."""
        mocker.patch("time.sleep")
        self._registrar(34)
        self._registrar(449)

        df = ScraperSenadoComissoesDetalhes(debug=False).raspar(id_colegiado=[34, 449])

        assert list(df.columns) == self.COLUNAS
        assert df["id_colegiado"].tolist() == [34, 449] and (df["id_colegiado"] == df["codigo_colegiado"]).all()
        assert df["tipo_colegiado_sigla_casa"].tolist() == ["SF", "CN"]
        # A CCJ traz a distribuição das vagas; a CCAI, o número de titulares.
        assert df["quantidades_membros_distribuicao_senadores"].tolist()[0] == 54
        assert df["quantidades_membros_titulares"].isna().tolist() == [True, False]
        assert df["membros_bloco_sf"].map(len).tolist() == [11, 6] and df["cargos"].map(len).tolist() == [2, 2]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_subcomissoes(self):
        self._registrar(1664)

        df = ScraperSenadoComissoesDetalhes(debug=False).raspar(id_colegiado=1664)

        assert list(df.columns) == self.COLUNAS
        assert df["sigla_colegiado"].tolist() == ["CMO"] and len(df["sub_comissao"].iloc[0]) == 5
        assert df["informacoes_secretaria_local_reuniao"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_codigo_sem_detalhes(self):
        """Código inexistente (e 23 dos colegiados da lista) devolve só os metadados."""
        self._registrar(99999999, "no_results")

        df = ScraperSenadoComissoesDetalhes(debug=False).raspar(id_colegiado=99999999)

        assert df.empty
        assert list(df.columns) == self.COLUNAS

    def test_sem_colegiado_e_recusado(self):
        with pytest.raises(ValidationError, match="id_colegiado"):
            ScraperSenadoComissoesDetalhes(debug=False).raspar()
