"""Contratos offline de ``corteidh.casos()``.

As duas listas vêm inteiras num GET cada uma, e os filtros são do raspador: o caso único
(single_page) e a busca vazia (no_results) saem das mesmas amostras da busca típica.
"""

import os
import time
from pathlib import Path

import pytest
import requests
import responses
from responses.registries import OrderedRegistry

from raspe.exceptions import CaptchaError, ScraperError, ValidationError
from raspe.schemas import OutputCorteIDH
from raspe.scrapers.corteidh import (
    LISTAS,
    URL_CORTE,
    VALIDADE_DAS_LISTAS,
    ScraperCorteIDH,
    _endereco,
    ler_data_por_extenso,
)
from tests._helpers import load_sample_bytes

PDF = b"%PDF-1.5 corpo"
MAYAGNA = [
    f"{URL_CORTE}/docs/casos/articulos/Seriec_79_esp.pdf",
    f"{URL_CORTE}/docs/supervisiones/mayagna_03_04_09.pdf",
    f"{URL_CORTE}/docs/supervisiones/mayagna_07_05_08.pdf",
    f"{URL_CORTE}/docs/supervisiones/mayagna_14_03_08.pdf",
]


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture(name="raspador")
def _raspador(tmp_path) -> ScraperCorteIDH:
    return ScraperCorteIDH(cache_path=tmp_path / "cache")


def _registrar_listas() -> None:
    for url, amostra in zip(LISTAS.values(), ("page_01", "page_02")):
        responses.add(responses.GET, url, body=load_sample_bytes("corteidh", f"raspar/{amostra}.html"))


def _pedidos() -> list[str | None]:
    return [chamada.request.url for chamada in responses.calls]


@responses.activate(registry=OrderedRegistry)
def test_typical_junta_as_duas_listas(raspador):
    _registrar_listas()
    df = raspador.raspar()
    assert _pedidos() == list(LISTAS.values())
    assert list(df.columns) == OutputCorteIDH.colunas()
    assert list(zip(df["id_expediente"], df["pais"], df["situacao"], df["data_sentenca"], df["serie_c"])) == [
        (439, "Honduras", "supervisao", "2025-11-20", 576),
        (104, "Paraguay", "supervisao", "2005-06-17", 125),
        (105, "Paraguay", "supervisao", "2006-03-29", 146),
        (151, "Venezuela", "supervisao_artigo_65", "2002-08-29", 95),
        (332, "Chile", "arquivado", "2021-11-10", 443),
        (198, "Nicaragua", "arquivado", "2001-08-31", 79),
    ]


@responses.activate
def test_single_page_um_caso_com_todos_os_campos(raspador):
    _registrar_listas()
    df = raspador.raspar(caso="MAYAGNA")
    assert df.to_dict("records") == [{
        "id_expediente": 198,
        "caso": "Comunidad Mayagna (Sumo) Awas Tingni Vs. Nicaragua",
        "pais": "Nicaragua",
        "situacao": "arquivado",
        "data_sentenca": "2001-08-31",
        "serie_c": 79,
        "url_sentenca": MAYAGNA[0],
        "arquivo_sentenca": pytest.approx(float("nan"), nan_ok=True),
        "resolucoes": [
            {"data": data, "url": url, "arquivo": None}
            for data, url in zip(("2009-04-03", "2008-05-07", "2008-03-14"), MAYAGNA[1:])
        ],
        "url_medidas_cumpridas": pytest.approx(float("nan"), nan_ok=True),
        "url_medidas_pendentes": pytest.approx(float("nan"), nan_ok=True),
        "url_ficha": f"{URL_CORTE}/ver_ficha_tecnica.cfm?nId_Ficha=240&lang=es",
        "url_escritos": pytest.approx(float("nan"), nan_ok=True),
    }]


@responses.activate
def test_no_results_mantem_as_colunas(raspador):
    _registrar_listas()
    df = raspador.raspar(caso="caso que não existe", baixar_pdfs=True)
    assert df.empty
    assert list(df.columns) == OutputCorteIDH.colunas()
    assert len(responses.calls) == 2


