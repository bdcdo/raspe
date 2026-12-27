"""Base declarativa das tabelas das APIs (:mod:`raspe.api_scraper`), fora dos contratos por tabela."""

import json
from datetime import date
from typing import Any

import pandas as pd
import pytest
import requests
import responses
from pydantic import Field, model_validator
from responses import matchers

from raspe import api_scraper
from raspe.api_scraper import (
    API_CAMARA,
    API_SENADO_ADM,
    APIScraper,
    Rota,
    SenadoAdmAPIScraper,
    SenadoAPIScraper,
    _meses,
    achatar,
    ler_ical,
    nome_de_coluna,
)
from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.base import (
    Dia,
    FormatoCsvMixin,
    InputBase,
    IntervaloDatasMixin,
    OutputBase,
    OutputRaiz,
    PesquisaOpcionalMixin,
    _aceita_nulo,
    campos_de_dia,
    validar_entrada,
)
from raspe.schemas.documentacao import descobrir_raspadores
from raspe.scrapers.camara_votacoes import ScraperCamaraOrientacoes, ScraperCamaraVotos
from tests._helpers import amostra_api, registrar_404_senado_adm

URL_VOTOS = "https://dadosabertos.camara.leg.br/api/v2/votacoes/1713431-120/votos"


@pytest.mark.parametrize(
    ("chave", "coluna"),
    [
        ("dataHoraRegistro", "data_hora_registro"),
        ("siglaUF", "sigla_uf"),
        ("deputado_", "deputado"),
        ("CodigoParlamentar", "codigo_parlamentar"),
        ("id", "id"),
        ("urlWebSite", "url_web_site"),
    ],
)
def test_nome_de_coluna(chave, coluna):
    assert nome_de_coluna(chave) == coluna


def test_achatar_poe_prefixo_no_objeto_aninhado_e_deixa_a_lista():
    item = {"tipoVoto": "Sim", "deputado_": {"id": 1, "siglaUf": "SP"}, "temas": [{"cod": 1}], "nulo": None}
    assert achatar(item) == {
        "tipo_voto": "Sim", "deputado_id": 1, "deputado_sigla_uf": "SP", "temas": [{"cod": 1}], "nulo": None
    }


def _votos_sem(campo: str, quantos: int) -> bytes:
    """Votos de 1713431-120 com ``campo`` tirado do deputado dos ``quantos`` primeiros itens."""
    corpo = json.loads(amostra_api("camara_votos/votacao_01.json"))
    for item in corpo["dados"][:quantos]:
        del item["deputado_"][campo]
    return json.dumps(corpo).encode()


@responses.activate
def test_campo_obrigatorio_ausente_em_parte_dos_itens_avisa():
    """Campo que o schema declara sem nulo e some da resposta não vira coluna vazia: o item sai, com aviso."""
    responses.add(responses.GET, URL_VOTOS, body=_votos_sem("nome", 2))

    with pytest.warns(UserWarning, match=r"2 de 44 itens não puderam ser lidos .*deputado_nome"):
        df = ScraperCamaraVotos(debug=False).raspar(id_votacao="1713431-120")

    assert len(df) == 42


@responses.activate
def test_campo_obrigatorio_ausente_em_todos_os_itens_levanta():
    responses.add(responses.GET, URL_VOTOS, body=_votos_sem("nome", 44))

    with pytest.raises(ScraperError, match="nenhuma das 1 páginas baixadas rendeu resultados"):
        ScraperCamaraVotos(debug=False).raspar(id_votacao="1713431-120")


@responses.activate
def test_campo_que_aceita_nulo_pode_faltar():
    responses.add(responses.GET, URL_VOTOS, body=_votos_sem("email", 44))

    df = ScraperCamaraVotos(debug=False).raspar(id_votacao="1713431-120")

    assert len(df) == 44
    assert df["deputado_email"].isna().all()


def test_colunas_do_parser_sao_as_do_schema_sem_as_de_id():
    assert ScraperCamaraOrientacoes.colunas == [
        "orientacao_voto", "cod_tipo_lideranca", "sigla_partido_bloco", "cod_partido_bloco", "uri_partido_bloco"
    ]
    assert ScraperCamaraOrientacoes.parametros_lidos() == {"id_votacao"}


def test_calendario_ano_com_filtro_que_dispensa_o_periodo_nao_tira_data_fim_de_outro_ano():
    """Sem janelas (o filtro dispensa o período), a consulta de 2015 a 2024 não pode ir sem ``dataFim``."""
    classe = type("MesmoAnoLivre", (APIScraper,), {
        "nome": "X", "api_raiz": API_CAMARA, "coluna_id": "id", "schema_entrada": _InputSintetico,
        "rotas": {"id_senador": Rota("/x/{id}", filtros={"data_inicio": "di", "data_fim": "df"}, calendario="ano",
                                     coluna_data="data", dispensam_periodo=("id_senador",))},
    })
    scraper = classe(debug=False)
    query = scraper._set_query_base(**scraper._validar_parametros(
        id_senador=1, data_inicio="2015-01-01", data_fim="2024-12-31"
    ))
    assert query == {"di": "2015-01-01", "df": "2025-01-01"}


class _SaidaCamara(OutputRaiz):
    id: int = Field(description="Id.", examples=[1])
    data_hora_inicio: str = Field(description="Início.", examples=["2024-01-01"])


@responses.activate
def test_contagem_do_total_com_coluna_id_composta_usa_as_colunas_do_schema():
    """Dois registros com o mesmo id e dias diferentes são dois, como o X-Total-Count diz: sem aviso."""

    classe = type("Composta", (APIScraper,), {
        "nome": "X", "api_raiz": API_CAMARA, "coluna_id": ("id", "data_hora_inicio"), "schema_saida": _SaidaCamara,
        "rotas": {None: Rota("/x", paginada=True)},
    })
    responses.add(responses.GET, API_CAMARA + "/x", headers={"X-Total-Count": "2"}, json={"dados": [
        {"id": 1, "dataHoraInicio": "2024-01-01"}, {"id": 1, "dataHoraInicio": "2024-01-02"},
    ]})

    df = classe(debug=False).raspar()

    assert df["data_hora_inicio"].tolist() == ["2024-01-01", "2024-01-02"]


def test_rota_com_coluna_data_que_divide_o_periodo_exige_coluna_id():
    """Sem ``coluna_id``, a votação do dia seguinte, que entra em duas janelas, sairia repetida."""
    with pytest.raises(TypeError, match="exige 'coluna_id'"):
        type("SemColunaId", (APIScraper,), {
            "nome": "X", "api_raiz": API_CAMARA,
            "rotas": {None: Rota("/x", filtros={"data_fim": "dataFim"}, meses_por_consulta=3, coluna_data="data")},
        })


# --- Recursos que as rotas do Senado pedem (tabelas sintéticas) ---------------------------------------------

class _InputSintetico(IntervaloDatasMixin):
    """Entrada das tabelas sintéticas abaixo."""

    id_senador: int | list[int] | None = Field(default=None, description="Senador.", examples=[5672])
    materia: str | list[str] | None = Field(default=None, description="Matéria.", examples=["PEC 45/2019"])
    sigla: str | None = Field(default=None, description="Sigla.", examples=["PEC"])


class _OutputSintetico(OutputRaiz):
    """Saída das tabelas sintéticas abaixo."""

    id_senador: int | None = Field(description="Senador pedido.", examples=[5672])
    materia: str | None = Field(description="Matéria pedida.", examples=["PEC 45/2019"])
    codigo: int = Field(description="Código, que o XML convertido manda como texto.", examples=[1])
    data: str | None = Field(description="Dia e hora.", examples=["2024-12-10T14:00:00"])
    votos: list[dict[str, Any]] = Field(description="Votos.", examples=[[]])


class _Senado(SenadoAPIScraper):
    nome = "SENADO_SINTETICO"
    schema_entrada = _InputSintetico
    schema_saida = _OutputSintetico
    registros = ("*", "Votacoes", "Votacao")
    listas = {"Votos": "Voto"}
    coluna_id = "codigo"
    rotas = {
        None: Rota(
            "/votacao/{data_inicio}/{data_fim}", formato_data="%Y%m%d", coluna_data="data",
            filtros={"sigla": "sigla"},
        ),
        "id_senador": Rota(
            "/votacao", filtros={"id_senador": "codigoParlamentar", "data_inicio": "dataInicio", "data_fim": "dataFim"},
            meses_por_consulta=12, exige_periodo=True, dispensam_periodo=("id_senador",),
        ),
        "materia": Rota(
            "/materia/{sigla}/{numero}/{ano}", padrao_id=r"(?P<sigla>[A-Z]+) (?P<numero>\d+)/(?P<ano>\d{4})"
        ),
    }


def _corpo(*votacoes: dict[str, Any]) -> dict[str, Any]:
    """Resposta no formato do XML convertido: uma votação vira objeto, nenhuma some."""
    if not votacoes:
        return {"VotacoesComissao": {"Metadados": {"Versao": "1"}}}
    lista: Any = votacoes[0] if len(votacoes) == 1 else list(votacoes)
    return {"VotacoesComissao": {"Metadados": {"Versao": "1"}, "Votacoes": {"Votacao": lista}}}


SENADO = "https://legis.senado.leg.br/dadosabertos"


class _Adm(SenadoAdmAPIScraper):
    nome = "SENADO_ADM_SINTETICO"
    schema_entrada = _InputSintetico
    schema_saida = _OutputSintetico
    rotas = {"id_senador": Rota("/v1/senadores/{id}")}


