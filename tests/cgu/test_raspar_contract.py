"""Contratos offline dos pedidos de acesso à informação da CGU (``raspe.scraper("cgu")``).

Samples de ``tests/fixtures/capture/cgu.py``: ZIPs com o cabeçalho real, as categorias do Fala.BR e o resto fictício.
"""

import io
import os
import time
import zipfile
from collections.abc import Callable
from datetime import date
from http import HTTPStatus
from pathlib import Path

import pytest
import responses
from responses.matchers import header_matcher

from raspe.exceptions import APIError, RateLimitError, ScraperError, ValidationError
from raspe.schemas import OutputCGUPedidos, OutputCGUPedidosTextos, OutputCGURecursos, OutputCGURecursosTextos
from raspe.scrapers.cgu import ScraperCGUPedidos, ScraperCGUPedidosTextos, ScraperCGURecursos, ScraperCGURecursosTextos
from tests._helpers import load_sample_bytes

BASE = "https://dadosabertos-download.cgu.gov.br/FalaBR/"
PEDIDOS = f"{BASE}Arquivos_FalaBR/Pedidos_csv_"
RECURSOS = f"{BASE}Arquivos_FalaBR/Recursos_Reclamacoes_csv_"
TEXTOS = f"{BASE}Arquivos_FalaBR_Filtrado/Arquivos_csv_"
ANO_2025 = {"data_inicio": "2025-01-01", "data_fim": "2025-12-31"}
DOIS_ANOS = {"data_inicio": "2024-01-01", "data_fim": "2025-12-31"}
ETAG = '"abc-1"'


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


def _amostra(nome: str) -> bytes:
    return load_sample_bytes("cgu", f"raspar/{nome}")


def registrar(url: str, amostra: str | bytes, **kwargs) -> None:
    """Registra o ZIP de um ano, com ETag; ``amostra`` é o nome do sample ou o corpo."""
    corpo = _amostra(amostra) if isinstance(amostra, str) else amostra
    responses.add(responses.GET, url, body=corpo, content_type="application/zip", headers={"ETag": ETAG}, **kwargs)


def _pedidos() -> list[str]:
    return [str(chamada.request.url) for chamada in responses.calls]


def _com_membro(amostra: str, nome: str, corpo: bytes) -> bytes:
    """O sample com mais um arquivo dentro."""
    memoria = io.BytesIO(_amostra(amostra))
    with zipfile.ZipFile(memoria, "a") as z:
        z.writestr(nome, corpo)
    return memoria.getvalue()


def _editado(amostra: str, editar: Callable[[str], str]) -> bytes:
    """O sample com o texto de cada CSV mudado por ``editar``."""
    memoria = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(_amostra(amostra))) as origem, zipfile.ZipFile(memoria, "w") as saida:
        for nome in origem.namelist():
            saida.writestr(nome, editar(origem.read(nome).decode("utf-16")).encode("utf-16"))
    return memoria.getvalue()


def _so_o_cabecalho(amostra: str) -> bytes:
    return _editado(amostra, lambda texto: texto.split("\r\n")[0] + "\r\n")


def _trocado(amostra: str, de: str, para: str) -> bytes:
    """O sample com um trecho do CSV trocado."""
    def trocar(texto: str) -> str:
        assert de in texto
        return texto.replace(de, para)
    return _editado(amostra, trocar)


def _envelhecer(pasta, horas: int) -> None:
    """Faz de conta que as cópias do cache foram conferidas há ``horas`` horas."""
    registros = list((pasta / "cgu").glob("*.versao"))
    assert registros
    for registro in registros:
        os.utime(registro, (time.time() - horas * 3600,) * 2)


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_junta_os_anos_do_periodo(tmp_path):
    registrar(f"{PEDIDOS}2024.zip", "Pedidos_csv_2024.zip")
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")

    df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**DOIS_ANOS)

    assert _pedidos() == [f"{PEDIDOS}2024.zip", f"{PEDIDOS}2025.zip"]
    assert list(df.columns) == OutputCGUPedidos.colunas()
    assert df["data_registro"].str[:4].value_counts().to_dict() == {"2024": 6, "2025": 7}
    negado = df.iloc[-1]
    assert (negado["data_registro"], negado["prazo_atendimento"], negado["data_resposta"]) == (
        "2025-03-07", "2025-03-17", "2025-03-12",
    )
    assert negado["decisao"] == "Acesso Negado"
    assert negado["especificacao_decisao"] == "Dados pessoais (art. 31 da Lei nº 12527/2011)"
    assert (negado["protocolo_pedido"], negado["prazo_restricao_acesso"]) == ("00000000000000007", 100)