@responses.activate
@pytest.mark.parametrize(
    ("filtros", "expedientes"),
    [
        ({"pais": "PARAGUAY"}, [104, 105]),
        ({"pais": ["honduras", " Chile "]}, [439, 332]),
        ({"caso": ["yakye", "chanaral"]}, [104, 332]),
        ({"pais": "", "caso": ["", "yakye"]}, [104]),
        ({"data_inicio": "2005-06-17", "data_fim": "29/03/2006"}, [104, 105]),
        ({"data_fim": "2002-08-28"}, [198]),
        ({"pais": ["Paraguay", "Chile"], "caso": ["indigena", "comunidad"]}, [104, 105]),
        ({"pais": []}, []),
        ({"caso": []}, []),
        ({"pais": "Paraguay", "data_inicio": "2006-01-01"}, [105]),
    ],
)
def test_filtros(raspador, filtros, expedientes):
    _registrar_listas()
    assert raspador.raspar(**filtros)["id_expediente"].tolist() == expedientes


@responses.activate
def test_pais_fora_das_listas_e_recusado_com_sugestao(raspador):
    _registrar_listas()
    with pytest.raises(ValidationError, match=r"'paraguai' não está .*\(você quis dizer 'Paraguay'\?\)"):
        raspador.raspar(pais="Paraguai")


class TestCacheDasListas:
    @responses.activate
    def test_na_validade_nao_pede_de_novo_nem_em_outra_instancia(self, raspador):
        _registrar_listas()
        primeiro = raspador.raspar()
        segundo = ScraperCorteIDH(cache_path=raspador.cache_path).raspar()
        assert len(responses.calls) == 2
        assert primeiro.equals(segundo)

    @responses.activate
    def test_com_uma_vencida_as_duas_sao_pedidas(self, raspador):
        _registrar_listas()
        raspador.raspar()
        vencida = time.time() - VALIDADE_DAS_LISTAS - 1
        os.utime(raspador.cache_path / "arquivados.html", (vencida, vencida))
        raspador.raspar()
        assert _pedidos()[2:] == list(LISTAS.values())

    @responses.activate
    def test_atualizar_pede_as_duas(self, raspador):
        _registrar_listas()
        raspador.raspar()
        raspador.raspar(atualizar=True)
        assert len(responses.calls) == 4

    @responses.activate
    @pytest.mark.parametrize(
        ("resposta", "mensagem"),
        [
            ({"status": 403, "body": "negado"}, "HTTP 403"),
            ({"body": '<script src="/.bunny-shield/assets/shield-challenge.js">'}, "antirrobô"),
            ({"body": "<html>Em manutenção</html>"}, "não trouxe a lista de casos"),
            ({"body": "<script>$('.ver_detalle_estado_lnk')</script>"}, "não trouxe a lista de casos"),
        ],
    )
    def test_resposta_que_nao_e_a_lista_para_e_preserva_o_cache(self, raspador, resposta, mensagem):
        _registrar_listas()
        raspador.raspar()
        antes = (raspador.cache_path / "supervisao.html").read_bytes()
        responses.replace(responses.GET, LISTAS["supervisao"], **resposta)
        with pytest.raises(ScraperError, match=mensagem):
            raspador.raspar(atualizar=True)
        assert len(responses.calls) == 3
        assert (raspador.cache_path / "supervisao.html").read_bytes() == antes

    @responses.activate
    def test_gravacao_interrompida_nao_mistura_listas(self, raspador, mocker):
        _registrar_listas()
        raspador.raspar()
        gravar = mocker.patch("raspe.scrapers.corteidh._gravar", side_effect=[None, OSError("disco cheio")])
        with pytest.raises(OSError):
            raspador.raspar(atualizar=True)
        mocker.stop(gravar)
        raspador.raspar()
        assert len(responses.calls) == 6

    def test_pasta_padrao(self, monkeypatch, tmp_path):
        monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
        assert ScraperCorteIDH().cache_path == tmp_path / "raspe" / "corteidh"
        monkeypatch.delenv("XDG_CACHE_HOME")
        assert ScraperCorteIDH().cache_path == Path.home() / ".cache" / "raspe" / "corteidh"


