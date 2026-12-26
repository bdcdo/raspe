"""Contratos offline de ``raspe.senado_reunioes_documentos()``.

Os samples guardam o endereço do redirecionamento real (``tests/fixtures/capture/senado_reunioes.py``).
"""

import json

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoReunioesDocumentos
from raspe.scrapers.senado_reunioes import ScraperSenadoReunioesDocumentos
from tests._helpers import amostra_api, registrar_404_sem_corpo_senado, registrar_erro_senado

API = "https://legis.senado.leg.br/dadosabertos/comissao/reuniao"
COLUNAS = OutputSenadoReunioesDocumentos.colunas()


def _registrar(sigla: str, documento: str, endereco: str) -> None:
    responses.add(responses.GET, f"{API}/{sigla}/documento/{documento}", status=307, headers={"Location": endereco})


@pytest.fixture
def scraper():
    return ScraperSenadoReunioesDocumentos(debug=False)


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_duas_comissoes(scraper, mocker):
    """O redirecionamento não é seguido: o ``responses`` recusaria o pedido do PDF."""
    mocker.patch("time.sleep")
    enderecos = [
        json.loads(amostra_api(f"senado_reunioes_documentos/{sigla}.json"))[0]["url"] for sigla in ("CCJ", "CAE")
    ]
    _registrar("CCJ", "resultado", enderecos[0])
    _registrar("CAE", "resultado", enderecos[1])

    df = scraper.raspar(sigla_comissao=["ccj", "CAE"], tipo_documento="resultado")

    assert list(df.columns) == COLUNAS
    assert df.values.tolist() == [["CCJ", "resultado", enderecos[0]], ["CAE", "resultado", enderecos[1]]]


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page(scraper):
    _registrar("CCJ", "pauta", "https://legis.senado.leg.br/doc/1")

    df = scraper.raspar(sigla_comissao="CCJ", tipo_documento="pauta")

    assert df["url"].tolist() == ["https://legis.senado.leg.br/doc/1"]


@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_comissao_inexistente(scraper):
    """A comissão ou o documento que não existe responde 404 sem corpo."""
    registrar_404_sem_corpo_senado(f"{API}/XXXX/documento/pauta")

    df = scraper.raspar(sigla_comissao="XXXX", tipo_documento="pauta")

    assert df.empty and list(df.columns) == COLUNAS


@responses.activate(assert_all_requests_are_fired=True)
def test_resposta_sem_redirecionamento_levanta(scraper):
    responses.add(responses.GET, f"{API}/CCJ/documento/pauta", body="<html>manutenção</html>")

    with pytest.raises(APIError, match="não traz o endereço"):
        scraper.raspar(sigla_comissao="CCJ", tipo_documento="pauta")


@responses.activate(assert_all_requests_are_fired=True)
def test_404_de_rota_inexistente_levanta(scraper):
    registrar_erro_senado(f"{API}/CCJ/documento/pauta", detail="No static resource dadosabertos/x.")

    with pytest.raises(APIError, match="recusou a consulta"):
        scraper.raspar(sigla_comissao="CCJ", tipo_documento="pauta")


@pytest.mark.parametrize("parametros", [
    {"sigla_comissao": "CCJ"}, {"tipo_documento": "pauta"}, {"sigla_comissao": "CCJ", "tipo_documento": "ata"},
])
def test_pede_a_comissao_e_um_documento_da_lista(scraper, parametros):
    with pytest.raises(ValidationError):
        scraper.raspar(**parametros)
