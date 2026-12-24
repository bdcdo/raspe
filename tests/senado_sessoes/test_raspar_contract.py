"""Contratos offline de ``raspe.senado_sessoes()``, ``senado_sessoes_pauta()`` e ``senado_sessoes_detalhes()``.

Samples reais, de ``tests/fixtures/capture/senado_sessoes.py``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoSessoes, OutputSenadoSessoesDetalhes, OutputSenadoSessoesPauta
from raspe.scrapers.senado_sessoes import ScraperSenadoSessoes, ScraperSenadoSessoesDetalhes, ScraperSenadoSessoesPauta
from tests._helpers import registrar_404_api, registrar_api

API = "https://legis.senado.leg.br/dadosabertos/plenario"


def _registrar(caminho: str, tabela: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", "senado_sessoes", f"{tabela}/{amostra}")


class TestAgenda:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_uma_consulta_por_mes(self, scraper, mocker):
        """De 19/12/2024 a 31/01/2025: uma consulta por mês, do dia pedido ao fim do mês."""
        dormir = mocker.patch("time.sleep")
        _registrar("agenda/mes/20241219", "senado_sessoes", "janela_01")
        _registrar("agenda/mes/20250101", "senado_sessoes", "no_results")

        df = scraper.raspar(data_inicio="2024-12-19", data_fim="2025-01-31")

        assert list(df.columns) == OutputSenadoSessoes.colunas()
        # A sessão que passa da meia-noite (448189) vem uma vez em cada dia: a chave é código e dia.
        assert df["codigo_sessao"].tolist() == [444467, 448189, 448189, 449578]
        assert df["data"].tolist() == ["2024-12-19", "2024-12-19", "2024-12-20", "2024-12-20"]
        assert df["casa"].tolist() == ["CN", "SF", "SF", "CN"]
        assert str(df["codigo_sessao"].dtype) == "Int64"
        for coluna in ("oradores", "materias"):
            assert df[coluna].map(lambda valor: isinstance(valor, list)).all(), coluna
        assert df["materias"].map(len).tolist() == [1, 6, 6, 0]
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_fim_corta_o_mes(self, scraper):
        """A API vai até o fim do mês; a base corta em ``data_fim``."""
        _registrar("agenda/mes/20241219", "senado_sessoes", "janela_01")

        df = scraper.raspar(data_inicio="2024-12-19", data_fim="2024-12-19")

        assert df["codigo_sessao"].tolist() == [444467, 448189]
        assert df["data"].eq("2024-12-19").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_sessao_especial(self, scraper):
        _registrar("agenda/mes/20241031", "senado_sessoes", "single_page")

        df = scraper.raspar(data_inicio="2024-10-31", data_fim="2024-10-31")

        assert list(df.columns) == OutputSenadoSessoes.colunas()
        sessao = df.iloc[0]
        assert sessao["codigo_sessao"] == 430403 and sessao["evento_descricao_tipo_evento"] == "Sessão Especial"
        assert sessao["evento_origem_autor_requerimento"] == [{
            "Origem": "Requerimento nº 633, de 2024", "NomeAutor": "Presidente do Senado Federal: Rodrigo Pacheco",
            "DataAprovacao": "2024-09-18", "TextoRequerimento": "Deferido pelo Presidente",
            "IndicadorTextoNegrito": "0",
        }]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_requerimentos_sempre_em_lista_e_nulos_sem_evento(self, scraper):
        """Mais de um requerimento vem em lista; a sessão sem evento fica com a coluna nula."""
        _registrar("agenda/mes/20161024", "senado_sessoes", "requerimentos")

        df = scraper.raspar(data_inicio="2016-10-24", data_fim="2016-10-31")

        requerimentos = df["evento_origem_autor_requerimento"]
        assert len(requerimentos.iloc[0]) == 2
        assert requerimentos.iloc[1:].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_recesso(self, scraper):
        _registrar("agenda/mes/20250101", "senado_sessoes", "no_results")

        df = scraper.raspar(data_inicio="2025-01-01", data_fim="2025-01-31")

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoes.colunas()

    def test_sem_periodo_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar()


class TestPauta:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesPauta(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_sessoes(self, scraper, mocker):
        mocker.patch("time.sleep")
        for codigo in (273718, 162023):
            _registrar(f"encontro/{codigo}/pauta", "senado_sessoes_pauta", str(codigo))

        df = scraper.raspar(id_sessao=[273718, 162023])

        assert list(df.columns) == OutputSenadoSessoesPauta.colunas()
        assert df["id_sessao"].tolist() == df["codigo_encontro_legislativo"].tolist() == [273718, 162023]
        assert df["materia_legislativa_identificacao"].tolist() == ["PLN 19/2021", "PDL 88/2020"]
        assert df["itens_resultado"].map(len).tolist() == [0, 1]
        assert str(df["materia_legislativa_id_processo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_dois_itens(self, scraper):
        _registrar("encontro/166454/pauta", "senado_sessoes_pauta", "166454")

        df = scraper.raspar(id_sessao=166454)

        assert list(df.columns) == OutputSenadoSessoesPauta.colunas()
        assert df["codigo"].tolist() == [166472, 166475]
        assert df["materia_legislativa_identificacao"].tolist() == ["PL 949/2020", "PL 1128/2020"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_sessao_sem_pauta(self, scraper):
        """A sessão solene não tem pauta: a API responde 200 sem corpo."""
        _registrar("encontro/449578/pauta", "senado_sessoes_pauta", "no_results")

        df = scraper.raspar(id_sessao=449578)

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesPauta.colunas()

    def test_sem_sessao_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="id_sessao"):
            scraper.raspar()


class TestDetalhes:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesDetalhes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_sessoes_realizadas(self, scraper, mocker):
        mocker.patch("time.sleep")
        for codigo in (70643, 39183):
            _registrar(f"encontro/{codigo}", "senado_sessoes_detalhes", str(codigo))

        df = scraper.raspar(id_sessao=[70643, 39183])

        assert list(df.columns) == OutputSenadoSessoesDetalhes.colunas()
        assert df["id_sessao"].tolist() == df["codigo"].tolist() == [70643, 39183]
        assert df["tipo_situacao_nome"].tolist() == ["Encerrada", "Encerrada"]
        # A sessão de três dias tem um segmento por dia; as coleções saem sempre como lista.
        assert df["segmentos"].map(len).tolist() == [3, 0]
        assert df["itens_pauta"].map(len).tolist() == [7, 2]
        assert df["encontro_realizado_usos_palavra"].map(len).tolist() == [19, 8]
        assert df["encontro_realizado_codigo_encontro_legislativo"].tolist() == [70643, 39183]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_sessao_nao_realizada(self, scraper):
        """Sem ``encontroRealizado``, as colunas dele ficam nulas, inclusive as listas."""
        _registrar("encontro/69472", "senado_sessoes_detalhes", "69472")

        df = scraper.raspar(id_sessao=69472)

        assert list(df.columns) == OutputSenadoSessoesDetalhes.colunas()
        sessao = df.iloc[0]
        assert sessao["tipo_situacao_nome"] == "NR - Termo de Reunião"
        assert sessao["sessao_nao_realizada_codigo_encontro_legislativo"] == 69472
        assert df["encontro_realizado_codigo_encontro_legislativo"].isna().all()
        assert sessao["encontro_realizado_usos_palavra"] is None

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sessao_inexistente_numa_lista_fica_de_fora_com_aviso(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("encontro/273718", "senado_sessoes_detalhes", "273718")
        registrar_404_api(f"{API}/encontro/99999999")

        with pytest.warns(UserWarning, match="1 de 2 valores de 'id_sessao' falharam"):
            df = scraper.raspar(id_sessao=[273718, 99999999])

        assert df["codigo"].tolist() == [273718]

    def test_no_results_lista_vazia(self, scraper):
        """O detalhe não tem resposta vazia (o código inexistente responde 404): a lista vazia não consulta."""
        df = scraper.raspar(id_sessao=[])

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesDetalhes.colunas()


@pytest.mark.parametrize(("classe", "caminho"), [
    (ScraperSenadoSessoesPauta, "encontro/99999999/pauta"), (ScraperSenadoSessoesDetalhes, "encontro/99999999"),
])
@responses.activate(assert_all_requests_are_fired=True)
def test_sessao_inexistente_levanta_erro(classe, caminho):
    """A API responde 404 ao código inexistente."""
    registrar_404_api(f"{API}/{caminho}")

    with pytest.raises(APIError, match="HTTP 404"):
        classe(debug=False).raspar(id_sessao=99999999)
