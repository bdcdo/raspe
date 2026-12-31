"""Contratos offline dos microdados de patentes e marcas do INPI (``raspe.scraper("inpi")``).

Samples de ``tests/fixtures/capture/inpi.py``: o trecho da página da BADEPI que o raspador lê e um ZIP por ativo, com
poucas linhas de cada tabela e os dados de pessoas trocados por valores fictícios.
"""

import io
import os
import re
import time
import zipfile
from collections.abc import Callable

import pytest
import requests
import responses

import raspe
from raspe.exceptions import ScraperError, ValidationError
from raspe.schemas import InputINPI
from raspe.scrapers.inpi import _e_cnpj, _Trecho
from tests._helpers import load_sample_bytes

PAGINA = "https://www.gov.br/inpi/pt-br/inpi-data/dados-e-series-temporais/badepi"
PATENTES = "https://inpidrive.inpi.gov.br/index.php/s/G33ljb4puihwzDR/download"
MARCAS = "https://inpidrive.inpi.gov.br/index.php/s/muKXZIss7b6t1Mc/download"
#: Coleta -> uma busca que traz a tabela inteira do sample, e quantas linhas são.
TODAS = {
    "patentes": ({"ano_inicio": 2000}, 9),
    "patentes_depositantes": ({"nome": "pessoa"}, 5),
    "patentes_inventores": ({"nome": "pessoa"}, 3),
    "patentes_despachos": ({"data_inicio": "2000-01-01"}, 3),
    "patentes_ipc": ({"no_pedido": [f"10201200000{n}" for n in range(1, 4)]}, 4),
    "patentes_pct": ({}, 3),
    "patentes_prioridades": ({}, 2),
    "marcas": ({"ano_inicio": 2000}, 7),
    "marcas_depositantes": ({"nome": "pessoa"}, 3),
    "marcas_despachos": ({"data_inicio": "2000-01-01"}, 3),
    "marcas_classes": ({"classe_nice": [30, 35, 41]}, 3),
}


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture
def raspador(tmp_path):
    """O raspador de uma coleta, como ``raspe.scraper("inpi")`` o cria."""
    return raspe.scraper("inpi", debug=False, pasta_cache=tmp_path)._raspador


def _amostra(nome: str) -> bytes:
    return load_sample_bytes("inpi", f"raspar/{nome}")


def registrar(ptn: bytes | None = None, mrc: bytes | None = None, pagina: bytes | None = None) -> None:
    """Registra a página e os dois ZIPs, que só atendem a pedido de trecho, como o INPI Drive."""
    responses.add(responses.GET, PAGINA, body=pagina or _amostra("pagina.html"), content_type="text/html")
    zips = {PATENTES: ptn or _amostra("badepiv12_ptn.zip"), MARCAS: mrc or _amostra("badepiv12_mrc.zip")}
    for url, corpo in zips.items():
        def trecho(pedido, corpo=corpo):
            faixa = re.fullmatch(r"bytes=(\d*)-(\d+)", pedido.headers["Range"])
            assert faixa
            inicio, fim = (
                (int(faixa[1]), int(faixa[2])) if faixa[1] else (max(0, len(corpo) - int(faixa[2])), len(corpo) - 1)
            )
            return 206, {"Content-Range": f"bytes {inicio}-{fim}/{len(corpo)}"}, corpo[inicio:fim + 1]
        responses.add_callback(responses.GET, url, callback=trecho, content_type="application/zip")


def pedidos(url: str) -> list[str | None]:
    """A faixa de bytes de cada pedido feito a ``url``."""
    return [c.request.headers.get("Range") for c in responses.calls if c.request.url == url]


def _alterar(nome: str, mudar: Callable[[bytes], bytes]) -> bytes:
    """O ZIP de patentes com uma das tabelas alterada."""
    saida = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(_amostra("badepiv12_ptn.zip"))) as z, zipfile.ZipFile(saida, "w") as novo:
        for item in z.namelist():
            corpo = z.read(item)
            novo.writestr(item, mudar(corpo) if item.endswith(f"_{nome}.csv") else corpo)
    return saida.getvalue()


