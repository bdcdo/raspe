"""Contratos offline das tabelas de sessões plenárias do Senado (agenda, pauta, detalhes e resultados).

Samples reais, de ``tests/fixtures/capture/senado_sessoes.py``.
"""


import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import (
    OutputSenadoSessoes,
    OutputSenadoSessoesDetalhes,
    OutputSenadoSessoesPauta,
    OutputSenadoSessoesResultados,
)
from raspe.scrapers.senado_sessoes import (
    ScraperSenadoSessoes,
    ScraperSenadoSessoesDetalhes,
    ScraperSenadoSessoesPauta,
    ScraperSenadoSessoesResultados,
)
from tests._helpers import registrar_api, registrar_erro_senado

API = "https://legis.senado.leg.br/dadosabertos/plenario"


def _registrar(caminho: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", amostra)


class TestAgenda:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_uma_consulta_por_mes(self, scraper, mocker):
        """De 19/12/2024 a 31/01/2025: uma consulta por mês, do dia pedido ao fim do mês."""
        dormir = mocker.patch("time.sleep")
        _registrar("agenda/mes/20241219", "senado_sessoes/janela_01")
        _registrar("agenda/mes/20250101", "senado_sessoes/no_results")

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
        _registrar("agenda/mes/20161024", "senado_sessoes/requerimentos")

        df = scraper.raspar(data_inicio="2016-10-24", data_fim="2016-10-25")

        assert df["data"].tolist() == ["2016-10-24", "2016-10-24", "2016-10-25"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_um_dia_vai_a_agenda_do_dia(self, scraper):
        """Com ``data_inicio`` igual a ``data_fim``, a consulta vai a ``/plenario/agenda/dia``, sem o mês."""
        _registrar("agenda/dia/20241031", "senado_sessoes/single_page")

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
        _registrar("agenda/mes/20161024", "senado_sessoes/requerimentos")

        df = scraper.raspar(data_inicio="2016-10-24", data_fim="2016-10-31")

        requerimentos = df["evento_origem_autor_requerimento"]
        assert len(requerimentos.iloc[0]) == 2
        assert requerimentos.iloc[1:].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_recesso(self, scraper):
        _registrar("agenda/mes/20250101", "senado_sessoes/no_results")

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
            _registrar(f"encontro/{codigo}/pauta", f"senado_sessoes_pauta/{codigo}")

        df = scraper.raspar(id_sessao=[273718, 162023])

        assert list(df.columns) == OutputSenadoSessoesPauta.colunas()
        assert df["id_sessao"].tolist() == df["codigo_encontro_legislativo"].tolist() == [273718, 162023]
        assert df["materia_legislativa_identificacao"].tolist() == ["PLN 19/2021", "PDL 88/2020"]
        assert df["itens_resultado"].map(len).tolist() == [0, 1]
        assert str(df["materia_legislativa_id_processo"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_dois_itens(self, scraper):
        _registrar("encontro/166454/pauta", "senado_sessoes_pauta/166454")

        df = scraper.raspar(id_sessao=166454)

        assert list(df.columns) == OutputSenadoSessoesPauta.colunas()
        assert df["codigo"].tolist() == [166472, 166475]
        assert df["materia_legislativa_identificacao"].tolist() == ["PL 949/2020", "PL 1128/2020"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_sessao_sem_pauta(self, scraper):
        """A sessão solene não tem pauta: a API responde 200 sem corpo."""
        _registrar("encontro/449578/pauta", "senado_sessoes_pauta/no_results")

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
            _registrar(f"encontro/{codigo}", f"senado_sessoes_detalhes/{codigo}")

        df = scraper.raspar(id_sessao=[70643, 39183])

        assert list(df.columns) == OutputSenadoSessoesDetalhes.colunas()
        assert df["id_sessao"].tolist() == df["codigo"].tolist() == [70643, 39183]
        assert df["tipo_situacao_nome"].tolist() == ["Encerrada", "Encerrada"]
        # A sessão de três dias tem um segmento por dia; as coleções saem sempre como lista.
        assert df["segmentos"].map(len).tolist() == [3, 0]
        assert df["itens_pauta"].map(len).tolist() == [7, 2]
        assert df["encontro_realizado_usos_palavra"].map(len).tolist() == [19, 8]
        assert df["encontro_realizado_codigo_encontro_legislativo"].tolist() == [70643, 39183]
        # A identificação dos itens vem com CRLF da API e sai com LF, também dentro da lista.
        assert "Projeto de Resolução nº 12, de 2017\n\n" in [item["identificacao"] for item in df["itens_pauta"][1]]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_sessao_nao_realizada(self, scraper):
        """Sem ``encontroRealizado``, as colunas dele ficam nulas, inclusive as listas."""
        _registrar("encontro/69472", "senado_sessoes_detalhes/69472")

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
        _registrar("encontro/273718", "senado_sessoes_detalhes/273718")
        registrar_erro_senado(f"{API}/encontro/99999999")

        with pytest.warns(UserWarning, match="1 de 2 valores de 'id_sessao' falharam"):
            df = scraper.raspar(id_sessao=[273718, 99999999])

        assert df["codigo"].tolist() == [273718]

    def test_no_results_lista_vazia(self, scraper):
        """O detalhe não tem resposta vazia (o código inexistente responde 404): a lista vazia não consulta."""
        df = scraper.raspar(id_sessao=[])

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesDetalhes.colunas()


class TestResultados:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesResultados(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_um_item_por_linha_com_a_sessao(self, scraper, mocker):
        """De 19/12/2024 a 31/01/2025: uma consulta por mês; a sessão de dois dias repete os itens em cada dia."""
        dormir = mocker.patch("time.sleep")
        _registrar("resultado/mes/20241219", "senado_sessoes_resultados/janela_01")
        _registrar("resultado/mes/20250101", "senado_sessoes_resultados/no_results")

        df = scraper.raspar(data_inicio="2024-12-19", data_fim="2025-01-31")

        assert list(df.columns) == OutputSenadoSessoesResultados.colunas()
        por_sessao = df.groupby(["codigo_sessao", "data_sessao"], sort=False).size()
        assert por_sessao.to_dict() == {(444467, "19/12/2024"): 1, (448189, "19/12/2024"): 8, (448189, "20/12/2024"): 8}
        assert df["descricao_deliberacao"].iloc[:3].tolist() == ["Não apreciado", "Apreciado", "Apreciado"]
        assert df["texto_resultado"].notna().all()
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_data_fim_corta_o_mes_com_data_dia_mes_ano(self, scraper):
        """A data vem em DD/MM/AAAA nas sessões novas, e o corte em ``data_fim`` a entende."""
        _registrar("resultado/mes/20241218", "senado_sessoes_resultados/corte")

        df = scraper.raspar(data_inicio="2024-12-18", data_fim="2024-12-19")

        assert df["data_sessao"].tolist() == ["18/12/2024"] * 4 + ["19/12/2024"] * 3

    @responses.activate(assert_all_requests_are_fired=True)
    def test_um_dia_vai_ao_resultado_do_dia(self, scraper):
        """Com ``data_inicio`` igual a ``data_fim``, a consulta vai a ``/plenario/resultado/{data}``, sem o mês."""
        _registrar("resultado/20241219", "senado_sessoes_resultados/dia")

        df = scraper.raspar(data_inicio="2024-12-19", data_fim="2024-12-19")

        assert list(df.columns) == OutputSenadoSessoesResultados.colunas()
        assert df["data_sessao"].eq("19/12/2024").all() and len(df) == 9

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_resultado(self, scraper):
        _registrar("resultado/mes/20230110", "senado_sessoes_resultados/single_page")

        df = scraper.raspar(data_inicio="2023-01-10", data_fim="2023-01-31")

        assert list(df.columns) == OutputSenadoSessoesResultados.colunas()
        item = df.iloc[0]
        assert item["codigo_sessao"] == 319936 and item["codigo_item"] == 319939
        assert item["indicador_deliberacao"] == "S"
        assert item["texto_resultado"].startswith("Resultado da matéria: Aprovado o Projeto.")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sessao_antiga_com_data_iso_e_sem_deliberacao(self, scraper):
        """Até 2018, a data vem em AAAA-MM-DD e o item, sem a deliberação."""
        _registrar("resultado/mes/20110428", "senado_sessoes_resultados/datas_iso")

        df = scraper.raspar(data_inicio="2011-04-28", data_fim="2011-04-30")

        assert df["data_sessao"].tolist() == ["2011-04-28"]
        assert df["indicador_deliberacao"].tolist() == ["0"] and df["texto_resultado"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_recesso(self, scraper):
        _registrar("resultado/mes/20250101", "senado_sessoes_resultados/no_results")

        df = scraper.raspar(data_inicio="2025-01-01", data_fim="2025-01-31")

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesResultados.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_periodo_na_lacuna_avisa(self, scraper):
        """De abril de 2017 a outubro de 2022 a API só manda os metadados: a consulta avisa e indica a pauta."""
        _registrar("resultado/mes/20221001", "senado_sessoes_resultados/lacuna")

        with pytest.warns(UserWarning, match="senado_sessoes_pauta"):
            df = scraper.raspar(data_inicio="2022-10-01", data_fim="2022-10-31")

        assert df.empty and list(df.columns) == OutputSenadoSessoesResultados.colunas()

    @pytest.mark.parametrize("periodo", [
        {"data_inicio": "2017-01-01", "data_fim": "2017-04-01"},
        {"data_inicio": "2022-10-31", "data_fim": "2022-12-31"},
        {"data_inicio": "2020-01-01"},
    ])
    def test_periodo_que_toca_a_lacuna_avisa(self, scraper, periodo):
        with pytest.warns(UserWarning, match="lacuna"):
            scraper._validar_parametros(**periodo)

    @pytest.mark.parametrize("periodo", [
        {"data_inicio": "2017-01-01", "data_fim": "2017-03-31"},
        {"data_inicio": "2022-11-01", "data_fim": "2022-12-31"},
    ])
    def test_periodo_fora_da_lacuna_nao_avisa(self, scraper, periodo):
        """Com ``filterwarnings = error``, qualquer aviso reprova."""
        scraper._validar_parametros(**periodo)

    def test_sem_periodo_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar()


@pytest.mark.parametrize(("classe", "caminho"), [
    (ScraperSenadoSessoesPauta, "encontro/99999999/pauta"), (ScraperSenadoSessoesDetalhes, "encontro/99999999"),
])
@responses.activate(assert_all_requests_are_fired=True)
def test_sessao_inexistente_levanta_erro(classe, caminho):
    """A API responde 404 ao código inexistente."""
    registrar_erro_senado(f"{API}/{caminho}")

    with pytest.raises(APIError, match="HTTP 404"):
        classe(debug=False).raspar(id_sessao=99999999)