class TestAPIAdministrativa:
    """A API administrativa tem outra raiz e embrulha a lista em ``data``, ao lado de ``statusCode`` e ``msg``."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_le_os_registros_de_data(self):
        responses.add(responses.GET, API_SENADO_ADM + "/v1/senadores/5012",
                      json={"statusCode": 200, "msg": "OK", "data": [{"codigo": 1, "data": "2024-12-10", "votos": []}]})

        df = _Adm(debug=False).raspar(id_senador=5012)

        assert df[["id_senador", "codigo", "data"]].values.tolist() == [[5012, 1, "2024-12-10"]]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_status_de_erro_na_resposta_levanta(self, mocker):
        """O 5xx no corpo é repetido como o HTTP 5xx; depois da última tentativa, levanta com a ``msg``."""
        espera = mocker.patch("time.sleep")
        responses.add(responses.GET, API_SENADO_ADM + "/v1/senadores/5012",
                      json={"statusCode": 500, "msg": "Erro ao gerar dados", "data": None})
        scraper = _Adm(debug=False)

        with pytest.raises(APIError, match="statusCode 500: Erro ao gerar dados"):
            scraper.raspar(id_senador=5012)

        assert len(responses.calls) == scraper.max_retries
        assert espera.call_count == scraper.max_retries - 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_status_5xx_no_corpo_e_repetido_ate_vir_o_dado(self, mocker):
        mocker.patch("time.sleep")
        url = API_SENADO_ADM + "/v1/senadores/5012"
        responses.add(responses.GET, url, json={"statusCode": 503, "msg": "Indisponível", "data": None})
        responses.add(responses.GET, url, json={"statusCode": 200, "data": [{"codigo": 1, "votos": []}]})

        df = _Adm(debug=False).raspar(id_senador=5012)

        assert df["codigo"].tolist() == [1] and len(responses.calls) == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_com_status_5xx_no_corpo_e_repetido(self, mocker):
        """O erro da rota CSV vem em JSON; o CSV que veio certo não passa pela leitura do JSON."""
        mocker.patch("time.sleep")
        ler_json = mocker.spy(api_scraper, "exigir_json")
        _registrar_csv('{"statusCode": 500, "msg": "Erro ao gerar dados"}', tipo="application/json")
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n"1";"2";"A";"S"\n')

        df = _AdmCsv(debug=False).raspar(formato="csv")

        assert df["codigo"].tolist() == [1] and len(responses.calls) == 2
        assert ler_json.call_count == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_status_4xx_no_corpo_nao_e_repetido(self):
        responses.add(responses.GET, API_SENADO_ADM + "/v1/senadores/5012",
                      json={"statusCode": 404, "msg": "Senador não encontrado", "data": []})

        with pytest.raises(APIError, match="statusCode 404: Senador não encontrado"):
            _Adm(debug=False).raspar(id_senador=5012)
        assert len(responses.calls) == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_404_sem_corpo_e_consulta_sem_registros_e_com_corpo_e_erro(self):
        """O ano sem despesas responde 404 sem corpo; a rota inexistente, 404 com a explicação."""
        registrar_404_senado_adm(API_SENADO_ADM + "/v1/senadores/1")
        responses.add(responses.GET, API_SENADO_ADM + "/v1/senadores/2", status=404,
                      json={"title": "Not Found", "status": 404, "detail": "No static resource."})
        scraper = _Adm(debug=False)
        scraper._total_esperado = 50  # o total da consulta anterior não vaza para esta

        df = scraper.raspar(id_senador=1)

        assert df.empty and list(df.columns) == _OutputSintetico.colunas()
        assert scraper._total_esperado is None
        with pytest.raises(APIError, match="HTTP 404"):
            scraper.raspar(id_senador=2)


_META_XML = {"noNamespaceSchemaLocation": "x.xsd", "Metadados": {"Versao": "1"}}


class _ListaXML(_Senado):
    registros = ("*", "*", "*")



class TestSenado:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_datas_no_caminho_no_formato_da_rota_e_ate_o_dia_seguinte(self):
        """A data final vai no caminho, em AAAAMMDD e um dia depois; o corte pela coluna conta só o dia."""
        responses.add(responses.GET, SENADO + "/votacao/20241210/20241213", json=_corpo(
            {"Codigo": "1", "Data": "2024-12-10T14:00:00", "Votos": {"Voto": [{"a": 1}, {"a": 2}]}},
            {"Codigo": "2", "Data": "2024-12-12T23:59:00", "Votos": {"Voto": {"a": 3}}},
            {"Codigo": "3", "Data": "2024-12-13T10:00:00"},
        ), match=[matchers.query_param_matcher({})])

        df = _Senado(debug=False).raspar(data_inicio="2024-12-10", data_fim="2024-12-12")

        assert df["codigo"].tolist() == [1, 2]
        assert str(df["codigo"].dtype) == "Int64"
        assert df["votos"].tolist() == [[{"a": 1}, {"a": 2}], [{"a": 3}]]
        assert list(df.columns) == _OutputSintetico.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_calendario_mes_uma_consulta_por_mes_cortada_em_data_fim(self, mocker):
        """A rota só recebe o início e vai até o fim do mês dele: uma consulta por mês do calendário.

        ``data_fim`` não vai à API: o corte pela coluna tira o que passa dela, e ``coluna_id``, a repetição.
        """
        mocker.patch("time.sleep")

        class _PorMes(_Senado):
            rotas = {None: Rota(
                "/agenda/mes/{data_inicio}", formato_data="%Y%m%d", calendario="mes", coluna_data="data",
                exige_periodo=True,
            )}

        responses.add(responses.GET, SENADO + "/agenda/mes/20241115", json=_corpo(
            {"Codigo": "1", "Data": "2024-11-20"}, {"Codigo": "2", "Data": "2024-11-30T10:00:00"},
        ), match=[matchers.query_param_matcher({})])
        responses.add(responses.GET, SENADO + "/agenda/mes/20241201", json=_corpo(
            {"Codigo": "2", "Data": "2024-11-30T10:00:00"}, {"Codigo": "3", "Data": "2024-12-10T18:00:00"},
            {"Codigo": "4", "Data": "2024-12-11"},
        ), match=[matchers.query_param_matcher({})])

        df = _PorMes(debug=False).raspar(data_inicio="2024-11-15", data_fim="2024-12-10")

        assert df["codigo"].tolist() == [1, 2, 3]
        # data_fim é lido pela base, e não pela API: conta entre os parâmetros lidos (paridade com o schema).
        assert _PorMes.parametros_lidos() == {"data_inicio", "data_fim"}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_corte_pela_coluna_aceita_dia_mes_ano_e_recusa_outro_formato(self):
        """A mesma coluna do Senado traz YYYY-MM-DD e DD/MM/YYYY; vazia, a linha sai; outro formato para a coleta."""

        class _PorDia(_Senado):
            rotas = {None: Rota(
                "/agenda/mes/{data_inicio}", formato_data="%Y%m%d", calendario="mes", coluna_data="data",
            )}

        responses.add(responses.GET, SENADO + "/agenda/mes/20241110", json=_corpo(
            {"Codigo": "1", "Data": "09/11/2024"}, {"Codigo": "2", "Data": "10/11/2024"},
            {"Codigo": "3", "Data": "2024-11-12T10:00:00"}, {"Codigo": "4", "Data": "13/11/2024"},
            {"Codigo": "6", "Data": ""},
        ))
        responses.add(
            responses.GET, SENADO + "/agenda/mes/20241101", json=_corpo(
                {"Codigo": "5", "Data": "12 nov 2024"}, {"Codigo": "7", "Data": "11/13/2024"},
            )
        )

        df = _PorDia(debug=False).raspar(data_inicio="2024-11-10", data_fim="2024-11-12")

        assert df["codigo"].tolist() == [2, 3]
        assert df["data"].tolist() == ["10/11/2024", "2024-11-12T10:00:00"]  # a coluna sai como a API a manda
        with pytest.raises(APIError, match=r"nem em DD/MM/YYYY: \['12 nov 2024', '11/13/2024'\]"):
            _PorDia(debug=False).raspar(data_inicio="2024-11-01", data_fim="2024-11-30")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_coluna_id_composta_tira_so_a_linha_repetida_inteira(self, mocker):
        """O registro de dois dias vem uma vez por dia, com o mesmo código: a chave composta guarda os dois dias.

        A repetição entre janelas (o mesmo código e o mesmo dia) sai.
        """
        mocker.patch("time.sleep")

        class _PorDia(_Senado):
            coluna_id = ("codigo", "data")
            rotas = {None: Rota(
                "/agenda/mes/{data_inicio}", formato_data="%Y%m%d", calendario="mes", coluna_data="data",
            )}

        responses.add(responses.GET, SENADO + "/agenda/mes/20241130", json=_corpo(
            {"Codigo": "1", "Data": "2024-11-30"},
        ))
        responses.add(responses.GET, SENADO + "/agenda/mes/20241201", json=_corpo(
            {"Codigo": "1", "Data": "2024-11-30"}, {"Codigo": "1", "Data": "2024-12-01"},
        ))

        df = _PorDia(debug=False).raspar(data_inicio="2024-11-30", data_fim="2024-12-01")

        assert df["codigo"].tolist() == [1, 1]
        assert df["data"].tolist() == ["2024-11-30", "2024-12-01"]

    @pytest.mark.parametrize("coluna_id", [(), ("codigo", "id_senador"), ("codigo", "dta")],
                             ids=["vazia", "com_id_de_rota", "fora_do_schema"])
    def test_coluna_id_que_o_parser_nao_le_e_recusada(self, coluna_id):
        with pytest.raises(TypeError, match="'coluna_id' precisa de colunas do schema de saída"):
            type("ColunaIdRuim", (_Senado,), {"coluna_id": coluna_id})

    @responses.activate(assert_all_requests_are_fired=True)
    def test_corpo_vazio_so_e_busca_vazia_na_rota_que_o_declara(self):
        class _CorpoVazio(_Senado):
            rotas = {**_Senado.rotas, "id_senador": Rota("/senador/{id}", corpo_vazio_sem_registros=True)}

        responses.add(responses.GET, SENADO + "/senador/1", body=b"")
        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", body=b"")
        scraper = _CorpoVazio(debug=False)
        scraper._total_esperado = 50  # o total de uma consulta anterior não pode valer para esta

        vazio = scraper.raspar(id_senador=1)
        assert vazio.empty and list(vazio.columns) == _OutputSintetico.colunas()
        with pytest.raises(APIError, match="não é JSON"):
            scraper.raspar(materia="PEC 45/2019")
        with pytest.raises(TypeError, match="não vale na rota paginada"):
            Rota("/x", paginada=True, corpo_vazio_sem_registros=True)

    def test_data_fim_que_nao_vai_a_api_fora_de_calendario_e_recusada(self):
        with pytest.raises(ValidationError, match=r"não aceita \['data_fim'\]"):
            _Senado(debug=False).raspar(materia="PEC 45/2019", data_fim="2024-12-10")

    def test_calendario_sem_data_fim_na_api_exige_coluna_data(self):
        with pytest.raises(TypeError, match="não manda 'data_fim' à API precisa de 'coluna_data'"):
            Rota("/agenda/mes/{data_inicio}", calendario="mes")
        # Mandando data_fim à API, o corte local não é preciso.
        assert not Rota("/x/{data_inicio}/{data_fim}", calendario="mes").corta_data_fim

    def test_calendario_com_meses_por_consulta_e_recusado(self):
        with pytest.raises(TypeError, match="declare só um"):
            Rota("/x", filtros={"data_inicio": "di", "data_fim": "df"}, calendario="ano", meses_por_consulta=1)

    @pytest.mark.parametrize("rota", [
        {"caminho": "/x/{data_inicio}/{data_fim}", "calendario": "ano"},
        {"caminho": "/x", "filtros": {"data_inicio": "di", "data_fim": "df"}, "calendario": "mes"},
    ], ids=["ano_no_caminho", "mes_na_query"])
    def test_calendario_com_coluna_data_que_manda_data_fim_fora_da_query_anual_e_recusado(self, rota):
        """O dia seguinte ao fim da janela (01/01 do ano seguinte, 01 do mês seguinte) sairia da janela do calendário.

        Só a query anual pode ir sem data_fim na janela de 31/12; no caminho, ia ``None``.
        """
        with pytest.raises(TypeError, match="'data_fim' só vai à API na query da rota 'ano'"):
            Rota(coluna_data="data", **rota)

    @pytest.mark.parametrize("valor", [True, "mês", "dia"])
    def test_calendario_com_outro_valor_e_recusado(self, valor):
        with pytest.raises(TypeError, match="'calendario' é 'ano', 'mes' ou None"):
            Rota("/x", calendario=valor)

    def test_meses_do_calendario_sem_limite_do_pandas(self):
        assert _meses("2024-11-15", "2025-02-03") == [
            ("2024-11-01", "2024-11-30"), ("2024-12-01", "2024-12-31"), ("2025-01-01", "2025-01-31"),
            ("2025-02-01", "2025-02-28"),
        ]
        assert _meses("2999-12-01", "3000-01-01")[-1] == ("3000-01-01", "3000-01-31")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_registro_unico_e_colecao_vazia(self):
        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json=_corpo({"Codigo": "7", "Data": None}))
        responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json=_corpo())
        scraper = _Senado(debug=False)

        df = scraper.raspar(materia="PEC 45/2019")
        assert df["codigo"].tolist() == [7]
        assert df["materia"].tolist() == ["PEC 45/2019"]
        assert df["votos"].tolist() == [[]]

        vazio = scraper.raspar(materia="PL 1/2020")
        assert vazio.empty and list(vazio.columns) == _OutputSintetico.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_grupo_de_padrao_id_mantem_a_barra_no_caminho(self):
        """A barra casada por um grupo separa trechos do caminho; o resto do grupo segue codificado."""

        class _Listas(_Senado):
            rotas = {"materia": Rota("/{lista}", padrao_id=r"(?P<lista>[a-z]+(?:/[a-z ]+)+)")}

        responses.add(responses.GET, SENADO + "/plenario/lista/tipos", json=_corpo({"Codigo": "7"}))
        responses.add(responses.GET, SENADO + "/processo/tipos%20autor", json=_corpo({"Codigo": "8"}))
        scraper = _Listas(debug=False)

        assert scraper.raspar(materia="plenario/lista/tipos")["codigo"].tolist() == [7]
        assert scraper.raspar(materia="processo/tipos autor")["codigo"].tolist() == [8]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_estrela_nao_conta_os_metadados_do_xml_convertido(self):
        """``("*", "*", "*")`` lê ``Lista* > coleção > item``; sem a coleção, a lista está vazia."""
        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json={
            "ListaTipos": {**_META_XML, "Tipos": {"Tipo": [{"Codigo": "7"}, {"Codigo": "8"}]}}
        })
        responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json={"ListaTipos": _META_XML})
        scraper = _ListaXML(debug=False)

        assert scraper.raspar(materia="PEC 45/2019")["codigo"].tolist() == [7, 8]
        assert scraper.raspar(materia="PL 1/2020").empty

    @pytest.mark.parametrize("lista", [
        {**_META_XML, "Tipos": {"Tipo": {"Codigo": "7"}}, "Outros": {"Tipo": {"Codigo": "8"}}},
        {**_META_XML, "Mensagem": ""},
        {"noNamespaceSchemaLocation": "x.xsd"},
    ], ids=["duas_colecoes", "texto_no_lugar_da_colecao", "sem_metadados"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_estrela_recusa_o_que_nao_e_uma_colecao_so(self, lista):
        responses.add(responses.GET, SENADO + "/materia/PL/2/2020", json={"ListaTipos": lista})

        with pytest.raises(APIError, match=r"não traz os registros em \* > \* > \*"):
            _ListaXML(debug=False).raspar(materia="PL 2/2020")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_prefixo_sobe_os_campos_antes_das_listas(self):
        """Os campos do objeto sobem sem prefixo, e a lista embrulhada dentro dele é desembrulhada."""

        class _SemPrefixo(_Senado):
            sem_prefixo = ("Identificacao",)

        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json=_corpo(
            {"Identificacao": {"Codigo": "7", "Votos": {"Voto": {"a": 1}}}, "Data": None},
        ))
        responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json=_corpo(
            {"Identificacao": {"Codigo": "8"}, "Codigo": "9"},
        ))
        responses.add(responses.GET, SENADO + "/materia/PL/2/2020", json=_corpo(
            {"Identificacao": [{"Codigo": "8"}, {"Codigo": "9"}]},
        ))
        scraper = _SemPrefixo(debug=False)

        df = scraper.raspar(materia="PEC 45/2019")
        assert df["codigo"].tolist() == [7]
        assert df["votos"].tolist() == [[{"a": 1}]]

        with pytest.raises(APIError, match=r"'Identificacao' de um registro de .* repete os campos \['Codigo'\]"):
            scraper.raspar(materia="PL 1/2020")
        with pytest.raises(APIError, match=r"'Identificacao' de um registro de .* não é um objeto"):
            scraper.raspar(materia="PL 2/2020")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_explodir_da_um_registro_por_item_com_os_campos_de_fora(self):
        """Cada parte da votação vira registro, com o código da votação; votação sem partes não dá linha."""

        class _Explodido(_Senado):
            explodir = ("Partes", "Parte")
            coluna_id = None  # as partes repetem o código da votação

        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json=_corpo(
            {"Codigo": "7", "Partes": {"Parte": [{"Data": "a", "Votos": {"Voto": {"x": 1}}}, {"Data": "b"}]}},
            {"Codigo": "8", "Partes": {"Parte": {"Data": "c"}}},
            {"Codigo": "9"},
        ))
        responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json=_corpo(
            {"Codigo": "7", "Partes": {"Parte": [{"Codigo": "1"}]}},
        ))
        responses.add(responses.GET, SENADO + "/materia/PL/2/2020", json=_corpo(
            {"Codigo": "7", "Partes": {"Parte": ["texto"]}},
        ))
        scraper = _Explodido(debug=False)

        df = scraper.raspar(materia="PEC 45/2019")
        assert df["codigo"].tolist() == [7, 7, 8]
        assert df["data"].tolist() == ["a", "b", "c"]
        # As listas do item saem desembrulhadas.
        assert df["votos"].tolist() == [[{"x": 1}], [], []]

        with pytest.raises(APIError, match=r"um item de 'Partes' de um registro de .* repete os campos \['Codigo'\]"):
            scraper.raspar(materia="PL 1/2020")
        with pytest.raises(APIError, match=r"um item de 'Partes' de um registro de .* não é um objeto"):
            scraper.raspar(materia="PL 2/2020")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_explodir_lista_sem_embrulho(self):
        """Com chave ``None``, a lista é o próprio campo, e o item único chega como objeto."""

        class _Explodido(_Senado):
            explodir = ("Partes", None)
            coluna_id = None

        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json=_corpo(
            {"Codigo": "7", "Partes": [{"Data": "a"}, {"Data": "b"}]},
            {"Codigo": "8", "Partes": {"Data": "c"}},
            {"Codigo": "9", "Partes": ""},
        ))
        responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json=_corpo({"Codigo": "7", "Partes": "texto"}))
        scraper = _Explodido(debug=False)

        df = scraper.raspar(materia="PEC 45/2019")

        assert df[["codigo", "data"]].values.tolist() == [[7, "a"], [7, "b"], [8, "c"]]
        with pytest.raises(APIError, match=r"'Partes' de um registro de .* não é lista nem objeto"):
            scraper.raspar(materia="PL 1/2020")

    def test_id_fora_do_padrao_levanta_antes_de_buscar(self):
        with pytest.raises(ValidationError, match=r"'materia' fora do formato esperado \(como 'PEC 45/2019'\)"):
            _Senado(debug=False).raspar(materia=["PEC 45/2019", "PEC45/2019"])

    @pytest.mark.parametrize(
        "corpo",
        [[{"Codigo": "1"}], {"Erro": {"Mensagem": "parâmetro inválido"}}, {"A": {}, "B": {}}],
        ids=["lista", "erro_com_status_200", "duas_raizes"],
    )
    @responses.activate
    def test_resposta_fora_do_formato_levanta(self, corpo):
        """Sem ``Metadados`` na raiz, a chave que falta não é coleção vazia: é resposta fora do formato."""
        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json=corpo)
        with pytest.raises(APIError, match=r"não traz os registros em \* > Votacoes > Votacao"):
            _Senado(debug=False).raspar(materia="PEC 45/2019")

    @responses.activate
    def test_colecao_vazia_como_texto_vazio(self):
        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019",
                      json={"VotacoesComissao": {"Metadados": {}, "Votacoes": ""}})
        assert _Senado(debug=False).raspar(materia="PEC 45/2019").empty

    @responses.activate
    def test_objeto_vazio_no_lugar_da_colecao_e_colecao_vazia(self):
        """Sem ``Metadados`` também: ``{"blocos": {}}`` é o bloco inexistente, não resposta fora do formato."""

        class _Novo(_Senado):
            registros = ("blocos", "bloco")

        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json={"blocos": {}})
        responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json={"blocos": {"outro": {}}})
        responses.add(responses.GET, SENADO + "/materia/PL/2/2020", json={})
        # Sob a raiz de nome variável (``"*"``), o objeto vazio é erro, não coleção vazia.
        responses.add(responses.GET, SENADO + "/materia/PL/3/2020", json={"Erro": {}})
        scraper = _Novo(debug=False)

        assert scraper.raspar(materia="PEC 45/2019").empty
        for materia in ("PL 1/2020", "PL 2/2020"):
            with pytest.raises(APIError, match=r"não traz os registros em blocos > bloco"):
                scraper.raspar(materia=materia)
        with pytest.raises(APIError, match=r"não traz os registros em \* > Votacoes > Votacao"):
            _Senado(debug=False).raspar(materia="PL 3/2020")

    def test_listas_sem_embrulho_e_por_caminho(self):
        """Chave ``None``: o item repetido sem embrulho é sempre lista. Caminho: a lista dentro de um objeto."""

        class _Listas(_Senado):
            listas = {"Partes": None, "Sessao.Votos": "Voto", "Sessao.Oradores": None}

        scraper = _Listas(debug=False)
        scraper._url = "/x"
        sessao = {"Nome": "a", "Votos": {"Voto": {"v": 1}}, "Oradores": {"o": 1}}
        corpo = _corpo(
            {"Codigo": "1", "Partes": {"p": 1}, "Sessao": sessao}, {"Codigo": "2", "Partes": [{"p": 1}, {"p": 2}]},
        )

        um, dois = scraper._itens(corpo)
        assert um["Partes"] == [{"p": 1}] and dois["Partes"] == [{"p": 1}, {"p": 2}]
        assert um["Sessao"] == {"Nome": "a", "Votos": [{"v": 1}], "Oradores": [{"o": 1}]}
        assert sessao["Votos"] == {"Voto": {"v": 1}}  # a resposta não muda
        assert "Sessao" not in dois  # sem o objeto de fora, nada muda
        vazio, = scraper._itens(_corpo({"Codigo": "3", "Partes": {}, "Sessao": ""}))
        assert vazio["Partes"] == [] and vazio["Sessao"] == ""
        with pytest.raises(APIError, match="o campo 'Partes' de um registro de /x não é lista nem objeto"):
            scraper._itens(_corpo({"Codigo": "4", "Partes": "texto"}))
        with pytest.raises(APIError, match="'Sessao' de um registro de /x não é um objeto nem uma lista de objetos"):
            scraper._itens(_corpo({"Codigo": "5", "Sessao": ["texto"]}))

    def test_caminho_de_listas_atravessa_os_itens_de_uma_lista(self):
        """``Mandatos.Suplentes`` desembrulha os suplentes de cada mandato, também o único que vem como objeto.

        A lista de fora é desembrulhada antes, mesmo declarada depois.
        """

        class _Mandatos(_Senado):
            listas = {"Mandatos.Suplentes": "Suplente", "Mandatos": "Mandato"}

        scraper = _Mandatos(debug=False)
        scraper._url = "/x"
        varios = {"Mandato": [
            {"Codigo": "a", "Suplentes": {"Suplente": {"s": 1}}},
            {"Codigo": "b", "Suplentes": {"Suplente": [{"s": 2}, {"s": 3}]}},
            {"Codigo": "c"},
        ]}

        um, dois, tres = scraper._itens(_corpo(
            {"Codigo": "1", "Mandatos": varios},
            {"Codigo": "2", "Mandatos": {"Mandato": {"Codigo": "d", "Suplentes": {"Suplente": {"s": 4}}}}},
            {"Codigo": "3"},
        ))

        assert um["Mandatos"] == [
            {"Codigo": "a", "Suplentes": [{"s": 1}]}, {"Codigo": "b", "Suplentes": [{"s": 2}, {"s": 3}]},
            {"Codigo": "c", "Suplentes": []},
        ]
        assert dois["Mandatos"] == [{"Codigo": "d", "Suplentes": [{"s": 4}]}]
        assert tres["Mandatos"] == []
        assert varios["Mandato"][0]["Suplentes"] == {"Suplente": {"s": 1}}  # a resposta não muda
        # O item vazio da lista atravessada (o <Mandato/> sem nada) sai dela; o texto é resposta fora do formato.
        mandatos = {"Mandato": [{"Suplentes": {"Suplente": {}}}, None]}
        vazio, = scraper._itens(_corpo({"Codigo": "4", "Mandatos": mandatos}))
        assert vazio["Mandatos"] == [{"Suplentes": [{}]}]
        with pytest.raises(APIError, match="'Mandatos' de um registro de /x não é um objeto nem uma lista de objetos"):
            scraper._itens(_corpo({"Codigo": "5", "Mandatos": {"Mandato": [{"Codigo": "a"}, "texto"]}}))

    def test_lista_de_textos_com_um_item_vira_lista(self):
        """O XML convertido manda o texto único sem a lista; só ``listas_de_texto`` o aceita."""

        class _Textos(_Senado):
            listas = {"Classes": "Classe", "Frases": None, "Votos": "Voto"}
            listas_de_texto = frozenset({"Classes", "Frases"})

        scraper = _Textos(debug=False)
        scraper._url = "/x"
        um, varios, vazio = scraper._itens(_corpo(
            {"Codigo": "1", "Classes": {"Classe": "Saúde"}, "Frases": "a"},
            {"Codigo": "2", "Classes": {"Classe": ["a", "b"]}, "Frases": ["a", "b"]},
            {"Codigo": "3", "Classes": {"Classe": ""}, "Frases": ""},
        ))
        assert um["Classes"] == ["Saúde"] and um["Frases"] == ["a"]
        assert varios["Classes"] == ["a", "b"] and varios["Frases"] == ["a", "b"]
        assert vazio["Classes"] == [] and vazio["Frases"] == []
        with pytest.raises(APIError, match="o campo 'Votos' de um registro de /x não traz a lista 'Voto'"):
            scraper._itens(_corpo({"Codigo": "4", "Votos": {"Voto": "texto"}}))
        with pytest.raises(TypeError, match=r"'listas_de_texto' com campos fora de 'listas': \['Outro'\]"):
            type("_Mal", (_Senado,), {"listas_de_texto": frozenset({"Outro"})})

    def test_item_vazio_do_xml_sai_da_lista(self):
        """O elemento sem conteúdo chega como nulo ou texto vazio no meio dos itens; o objeto vazio fica."""
        scraper = _Senado(debug=False)
        scraper._url = "/x"

        registro, = scraper._itens(_corpo({"Codigo": "1", "Votos": {"Voto": ["", {"a": 1}, None, {}]}}))

        assert registro["Votos"] == [{"a": 1}, {}]

    def test_item_nulo_em_explodir_levanta(self):
        """Em ``explodir`` cada item é uma linha: o nulo não some sem aviso."""

        class _Explodido(_Senado):
            explodir = ("Votos", "Voto")

        scraper = _Explodido(debug=False)
        scraper._url = "/x"
        with pytest.raises(APIError, match="não é um objeto"):
            scraper._itens(_corpo({"Codigo": "1", "Votos": {"Voto": [{"a": 1}, None]}}))

    def test_caminho_de_listas_com_trecho_vazio_e_recusado(self):
        with pytest.raises(TypeError, match="caminho de 'listas' com trecho vazio"):
            type("_Mal", (_Senado,), {"listas": {"Sessao.": None}})

    @responses.activate
    def test_lista_embrulhada_com_outra_chave_levanta(self):
        """A API que renomeia o item (``Voto`` -> ``VotoParlamentar``) não pode zerar a lista sem aviso."""
        responses.add(responses.GET, SENADO + "/materia/PEC/45/2019",
                      json=_corpo({"Codigo": "1", "Votos": {"VotoParlamentar": [{"a": 1}]}}))
        with pytest.raises(APIError, match="'Votos' de um registro .* não traz a lista 'Voto'"):
            _Senado(debug=False).raspar(materia="PEC 45/2019")

    def test_parametro_do_caminho_e_obrigatorio_e_data_fim_vai_ate_hoje(self, mocker):
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-12-20")
        scraper = _Senado(debug=False)
        with pytest.raises(ValidationError, match=r"precisa de \['data_inicio'\] sem id: a API os pede no caminho"):
            scraper.raspar(data_fim="2024-12-10")
        assert scraper._validar_parametros(data_inicio="2024-12-01")["data_fim"] == "2024-12-20"
        assert _Senado.parametros_lidos() == {"id_senador", "materia", "sigla", "data_inicio", "data_fim"}

    def test_data_fim_sem_data_inicio_na_rota_que_divide_e_recusada(self):
        """Sem ``data_inicio`` não há janelas, e a API escolheria o começo; o filtro que dispensa o período libera."""

        class _SemExigir(_Senado):
            rotas = {None: Rota(
                "/lideranca", filtros={"sigla": "sigla", "data_inicio": "dataInicio", "data_fim": "dataFim"},
                meses_por_consulta=12, dispensam_periodo=("sigla",),
            )}

        scraper = _SemExigir(debug=False)
        with pytest.raises(ValidationError, match=r"precisa de 'data_inicio' com 'data_fim' sem id"):
            scraper.raspar(data_fim="2024-12-31")
        assert scraper._validar_parametros(sigla="X", data_fim="2024-12-31")["data_inicio"] is None
        assert scraper._validar_parametros()["data_fim"] is None

    def test_filtro_que_dispensa_o_periodo(self, mocker):
        """Com ``id_senador``, a rota não exige período nem divide em janelas de 12 meses."""
        mocker.patch("raspe.api_scraper._hoje", return_value="2024-12-20")
        scraper = _Senado(debug=False)
        livre = scraper._validar_parametros(id_senador=5672, data_inicio="2015-01-01", data_fim="2024-12-31")
        assert scraper._dividir_busca(**livre) == [livre]
        assert scraper._validar_parametros(id_senador=5672)["data_fim"] is None


@responses.activate(assert_all_requests_are_fired=True)
def test_coluna_data_so_com_data_fim_corta_o_que_passa_dela():
    """Rota que ignora ``data_fim`` sem ``data_inicio``: o corte pela coluna tira o que passa do fim."""

    class _SoFim(_Senado):
        nome = "SENADO_SO_FIM"
        rotas = {"id_senador": Rota("/x/{id}", filtros={"data_fim": "dataFim"}, coluna_data="data",
                                    formato_data="%Y%m%d")}

    responses.add(responses.GET, SENADO + "/x/1", json=_corpo(
        {"Codigo": "1", "Data": "2015-12-31T10:00:00"}, {"Codigo": "2", "Data": "2016-01-01T10:00:00"},
    ), match=[matchers.query_param_matcher({"dataFim": "20160101"})])

    df = _SoFim(debug=False).raspar(id_senador=1, data_fim="2015-12-31")

    assert df["codigo"].tolist() == [1]


def test_filtro_com_valor_zero_vai_na_query():
    """O 0 conta como filtro presente (dispensa o período) e por isso tem de ir à API, e não sumir da query."""
    scraper = _Senado(debug=False)
    assert scraper._set_query_base(**scraper._validar_parametros(id_senador=0)) == {"codigoParlamentar": 0}


def test_texto_vazio_em_filtro_e_recusado():
    with pytest.raises(ValidationError, match="'sigla' não pode ser vazio"):
        _Senado(debug=False).raspar(sigla="", data_inicio="2024-12-10", data_fim="2024-12-12")



class _InputComPesquisa(PesquisaOpcionalMixin):
    """Entrada de uma tabela que busca por termo, opcional."""

    codigo: int | list[int] | None = Field(default=None, description="Código.", examples=[1])


class _OutputComPesquisa(OutputBase):
    """Saída de uma tabela que busca por termo."""

    codigo: int | None = Field(description="Código pedido.", examples=[1])
    item: int = Field(description="Item.", examples=[1])


class _ComPesquisa(SenadoAPIScraper):
    nome = "SENADO_COM_PESQUISA"
    schema_entrada = _InputComPesquisa
    schema_saida = _OutputComPesquisa
    registros = ("*", "Itens", "Item")
    rotas = {None: Rota("/termos", filtros={"pesquisa": "termo"}), "codigo": Rota("/termos/{id}")}


@responses.activate(assert_all_requests_are_fired=True)
def test_pesquisa_vazia_e_a_busca_sem_termo_e_a_lista_uma_busca_por_termo(mocker):
    """O default de ``PesquisaOpcionalMixin`` ("") não é recusado nem vai à query, também na rota sem pesquisa.

    A pesquisa só de espaços é a mesma busca sem termo; numa lista, o item vazio é recusado.
    """
    mocker.patch("time.sleep")
    for url, query, item in (("/termos", {}, "0"), ("/termos", {"termo": "a"}, "1"), ("/termos", {"termo": "b"}, "2"),
                             ("/termos/5", {}, "3")):
        corpo = {"Lista": {"Metadados": {}, "Itens": {"Item": {"Item": item}}}}
        responses.add(responses.GET, SENADO + url, json=corpo, match=[matchers.query_param_matcher(query)])
    scraper = _ComPesquisa(debug=False)

    sem_termo = scraper.raspar(pesquisa="  ")
    por_termo = scraper.raspar(pesquisa=["a", "b"])
    por_codigo = scraper.raspar(codigo=5)

    assert sem_termo["item"].tolist() == [0] and sem_termo["termo_busca"].tolist() == [""]
    assert por_termo[["item", "termo_busca"]].values.tolist() == [[1, "a"], [2, "b"]]
    assert por_codigo[["codigo", "item"]].values.tolist() == [[5, 3]]
    with pytest.raises(ValidationError, match="'pesquisa' não pode ser vazio"):
        scraper.raspar(pesquisa=["a", " "])
    # A pesquisa vazia não dispensa o período, porque não vai à API.
    rota = Rota("/x", exige_periodo=True, dispensam_periodo=("pesquisa",))
    assert not rota.periodo_livre({"pesquisa": ""}) and rota.periodo_livre({"pesquisa": "a"})

@responses.activate
@pytest.mark.parametrize("parametros", [{"materia": []}, {"id_senador": []}])
def test_lista_vazia_devolve_dataframe_vazio_sem_requisicao(parametros):
    """A busca encadeada que não achou nada (``ids = df["id"].tolist()``) não quebra: zero consultas."""
    df = _Senado(debug=False).raspar(**parametros)

    assert df.empty and list(df.columns) == _OutputSintetico.colunas()


@responses.activate(assert_all_requests_are_fired=True)
def test_lista_com_item_repetido_consulta_cada_um_uma_vez():
    responses.add(responses.GET, SENADO + "/materia/PEC/45/2019", json=_corpo({"Codigo": "7", "Data": None}))
    responses.add(responses.GET, SENADO + "/materia/PL/1/2020", json=_corpo({"Codigo": "8", "Data": None}))

    df = _Senado(debug=False).raspar(materia=["PEC 45/2019", "PL 1/2020", "PEC 45/2019"])

    assert df["materia"].tolist() == ["PEC 45/2019", "PL 1/2020"]
    assert len(responses.calls) == 2


@pytest.mark.parametrize("valor", ["sete", "7.5", {"@nil": "true"}, False, "Infinity"])
def test_inteiro_invalido_levanta_com_a_tabela_e_a_coluna(valor):
    """A API que muda o formato de um campo inteiro não vira erro do pandas sem contexto."""
    with pytest.raises(APIError, match=r"SENADO_SINTETICO: a coluna 'id_senador'.*não são inteiros: \["):
        _Senado(debug=False)._tipar(pd.DataFrame({"id_senador": [valor, "1"]}))


class _OutputComValor(OutputRaiz):
    """Saída sintética com uma coluna de valor em reais."""

    valor: float | None = Field(description="Valor.", examples=[1.5])


class _SenadoComValor(SenadoAPIScraper):
    nome = "SENADO_SINTETICO"
    schema_entrada = _InputSintetico
    schema_saida = _OutputComValor
    rotas = {None: Rota("/valores")}


def test_float_redondo_fica_float64():
    """A página só com valores redondos, que o JSON manda sem decimal, não vira coluna inteira."""
    df = _SenadoComValor(debug=False)._tipar(pd.DataFrame({"valor": [102, 0, None, "", "7.5"]}))

    pd.testing.assert_series_equal(df["valor"], pd.Series([102.0, 0.0, None, None, 7.5], name="valor"))


@pytest.mark.parametrize("valor", ["sete", {"@nil": "true"}, True, "inf", float("inf")])
def test_float_invalido_levanta_com_a_tabela_e_a_coluna(valor):
    """O infinito como número (o ``Infinity`` do JSON) chega numa coluna que o pandas já monta float64."""
    with pytest.raises(APIError, match=r"SENADO_SINTETICO: a coluna 'valor'.*declara numérica.*não são números: \["):
        _SenadoComValor(debug=False)._tipar(pd.DataFrame({"valor": [valor, 1.5]}))


def test_inteiro_em_texto_vazio_vira_nulo():
    df = _Senado(debug=False)._tipar(pd.DataFrame({"id_senador": ["5672", "", None]}))
    assert df["id_senador"].tolist() == [5672, pd.NA, pd.NA]


class _InputComDia(_InputSintetico):
    dia: Dia | None = Field(default=None, description="Dia de referência.", examples=["2024-11-12"])


@pytest.mark.parametrize("dia", ["2024-11-12", "12/11/2024", "20241112", date(2024, 11, 12)])
def test_filtro_dia_vai_no_formato_de_data_da_rota(dia):
    """O campo ``Dia`` aceita os três formatos e ``date``, e vai à API como a rota pede, igual às datas do período."""
    class _ComDia(_Senado):
        schema_entrada = _InputComDia
        rotas = {None: Rota("/x", filtros={"dia": "dataReferencia", "data_inicio": "di"}, formato_data="%Y%m%d")}

    scraper = _ComDia(debug=False)

    query = scraper._set_query_base(**scraper._validar_parametros(dia=dia, data_inicio="2024-01-31"))

    assert query == {"dataReferencia": "20241112", "di": "20240131"}


def test_campos_de_dia_acha_o_dia_com_e_sem_none():
    class _DiaObrigatorio(InputBase):
        dia: Dia = Field(description="Dia.", examples=["2024-11-12"])

    assert campos_de_dia(_InputComDia) == {"data_inicio", "data_fim", "dia"}
    assert campos_de_dia(_DiaObrigatorio) == {"dia"}


@pytest.mark.parametrize(("dia", "erro"), [("2024-02-30", "data impossível"), ("12-11-2024", "formato inválido")])
def test_filtro_dia_invalido_e_recusado_pelo_schema(dia, erro):
    with pytest.raises(ValidationError, match=rf"- 'dia': (contém uma|está em) {erro}"):
        validar_entrada(_InputComDia, {"dia": dia}, "X.raspar()")


def test_dia_em_branco_passa_como_veio():
    """O texto em branco não vira ausente no schema: a base das APIs o recusa como os demais filtros vazios."""
    assert validar_entrada(_InputComDia, {"dia": " "}, "X.raspar()")["dia"] == " "


class TestExigeUmDe:
    """``Rota.exige_um_de``: a consulta precisa de ao menos um dos filtros, ou a API devolve só uma janela padrão."""

    class _Normas(_Senado):
        rotas = {None: Rota(
            "/x", filtros={"sigla": "sigla", "data_inicio": "di"}, exige_um_de=("sigla", "data_inicio"),
        )}

    def test_sem_nenhum_dos_filtros_e_recusada(self):
        with pytest.raises(ValidationError, match=r"precisa de 'sigla' ou 'data_inicio' sem id: sem nenhum deles"):
            self._Normas(debug=False).raspar()

    @pytest.mark.parametrize("filtro", [{"sigla": "PEC"}, {"data_inicio": "2024-01-01"}])
    def test_com_um_dos_filtros_passa(self, filtro):
        assert self._Normas(debug=False)._validar_parametros(**filtro)

    def test_parametro_que_a_rota_nao_manda_e_recusado_na_declaracao(self):
        with pytest.raises(TypeError, match=r"'exige_um_de' com parâmetros que a rota não manda à API: \['ano'\]"):
            Rota("/x", filtros={"sigla": "sigla"}, exige_um_de=("sigla", "ano"))


class TestPadraoId:
    """Os grupos de ``padrao_id`` preenchem o caminho: todos vão nele, e todos têm de casar."""

    @pytest.mark.parametrize("rota", [
        {"caminho": "/materia/{id}", "padrao_id": r"(?P<sigla>[A-Z]+)"},
        {"caminho": "/materia/{sigla}", "padrao_id": r"(?P<sigla>[A-Z]+)/(?P<ano>\d{4})"},
        {"caminho": "/materia/{id}", "padrao_id": r"[A-Z]+"},
    ], ids=["com_id_no_caminho", "grupo_fora_do_caminho", "sem_grupo"])
    def test_declaracao_que_nao_preenche_o_caminho_e_recusada(self, rota):
        with pytest.raises(TypeError, match="os grupos nomeados preenchem o caminho"):
            Rota(**rota)

    def test_id_que_deixa_grupo_opcional_de_fora_esta_fora_do_formato(self):
        """Antes, o grupo de fora ia ao caminho como ``None``."""

        class _Opcional(_Senado):
            rotas = {"materia": Rota(
                "/materia/{sigla}/{ano}", padrao_id=r"(?P<sigla>[A-Z]+)(?: (?P<ano>\d{4}))?",
            )}

        scraper = _Opcional(debug=False)
        with pytest.raises(ValidationError, match=r"'materia' fora do formato esperado.*\['PEC'\]"):
            scraper.raspar(materia="PEC")
        scraper._set_query_base(**scraper._validar_parametros(materia="PEC 2019"))
        assert scraper._url == SENADO + "/materia/PEC/2019"
        # Sem a validação, _set_query_base também recusa, em vez de levar None ao caminho (ou KeyError).
        with pytest.raises(ValidationError, match="fora do formato esperado"):
            scraper._set_query_base(materia="PEC")


class _InputComFormato(FormatoCsvMixin):
    """Entrada sintética com o formato e um id."""

    id_senador: int | list[int] | None = Field(default=None, description="Senador.", examples=[5672])


class _OutputCsv(OutputRaiz):
    """Saída sintética lida do JSON e do CSV."""

    id_senador: int | None = Field(description="Senador pedido.", examples=[5672])
    codigo: int = Field(description="Código.", examples=[1])
    valor: float | None = Field(description="Valor.", examples=[1.5])
    nome: str | None = Field(description="Nome.", examples=["ALAN RICK"])
    so_no_json: str | None = Field(description="Campo que o CSV não traz.", examples=["x"])
    inteiro_so_no_json: int | None = Field(description="Inteiro que o CSV não traz.", examples=[3])
    lista_so_no_json: list[str] | None = Field(description="Lista que o CSV não traz.", examples=[["x"]])
    ativo: bool | None = Field(description="Booleano, S ou N no CSV.", examples=[True])


class _AdmCsv(SenadoAdmAPIScraper):
    nome = "SENADO_ADM_CSV"
    schema_entrada = _InputComFormato
    schema_saida = _OutputCsv
    rotas = {
        None: Rota("/v1/valores", formatos={"csv": "/v1/valores/csv"}),
        "id_senador": Rota("/v1/valores/{id}"),
    }
    colunas_csv = {"CODIGO": "codigo", "VALOR": "valor", "NOME": "nome", "ATIVO": "ativo"}


class _OutputComPrefixo(OutputRaiz):
    """Saída sintética com os campos do item sob um prefixo."""

    codigo: int = Field(description="Código do registro.", examples=[7])
    parte_codigo: int | None = Field(description="Código da parte.", examples=[1])


class _AdmComPrefixo(SenadoAdmAPIScraper):
    nome = "SENADO_ADM_PREFIXO"
    schema_entrada = _InputComFormato
    schema_saida = _OutputComPrefixo
    explodir = ("partes", None)
    prefixo_do_item = "parte"
    rotas = {None: Rota("/v1/partes")}


@responses.activate(assert_all_requests_are_fired=True)
def test_explodir_com_prefixo_guarda_o_registro_sem_itens():
    """O item que repete um campo do registro entra com prefixo, e o registro sem itens dá uma linha."""
    responses.add(responses.GET, API_SENADO_ADM + "/v1/partes", json={"data": [
        {"codigo": 7, "partes": [{"codigo": 1}, {"codigo": 2}]}, {"codigo": 8, "partes": []},
    ]})

    df = _AdmComPrefixo(debug=False).raspar()

    assert df.values.tolist() == [[7, 1], [7, 2], [8, pd.NA]]


@pytest.mark.parametrize(
    ("registro", "mensagem"),
    [
        ({"codigo": 7, "partes": ["texto"]}, "um item de 'partes' .* não é um objeto"),
        ({"codigo": 7, "pedacos": [{"codigo": 1}]}, "não traz a lista 'partes'"),
        ({"codigo": 7, "partes": [{"codigo": 1}, {"cod": 2}]}, r"não traz os campos das colunas \['parte_codigo'\]"),
        ({"codigo": 7, "partes": [{}]}, r"não traz os campos das colunas \['parte_codigo'\]"),
        ({"codigo": 7, "parte": "x", "partes": [{"codigo": 1}]}, r"repete os campos \['parte'\]"),
    ],
)
@responses.activate(assert_all_requests_are_fired=True)
def test_explodir_com_prefixo_recusa_registro_fora_do_formato(registro, mensagem):
    responses.add(responses.GET, API_SENADO_ADM + "/v1/partes", json={"data": [registro]})

    with pytest.raises(APIError, match=mensagem):
        _AdmComPrefixo(debug=False).raspar()


def _registrar_csv(texto: str, tipo: str = "text/csv;charset=UTF-8") -> None:
    responses.add(responses.GET, API_SENADO_ADM + "/v1/valores/csv", body=texto.encode("utf-8"), content_type=tipo,
                  match=[matchers.header_matcher({"Accept": "text/csv, application/json"})])


class TestResultadoVazio:
    """A busca sem linhas sai com os dtypes da busca com linhas: ``Int64``, ``float64`` e ``boolean``."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_sem_resultado_e_lista_vazia_tem_os_dtypes_do_resultado(self):
        url = API_SENADO_ADM + "/v1/valores/5012"
        responses.add(responses.GET, url, json={"statusCode": 200, "data": [
            {"codigo": 1, "valor": 2, "nome": "A", "soNoJson": "x", "ativo": True},
        ]})
        responses.add(responses.GET, url, json={"statusCode": 200, "data": []})
        scraper = _AdmCsv(debug=False)
        cheio = scraper.raspar(id_senador=5012)

        sem_resultado = scraper.raspar(id_senador=5012)
        lista_vazia = scraper.raspar(id_senador=[])

        tipadas = ["id_senador", "codigo", "valor", "ativo"]
        assert cheio[tipadas].dtypes.astype(str).tolist() == ["Int64", "Int64", "float64", "boolean"]
        for vazio in (sem_resultado, lista_vazia):
            assert vazio.empty and list(vazio.columns) == _OutputCsv.colunas()
            assert vazio[tipadas].dtypes.astype(str).tolist() == ["Int64", "Int64", "float64", "boolean"]