@pytest.mark.parametrize("coleta", TODAS)
@responses.activate
def test_typical_traz_a_tabela_com_as_colunas_do_schema(tmp_path, coleta):
    registrar()
    filtros, linhas = TODAS[coleta]
    inpi = raspe.scraper("inpi", debug=False, pasta_cache=tmp_path)

    df = getattr(inpi, coleta)(**filtros)

    assert list(df.columns) == inpi.coletas()[coleta].schema_saida.colunas()
    assert len(df) == linhas
    for coluna in df.columns[df.columns.str.startswith("dt_")]:
        assert df[coluna].dropna().str.fullmatch(r"\d{4}-\d\d-\d\d").all()
    assert df["no_pedido"].str.fullmatch(r"\w+").all()


@responses.activate
def test_single_page_baixa_so_a_tabela_e_uma_vez(raspador, tmp_path):
    """Um pedido à página, um ao índice do ZIP e um à tabela; na segunda busca, nenhum."""
    registrar()
    raspador("patentes_pct").raspar()
    raspador("patentes_pct").raspar()

    assert len(pedidos(PAGINA)) == 1
    indice, trecho = pedidos(PATENTES)
    assert indice == "bytes=-65536"
    with zipfile.ZipFile(io.BytesIO(_amostra("badepiv12_ptn.zip"))) as z:
        membro = z.getinfo("badepiv12_ptn_pct.csv")
    assert trecho.startswith(f"bytes={membro.header_offset}-")
    with zipfile.ZipFile(tmp_path / "inpi" / "ptn_pct.zip") as z:
        assert z.namelist() == ["badepiv12_ptn_pct.csv"]


@pytest.mark.parametrize("coleta", TODAS)
@responses.activate
def test_no_results_mantem_as_colunas(raspador, coleta):
    registrar(ptn=_amostra("no_results_ptn.zip"), mrc=_amostra("no_results_mrc.zip"))
    tabela = raspador(coleta)
    df = tabela.raspar(**TODAS[coleta][0])
    assert df.empty and list(df.columns) == tabela.schema_saida.colunas()


@responses.activate
def test_titulo_com_ponto_e_virgula_aspas_e_quebra_de_linha(raspador):
    registrar()
    titulos = raspador("patentes").raspar(ano_inicio=2000)["nm_titulo_patente"].dropna().tolist()
    assert 'FILTRO FICTÍCIO 3 "COM ASPAS"' in titulos
    assert "FILTRO FICTÍCIO 4; COM PONTO E VÍRGULA" in titulos
    assert any("\nSEGUNDA LINHA “COM ASPAS CURVAS”" in titulo for titulo in titulos)


@responses.activate
def test_filtros_dos_depositos(raspador):
    registrar()
    patentes = raspador("patentes")
    assert set(patentes.raspar(ano_inicio=2003)["ano"]) == {2003, 2013}
    assert set(patentes.raspar(ano_inicio=2001, ano_fim=2003)["ano"]) == {2003}
    assert set(patentes.raspar(ano_fim=2000)["ano"]) == {2000}
    assert len(patentes.raspar(titulo="ficticio 4;")) == 1
    assert len(raspador("marcas").raspar(titulo="ficticia 1")) == 1


@responses.activate
def test_lista_de_pedidos_le_a_tabela_uma_vez(raspador, mocker):
    registrar()
    patentes = raspador("patentes")
    leitura = mocker.spy(patentes, "_blocos")
    df = patentes.raspar(no_pedido=["PI0300001", "pi0300008 ", "102012000009", "102012999999"])
    assert df["no_pedido"].tolist() == ["PI0300001", "PI0300008", "102012000009"]
    assert leitura.call_count == 1
    assert patentes.raspar(no_pedido="PI0300008")["ano"].tolist() == [2003]


@responses.activate
def test_lista_vazia_nao_faz_pedido(raspador):
    patentes = raspador("patentes")
    df = patentes.raspar(no_pedido=[])
    assert df.empty and list(df.columns) == patentes.schema_saida.colunas()
    assert not responses.calls