@responses.activate(assert_all_requests_are_fired=True)
def test_celula_com_espaco_ou_caractere_nulo_vira_nula(tmp_path):
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")

    df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert df["motivo_negativa_acesso"].isna().tolist() == [True] * 4 + [False, True, False]
    assert df["uf"].isna().tolist() == [True, True, False, True, True, True, True]


TABELAS = pytest.mark.parametrize(("classe", "url", "amostra", "saida"), [
    (ScraperCGUPedidos, PEDIDOS, "Pedidos_csv_2025.zip", OutputCGUPedidos),
    (ScraperCGURecursos, RECURSOS, "Recursos_Reclamacoes_csv_2025.zip", OutputCGURecursos),
    (ScraperCGUPedidosTextos, TEXTOS, "Arquivos_csv_2025.zip", OutputCGUPedidosTextos),
    (ScraperCGURecursosTextos, TEXTOS, "Arquivos_csv_2025.zip", OutputCGURecursosTextos),
], ids=["pedidos", "recursos", "pedidos_textos", "recursos_textos"])


@TABELAS
@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_corta_pelos_dias_do_periodo(tmp_path, classe, url, amostra, saida):
    registrar(f"{url}2025.zip", amostra)

    df = classe(debug=False, pasta_cache=tmp_path).raspar(data_inicio="02/03/2025", data_fim="2025-03-04")

    assert list(df.columns) == saida.colunas()
    assert df["data_registro"].tolist() == ["2025-03-02", "2025-03-03", "2025-03-04"]


@TABELAS
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_so_com_cabecalho(tmp_path, classe, url, amostra, saida):
    registrar(f"{url}2025.zip", _so_o_cabecalho(amostra))

    df = classe(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert df.empty and list(df.columns) == saida.colunas()


@pytest.mark.parametrize(("orgao", "ids"), [
    ("uff", [1000002]),
    ("INSS - Instituto Nacional", [1000006]),  # no arquivo, o traço é maior (–)
    ("PORTUARIA DE SANTOS", [1000001, 1000007]),
    ("inexistente", []),
])
@responses.activate(assert_all_requests_are_fired=True)
def test_filtro_de_orgao_nos_pedidos(tmp_path, orgao, ids):
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")

    df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025, orgao=orgao)

    assert df["id_pedido"].tolist() == ids


@responses.activate(assert_all_requests_are_fired=True)
def test_recursos_filtram_pelo_orgao_do_pedido(tmp_path):
    """O recurso do MTE foi julgado pela CGU: vem na busca pelo MTE, e não na busca pela CGU."""
    registrar(f"{RECURSOS}2025.zip", "Recursos_Reclamacoes_csv_2025.zip")
    raspador = ScraperCGURecursos(debug=False, pasta_cache=tmp_path)

    mte = raspador.raspar(**ANO_2025, orgao="mte -")
    cgu = raspador.raspar(**ANO_2025, orgao="cgu")

    assert list(mte.columns) == OutputCGURecursos.colunas()
    assert mte[["id_recurso", "instancia", "id_recurso_precedente"]].values.tolist() == [[2000005, "CGU", 2000001]]
    assert cgu["id_recurso"].tolist() == [2000002, 2000003]


