"""Contratos offline de ``corteidh.documentos()``, com respostas reais em páginas de 20."""

import json
from typing import Any

import pytest
import responses
from responses.matchers import query_param_matcher
from responses.registries import OrderedRegistry

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas import OutputCorteIDHDocumentos
from raspe.schemas.corteidh import PaisCorteIDH, TipoDocumentoCorteIDH
from raspe.scrapers.corteidh_documentos import (
    PAISES,
    TIPOS,
    URL_BASE,
    ScraperCorteIDHDocumentos,
    _data_do_titulo,
    _pais_do_titulo,
)
from tests._helpers import load_sample_bytes


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture(name="raspador")
def _raspador() -> ScraperCorteIDHDocumentos:
    raspador = ScraperCorteIDHDocumentos()
    raspador.ITENS_POR_PAGINA = 20
    return raspador


def _query(tipo: str, pagina: int = 1, por_pagina: int = 20, **extra: str) -> dict[str, Any]:
    return {
        "product_id": "WW", "jurisdiction": "EA", "content_type": "79", "bypass_rabl": "true",
        "include_local_exclusive": "true", "type": "document", "locale": "es", "sort": "date",
        "per_page": str(por_pagina), "page": str(pagina), "tipoDeDocumento": TIPOS[tipo], **extra,
    }


def _registrar(query: dict[str, Any], corpo: str | dict, status: int = 200) -> None:
    if isinstance(corpo, str):
        conteudo = load_sample_bytes("corteidh", f"documentos/{corpo}.json")
    else:
        conteudo = json.dumps(corpo).encode()
    responses.add(
        responses.GET, f"{URL_BASE}/search.json", body=conteudo, status=status, content_type="application/json",
        match=[query_param_matcher(query)],
    )


def _item(numero: int, dia: str | None, titulo: str = "Corte IDH. Caso X Vs. Chile.") -> dict[str, Any]:
    return {"id": numero, "title": titulo, "document_date": dia}


@responses.activate(registry=OrderedRegistry)
def test_typical_pagina_e_le_o_titulo(raspador):
    for pagina in (1, 2):
        _registrar(_query("opiniao_consultiva", pagina), f"page_0{pagina}")
    df = raspador.raspar(tipo="opiniao_consultiva")
    assert list(df.columns) == OutputCorteIDHDocumentos.colunas()
    assert len(df) == 33 and df["id_documento"].is_unique
    assert df["data"].is_monotonic_decreasing
    assert set(df["serie"]) == {"A"}
    assert set(range(1, 33)) <= set(df["numero"])
    oc21 = df.set_index("numero").loc[21]
    assert (oc21["data"], oc21["tipos"]) == ("2014-08-19", ["opiniao_consultiva"])
    assert df["pais"].isna().all()
    assert oc21["url"] == f"{URL_BASE}/es/vid/{oc21['id_documento']}"


@responses.activate
def test_single_page(raspador):
    _registrar(_query("pedido_opiniao_consultiva"), "single_page")
    df = raspador.raspar(tipo="pedido_opiniao_consultiva")
    assert len(df) == 15
    assert df["numero"].isna().all()


@responses.activate
def test_no_results(raspador):
    _registrar(_query("opiniao_consultiva", date="1970-01-01..1970-12-31"), "no_results")
    df = raspador.raspar(tipo="opiniao_consultiva", data_inicio="1970-01-01", data_fim="31/12/1970")
    assert df.empty
    assert list(df.columns) == OutputCorteIDHDocumentos.colunas()


@responses.activate
def test_sentencas_com_pais_e_serie(raspador):
    _registrar(_query("sentenca", estado=PAISES["Surinam"], date="2005-01-01..2008-12-31"), "sentencas")
    df = raspador.raspar(tipo="sentenca", pais="Surinam", data_inicio="2005-01-01", data_fim="2008-12-31")
    assert df["numero"].tolist() == [185, 172, 145, 124]
    assert set(df["serie"]) == {"C"} and set(df["pais"]) == {"Surinam"}
    assert df["data"].tolist() == ["2008-08-12", "2007-11-28", "2006-02-08", "2005-06-15"]