@responses.activate
def test_filtros_das_demais_tabelas(raspador):
    registrar()
    depositantes = raspador("patentes_depositantes").raspar(nome="ficticia", uf="sp")
    assert set(depositantes["cd_uf_pfpj"]) == {"SP"}
    assert raspador("patentes_ipc").raspar(ipc="a61k")["cd_classif"].tolist() == ["A61K 8/18"]
    assert raspador("marcas_classes").raspar(classe_nice=41)["cd_classe_nice"].tolist() == [41]
    despachos = raspador("marcas_despachos")
    assert despachos.raspar(codigo_despacho=["ipas158", "DESP000"])["cd_despach_rpi"].tolist() == ["DESP000", "IPAS158"]
    assert len(despachos.raspar(data_inicio="2010-03-02", data_fim="02/03/2010")) == 3
    assert len(despachos.raspar(data_inicio="2010-03-02", data_fim=" ")) == 3
    assert despachos.raspar(data_inicio="2010-03-03").empty and despachos.raspar(data_fim="2010-03-01").empty


@pytest.mark.parametrize("codigo", ["16.1", ["9.1", "16.1"]])
@responses.activate
def test_concessao_avisa_do_corte_de_2000(raspador, codigo):
    registrar()
    with pytest.warns(UserWarning, match="desde 2000"):
        df = raspador("patentes_despachos").raspar(codigo_despacho=codigo)
    assert df["ds_tipo_despach"].tolist() == ["Concessão de Patente ou Certificado de Adição de Invenção"]


@pytest.mark.parametrize("coleta", ["patentes_depositantes", "marcas_depositantes"])
@responses.activate
def test_so_o_cnpj_sai_e_fica_no_cache(raspador, tmp_path, coleta):
    """O CPF mascarado aparece também em linha de pessoa jurídica, e o estrangeiro traz 14 zeros."""
    registrar()
    df = raspador(coleta).raspar(nome="pessoa")
    assert set(df["no_cnpj"].dropna()) == {"11222333000181"}
    assert df.loc[df["cd_tipo_pfpj"] == "F", "no_cnpj"].isna().all()
    guardado, = tmp_path.rglob("*_depositante.zip")
    with zipfile.ZipFile(guardado) as z:
        assert b"***" not in z.read(z.namelist()[0])


@responses.activate
def test_documento_do_inventor_nao_sai_nem_fica_no_cache(raspador, tmp_path):
    registrar()
    assert not any("cpf" in coluna for coluna in raspador("patentes_inventores").raspar(nome="pessoa").columns)
    guardado, = tmp_path.rglob("ptn_inventor.zip")
    with zipfile.ZipFile(guardado) as z:
        assert b"***" not in z.read(z.namelist()[0])


@pytest.mark.parametrize(("documento", "valido"), [
    ("11222333000181", True), ("00000000000191", True), ("11222333000182", False), ("11222333000191", False),
    ("00000000000000", False), ("00012345678909", False), ("12ABC34501DE35", True), ("12ABC34501DE36", False),
    ("12345678909", False), ("***000000**", False), ("", False), ("00000123456797", False),
])
def test_cnpj(documento, valido):
    assert _e_cnpj(documento) is valido


@responses.activate
def test_cpf_no_nome_nao_sai_nem_fica_no_cache(raspador, tmp_path):
    com_cpf = _alterar("ptn_inventor", lambda corpo: corpo.replace("FICTÍCIA 1".encode("cp1252"), b"X 12345678909"))
    registrar(ptn=com_cpf)
    assert "PESSOA X [CPF omitido]" in raspador("patentes_inventores").raspar(nome="pessoa")["nm_complet_pfpj"].tolist()
    guardado, = tmp_path.rglob("ptn_inventor.zip")
    with zipfile.ZipFile(guardado) as z:
        assert b"12345678909" not in z.read(z.namelist()[0])


@pytest.mark.parametrize(("impresso", "pedido"), [
    ("BR 10 2012 000009-3", "102012000009"), ("PI 0300001-5", "PI0300001"), ("102012000009", "102012000009"),
    ("900123456", "900123456"),
])
def test_numero_do_pedido_impresso(impresso, pedido):
    assert InputINPI(no_pedido=impresso).no_pedido == pedido
    assert InputINPI(no_pedido=[impresso]).no_pedido == {pedido}


@responses.activate
def test_versao_nova_substitui_a_do_cache(raspador, tmp_path):
    registrar()
    assert not raspador("patentes_pct").raspar().empty
    ontem = time.time() - 25 * 3600
    os.utime(tmp_path / "inpi" / "badepi.html", (ontem, ontem))
    responses.reset()
    registrar(ptn=_amostra("no_results_ptn.zip"), pagina=_amostra("pagina.html").replace(b"12.0", b"13.0"))

    assert raspador("patentes_pct").raspar().empty
    assert len(list(tmp_path.rglob("ptn_pct.zip"))) == 1