@responses.activate(assert_all_requests_are_fired=True)
def test_tabelas_de_textos_leem_o_mesmo_zip(tmp_path):
    registrar(f"{TEXTOS}2015.zip", "Arquivos_csv_2015.zip")
    ano = {"data_inicio": "2015-01-01", "data_fim": "2015-12-31"}

    pedidos = ScraperCGUPedidosTextos(debug=False, pasta_cache=tmp_path).raspar(**ano)
    recursos = ScraperCGURecursosTextos(debug=False, pasta_cache=tmp_path).raspar(**ano)

    assert len(responses.calls) == 1
    assert list(pedidos.columns) == OutputCGUPedidosTextos.colunas()
    assert list(recursos.columns) == OutputCGURecursosTextos.colunas()
    # As aspas são do texto, e não delimitam o campo.
    assert set(pedidos["detalhamento_solicitacao"]) == {'"Pedido" fictício'}
    assert set(recursos["desc_recurso"]) == {"Recurso fictício"}


@pytest.mark.parametrize("nome", ["20251227_Solicitantes_csv_2025.csv", "20251227_perfil_csv_2025.csv"])
@responses.activate(assert_all_requests_are_fired=True)
def test_solicitantes_nao_entram_no_cache(tmp_path, nome):
    """Nem com o nome que o CSV deles tem hoje, nem com outro."""
    corpo = _com_membro("Pedidos_csv_2025.zip", nome, b"dado pessoal")
    registrar(f"{PEDIDOS}2025.zip", corpo)

    df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert len(df) == 7
    assert sorted(p.name for p in (tmp_path / "cgu").iterdir()) == [
        "Pedidos_csv_2025.zip", "Pedidos_csv_2025.zip.versao",
    ]
    with zipfile.ZipFile(tmp_path / "cgu" / "Pedidos_csv_2025.zip") as z:
        assert z.namelist() == ["20251227_Pedidos_csv_2025.csv"]


@responses.activate(assert_all_requests_are_fired=True)
def test_copia_recente_nao_gera_pedido(tmp_path):
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")
    primeira = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)
    _envelhecer(tmp_path, 11)

    segunda = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert len(responses.calls) == 1
    assert segunda.equals(primeira)


@responses.activate(assert_all_requests_are_fired=True)
def test_copia_antiga_e_conferida_pelo_etag(tmp_path):
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")
    raspador.raspar(**ANO_2025)
    _envelhecer(tmp_path, 13)
    responses.reset()
    responses.add(
        responses.GET, f"{PEDIDOS}2025.zip", status=HTTPStatus.NOT_MODIFIED,
        match=[header_matcher({"If-None-Match": ETAG})],
    )

    assert len(raspador.raspar(**ANO_2025)) == 7
    # O 304 renova a cópia por mais 12 horas.
    assert len(raspador.raspar(**ANO_2025)) == 7
    assert len(responses.calls) == 1


@responses.activate(assert_all_requests_are_fired=True)
def test_arquivo_refeito_no_portal_substitui_a_copia(tmp_path):
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")
    raspador.raspar(**ANO_2025)
    _envelhecer(tmp_path, 13)
    responses.reset()
    registrar(f"{PEDIDOS}2025.zip", "no_results.zip")

    assert raspador.raspar(**ANO_2025).empty


@responses.activate(assert_all_requests_are_fired=True)
def test_captcha_guarda_os_anos_ja_baixados(tmp_path):
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)
    registrar(f"{PEDIDOS}2024.zip", "Pedidos_csv_2024.zip")
    responses.add(
        responses.GET, f"{PEDIDOS}2025.zip", status=HTTPStatus.METHOD_NOT_ALLOWED, content_type="text/html",
        headers={"x-amzn-waf-action": "captcha"},
    )

    with pytest.raises(RateLimitError, match="pediu captcha.*Espere uns 10 minutos"):
        raspador.raspar(**DOIS_ANOS)

    # Sem repetir o pedido ao portal que acabou de barrar.
    assert _pedidos() == [f"{PEDIDOS}2024.zip", f"{PEDIDOS}2025.zip"]
    responses.reset()
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")
    assert len(raspador.raspar(**DOIS_ANOS)) == 13
    assert len(responses.calls) == 1


@responses.activate(assert_all_requests_are_fired=True)
def test_resposta_que_nao_e_zip_levanta_e_nao_fica_no_cache(tmp_path):
    registrar(f"{PEDIDOS}2025.zip", b"Acesso negado")

    with pytest.raises(ScraperError, match="não é zip"):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert not list((tmp_path / "cgu").iterdir())