# Colunas fora de ``colunas_csv`` que a tabela monta das linhas do próprio CSV, e que por isso não saem nulas.
_MONTADAS_DO_CSV = {"ScraperSenadoHorasExtras": {"horas_extras"}}


@pytest.mark.parametrize(
    "classe",
    [c for c in descobrir_raspadores() if issubclass(c, APIScraper) and c.colunas_csv],
    ids=lambda classe: classe.__name__,
)
def test_coluna_que_o_csv_nao_traz_aceita_nulo_no_schema(classe):
    """No CSV, a coluna fora de ``colunas_csv`` sai nula: o schema que a declara sem nulo promete o que não entrega."""
    montadas = _MONTADAS_DO_CSV.get(classe.__name__, set())
    sem_nulo = [
        coluna for coluna in classe.colunas
        if coluna not in classe.colunas_csv.values() and coluna not in montadas
        and not _aceita_nulo(classe.schema_saida.model_fields[coluna].annotation)
    ]
    assert not sem_nulo, f"declare com '| None' (e 'Nulo no CSV.' na descrição): {sem_nulo}"


@responses.activate(assert_all_requests_are_fired=True)
def test_nulo_em_coluna_que_o_schema_declara_sem_nulo_sai_nulo():
    """O nulo que a API manda fica nulo, sem aviso: tirar a linha ou levantar perderia o resto do registro."""
    responses.add(responses.GET, API_SENADO_ADM + "/v1/senadores/5012",
                  json={"statusCode": 200, "data": [{"codigo": None, "data": "2024-12-10", "votos": []}]})

    df = _Adm(debug=False).raspar(id_senador=5012)

    assert df["codigo"].isna().tolist() == [True] and df["data"].tolist() == ["2024-12-10"]


