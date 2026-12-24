"""Contratos offline de ``raspe.senado_liderancas()``.

Samples reais, de ``tests/fixtures/capture/senado_blocos.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoLiderancas
from raspe.scrapers.senado_blocos import ScraperSenadoLiderancas
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos/composicao/lideranca"
COLUNAS = OutputSenadoLiderancas.colunas()


def _registrar(amostra: str, **params: str) -> None:
    registrar_api(API, "senado_blocos", f"senado_liderancas/{amostra}", **params)


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_historia_com_vigentes_e_encerradas(mocker):
    """``vigente=["S", "N"]`` faz as duas consultas: a história do Congresso inteira."""
    mocker.patch("time.sleep")
    _registrar("cn_s", casa="CN", vigente="S")
    _registrar("cn_n", casa="CN", vigente="N")

    df = ScraperSenadoLiderancas(debug=False).raspar(casa="CN", vigente=["S", "N"])

    assert list(df.columns) == COLUNAS
    assert len(df) == 39 + 87 and df["codigo"].is_unique and (df["casa"] == "CN").all()
    assert df["data_termino"].isna().sum() == 39
    assert str(df["codigo_bloco"].dtype) == "Int64"


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_lista_de_parlamentares(mocker):
    """Com o código do parlamentar vêm vigentes e encerradas, das três Casas."""
    mocker.patch("time.sleep")
    _registrar("5012", codigoParlamentar="5012")
    _registrar("5350", codigoParlamentar="5350")

    df = ScraperSenadoLiderancas(debug=False).raspar(codigo_parlamentar=[5012, 5350])

    assert list(df.columns) == COLUNAS
    assert df["codigo_parlamentar"].value_counts().to_dict() == {5012: 12, 5350: 12}
    assert set(df["casa"]) == {"SF", "CD", "CN"}
    assert df["observacoes"].notna().sum() == 8


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_sem_filtro_de_vigencia_so_as_vigentes():
    _registrar("vigentes_sf", casa="SF")

    df = ScraperSenadoLiderancas(debug=False).raspar(casa="SF")

    assert list(df.columns) == COLUNAS
    assert len(df) == 39 and df["data_termino"].isna().all()


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_do_bloco():
    _registrar("bloco_346", codigoBloco="346")

    df = ScraperSenadoLiderancas(debug=False).raspar(codigo_bloco=346)

    assert list(df.columns) == COLUNAS
    assert len(df) == 4 and (df["codigo_bloco"] == 346).all() and df["data_termino"].isna().sum() == 1


@responses.activate(assert_all_requests_are_fired=True)
def test_no_results():
    _registrar("no_results", codigoParlamentar="99999999")

    df = ScraperSenadoLiderancas(debug=False).raspar(codigo_parlamentar=99999999)

    assert df.empty
    assert list(df.columns) == COLUNAS


@pytest.mark.parametrize("parametros", [{"data_inicio": "2024-01-01"}, {"casa": "XX"}, {"vigente": "X"}])
def test_periodo_e_valores_fora_da_api_sao_recusados(parametros):
    """Não há filtro de período (a API só devolveria as lideranças contidas nele) e casa e vigente são fechados."""
    with pytest.raises(ValidationError):
        ScraperSenadoLiderancas(debug=False).raspar(**parametros)
