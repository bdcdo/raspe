"""Contratos offline das tabelas de sessões plenárias do Senado e do Congresso e das legislaturas.

Samples reais, de ``tests/fixtures/capture/senado_sessoes.py``.
"""


import pytest
import responses
from responses import matchers

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import (
    OutputSenadoLegislaturas,
    OutputSenadoSessoes,
    OutputSenadoSessoesCongresso,
    OutputSenadoSessoesDetalhes,
    OutputSenadoSessoesPauta,
    OutputSenadoSessoesProximas,
    OutputSenadoSessoesRealizadas,
    OutputSenadoSessoesResultados,
    OutputSenadoSessoesResultadosCongresso,
    OutputSenadoSessoesResumo,
)
from raspe.scrapers.senado_sessoes import (
    ScraperSenadoLegislaturas,
    ScraperSenadoSessoes,
    ScraperSenadoSessoesCongresso,
    ScraperSenadoSessoesDetalhes,
    ScraperSenadoSessoesPauta,
    ScraperSenadoSessoesProximas,
    ScraperSenadoSessoesRealizadas,
    ScraperSenadoSessoesResultados,
    ScraperSenadoSessoesResultadosCongresso,
    ScraperSenadoSessoesResumo,
)
from tests._helpers import amostra_api, registrar_api, registrar_erro_senado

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
    (ScraperSenadoSessoesResumo, "encontro/99999999/resumo"),
    (ScraperSenadoSessoesRealizadas, "encontro/99999999/resultado"),
])
@responses.activate(assert_all_requests_are_fired=True)
def test_sessao_inexistente_levanta_erro(classe, caminho):
    """A API responde 404 ao código inexistente."""
    registrar_erro_senado(f"{API}/{caminho}")

    with pytest.raises(APIError, match="HTTP 404"):
        classe(debug=False).raspar(id_sessao=99999999)


@pytest.mark.parametrize("classe", [ScraperSenadoSessoesDetalhes, ScraperSenadoSessoesResumo])
@responses.activate
def test_no_results_lista_vazia(classe):
    """O detalhe e o resumo não têm resposta vazia (o código inexistente responde 404): a lista vazia não consulta."""
    df = classe(debug=False).raspar(id_sessao=[])

    assert df.empty
    assert list(df.columns) == classe.schema_saida.colunas()