class TestFormatoCsv:
    """``Rota.formatos`` leva a consulta ao CSV da API, lido por ``colunas_csv``."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_le_o_csv_com_virgula_decimal_e_vazio_nulo(self):
        _registrar_csv(
            '\ufeff"CODIGO";"VALOR";"NOME";"ATIVO";"OUTRA"\n"1";"1.331,12";"ALAN ""RICK""";"S";"x"\n'
            '"2";"8692.98";;"N";"y"\n'
        )

        df = _AdmCsv(debug=False).raspar(formato="csv")

        assert list(df.columns) == _OutputCsv.colunas()
        assert df[["codigo", "valor", "nome"]].values.tolist()[0] == [1, 1331.12, 'ALAN "RICK"']
        assert df.loc[1, "valor"] == 8692.98 and pd.isna(df.loc[1, "nome"])
        assert df["so_no_json"].isna().all() and str(df["valor"].dtype) == "float64"
        assert df["ativo"].tolist() == [True, False] and str(df["ativo"].dtype) == "boolean"
        # O texto sai com o dtype do texto do JSON.
        assert df["nome"].dtype == pd.Series(["x"]).dtype
        # A coluna que o CSV não traz sai nula, e não float64: a de texto, como texto; a lista, object; o
        # inteiro, Int64 (pelo _tipar).
        assert df["so_no_json"].dtype == df["nome"].dtype and df["so_no_json"].isna().all()
        assert df["lista_so_no_json"].dtype == object and str(df["inteiro_so_no_json"].dtype) == "Int64"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_so_com_cabecalho_sai_vazio(self):
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n')

        df = _AdmCsv(debug=False).raspar(formato="csv")

        assert df.empty and list(df.columns) == _OutputCsv.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_o_padrao_e_o_json_tambem_depois_do_csv(self):
        """O Accept volta ao JSON na consulta seguinte do mesmo raspador (a API responde 406 ao Accept errado)."""
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n')
        responses.add(responses.GET, API_SENADO_ADM + "/v1/valores",
                      json={"statusCode": 200, "data": [{"codigo": 1, "valor": 2, "soNoJson": "x"}]},
                      match=[matchers.header_matcher({"Accept": "application/json"})])
        scraper = _AdmCsv(debug=False)
        scraper.raspar(formato="csv")

        df = scraper.raspar()

        assert df[["codigo", "valor", "so_no_json"]].values.tolist() == [[1, 2.0, "x"]]

    @pytest.mark.parametrize(("corpo", "tipo"), [("<html>manutenção</html>", "text/html"), ("", "text/csv")])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_resposta_que_nao_e_csv_ou_sem_cabecalho_levanta(self, corpo, tipo):
        _registrar_csv(corpo, tipo=tipo)

        with pytest.raises(APIError, match=r"\(HTTP 200\) não é CSV"):
            _AdmCsv(debug=False).raspar(formato="csv")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_sem_coluna_declarada_levanta(self):
        _registrar_csv('"CODIGO";"NOME";"ATIVO"\n"1";"A";"S"\n')

        with pytest.raises(ScraperError, match=r"não traz as colunas \['VALOR'\]"):
            _AdmCsv(debug=False).raspar(formato="csv")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_o_padrao_vale_na_rota_sem_outro_formato(self):
        responses.add(responses.GET, API_SENADO_ADM + "/v1/valores/5", json={"statusCode": 200, "data": []})

        assert _AdmCsv(debug=False).raspar(id_senador=5, formato="json").empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_rota_sem_formatos_depois_do_csv_pede_json(self):
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n')
        responses.add(responses.GET, API_SENADO_ADM + "/v1/valores/5", json={"statusCode": 200, "data": []},
                      match=[matchers.header_matcher({"Accept": "application/json"})])
        scraper = _AdmCsv(debug=False)
        scraper.raspar(formato="csv")

        assert scraper.raspar(id_senador=5).empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_sem_charset_e_lido_em_utf8_e_ignora_o_total(self):
        corpo = '"CODIGO";"VALOR";"NOME";"ATIVO"\n"1";"2";"JOSÉ";"S"\n'.encode("utf-8")
        responses.add(responses.GET, API_SENADO_ADM + "/v1/valores/csv", body=corpo, content_type="text/csv",
                      headers={"X-Total-Count": "50"})

        df = _AdmCsv(debug=False).raspar(formato="csv")

        assert df["nome"].tolist() == ["JOSÉ"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_linha_curta_do_csv_sai_nula(self):
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n"1";"2,5"\n')

        df = _AdmCsv(debug=False).raspar(formato="csv")

        assert df.loc[0, "valor"] == 2.5 and pd.isna(df.loc[0, "nome"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_rotulado_como_json_se_reconhece_pelo_anexo(self):
        """O CSV de /contratacoes/empresas vem com Content-Type de JSON e o nome do anexo em .csv."""
        responses.add(responses.GET, API_SENADO_ADM + "/v1/valores/csv",
                      body='"CODIGO";"VALOR";"NOME";"ATIVO"\n"1";"2";"A";"true"\n"2";"3";"B";"false"\n',
                      content_type="application/json",
                      headers={"Content-Disposition": "attachment; filename=dados.csv"})

        df = _AdmCsv(debug=False).raspar(formato="csv")

        assert df["ativo"].tolist() == [True, False]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_booleano_fora_de_s_ou_n_levanta(self):
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n"1";"2";"A";"talvez"\n')

        with pytest.raises(ScraperError, match=r"declara booleana.*\['talvez'\]"):
            _AdmCsv(debug=False).raspar(formato="csv")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_linha_mais_longa_que_o_cabecalho_levanta(self):
        _registrar_csv('"CODIGO";"VALOR";"NOME";"ATIVO"\n"1";"2";"A";"S";"sobra"\n')

        with pytest.raises(ScraperError, match="traz linha com 5 valores"):
            _AdmCsv(debug=False).raspar(formato="csv")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cabecalho_vazio_le_o_valor_sem_nome(self):
        """A API às vezes esquece o nome da última coluna: ``""`` em ``colunas_csv`` lê o valor a mais."""
        _registrar_csv('"CODIGO";"VALOR";"ATIVO"\n"1";"2";"S";"ALAN"\n')
        colunas_csv = {"CODIGO": "codigo", "VALOR": "valor", "ATIVO": "ativo", "": "nome"}
        classe = type("_SemNome", (_AdmCsv,), {"colunas_csv": colunas_csv})

        df = classe(debug=False).raspar(formato="csv")

        assert df.loc[0, "nome"] == "ALAN"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cabecalho_vazio_que_o_csv_nao_traz_mais_levanta(self):
        """A API que passa a nomear a coluna não a deixa nula em silêncio."""
        _registrar_csv('"CODIGO";"VALOR";"NOME"\n"1";"2";"ALAN"\n')
        classe = type("_SemNome", (_AdmCsv,), {"colunas_csv": {"CODIGO": "codigo", "": "nome"}})

        with pytest.raises(ScraperError, match=r"não traz as colunas \[''\]"):
            classe(debug=False).raspar(formato="csv")

    @pytest.mark.parametrize(("valor", "numero"), [("1.915,00", 1915.0), ("-0,5", -0.5), ("8692.98", 8692.98)])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_valor_em_texto_com_virgula_no_json_vira_numero(self, valor, numero):
        responses.add(responses.GET, API_SENADO_ADM + "/v1/valores",
                      json={"statusCode": 200, "data": [{"codigo": 1, "valor": valor}]})

        assert _AdmCsv(debug=False).raspar().loc[0, "valor"] == numero

    def test_coluna_object_so_de_numeros_passa(self):
        df = _AdmCsv(debug=False)._tipar(pd.DataFrame({"valor": pd.Series([1.5, None], dtype=object)}))

        assert str(df["valor"].dtype) == "float64" and df.loc[0, "valor"] == 1.5

    def test_numero_mal_formado_continua_erro(self):
        with pytest.raises(APIError, match="não são números"):
            _AdmCsv(debug=False)._tipar(pd.DataFrame({"valor": ["1,234.50"]}))

    def test_formato_que_a_rota_nao_tem_levanta_antes_da_coleta(self):
        with pytest.raises(ValidationError, match="não tem o formato 'csv' com 'id_senador'"):
            _AdmCsv(debug=False).raspar(id_senador=5, formato="csv")

    def test_rota_com_csv_exige_colunas_csv_do_schema(self):
        with pytest.raises(TypeError, match="colunas_csv"):
            type("_SemColunas", (_AdmCsv,), {"colunas_csv": {}})
        with pytest.raises(TypeError, match=r"fora: \['id_senador'\]"):
            type("_ColunaDeId", (_AdmCsv,), {"colunas_csv": {"ID": "id_senador"}})

    @pytest.mark.parametrize("formatos", [{"csv": "/v1/valores/csv"}, {"json": "/v1/valores/{id}/json"}])
    def test_formato_com_outros_campos_ou_o_padrao_levanta(self, formatos):
        with pytest.raises(TypeError, match="formatos"):
            Rota("/v1/valores/{id}", formatos=formatos)

    def test_formatos_em_rota_paginada_levanta(self):
        with pytest.raises(TypeError, match="paginada"):
            Rota("/v1/valores", paginada=True, formatos={"csv": "/v1/valores/csv"})


class TestCaminhoDoDia:
    """``Rota.caminho_do_dia`` leva a consulta de um dia só ao recorte do dia, sem buscar o mês."""

    class _ComDia(_Senado):
        rotas = {None: Rota(
            "/agenda/mes/{data_inicio}", formato_data="%Y%m%d", calendario="mes", coluna_data="data",
            exige_periodo=True, caminho_do_dia="/agenda/dia/{data_inicio}",
        )}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_um_dia_vai_ao_caminho_do_dia(self):
        responses.add(responses.GET, SENADO + "/agenda/dia/20241210", json=_corpo(
            {"Codigo": "1", "Data": "2024-12-10"},
        ), match=[matchers.query_param_matcher({})])

        df = self._ComDia(debug=False).raspar(data_inicio="2024-12-10", data_fim="2024-12-10")

        assert df["codigo"].tolist() == [1]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_periodo_de_dois_dias_fica_na_rota_do_mes(self):
        responses.add(responses.GET, SENADO + "/agenda/mes/20241210", json=_corpo(
            {"Codigo": "1", "Data": "2024-12-10"}, {"Codigo": "2", "Data": "2024-12-11"},
            {"Codigo": "3", "Data": "2024-12-12"},
        ), match=[matchers.query_param_matcher({})])

        df = self._ComDia(debug=False).raspar(data_inicio="2024-12-10", data_fim="2024-12-11")

        assert df["codigo"].tolist() == [1, 2]

    @pytest.mark.parametrize(("caminho", "extra"), [
        ("/agenda/{data_inicio}", {"caminho_do_dia": "/agenda/dia"}),
        ("/agenda/{data_inicio}", {"caminho_do_dia": "/agenda/dia/{data_inicio}/{sigla}"}),
        ("/agenda/{id}/{data_inicio}/{data_fim}", {"caminho_do_dia": "/agenda/dia/{data_inicio}"}),
        ("/agenda", {"caminho_do_dia": "/agenda/dia/{data_inicio}", "filtros": {"data_inicio": "dataInicio"}}),
        ("/agenda/{data_inicio}", {"caminho_do_dia": "/agenda/dia/{data_inicio}", "filtros": {"data_fim": "fim"}}),
        ("/agenda/{data_inicio}", {
            "caminho_do_dia": "/agenda/dia/{data_inicio}", "formatos": {"csv": "/agenda/{data_inicio}/csv"},
        }),
    ])
    def test_caminho_do_dia_fora_das_combinacoes_levanta(self, caminho, extra):
        with pytest.raises(TypeError, match="caminho_do_dia"):
            Rota(caminho, **extra)

    def test_caminho_do_dia_com_id_e_sem_data_fim_vale(self):
        rota = Rota("/agenda/{id}/{data_inicio}/{data_fim}", caminho_do_dia="/agenda/{id}/dia/{data_inicio}")

        assert rota.caminho_do_dia == "/agenda/{id}/dia/{data_inicio}"


class TestCaminhoDoMes:
    """``Rota.caminho_do_mes`` leva a janela de um mês inteiro do calendário ao recorte do mês."""

    class _ComMes(_Senado):
        rotas = {None: Rota(
            "/agenda/{data_inicio}/{data_fim}", formato_data="%Y%m%d", meses_por_consulta=1, exige_periodo=True,
            caminho_do_dia="/agenda/{data_inicio}", caminho_do_mes="/agenda/mes/{mes}",
        )}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_meses_inteiros_vao_ao_caminho_do_mes_e_o_resto_ao_periodo(self, mocker):
        mocker.patch("time.sleep")
        for caminho, codigo in [("/agenda/mes/202402", "1"), ("/agenda/20240301/20240315", "2")]:
            responses.add(responses.GET, SENADO + caminho, json=_corpo({"Codigo": codigo, "Data": "2024-02-10"}),
                          match=[matchers.query_param_matcher({})])

        df = self._ComMes(debug=False).raspar(data_inicio="2024-02-01", data_fim="2024-03-15")

        assert df["codigo"].tolist() == [1, 2]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_um_dia_fica_no_caminho_do_dia(self):
        responses.add(responses.GET, SENADO + "/agenda/20240201", json=_corpo({"Codigo": "1", "Data": "2024-02-01"}))

        df = self._ComMes(debug=False).raspar(data_inicio="2024-02-01", data_fim="2024-02-01")

        assert df["codigo"].tolist() == [1]

    @pytest.mark.parametrize(("inicio", "fim", "esperado"), [
        ("2024-02-01", "2024-02-29", True),
        ("2023-02-01", "2023-02-28", True),
        ("2024-12-01", "2024-12-31", True),
        ("2024-02-01", "2024-02-28", False),
        ("2024-02-02", "2024-02-29", False),
        ("2024-01-01", "2024-02-29", False),
        ("2024-02-01", None, False),
        (None, "2024-02-29", False),
    ])
    def test_mes_inteiro(self, inicio, fim, esperado):
        assert api_scraper._mes_inteiro(inicio, fim) is esperado

    @pytest.mark.parametrize(("caminho", "extra"), [
        ("/agenda/{data_inicio}/{data_fim}", {"caminho_do_mes": "/agenda/mes"}),
        ("/agenda/{data_inicio}/{data_fim}", {"caminho_do_mes": "/agenda/mes/{data_inicio}"}),
        ("/agenda/{id}/{data_inicio}/{data_fim}", {"caminho_do_mes": "/agenda/mes/{mes}"}),
        ("/agenda", {"caminho_do_mes": "/agenda/mes/{mes}", "filtros": {"data_inicio": "dataInicio"}}),
        ("/agenda/{data_inicio}", {"caminho_do_mes": "/agenda/mes/{mes}", "filtros": {"data_fim": "fim"}}),
        ("/agenda/{data_inicio}/{data_fim}", {
            "caminho_do_mes": "/agenda/mes/{mes}", "formatos": {"csv": "/agenda/{data_inicio}/{data_fim}/csv"},
        }),
    ])
    def test_caminho_do_mes_fora_das_combinacoes_levanta(self, caminho, extra):
        with pytest.raises(TypeError, match="caminho_do_mes"):
            Rota(caminho, **extra)

    def test_caminho_do_mes_com_id_vale_e_entra_nos_caminhos(self):
        rota = Rota("/agenda/{id}/{data_inicio}/{data_fim}", caminho_do_mes="/agenda/{id}/mes/{mes}")

        assert "/agenda/{id}/mes/{mes}" in rota.caminhos


class TestLeitura:
    """Cada página é decodificada uma vez, e a coluna já tipada não passa de novo pela conversão."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_pagina_decodificada_uma_vez(self, mocker):
        """Antes, a rota sem paginação decodificava a página ao contar, ao gravar, ao conferir o total e no parser."""
        responses.add(responses.GET, API_CAMARA + "/x", headers={"X-Total-Count": "2"}, json={"dados": [
            {"id": 1, "dataHoraInicio": "2024-01-01"}, {"id": 2, "dataHoraInicio": "2024-01-02"},
        ]})
        json_da_resposta = mocker.spy(requests.Response, "json")
        ler_do_arquivo = mocker.spy(api_scraper, "ler_json")

        df = _Camara(debug=False).raspar()

        assert df["id"].tolist() == [1, 2]
        assert json_da_resposta.call_count == 1
        assert ler_do_arquivo.call_count == 0

    @responses.activate(assert_all_requests_are_fired=True)
    def test_coleta_que_falha_nao_deixa_registros_guardados(self):
        """O total que não bate, com os avisos como erro, para a coleta antes da leitura das páginas."""
        responses.add(responses.GET, API_CAMARA + "/x", headers={"X-Total-Count": "3"},
                      json={"dados": [{"id": 1, "dataHoraInicio": "2024-01-01"}]})
        scraper = _Camara(debug=False)

        with pytest.raises(UserWarning, match="a fonte informou 3 registros"):
            scraper.raspar()

        assert scraper._planos == {}

    def test_pagina_sem_corpo_guardado_e_lida_do_arquivo(self, tmp_path):
        """Fora da coleta (a página gravada antes, lida depois), o parser lê o arquivo."""
        pagina = tmp_path / "pagina.json"
        pagina.write_text(json.dumps({"dados": [{"id": 1, "dataHoraInicio": "2024-01-01"}]}), encoding="utf-8")

        assert _Camara(debug=False)._parse_page(str(pagina))["id"].tolist() == [1]

    def test_tipar_pula_a_coluna_que_ja_tem_o_dtype(self, mocker):
        """O parser tipa cada página, e a coleta tipa de novo só o que ainda não está no dtype (as colunas de id)."""
        df = pd.DataFrame({"id_senador": pd.array([5672, None], dtype="Int64"), "codigo": ["1", "2"]})
        convertidas = mocker.spy(pd, "to_numeric")

        df = _Senado(debug=False)._tipar(df)

        assert [chamada.args[0].name for chamada in convertidas.call_args_list] == ["codigo"]
        assert df.dtypes[["id_senador", "codigo"]].tolist() == ["Int64", "Int64"]


class _Camara(APIScraper):
    nome = "CAMARA_SINTETICO"
    api_raiz = API_CAMARA
    schema_saida = _SaidaCamara
    rotas = {None: Rota("/x")}


class _InputComRegra(InputBase):
    a: int | None = Field(default=None, description="A.", examples=[1])

    @model_validator(mode="after")
    def _regra(self):
        raise ValueError("a regra do modelo falhou")


def test_erro_do_validador_do_modelo_vai_na_mensagem_sem_campo():
    """O erro do modelo inteiro não tem campo em ``loc``: antes, a tradução levantava IndexError."""
    with pytest.raises(ValidationError, match=r"inválidos:\n  - a regra do modelo falhou\nParâmetros aceitos"):
        validar_entrada(_InputComRegra, {"a": 1}, "X.raspar()")


class TestLerIcal:
    def test_desdobra_linhas_e_tira_escapes(self):
        texto = (
            "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:1\r\nDESCRIPTION:Dia: terça\\, 9h\\nLocal: Plen\r\n ário\\; "
            "sala \\\\ 2\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"
        )

        assert ler_ical(texto) == [{"UID": "1", "DESCRIPTION": "Dia: terça, 9h\nLocal: Plenário; sala \\ 2"}]

    def test_parametros_ficam_de_fora_e_a_repetida_fica_com_o_primeiro(self):
        texto = (
            'BEGIN:VEVENT\nDTSTART;TZID="America/Sao_Paulo: BR":20270105T093000\nattendee:a\nATTENDEE:b\n'
            "END:VEVENT\n"
        )

        assert ler_ical(texto) == [{"DTSTART": "20270105T093000", "ATTENDEE": "a"}]

    def test_so_le_os_eventos(self):
        texto = "BEGIN:VCALENDAR\nPRODID:x\nBEGIN:VEVENT\nUID:1\nEND:VEVENT\nBEGIN:VEVENT\nUID:2\nEND:VEVENT\n"

        assert ler_ical(texto) == [{"UID": "1"}, {"UID": "2"}]
        assert not ler_ical("BEGIN:VCALENDAR\r\nEND:VCALENDAR\r\n")

    def test_begin_e_end_em_qualquer_caixa_e_componente_de_dentro_fica_de_fora(self):
        texto = (
            "begin:vevent \nUID:1\nBEGIN:VALARM\nDESCRIPTION:alarme\nTRIGGER:-PT15M\nEND:VALARM\n"
            "SUMMARY:Sessão\nend:vevent\n"
        )

        assert ler_ical(texto) == [{"UID": "1", "SUMMARY": "Sessão"}]