@responses.activate
@pytest.mark.parametrize(("periodo", "enviado"), [
    ({"data_fim": "1979-12-31"}, "1979-12-31..1979-12-31"),
    ({"data_inicio": "2999-01-01"}, "2999-01-01..2999-01-01"),
])
def test_ponta_que_falta_nao_inverte_o_periodo(raspador, periodo, enviado):
    _registrar(_query("sentenca", date=enviado), "no_results")
    assert raspador.raspar(tipo="sentenca", **periodo).empty


@responses.activate
def test_titulo_sem_pais_fica_com_o_do_filtro(raspador):
    _registrar(
        _query("supervisao", estado=PAISES["México"]),
        {"count": 1, "results": [_item(1, "2020/05/04", "Corte IDH. Asunto Y.")]},
    )
    assert raspador.raspar(tipo="supervisao", pais="mexico")["pais"].tolist() == ["México"]


@responses.activate
def test_data_do_titulo_vence_a_do_portal(raspador):
    _registrar(_query("sentenca"), {"count": 1, "results": [
        _item(1, "2016/10/28", "Corte IDH. Caso X Vs. Ecuador. Sentencia de 1 de septiembre de 2016."),
    ]})
    linha = raspador.raspar(tipo="sentenca").iloc[0]
    assert (linha["data"], linha["data_portal"]) == ("2016-09-01", "2016-10-28")


@responses.activate
def test_sem_tipo_faz_uma_busca_por_tipo_e_junta_o_repetido(raspador):
    for tipo in TIPOS:
        itens = [_item(1, "2020/05/04")] if tipo in ("supervisao", "medidas_provisorias") else []
        _registrar(_query(tipo), {"count": len(itens), "results": itens})
    df = raspador.raspar()
    assert len(responses.calls) == len(TIPOS)
    assert df["tipos"].tolist() == [["supervisao", "medidas_provisorias"]]


@responses.activate
def test_pais_sem_tipo_nao_pede_as_opinioes(raspador):
    for tipo in set(TIPOS) - {"opiniao_consultiva"}:
        _registrar(_query(tipo, estado=PAISES["Chile"]), "no_results")
    assert raspador.raspar(pais="Chile").empty
    assert len(responses.calls) == len(TIPOS) - 1


class TestLimiteDoPortal:
    @pytest.fixture(autouse=True)
    def _limite_de_dois(self, raspador):
        raspador.ITENS_POR_PAGINA = raspador.MAX_RESULTADOS = 2

    @responses.activate(registry=OrderedRegistry)
    def test_continua_do_dia_do_ultimo_e_nao_repete(self, raspador):
        _registrar(_query("supervisao", por_pagina=2), {
            "count": 3, "results": [_item(3, "2022/01/01"), _item(2, "2021/01/01")],
        })
        _registrar(_query("supervisao", por_pagina=2, date="1980-01-01..2021-01-01"), {
            "count": 2, "results": [_item(2, "2021/01/01"), _item(1, "2020/01/01")],
        })
        assert raspador.raspar(tipo="supervisao")["id_documento"].tolist() == [3, 2, 1]

    @responses.activate(registry=OrderedRegistry)
    @pytest.mark.parametrize("dia_do_titulo", ["5 de mayo de 2022", "5 de mayo de 2001"])
    def test_continua_pela_data_do_portal_e_nao_pela_do_titulo(self, raspador, dia_do_titulo):
        sem_data = _item(2, None, f"Corte IDH. Asunto X. Resolución de {dia_do_titulo}.")
        _registrar(_query("supervisao", por_pagina=2, date="1980-01-01..2021-12-31"), {
            "count": 3, "results": [_item(3, "2021/06/01"), sem_data],
        })
        _registrar(_query("supervisao", por_pagina=2, date="1980-01-01..2021-06-01"), {
            "count": 2, "results": [sem_data, _item(1, "2020/01/01")],
        })
        df = raspador.raspar(tipo="supervisao", data_fim="2021-12-31")
        assert set(df["id_documento"]) == {1, 2, 3}

    @responses.activate(registry=OrderedRegistry)
    def test_total_que_nao_bate_avisa(self, raspador):
        _registrar(_query("supervisao", por_pagina=2), {
            "count": 4, "results": [_item(4, "2022/01/01"), _item(3, "2021/01/01")],
        })
        _registrar(_query("supervisao", por_pagina=2, date="1980-01-01..2021-01-01"), {
            "count": 1, "results": [_item(3, "2021/01/01")],
        })
        with pytest.warns(UserWarning, match="informou 4 documentos, e vieram 2"):
            raspador.raspar(tipo="supervisao")

    @responses.activate
    def test_dia_que_passa_do_limite_levanta(self, raspador):
        _registrar(_query("supervisao", por_pagina=2, date="1980-01-01..2022-01-01"), {
            "count": 3, "results": [_item(3, "2022/01/01"), _item(2, "2022/01/01")],
        })
        with pytest.raises(ScraperError, match="até 2022-01-01"):
            raspador.raspar(tipo="supervisao", data_fim="2022-01-01")