class TestAgendaCongresso:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesCongresso(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_uma_consulta_pelo_periodo(self, scraper):
        """O período vai inteiro no caminho, numa consulta só, com os dois dias inclusive."""
        _registrar("agenda/cn/20241201/20241231", "senado_sessoes_congresso/typical")

        df = scraper.raspar(data_inicio="2024-12-01", data_fim="2024-12-31")

        assert list(df.columns) == OutputSenadoSessoesCongresso.colunas()
        assert df["codigo_sessao"].tolist() == [440979, 444468, 444467, 449578]
        assert df["data"].tolist() == ["2024-12-12", "2024-12-18", "2024-12-19", "2024-12-20"]
        assert df["sigla_tipo_sessao"].tolist() == ["CNJ", "CNJ", "CNJ", "SOL"]
        assert df["codigo_tipo_sessao"].tolist() == [45, 45, 45, 44]
        assert str(df["codigo_tipo_sessao"].dtype) == "Int64"
        assert df["materias"].map(len).tolist() == [2, 2, 1, 0]
        assert df["feriado"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_um_dia_vai_a_agenda_do_dia(self, scraper):
        _registrar("agenda/cn/20241218", "senado_sessoes_congresso/single_page")

        df = scraper.raspar(data_inicio="2024-12-18", data_fim="2024-12-18")

        assert list(df.columns) == OutputSenadoSessoesCongresso.colunas()
        assert df["codigo_sessao"].tolist() == [444468]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_oradores_por_tipo_sempre_em_lista(self, scraper):
        _registrar("agenda/cn/20150825", "senado_sessoes_congresso/oradores")

        df = scraper.raspar(data_inicio="2015-08-25", data_fim="2015-08-25")

        (tipo,) = df["oradores"].iloc[0]
        assert tipo["DescricaoTipoOrador"] == "Oradores Inscritos"
        assert [orador["Ordem"] for orador in tipo["OradorSessao"]] == ["1", "2", "3"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_requerimento_em_lista(self, scraper):
        _registrar("agenda/cn/20260521", "senado_sessoes_congresso/requerimentos")

        df = scraper.raspar(data_inicio="2026-05-21", data_fim="2026-05-21")

        (requerimento,) = df["evento_origem_autor_requerimento"].iloc[0]
        assert requerimento["Origem"] == "Veto nº 51, de 2025"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_feriado_e_materias_vazias(self, scraper):
        """A sessão de 01/01/2023 cai no recesso; ``Materias`` vem como objeto vazio e sai lista vazia."""
        _registrar("agenda/cn/20230101", "senado_sessoes_congresso/feriado")

        df = scraper.raspar(data_inicio="2023-01-01", data_fim="2023-01-01")

        assert df["feriado"].tolist() == ["Recesso Parlamentar"]
        assert df["materias"].tolist() == [[]]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sessao_sem_evento(self, scraper):
        _registrar("agenda/cn/20130806", "senado_sessoes_congresso/sem_evento")

        df = scraper.raspar(data_inicio="2013-08-06", data_fim="2013-08-06")

        assert df["codigo_sessao"].tolist() == [4065]
        assert df[["local_sessao", "evento_descricao_evento", "evento_origem_autor_requerimento"]].isna().all().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_recesso(self, scraper):
        _registrar("agenda/cn/20250101/20250131", "senado_sessoes_congresso/no_results")

        df = scraper.raspar(data_inicio="2025-01-01", data_fim="2025-01-31")

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesCongresso.colunas()

    def test_sem_periodo_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_inicio"):
            scraper.raspar()


class TestResultadosCongresso:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesResultadosCongresso(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_dias(self, scraper, mocker):
        """Uma consulta por dia; o dia pedido volta em ``data_sessao``, a sessão sem itens dá linha."""
        mocker.patch("time.sleep")
        _registrar("resultado/cn/20241219", "senado_sessoes_resultados_congresso/single_page")
        _registrar("resultado/cn/20221128", "senado_sessoes_resultados_congresso/intervalo")

        df = scraper.raspar(data_sessao=["2024-12-19", "28/11/2022"])

        assert list(df.columns) == OutputSenadoSessoesResultadosCongresso.colunas()
        assert df["data_sessao"].tolist() == ["2024-12-19", "2022-11-28"]
        assert df["codigo_sessao"].tolist() == [444467, 25283]
        assert df["itens"].map(len).tolist() == [1, 0]
        assert df["legislatura_numero_legislatura"].tolist() == [57, 56]
        assert df["legislatura_data_inicio_intervalo"].notna().tolist() == [False, True]
        (item,) = df["itens"].iloc[0]
        assert item["IdentificacaoMateria"] == "CN PLN 26/2024"
        for lista in ("Avulsos", "DetalheVeto", "ItensResultado"):
            assert isinstance(item[lista], list), lista

    @responses.activate(assert_all_requests_are_fired=True)
    def test_pautas_de_2015_sem_codigo(self, scraper):
        """Em 2015 e 2016 os itens vêm por parte da sessão, e a sessão vem sem código nem legislatura."""
        _registrar("resultado/cn/20150428", "senado_sessoes_resultados_congresso/pautas")

        df = scraper.raspar(data_sessao="2015-04-28")

        assert df["codigo_sessao"].isna().all() and df["legislatura_codigo"].isna().all()
        assert df["itens"].tolist() == [[]]
        (parte,) = df["pautas"].iloc[0]
        assert isinstance(parte["Itens"], list) and parte["Itens"]
        assert all(isinstance(item["Avulsos"], list) for item in parte["Itens"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cedulas_e_lista_de_presenca(self, scraper):
        _registrar("resultado/cn/20230426", "senado_sessoes_resultados_congresso/lista_presenca")

        df = scraper.raspar(data_sessao="2023-04-26")

        assert df["lista_presenca"].iloc[0][0]["CodigoSessao"] == "25465"
        assert df["cedulas"].map(len).iloc[0] > 0
        assert df["continuacao_datas"].isna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sessao_em_duas_partes(self, scraper):
        _registrar("resultado/cn/20240528", "senado_sessoes_resultados_congresso/continuacao")

        df = scraper.raspar(data_sessao="2024-05-28")

        assert df["codigo_sessao"].tolist() == [26216, 26221]
        assert df["continuacao_datas"].iloc[0] is None
        assert len(df["continuacao_datas"].iloc[1]) == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_dia_na_lacuna_avisa(self, scraper):
        """02/05/2018 teve sessão (65620), mas a API não traz o resultado: sai sem linhas, com aviso."""
        _registrar("resultado/cn/20180502", "senado_sessoes_resultados_congresso/no_results")

        with pytest.warns(UserWarning, match=r"\['2018-05-02'\] cai nessa lacuna"):
            df = scraper.raspar(data_sessao="2018-05-02")

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesResultadosCongresso.colunas()

    def test_sem_dia_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data_sessao"):
            scraper.raspar()


class TestLegislaturas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoLegislaturas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_um_dia(self, scraper):
        """O dia em DD/MM/AAAA vai à rota em AAAAMMDD e volta em AAAA-MM-DD na coluna ``data``."""
        _registrar("legislatura/20241219", "senado_legislaturas/atual")

        df = scraper.raspar(data="19/12/2024")

        assert list(df.columns) == OutputSenadoLegislaturas.colunas()
        assert df[["data", "numero_legislatura", "data_fim", "data_eleicao"]].values.tolist() == [
            ["2024-12-19", 57, "2027-01-31", "2022-10-02"]
        ]
        assert df["sessoes_legislativas"].iloc[0][0] == {
            "NumeroSessaoLegislativa": "1", "TipoSessaoLegislativa": "Preparatória", "DataInicio": "2023-02-01",
            "DataFim": "2023-02-01",
        }

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_dias(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("legislatura/20241219", "senado_legislaturas/atual")
        _registrar("legislatura/19500101", "senado_legislaturas/antiga")

        df = scraper.raspar(data=["2024-12-19", "1950-01-01"])

        assert list(df.columns) == OutputSenadoLegislaturas.colunas()
        assert df["numero_legislatura"].tolist() == [57, 38]
        assert df["data"].tolist() == ["2024-12-19", "1950-01-01"]
        assert df["data_inicio"].tolist() == ["2023-02-01", "1946-09-23"]
        assert df["sessoes_legislativas"].map(len).tolist() == [7, 10]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_antes_da_primeira(self, scraper):
        _registrar("legislatura/18000101", "senado_legislaturas/no_results")

        df = scraper.raspar(data="1800-01-01")

        assert df.empty
        assert list(df.columns) == OutputSenadoLegislaturas.colunas()

    def test_sem_dia_e_recusado(self, scraper):
        with pytest.raises(ValidationError, match="data"):
            scraper.raspar()


class TestResumo:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesResumo(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_sessoes(self, scraper, mocker):
        mocker.patch("time.sleep")
        for codigo in (449578, 550743):
            _registrar(f"encontro/{codigo}/resumo", f"senado_sessoes_resumo/{codigo}")

        df = scraper.raspar(id_sessao=[449578, 550743])

        assert list(df.columns) == OutputSenadoSessoesResumo.colunas()
        assert df["id_sessao"].tolist() == df["codigo"].tolist() == [449578, 550743]
        assert df["casa_legislativa_sigla"].tolist() == ["CN", "SF"]
        assert df["encontro_realizado_partes"].map(len).tolist() == [0, 1]
        assert df["encontro_realizado_membros_mesa"].map(len).tolist() == [1, 2]
        assert str(df["encontro_realizado_evento_inicio_codigo_operador"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_login_do_operador_como_a_api_manda(self, scraper):
        """O login vem como a API o publica; no sample, o que é CPF foi trocado pelo fictício."""
        _registrar("encontro/550743/resumo", "senado_sessoes_resumo/550743")

        df = scraper.raspar(id_sessao=550743)

        sessao = df.iloc[0]
        assert sessao["encontro_realizado_evento_inicio_login_operador"] == "00000000000"
        assert sessao["encontro_realizado_evento_inicio_nome_operador"] == "Luana Santos de Oliveira"
        (membro, _) = sessao["encontro_realizado_membros_mesa"]
        assert membro["tipoCargo"]["descricao"] == "PRESIDENTE"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_realizada_sem_mesa(self, scraper):
        _registrar("encontro/83239/resumo", "senado_sessoes_resumo/83239")

        df = scraper.raspar(id_sessao=83239)

        assert df["encontro_realizado_membros_mesa"].tolist() == [[]]
        assert df["encontro_realizado_evento_inicio_login_operador"].tolist() == ["gsdourado"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_nao_realizada_sem_o_registro_da_realizada(self, scraper):
        _registrar("encontro/69472/resumo", "senado_sessoes_resumo/69472")

        df = scraper.raspar(id_sessao=69472)

        assert df["realizado"].tolist() == ["false"]
        colunas = ["encontro_realizado_codigo", "encontro_realizado_partes", "encontro_realizado_membros_mesa"]
        assert df[colunas].isna().all().all()


class TestRealizadas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesRealizadas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_de_sessoes(self, scraper, mocker):
        mocker.patch("time.sleep")
        for codigo in (449578, 448189):
            _registrar(f"encontro/{codigo}/resultado", f"senado_sessoes_realizadas/{codigo}")

        df = scraper.raspar(id_sessao=[449578, 448189])

        assert list(df.columns) == OutputSenadoSessoesRealizadas.colunas()
        assert df["id_sessao"].tolist() == df["codigo_encontro_legislativo"].tolist() == [449578, 448189]
        assert df["num_encontro"].tolist() == [17, 187]
        assert df["usos_palavra"].map(len).tolist() == [2, 2]
        assert df["itens_pauta"].map(len).tolist() == [0, 2]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_listas_de_cada_item_sempre_listas(self, scraper):
        _registrar("encontro/448189/resultado", "senado_sessoes_realizadas/448189")

        df = scraper.raspar(id_sessao=448189)

        itens = df["itens_pauta"].iloc[0]
        assert [(len(i["itensResultado"]), len(i["usosPalavra"]), len(i["itensDiscussao"])) for i in itens] == [
            (2, 2, 1), (2, 2, 2)
        ]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_usos_da_palavra_e_eventos_verificados(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("encontro/83239/resultado", "senado_sessoes_realizadas/83239")
        _registrar("encontro/70961/resultado", "senado_sessoes_realizadas/70961")

        df = scraper.raspar(id_sessao=[83239, 70961])

        assert df["usos_palavra"].map(len).tolist() == [0, 2]
        assert df["evento_inicio_ind_verificado"].isna().tolist() == [True, False]
        assert df.loc[1, "evento_inicio_ind_verificado"] == "S"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_sessao_nao_realizada(self, scraper):
        """A sessão não realizada: a API responde 200 sem corpo."""
        _registrar("encontro/69472/resultado", "senado_sessoes_realizadas/no_results")

        df = scraper.raspar(id_sessao=69472)

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesRealizadas.colunas()


class TestProximas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoSessoesProximas(debug=False)

    @staticmethod
    def _registrar(corpo: bytes, tipo: str = "text/calendar") -> None:
        # A API responde 406 ao pedido só de JSON: a tabela pede o iCal.
        responses.add(
            responses.GET, f"{API}/agenda/atual/iCal", body=corpo, content_type=tipo,
            match=[matchers.query_param_matcher({}),
                   matchers.header_matcher({"Accept": "text/calendar, application/json"})],
        )

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_um_evento_por_linha(self, scraper):
        self._registrar(amostra_api("senado_sessoes_proximas/typical.ics"))

        df = scraper.raspar()

        assert list(df.columns) == OutputSenadoSessoesProximas.colunas()
        assert df["uid"].tolist() == [607290]
        linha = df.iloc[0]
        assert (linha["dtstart"], linha["dtend"], linha["organizer"]) == ("20270105T093000", "20270105T133000", "CN")
        assert linha["summary"] == "Sessão solene  às 9:30h."
        # A linha dobrada no meio do texto volta inteira, com o espaço que vinha antes da dobra, e os escapes
        # (\n, \,) viram o caractere.
        assert "receber o compromisso e dar posse" in linha["description"]
        assert linha["description"].startswith("Dia: terça-feira, 9 horas  e 30 minutos\n\nLocal: Plenário d")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_corpo_vazio(self, scraper):
        """A agenda sem eventos vem com 200 e corpo vazio (o iCal das comissões, no recesso de dezembro de 2026)."""
        self._registrar(b"")

        df = scraper.raspar()

        assert df.empty
        assert list(df.columns) == OutputSenadoSessoesProximas.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_corpo_que_nao_e_calendario_levanta_erro(self, scraper):
        self._registrar(b"<html><body>Em manuten\xc3\xa7\xc3\xa3o</body></html>", tipo="text/html")

        with pytest.raises(APIError, match="não é um calendário iCal"):
            scraper.raspar()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_corpo_fora_de_utf8_levanta_erro(self, scraper):
        self._registrar("<html>Em manutenção</html>".encode("latin-1"), tipo="text/html")

        with pytest.raises(APIError, match="não é um calendário iCal"):
            scraper.raspar()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_calendario_com_bom_e_lido(self, scraper):
        self._registrar(b"\xef\xbb\xbf" + amostra_api("senado_sessoes_proximas/typical.ics"))

        assert scraper.raspar()["uid"].tolist() == [607290]