class TestPDFs:
    @responses.activate
    def test_baixa_uma_vez_e_devolve_os_caminhos(self, raspador):
        _registrar_listas()
        for url in MAYAGNA:
            responses.add(responses.GET, url, body=PDF)
        caso = raspador.raspar(caso="mayagna", baixar_pdfs=True).iloc[0]
        caminhos = [caso["arquivo_sentenca"], *(r["arquivo"] for r in caso["resolucoes"])]
        assert caminhos == [str(raspador.cache_path / url.removeprefix(f"{URL_CORTE}/")) for url in MAYAGNA]
        assert all(Path(caminho).read_bytes() == PDF for caminho in caminhos)
        assert not list(raspador.cache_path.rglob("*.parcial"))

        raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert _pedidos() == [*LISTAS.values(), *MAYAGNA]

    @responses.activate
    def test_pdf_que_falha_sai_nulo_com_aviso_e_e_pedido_de_novo(self, raspador):
        _registrar_listas()
        responses.add(responses.GET, MAYAGNA[0], body=PDF)
        responses.add(responses.GET, MAYAGNA[1], status=404)
        responses.add(responses.GET, MAYAGNA[2], body="<html>não é PDF</html>", content_type="text/html")
        responses.add(responses.GET, MAYAGNA[3], body=PDF)
        with pytest.warns(UserWarning, match=r"2 de 4 PDFs .*HTTP 404.*não é um PDF") as avisos:
            df = raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert avisos[0].filename == __file__
        assert [r["arquivo"] is None for r in df["resolucoes"][0]] == [True, True, False]

        responses.replace(responses.GET, MAYAGNA[1], body=PDF)
        responses.replace(responses.GET, MAYAGNA[2], body=PDF)
        raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert _pedidos()[6:] == MAYAGNA[1:3]

    @responses.activate
    @pytest.mark.parametrize("falha", [
        {"status": 500},
        {"status": 403},
        {"body": requests.ReadTimeout("lento")},
        {"body": "<html>manutenção</html>", "content_type": "text/html"},
    ])
    def test_falhas_seguidas_do_site_param_e_devolvem_o_que_veio(self, raspador, falha):
        _registrar_listas()
        for url in MAYAGNA:
            responses.add(responses.GET, url, **falha)
        with pytest.warns(UserWarning, match=r"4 de 4 PDFs .*3 falhas seguidas, sem pedir 1"):
            df = raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert len(df) == 1
        assert MAYAGNA[3] not in _pedidos()

    @responses.activate
    def test_pdf_do_cache_nao_zera_as_falhas_seguidas(self, raspador, mocker):
        """Com o site fora do ar, o cache pela metade não pode fazer a coleta insistir em cada PDF que falta."""
        _registrar_listas()
        mocker.patch.object(raspador, "_baixar_pdf", side_effect=requests.ReadTimeout("lento"))
        destino = raspador._caminho(MAYAGNA[1])
        destino.parent.mkdir(parents=True)
        destino.write_bytes(PDF)
        with pytest.warns(UserWarning, match=r"3 de 4 PDFs .*3 falhas seguidas, sem pedir 0"):
            df = raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert df["resolucoes"][0][0]["arquivo"] == str(destino)

    @responses.activate
    @pytest.mark.parametrize("resposta", [{"status": 404}, {"body": b"PK", "content_type": "application/msword"}])
    def test_links_mortos_nao_param_o_download(self, raspador, resposta):
        _registrar_listas()
        for url in MAYAGNA[:3]:
            responses.add(responses.GET, url, **resposta)
        responses.add(responses.GET, MAYAGNA[3], body=PDF)
        with pytest.warns(UserWarning, match="3 de 4 PDFs"):
            df = raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert df["resolucoes"][0][2]["arquivo"]

    @responses.activate
    def test_bloqueio_para_no_primeiro_e_guarda_o_que_veio(self, raspador):
        _registrar_listas()
        responses.add(responses.GET, MAYAGNA[0], body=PDF)
        responses.add(responses.GET, MAYAGNA[1], status=403, body="shield-challenge")
        with pytest.raises(CaptchaError, match="antirrobô"):
            raspador.raspar(caso="mayagna", baixar_pdfs=True)
        assert len(responses.calls) == 4
        assert (raspador.cache_path / "docs/casos/articulos/Seriec_79_esp.pdf").is_file()

    @responses.activate
    def test_corpo_cortado_nao_entra_no_cache(self, raspador):
        responses.add(
            responses.GET, MAYAGNA[0], body=PDF, headers={"Content-Length": "9999"}, auto_calculate_content_length=False
        )
        with pytest.raises((requests.exceptions.ChunkedEncodingError, requests.ConnectionError)):
            raspador._baixar_pdf(MAYAGNA[0], raspador._caminho(MAYAGNA[0]))
        assert not list(raspador.cache_path.rglob("*.pdf*"))

    @pytest.mark.parametrize("url", [
        "https://outro.site/docs/a.pdf",
        f"{URL_CORTE}/docs/../../../a.pdf",
        f"{URL_CORTE}/docs/%2e%2e/%2e%2e/a.pdf",
        f"{URL_CORTE}/index.cfm",
    ])
    def test_endereco_fora_do_acervo_e_recusado(self, raspador, url):
        with pytest.raises(ScraperError, match="fora do acervo"):
            raspador._caminho(url)