@responses.activate
def test_sem_titulo_avisa_e_mantem_a_linha(raspador):
    _registrar(_query("sentenca"), {"count": 1, "results": [{"id": 9, "document_date": "2023/02/17"}]})
    with pytest.warns(UserWarning, match="sem título"):
        linha = raspador.raspar(tipo="sentenca").iloc[0]
    assert linha["data"] == "2023-02-17"
    assert linha[["titulo", "pais"]].isna().all()


@responses.activate
@pytest.mark.parametrize(("corpo", "status", "mensagem"), [
    ({"error": "pagination_limit_exceeded"}, 404, "HTTP 404"),
    ({"results": []}, 200, "sem a contagem"),
])
def test_resposta_que_nao_e_a_busca_levanta(raspador, corpo, status, mensagem):
    _registrar(_query("sentenca"), corpo, status)
    with pytest.raises(APIError, match=mensagem):
        raspador.raspar(tipo="sentenca")


def test_pais_desconhecido_e_recusado(raspador):
    with pytest.raises(ValidationError, match="pais"):
        raspador.raspar(pais="Portugal")


def test_opcoes_do_schema_sao_as_do_portal():
    assert set(TipoDocumentoCorteIDH.__args__) == set(TIPOS)
    assert set(PaisCorteIDH.__args__) == {"", *PAISES}


@pytest.mark.parametrize(("titulo", "pais"), [
    ("Corte IDH. Caso X Vs. Perú. Fondo.", "Perú"),
    ("Corte IDH. Caso X Vs. República Dominicana.", "República Dominicana"),
    ("Corte IDH. Caso X Vs. Dominicana.", "República Dominicana"),
    ("I/A Court H.R., Case of X v. Peru. Request for Provisional Measures.", "Perú"),
    ("Corte IDH. Asunto X respecto de la República Bolivariana de Venezuela. Medidas.", "Venezuela"),
    ("Corte IDH. Solicitud de Opinión Consultiva presentada por Chile.", None),
])
def test_pais_do_titulo(titulo, pais):
    assert _pais_do_titulo(titulo) == pais


@pytest.mark.parametrize(("titulo", "data"), [
    ("Interpretación de la Sentencia de 1 de julio de 2006. Sentencia de 2 de agosto de 2008.", "2008-08-02"),
    ("Sentencia de 29 de noviembre de 2005. Sentencia de 1º de julio de 2006.", "2006-07-01"),
    ("Resolución de 31 de febrero de 2020.", None),
    ("Corte IDH. Asunto X.", None),
])
def test_data_do_titulo(titulo, data):
    assert _data_do_titulo(titulo) == data