@pytest.mark.parametrize(("corpo", "motivo"), [
    (lambda: _amostra("Recursos_Reclamacoes_csv_2025.zip"), "traz 0 arquivos Pedidos"),
    (lambda: _trocado("Pedidos_csv_2025.zip", "FoiProrrogado", "Prorrogado"), "o cabeçalho mudou"),
    (lambda: _trocado("Pedidos_csv_2025.zip", "01/03/2025", "2025.03.01"), "há data_registro fora do formato"),
])
@responses.activate(assert_all_requests_are_fired=True)
def test_zip_diferente_do_esperado_levanta(tmp_path, corpo, motivo):
    registrar(f"{PEDIDOS}2025.zip", corpo())

    with pytest.raises(ScraperError, match=f"não pôde ser lido como CSV .*{motivo}"):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)


@responses.activate(assert_all_requests_are_fired=True)
def test_arquivo_inteiro_com_layout_novo_nao_e_baixado_de_novo(tmp_path):
    registrar(f"{PEDIDOS}2025.zip", _trocado("Pedidos_csv_2025.zip", "FoiProrrogado", "Prorrogado"))
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)

    for _ in range(2):
        with pytest.raises(ScraperError, match="o cabeçalho mudou.*atualize o raspe"):
            raspador.raspar(**ANO_2025)

    assert len(responses.calls) == 1


@responses.activate(assert_all_requests_are_fired=True)
def test_data_com_espaco_na_ponta_sai_em_iso(tmp_path):
    corpo = _trocado("Pedidos_csv_2025.zip", ";06/03/2025;", ";06/03/2025 ;")
    registrar(f"{PEDIDOS}2025.zip", corpo)

    df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert df["data_resposta"].iloc[0] == "2025-03-06"
    assert df["data_registro"].iloc[5] == "2025-03-06"


@pytest.mark.parametrize("data_fim", ["", "  ", None])
@responses.activate(assert_all_requests_are_fired=True)
def test_data_fim_em_branco_vai_ate_hoje(tmp_path, data_fim):
    ano = date.today().year
    registrar(f"{PEDIDOS}{ano}.zip", "Pedidos_csv_2025.zip")

    df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(data_inicio=f"{ano}-01-01", data_fim=data_fim)

    assert list(df.columns) == OutputCGUPedidos.colunas()


def test_pasta_cache_aceita_o_til():
    assert ScraperCGUPedidos(pasta_cache="~/dados").pasta_cache == Path.home() / "dados"


@responses.activate(assert_all_requests_are_fired=True)
def test_copia_estragada_no_cache_e_baixada_de_novo(tmp_path):
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")
    raspador.raspar(**ANO_2025)
    (tmp_path / "cgu" / "Pedidos_csv_2025.zip").write_bytes(b"cortado")

    with pytest.raises(ScraperError, match="BadZipFile"):
        raspador.raspar(**ANO_2025)

    assert len(raspador.raspar(**ANO_2025)) == 7


@responses.activate(assert_all_requests_are_fired=True)
def test_conteudo_estragado_no_cache_e_baixado_de_novo(tmp_path):
    """O índice do ZIP está inteiro, e o erro só aparece ao ler o conteúdo."""
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")
    raspador.raspar(**ANO_2025)
    copia = tmp_path / "cgu" / "Pedidos_csv_2025.zip"
    corpo = bytearray(copia.read_bytes())
    corpo[200:210] = b"\xff" * 10
    copia.write_bytes(corpo)

    with pytest.raises(ScraperError, match="não pôde ser lido como CSV"):
        raspador.raspar(**ANO_2025)

    assert len(raspador.raspar(**ANO_2025)) == 7


@responses.activate(assert_all_requests_are_fired=True)
def test_download_estragado_levanta_e_nao_fica_no_cache(tmp_path):
    corpo = bytearray(_amostra("Pedidos_csv_2025.zip"))
    corpo[200:210] = b"\xff" * 10
    registrar(f"{PEDIDOS}2025.zip", bytes(corpo))

    with pytest.raises(ScraperError, match="está estragado"):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert not list((tmp_path / "cgu").iterdir())


