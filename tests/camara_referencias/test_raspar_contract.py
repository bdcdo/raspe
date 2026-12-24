"""Contratos offline das tabelas de referência da Câmara.

Samples reais de ``tests/fixtures/capture/camara_referencias.py``. Não há busca
vazia: a ``tabela`` é uma das 13 que existem, e o schema recusa as demais.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.scrapers.camara_referencias import ScraperCamaraReferencias
from tests._helpers import registrar_resposta_api

API = "https://dadosabertos.camara.leg.br/api/v2/referencias"
PASTA = "camara_referencias"


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_lista_de_tabelas(mocker):
    mocker.patch("time.sleep")
    registrar_resposta_api(f"{API}/eventos/codTipoEvento", PASTA, "camara_referencias/tipos_evento")
    registrar_resposta_api(f"{API}/deputados/codSituacao", PASTA, "camara_referencias/situacoes_deputado")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela=["eventos/codTipoEvento", "deputados/codSituacao"])

    assert list(df.columns) == ScraperCamaraReferencias.schema_saida.colunas()
    assert df["tabela"].value_counts().to_dict() == {"eventos/codTipoEvento": 41, "deputados/codSituacao": 8}
    # A barra da tabela fica no caminho: ``%2F`` a API recusa com 400.
    assert [c.request.url.split("?")[0] for c in responses.calls] == [
        f"{API}/eventos/codTipoEvento", f"{API}/deputados/codSituacao"
    ]
    # Os códigos são texto, e a tabela que se identifica pela sigla deixa ``cod`` vazio.
    situacoes = df[df["tabela"] == "deputados/codSituacao"]
    assert (situacoes["cod"] == "").all() and "A" in situacoes["sigla"].tolist()


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page():
    registrar_resposta_api(f"{API}/eventos/codTipoEvento", PASTA, "camara_referencias/tipos_evento")

    df = ScraperCamaraReferencias(debug=False).raspar(tabela="eventos/codTipoEvento")

    assert len(df) == 41 and df.loc[0, ["cod", "nome"]].tolist() == ["110", "Sessão Deliberativa"]


@responses.activate
def test_tabela_fora_da_lista_recusa():
    with pytest.raises(ValidationError, match="tabela"):
        ScraperCamaraReferencias(debug=False).raspar(tabela="referencias/uf")