class TestLeituraDaLista:
    def _ler(self, raspador, tmp_path, de: str, para: str):
        pagina = load_sample_bytes("corteidh", "raspar/page_01.html").decode()
        assert de in pagina
        (tmp_path / "lista.html").write_text(pagina.replace(de, para), encoding="utf-8")
        return raspador._parse_page(str(tmp_path / "lista.html"))

    def test_total_do_pais_que_nao_bate_avisa(self, raspador, tmp_path):
        with pytest.warns(UserWarning, match=r"Paraguay \(2 de 3\)"):
            df = self._ler(raspador, tmp_path, "Total de casos de Paraguay: 2", "Total de casos de Paraguay: 3")
        assert len(df) == 4

    @pytest.mark.parametrize("pais", ["Honduras", "Paraguay"])
    def test_pagina_sem_o_total_de_um_pais_levanta(self, raspador, tmp_path, pais):
        with pytest.raises(ScraperError, match=f"a lista de {pais} termina sem o total"):
            self._ler(raspador, tmp_path, f"Total de casos de {pais}", "Outra coisa")

    def test_tabela_desconhecida_levanta(self, raspador, tmp_path):
        with pytest.raises(ScraperError, match="tabela desconhecida"):
            self._ler(raspador, tmp_path, "excluyendo aquellos", "de otro tipo")

    def test_tabela_sem_o_titulo_nao_herda_a_situacao_da_anterior(self, raspador, tmp_path):
        with pytest.raises(ScraperError, match="tabela desconhecida"):
            self._ler(raspador, tmp_path, "Lista de casos en etapa de supervisión, en los cuales", "Casos en que")

    def test_resolucao_com_data_ilegivel_mantem_o_caso(self, raspador, tmp_path):
        with pytest.warns(UserWarning, match="data ilegível.*Cayos Cochinos"):
            df = self._ler(raspador, tmp_path, "11 de septiembre de 2026", "Resolución")
        assert df["resolucoes"][0][0]["data"] is None

    def test_pagina_sem_casos_levanta(self, raspador, tmp_path):
        (tmp_path / "vazia.html").write_text("<table></table>", encoding="utf-8")
        with pytest.raises(ScraperError, match="nenhum caso"):
            raspador._parse_page(str(tmp_path / "vazia.html"))


@pytest.mark.parametrize("texto, esperada", [
    ("27 de agosto de 1998", "1998-08-27"),
    ("1º de julio de 2006", "2006-07-01"),
    ("5 de Febrero de 2001", "2001-02-05"),
    ("24 de setiembre del 2026", "2026-09-24"),
])
def test_data_por_extenso(texto, esperada):
    assert ler_data_por_extenso(texto) == esperada


@pytest.mark.parametrize("texto", ["", "2001-02-05", "5 de brumario de 2001", "31 de febrero de 2001"])
def test_data_que_nao_se_le_levanta(texto):
    with pytest.raises(ValueError):
        ler_data_por_extenso(texto)


@pytest.mark.parametrize("href, esperado", [
    ("http://www.corteidh.or.cr/docs/a.pdf", "https://www.corteidh.or.cr/docs/a.pdf"),
    ("https://corteidh.or.cr/docs/a.pdf ", "https://www.corteidh.or.cr/docs/a.pdf"),
    ("docs/a.docx", "https://www.corteidh.or.cr/docs/a.docx"),
    ("http://corteidh.or.cr/docs/valle_ peña.pdf", "https://www.corteidh.or.cr/docs/valle_%20pe%C3%B1a.pdf"),
    ("http://corteidh.or.cr/docs/blake_%2027.pdf", "https://www.corteidh.or.cr/docs/blake_%2027.pdf"),
    ("docs/pe%F1a.pdf", "https://www.corteidh.or.cr/docs/pe%F1a.pdf"),
    ("https://outro.site/a.pdf", "https://outro.site/a.pdf"),
])
def test_endereco_unico_do_documento(href, esperado):
    assert _endereco(href) == esperado