@responses.activate(assert_all_requests_are_fired=True)
def test_resposta_sem_etag_vale_pelas_mesmas_horas(tmp_path):
    raspador = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path)
    responses.add(responses.GET, f"{PEDIDOS}2025.zip", body=_amostra("Pedidos_csv_2025.zip"))
    raspador.raspar(**ANO_2025)
    raspador.raspar(**ANO_2025)
    assert len(responses.calls) == 1
    _envelhecer(tmp_path, 13)

    raspador.raspar(**ANO_2025)

    assert len(responses.calls) == 2
    assert "If-None-Match" not in responses.calls[1].request.headers


@responses.activate(assert_all_requests_are_fired=True)
def test_sobra_de_download_interrompido_sai_do_cache(tmp_path):
    """A pasta velha tem o ZIP com os solicitantes; a recente pode ser de outro processo."""
    velha, recente = (tmp_path / "cgu" / f"Pedidos_csv_2025.zip.{nome}.parcial" for nome in ("velha", "recente"))
    for pasta in (velha, recente):
        pasta.mkdir(parents=True)
        (pasta / "Pedidos_csv_2025.zip").write_bytes(b"dado pessoal")
    os.utime(velha, (time.time() - 25 * 3600,) * 2)
    registrar(f"{PEDIDOS}2025.zip", "Pedidos_csv_2025.zip")

    ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)

    assert not velha.exists() and recente.exists()


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_corrente_ainda_nao_publicado_avisa_e_devolve_os_outros(tmp_path):
    ano = date.today().year
    registrar(f"{PEDIDOS}{ano - 1}.zip", "Pedidos_csv_2025.zip")
    responses.add(responses.GET, f"{PEDIDOS}{ano}.zip", status=HTTPStatus.NOT_FOUND)

    with pytest.warns(UserWarning, match=f"não publica .*{ano}.zip .*não traz registros desse ano"):
        df = ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(data_inicio=f"{ano - 1}-01-01")

    assert list(df.columns) == OutputCGUPedidos.colunas()


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_fechado_que_sumiu_levanta(tmp_path):
    registrar(f"{PEDIDOS}2024.zip", "Pedidos_csv_2024.zip")
    responses.add(responses.GET, f"{PEDIDOS}2025.zip", status=HTTPStatus.NOT_FOUND)

    with pytest.raises(ScraperError, match="HTTP 404"):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**DOIS_ANOS)


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_ainda_nao_publicado_da_a_dica(tmp_path):
    responses.add(responses.GET, f"{PEDIDOS}2025.zip", status=HTTPStatus.NOT_FOUND)

    with pytest.raises(ScraperError, match="a CGU não publica .*HTTP 404.*termine o período no ano anterior"):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)


@responses.activate(assert_all_requests_are_fired=True)
def test_erro_http_sobe(tmp_path):
    responses.add(responses.GET, f"{PEDIDOS}2025.zip", status=HTTPStatus.FORBIDDEN)

    with pytest.raises(APIError, match="HTTP 403"):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**ANO_2025)


@pytest.mark.parametrize(("classe", "primeiro"), [(ScraperCGUPedidos, 2012), (ScraperCGUPedidosTextos, 2015)])
def test_periodo_anterior_ao_primeiro_arquivo_levanta(tmp_path, classe, primeiro):
    with pytest.raises(ScraperError, match=f"só publica arquivos de {primeiro} a "):
        classe(debug=False, pasta_cache=tmp_path).raspar(data_inicio="2010-01-01", data_fim="2011-12-31")


@pytest.mark.parametrize(("parametros", "motivo"), [
    ({}, "informe 'data_inicio'"),
    ({"data_inicio": "9999-01-01"}, "está no futuro"),
    ({"data_inicio": "2025-02-01", "data_fim": "2025-01-01"}, "não pode ser posterior"),
])
def test_periodo_invalido_nao_chega_ao_portal(tmp_path, parametros, motivo):
    with pytest.raises(ValidationError, match=motivo):
        ScraperCGUPedidos(debug=False, pasta_cache=tmp_path).raspar(**parametros)
