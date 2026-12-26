"""Contratos offline das listas de referência do Senado.

Samples reais de ``tests/fixtures/capture/senado_referencias.py``. Não há busca vazia:
a ``tabela`` é uma das listas de ``TabelaDoSenado``, todas com itens, e o schema recusa as demais.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import OutputSenadoReferencias
from raspe.scrapers.senado_referencias import ScraperSenadoReferencias
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos"

# Sample -> (lista, itens): sete em XML convertido e seis em JSON.
AMOSTRAS = {
    "destinos": ("processo/destinos", 4),
    "tipos_colegiado": ("comissao/lista/tiposColegiado", 36),
    "partidos": ("composicao/lista/partidos", 108),
    "classes_legislacao": ("legislacao/classes", 205),
    "tipos_norma": ("legislacao/tiposNorma", 152),
    "legislaturas": ("plenario/lista/legislaturas", 59),
    "tipos_sessao": ("plenario/tiposSessao", 17),
    "tipos_uso_palavra": ("senador/lista/tiposUsoPalavra", 30),
    "assuntos": ("processo/assuntos", 65),
    "classes_processo": ("processo/classes", 10),
    "tipos_documento": ("processo/documento/tipos", 174),
    "entes": ("processo/entes", 10),
    "tipos_atualizacao": ("processo/tipos-atualizacao", 11),
}


def _registrar(amostra: str) -> None:
    registrar_api(f"{API}/{AMOSTRAS[amostra][0]}", f"senado_referencias/{amostra}")


def _raspar(amostra: str):
    _registrar(amostra)
    return ScraperSenadoReferencias(debug=False).raspar(tabela=AMOSTRAS[amostra][0])


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_lista_em_xml_e_lista_em_json(mocker):
    dormir = mocker.patch("time.sleep")
    _registrar("tipos_colegiado")
    _registrar("assuntos")

    df = ScraperSenadoReferencias(debug=False).raspar(tabela=["comissao/lista/tiposColegiado", "processo/assuntos"])

    assert list(df.columns) == OutputSenadoReferencias.colunas()
    assert df["tabela"].value_counts().to_dict() == {"comissao/lista/tiposColegiado": 36, "processo/assuntos": 65}
    # A barra da lista fica no caminho, com dois ou três trechos.
    assert [c.request.url for c in responses.calls] == [
        f"{API}/comissao/lista/tiposColegiado", f"{API}/processo/assuntos"
    ]
    colegiados = df[df["tabela"] == "comissao/lista/tiposColegiado"]
    # O XML convertido manda o código como texto; a coluna é inteira.
    assert colegiados.iloc[0][["codigo", "sigla", "casa", "ativo"]].tolist() == [124, "CCMO", "CN", "S"]
    assert str(df["codigo"].dtype) == "Int64" and colegiados["id"].isna().all()
    assunto = df[df["tabela"] == "processo/assuntos"].iloc[0]
    assert assunto[["id", "assunto_geral", "data_inicio"]].tolist() == [81, "Administrativo", "2009-11-25"]
    dormir.assert_called_once()


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page():
    df = _raspar("destinos")

    assert list(df.columns) == OutputSenadoReferencias.colunas()
    assert df.loc[0, ["tabela", "sigla", "descricao"]].tolist() == ["processo/destinos", "ARQUIVO", "Ao arquivo"]
    assert len(df) == 4


@pytest.mark.parametrize("amostra", list(AMOSTRAS))
@responses.activate(assert_all_requests_are_fired=True)
def test_toda_lista_le_os_itens(amostra):
    """Cada forma de resposta (``Lista* > coleção > item`` ou a lista em JSON) dá um item por linha."""
    df = _raspar(amostra)

    assert list(df.columns) == OutputSenadoReferencias.colunas()
    assert len(df) == AMOSTRAS[amostra][1]


@responses.activate(assert_all_requests_are_fired=True)
def test_listas_aninhadas_vem_como_a_api_as_escreve():
    legislaturas = _raspar("legislaturas").set_index("numero_legislatura")
    classes = _raspar("classes_processo")

    # A legislatura futura não tem sessões legislativas; as demais vêm numa lista, uma por sessão.
    assert legislaturas.loc[59, "sessoes_legislativas"] == []
    sessoes = legislaturas.loc[57, "sessoes_legislativas"]
    assert len(sessoes) == 7 and sessoes[0]["TipoSessaoLegislativa"] == "Preparatória"
    # A árvore de processo/classes fica inteira em ``filhos``.
    assert classes.loc[0, ["codigo", "nome"]].tolist() == [33685789, "Administração Pública"]
    assert classes.loc[0, "filhos"][0]["nome"] == "Agentes Públicos"


@pytest.mark.parametrize("tabela, corpo", [
    ("processo/siglas", []),
    ("plenario/tiposSessao", {"ListaTiposSessao": {"noNamespaceSchemaLocation": "x", "Metadados": {"Versao": "4"}}}),
], ids=["json", "xml_convertido"])
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_lista_sem_itens(tabela, corpo):
    """Nenhuma lista veio vazia na captura; o corpo sem itens, nas duas formas, sai sem linhas."""
    responses.add(responses.GET, f"{API}/{tabela}", json=corpo)

    df = ScraperSenadoReferencias(debug=False).raspar(tabela=tabela)

    assert df.empty and list(df.columns) == OutputSenadoReferencias.colunas()


@responses.activate(assert_all_requests_are_fired=True)
def test_senador_partidos_e_a_lista_de_partidos():
    """``senador/partidos`` redireciona ao mesmo arquivo de ``composicao/lista/partidos``: o sample serve aos dois."""
    registrar_api(f"{API}/senador/partidos", "senado_referencias/partidos")

    df = ScraperSenadoReferencias(debug=False).raspar(tabela="senador/partidos")

    assert len(df) == 108 and df["tabela"].eq("senador/partidos").all()


@pytest.mark.parametrize("tabela", ["plenario/legislatura/20241219", "processo"])
@responses.activate
def test_lista_fora_do_literal_recusa(tabela):
    with pytest.raises(ValidationError, match="tabela"):
        ScraperSenadoReferencias(debug=False).raspar(tabela=tabela)
