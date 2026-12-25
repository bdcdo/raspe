"""Contratos offline de ``raspe.senado_votacoes_comissao()``.

Samples reais, de ``tests/fixtures/capture/senado_votacoes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoVotacoesComissao
from raspe.scrapers.senado_votacoes import ScraperSenadoVotacoesComissao
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/votacaoComissao"
COLUNAS = OutputSenadoVotacoesComissao.colunas()


def _registrar(caminho: str, amostra: str, **params: str) -> None:
    registrar_api(API + caminho, "senado_votacoes", f"senado_votacoes_comissao/{amostra}", **params)


@pytest.fixture
def scraper():
    return ScraperSenadoVotacoesComissao(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_comissao_com_datas_em_aaaammdd_ate_o_dia_seguinte(self, scraper):
        """CCJ de 18 a 25/11/2026: as datas vão em AAAAMMDD, e a final um dia depois (corte pela coluna)."""
        _registrar("/comissao/CCJ", "comissao", dataInicio="20261118", dataFim="20261126")

        df = scraper.raspar(sigla_comissao="CCJ", data_inicio="2026-11-18", data_fim="2026-11-25")

        assert list(df.columns) == COLUNAS
        assert len(df) == 5
        assert (df["sigla_comissao"] == "CCJ").all() and (df["sigla_colegiado"] == "CCJ").all()
        assert df["id_senador"].isna().all() and df["materia"].isna().all()
        assert str(df["codigo_votacao"].dtype) == "Int64" and df["codigo_colegiado"].tolist() == [34] * 5
        assert all(isinstance(votos, list) and votos for votos in df["votos"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_materia_no_caminho(self, scraper):
        _registrar("/materia/PEC/45/2019", "materia")

        df = scraper.raspar(materia="PEC 45/2019")

        assert list(df.columns) == COLUNAS
        assert len(df) == 5
        assert (df["materia"] == "PEC 45/2019").all()
        assert (df["identificacao_materia"] == "PEC 45/2019").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_materia_em_minusculas_vai_em_maiusculas(self, scraper):
        """A rota diferencia a caixa: ``/materia/pec/45/2019`` volta vazia (visto ao vivo em 2026-12-24)."""
        _registrar("/materia/PEC/45/2019", "materia")

        df = scraper.raspar(materia="pec 45/2019")

        assert (df["materia"] == "PEC 45/2019").all() and len(df) == 5

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar("/materia/PL/2253/2022", "no_results")

        df = scraper.raspar(materia="PL 2253/2022")

        assert df.empty
        assert list(df.columns) == COLUNAS


class TestFormatosDaResposta:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_voto_unico_vira_lista_de_um(self, scraper):
        """Votação com um voto só: a API manda ``Votos.Voto`` como objeto, e a coluna fica lista."""
        _registrar("/comissao/CCJ", "voto_unico", dataInicio="20241211", dataFim="20241212")

        df = scraper.raspar(sigla_comissao="CCJ", data_inicio="2024-12-11", data_fim="2024-12-11")

        unica = df[df["codigo_votacao"] == 38031]
        assert unica["votos"].map(len).tolist() == [1]
        assert unica["identificacao_materia"].tolist() == ["PLP 68/2024"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_senadores_uma_consulta_por_item(self, scraper, mocker):
        dormir = mocker.patch("time.sleep")
        _registrar("/parlamentar/5672", "senador", dataInicio="20241201", dataFim="20250101")
        _registrar("/parlamentar/1", "no_results", dataInicio="20241201", dataFim="20250101")

        df = scraper.raspar(id_senador=[5672, 1], data_inicio="2024-12-01", data_fim="2024-12-31")

        assert len(df) == 8
        assert (df["id_senador"] == 5672).all()
        dormir.assert_called_once_with(0.5)


class TestPeriodo:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_so_data_fim_corta_as_posteriores(self, scraper):
        """A API ignora ``dataFim`` sem ``dataInicio`` e devolve o histórico: o corte sai pela coluna."""
        _registrar("/comissao/CCJ", "comissao", dataFim="20261119")

        df = scraper.raspar(sigla_comissao="CCJ", data_fim="2026-11-18")

        assert df["data_hora_inicio_reuniao"].str[:10].tolist() == ["2026-11-18"] * 2

    @pytest.mark.parametrize("materia", ["PEC45/2019", "PEC 45-2019", "45/2019"])
    def test_materia_fora_do_formato_recusa(self, scraper, materia):
        with pytest.raises(ValidationError, match="'materia' fora do formato esperado"):
            scraper.raspar(materia=materia)

    def test_pede_um_id(self, scraper):
        with pytest.raises(ValidationError, match="precisa de um destes parâmetros"):
            scraper.raspar(data_inicio="2024-01-01")