@responses.activate
def test_pagina_relida_sem_mudanca_nao_baixa_de_novo(raspador, tmp_path):
    registrar()
    raspador("patentes_pct").raspar()
    ontem = time.time() - 25 * 3600
    os.utime(tmp_path / "inpi" / "badepi.html", (ontem, ontem))
    raspador("patentes_pct").raspar()
    assert len(pedidos(PAGINA)) == 2 and len(pedidos(PATENTES)) == 2


@responses.activate
def test_endereco_trocado_faz_reler_a_pagina(raspador, tmp_path):
    responses.add(responses.GET, PAGINA, body=_amostra("pagina.html"), content_type="text/html")
    responses.add(responses.GET, PATENTES, status=404)
    with pytest.raises(ScraperError, match="não publica .* rode a busca de novo"):
        raspador("patentes_pct").raspar()
    assert not (tmp_path / "inpi" / "badepi.html").exists()


@responses.activate
def test_resposta_que_nao_e_o_trecho(raspador, tmp_path):
    """O HTML de manutenção, ou o ZIP inteiro de um servidor que ignore o ``Range``."""
    responses.add(responses.GET, PAGINA, body=_amostra("pagina.html"), content_type="text/html")
    responses.add(responses.GET, PATENTES, body="<html>manutenção</html>", content_type="text/html")
    with pytest.raises(ScraperError, match="não devolveu o trecho pedido"):
        raspador("patentes_pct").raspar()
    assert not list(tmp_path.rglob("*.zip"))


@pytest.mark.parametrize(("coleta", "ptn", "erro"), [
    pytest.param("patentes_pct", b"nada" * 50, "não é um zip", id="nao-e-zip"),
    pytest.param(
        "patentes_inventores",
        _alterar("ptn_inventor", lambda corpo: corpo.replace(b"NO_CNPJ_CPF", b"DOCUMENTO")),
        "o cabeçalho mudou", id="coluna-nova-de-pessoa",
    ),
    pytest.param(
        "patentes_inventores", _alterar("ptn_inventor", lambda corpo: corpo + b"PI0300009;1\r\n"),
        "tem 2 campos", id="linha-cortada",
    ),
    pytest.param("patentes", _alterar("ptn_deposito", lambda corpo: corpo.decode("cp1252").encode()),
                 "mudou de cp1252 para utf-8", id="cp1252-para-utf-8"),
    pytest.param("patentes_despachos", _alterar("ptn_despacho", lambda corpo: corpo.decode().encode("cp1252")),
                 "mudou de utf-8 para cp1252", id="utf-8-para-cp1252"),
])
@responses.activate
def test_arquivo_estranho_nao_entra_no_cache(raspador, tmp_path, coleta, ptn, erro):
    registrar(ptn=ptn)
    with pytest.raises(ScraperError, match=erro):
        raspador(coleta).raspar(**TODAS[coleta][0])
    assert not list(tmp_path.rglob("*.zip"))


@responses.activate
def test_pagina_sem_o_arquivo_nao_fica_no_cache(raspador, tmp_path):
    registrar(pagina=b"<html>em manutencao</html>")
    with pytest.raises(ScraperError, match="manutenção ou layout novo"):
        raspador("patentes_pct").raspar()
    assert not (tmp_path / "inpi" / "badepi.html").exists()


@pytest.mark.parametrize(("coleta", "parametros"), [
    ("patentes", {}), ("marcas", {"titulo": " "}), ("marcas_despachos", {}),
    ("marcas_despachos", {"data_inicio": " "}), ("marcas_classes", {"classe_nice": 0}),
    ("marcas_classes", {"classe_nice": [41, 46]}),
    ("patentes", {"ano_inicio": 1999}), ("patentes", {"ano_inicio": 2013, "ano_fim": 2010}),
    ("marcas_despachos", {"data_inicio": "2013-01-01", "data_fim": "2010-01-01"}),
])
@responses.activate
def test_recusa_antes_do_pedido(raspador, coleta, parametros):
    with pytest.raises(ValidationError):
        raspador(coleta).raspar(**parametros)
    assert not responses.calls


def test_erro_de_tipo_chama_o_conjunto_de_lista(raspador):
    with pytest.raises(ValidationError, match="lista de inteiros"):
        raspador("marcas_classes").raspar(classe_nice={"a": 1})


@responses.activate
def test_download_cortado_continua_de_onde_parou(raspador, mocker):
    """A primeira resposta da tabela vem pela metade; a segunda tentativa pede só o resto."""
    registrar()
    zip_inteiro = _amostra("badepiv12_ptn.zip")
    pct = raspador("patentes_pct")
    pedir = pct.session.get
    cortes = []

    def get(url, **kwargs):
        r = pedir(url, **kwargs)
        faixa = kwargs.get("headers", {}).get("Range", "")
        if url == PATENTES and not faixa.startswith("bytes=-") and not cortes:
            cortes.append(faixa)
            corpo = r.content
            mocker.patch.object(r, "iter_content", return_value=iter([corpo[:50]]))
        return r

    mocker.patch.object(pct.session, "get", side_effect=get)
    assert len(pct.raspar()) == 3
    with zipfile.ZipFile(io.BytesIO(zip_inteiro)) as z:
        inicio = z.getinfo("badepiv12_ptn_pct.csv").header_offset
    assert [faixa.split("-")[0] for faixa in pedidos(PATENTES)[1:]] == [f"bytes={inicio}", f"bytes={inicio + 50}"]


@responses.activate
def test_corte_que_se_repete_segue_em_outra_rodada_so_se_avancar(raspador, mocker):
    registrar()
    pct = raspador("patentes_pct")
    mocker.patch.object(pct, "MINIMO_POR_RODADA", 3)
    trecho = _Trecho(0, 9)
    vezes = []

    def cortado(url, destino, trecho):
        vezes.append(trecho.inicio)
        trecho.inicio += 1 if trecho.inicio < 4 else 0
        raise requests.exceptions.ChunkedEncodingError("corte")

    mocker.patch.object(pct, "_pedir_trecho", side_effect=cortado)
    with pytest.raises(requests.exceptions.ChunkedEncodingError):
        pct._baixar_trecho(PATENTES, "destino", trecho, "")
    assert vezes == [0, 1, 2, 3, 4, 4]


@pytest.mark.parametrize("faixa", [None, "bytes 0-0/*"])
@responses.activate
def test_trecho_sem_content_range_e_erro_claro(raspador, faixa):
    responses.add(responses.GET, PAGINA, body=_amostra("pagina.html"), content_type="text/html")
    responses.add(responses.GET, PATENTES, status=206, body=b"x", headers={"Content-Range": faixa} if faixa else {})
    with pytest.raises(ScraperError, match="não devolveu o trecho pedido"):
        raspador("patentes_pct").raspar()


@responses.activate
def test_linha_em_branco_no_fim_nao_conta(raspador):
    registrar(ptn=_alterar("ptn_inventor", lambda corpo: corpo + b"\r\n"))
    assert len(raspador("patentes_inventores").raspar(nome="pessoa")) == 3


@responses.activate
def test_coluna_da_data_de_prioridade_com_outro_nome(raspador, tmp_path):
    """A tabela fica no cache: baixá-la de novo a cada busca daria no mesmo erro."""
    registrar(ptn=_alterar("ptn_prioridade", lambda corpo: corpo.replace(b"DT_PEDIDO_ORIGEM", b"DT_PRIORIDADE")))
    for _ in range(2):
        with pytest.raises(ScraperError, match="o cabeçalho mudou.*atualize o raspe"):
            raspador("patentes_prioridades").raspar()
    assert list(tmp_path.rglob("ptn_prioridade.zip.versao"))
    assert len(pedidos(PATENTES)) == 2


@responses.activate
def test_pagina_guardada_sem_o_ativo_e_pedida_de_novo(raspador, tmp_path):
    registrar()
    (tmp_path / "inpi").mkdir()
    (tmp_path / "inpi" / "badepi.html").write_bytes(_amostra("pagina.html").replace(b">Patentes<", b"><"))
    assert not raspador("patentes_pct").raspar().empty
    assert len(pedidos(PAGINA)) == 1
    assert not list(tmp_path.rglob("*.parcial"))
