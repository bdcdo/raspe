"""Contratos offline de ``raspe.cade_atas()``.

As listas de sessões vêm inteiras num GET cada uma, e o período é filtro do raspador: a busca típica
(várias sessões), a de uma sessão (single_page) e a vazia (no_results) saem das mesmas amostras.
"""

import os
import time
from pathlib import Path

import pytest
import requests
import responses
from responses.registries import OrderedRegistry

import raspe
from raspe.exceptions import ScraperError
from raspe.schemas import OutputCadeAtas
from raspe.scrapers.cade_atas import (
    URL_SESSOES,
    VALIDADE_DO_ANO_CORRENTE,
    ScraperCadeAtas,
    _blocos,
    _data,
    _linhas,
    _processo,
)
from tests._helpers import load_sample_bytes

LISTA_ANTIGA = f"{URL_SESSOES}/PAUTAS-ATAS-E-AUDIOS-DAS-SESSOES-DE-JULGAMENTO-1997-2022"
LISTA_2026 = f"{URL_SESSOES}/2026"
_ARQUIVOS = "https://cdn.cade.gov.br/Portal/assuntos/sessoes/sessoes-de-julgamento"
ATA_144 = f"{_ARQUIVOS}/2019/144-sessao-ordinaria/ata-da-144a-soj.pdf"
ATA_262 = f"{_ARQUIVOS}/2026/262/Atas%20262%202026.pdf"


def _amostra(nome: str) -> bytes:
    return load_sample_bytes("cade_atas", f"raspar/{nome}")


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture(name="raspador")
def _raspador(tmp_path) -> ScraperCadeAtas:
    return raspe.cade_atas(cache_path=tmp_path / "cache")


def _registrar(*, sessoes: bool = True, antiga: bool = False, de_2026: bool = False) -> None:
    for usar, url, amostra in (
        (sessoes, URL_SESSOES, "sessoes.html"),
        (antiga, LISTA_ANTIGA, "page_01.html"),
        (de_2026, LISTA_2026, "page_02.html"),
    ):
        if usar:
            responses.add(responses.GET, url, body=_amostra(amostra))


def _pedidos() -> list[str | None]:
    return [chamada.request.url for chamada in responses.calls]


@responses.activate(registry=OrderedRegistry)
def test_typical_uma_linha_por_processo_e_sessao(raspador):
    _registrar(antiga=True)
    responses.add(responses.GET, ATA_144, body=_amostra("ata_144.pdf"))
    df = raspador.raspar(data_inicio="2019-01-01", data_fim="2019-12-31")
    # Só a lista do período é pedida, e a ata, por https.
    assert _pedidos() == [URL_SESSOES, LISTA_ANTIGA, ATA_144]
    assert list(df.columns) == OutputCadeAtas.colunas()
    assert df[["data_sessao", "sessao", "url_ata"]].drop_duplicates().values.tolist() == [
        ["2019-06-11", "144ª Sessão Ordinária", ATA_144]
    ]
    assert list(zip(df["item"].astype(object).where(df["item"].notna(), None), df["classe"], df["processo"])) == [
        (1, "Ato de Concentração", "08700.006637/2018-61"),
        (2, "Ato de Concentração", "08700.001206/2019-90"),
        (3, "Processo Administrativo", "08012.003970/2010-10"),
        (4, "Processo Administrativo", "08700.001783/2017-10"),
        (None, "Embargos de Declaração no Processo Administrativo", "08700.010769/2014-64"),
        (None, "Embargos de Declaração no Recurso Voluntário", "08700.000989/2019-94"),
        (5, "Requerimento", "08700.002715/2019-30"),
    ]
    assert set(df["arquivo_ata"]) == {
        str(raspador.cache_path / "Portal/assuntos/sessoes/sessoes-de-julgamento/2019/144-sessao-ordinaria"
            / "ata-da-144a-soj.pdf")
    }


@responses.activate
def test_julgamento_suspenso_tem_multas_no_texto_e_decisao_nula(raspador):
    _registrar(antiga=True)
    responses.add(responses.GET, ATA_144, body=_amostra("ata_144.pdf"))
    df = raspador.raspar(data_inicio="2019-06-11", data_fim="2019-06-11").set_index("processo")
    suspenso = df.loc["08012.003970/2010-10"]
    assert "multa de R$ 6.384.600,00" in suspenso["texto"]
    assert suspenso["texto"].endswith("Aguardam os demais.")
    assert df["decisao"].isna().sum() == 1 and df["decisao"].isna()["08012.003970/2010-10"]


@responses.activate
def test_julgamento_retomado_no_meio_de_outro_volta_ao_processo_dele(raspador):
    _registrar(antiga=True)
    responses.add(responses.GET, ATA_144, body=_amostra("ata_144.pdf"))
    df = raspador.raspar(data_inicio="2019-06-11", data_fim="2019-06-11").set_index("processo")
    embargos, requerimento = df.loc["08700.000989/2019-94"], df.loc["08700.002715/2019-30"]
    assert embargos["decisao"].startswith("O Plenário, por unanimidade, conheceu dos embargos de declaração")
    # A ata esqueceu os dois-pontos deste relator.
    assert embargos["relator"] == "Conselheira Polyanna Ferreira Silva Vilanova"
    assert "homologou a proposta" in requerimento["decisao"] and "embargos" not in requerimento["decisao"]


@responses.activate(registry=OrderedRegistry)
def test_single_page_uma_sessao_com_todos_os_campos(raspador):
    _registrar(de_2026=True)
    responses.add(responses.GET, ATA_262, body=_amostra("ata_262.pdf"))
    df = raspador.raspar(data_inicio="2026-03-01", data_fim="2026-03-31")
    assert df["item"].tolist() == [1, 3, 2, 4]
    linha = df.iloc[3].to_dict()
    decisao = (
        "O Plenário, por unanimidade, homologou a proposta de compromisso de cessação de conduta, nos termos do voto "
        "do Presidente do Cade."
    )
    texto = linha.pop("texto")
    assert texto.startswith("4. Requerimento de Termo de Compromisso de Cessação nº 08700.011458/2025-75 Requerente:")
    assert texto.endswith(decisao)
    assert linha == {
        "data_sessao": "2026-03-18",
        "sessao": "262ª Sessão Ordinária",
        "item": 4,
        "classe": "Requerimento de Termo de Compromisso de Cessação",
        "processo": "08700.011458/2025-75",
        "partes": [
            {"papel": "Requerente", "nomes": "Sindicato Nacional da Indústria de Produtos de Cimento - Sinaprocim."},
            {
                "papel": "Advogados",
                "nomes": "Daniel Costa Rebello, Gabriela Leão Ferreira Alves De Oliveira, José Alexandre Buaiz Neto, "
                "Vicente Coelho Araújo e Outros.",
            },
        ],
        "relator": "Presidente Gustavo Augusto Freitas de Lima",
        "decisao": decisao,
        "url_ata": ATA_262,
        "arquivo_ata": str(
            raspador.cache_path / "Portal/assuntos/sessoes/sessoes-de-julgamento/2026/262/Atas 262 2026.pdf"
        ),
    }


@responses.activate
def test_no_results_mantem_as_colunas(raspador):
    _registrar(de_2026=True)
    df = raspador.raspar(data_inicio="2026-01-01", data_fim="2026-01-31")
    assert df.empty
    assert list(df.columns) == OutputCadeAtas.colunas()


@responses.activate
def test_sessoes_sem_ata_ficam_fora_com_aviso(raspador):
    _registrar(antiga=True)
    with pytest.warns(UserWarning, match=r"ata de 1 das 1 sessões .*116ª Sessão Ordinária \(2017-12-13\)") as avisos:
        df = raspador.raspar(data_inicio="2017-01-01", data_fim="2017-12-31")
    assert df.empty
    assert avisos[0].filename == __file__


class TestListas:
    @responses.activate
    def test_sessao_repetida_em_duas_tabelas_sai_uma_vez(self, raspador):
        _registrar(antiga=True)
        sessoes = raspador._sessoes(data_inicio="2021-01-01", data_fim="2022-12-31", atualizar=False)
        assert [(s["data_sessao"], s["sessao"][:4], s["url_ata"] is not None) for s in sessoes] == [
            ("2021-09-15", "184ª", False), ("2021-11-03", "187ª", True),
            ("2022-08-03", "200ª", True), ("2022-12-14", "207ª", True),
        ]
        assert all(s["url_ata"].startswith("https://cdn.cade.gov.br/") for s in sessoes if s["url_ata"])

    @responses.activate
    def test_sessao_com_ata_e_sem_data_avisa(self, raspador, tmp_path):
        lista = tmp_path / "lista.html"
        lista.write_bytes(_amostra("page_02.html").replace(b"18/03/26", b"a definir") + _amostra("page_01.html"))
        with pytest.warns(UserWarning, match=r"'262ª Sessão Ordinária', de data ilegível \('a definir'\)"):
            sessoes = raspador._ler_lista(lista)
        assert "2026-03-18" not in {s["data_sessao"] for s in sessoes}

    def test_lista_sem_sessoes_levanta(self, raspador, tmp_path):
        (tmp_path / "vazia.html").write_text('<div id="content"><table></table></div>', encoding="utf-8")
        with pytest.raises(ScraperError, match="nenhuma sessão"):
            raspador._ler_lista(tmp_path / "vazia.html")

    @responses.activate
    @pytest.mark.parametrize(("corpo", "mensagem"), [
        ("<html>Em manutenção</html>", "não trouxe a lista de sessões"),
        ('<div id="content"><a href="/sessoes%20de%20julgamento/x">Sessões</a></div>', "links dos anos"),
    ])
    def test_pagina_inicial_que_mudou_levanta(self, raspador, corpo, mensagem):
        responses.add(responses.GET, URL_SESSOES, body=corpo)
        with pytest.raises(ScraperError, match=mensagem):
            raspador.raspar(data_inicio="2026-01-01")
        assert len(responses.calls) == 1

    @pytest.mark.parametrize("texto, esperada", [("18/03/26", "2026-03-18"), ("11/06/2019", "2019-06-11")])
    def test_data(self, texto, esperada):
        assert _data(texto) == esperada


class TestCache:
    PERIODO = {"data_inicio": "2026-03-18", "data_fim": "2026-03-18"}

    @responses.activate
    def test_o_que_esta_no_cache_nao_e_pedido_de_novo(self, raspador):
        _registrar(de_2026=True)
        responses.add(responses.GET, ATA_262, body=_amostra("ata_262.pdf"))
        primeiro = raspador.raspar(**self.PERIODO)
        segundo = raspe.cade_atas(cache_path=raspador.cache_path).raspar(**self.PERIODO)
        assert len(responses.calls) == 3
        assert primeiro.equals(segundo)
        assert not list(raspador.cache_path.rglob("*.parcial"))

    @responses.activate
    def test_atualizar_pede_as_listas_e_nao_a_ata(self, raspador):
        _registrar(de_2026=True)
        responses.add(responses.GET, ATA_262, body=_amostra("ata_262.pdf"))
        raspador.raspar(**self.PERIODO)
        raspador.raspar(**self.PERIODO, atualizar=True)
        assert _pedidos()[3:] == [URL_SESSOES, LISTA_2026]

    @responses.activate
    def test_lista_de_ano_encerrado_vale_mais_que_a_do_ano_corrente(self, raspador):
        _registrar(antiga=True)
        periodo = {"data_inicio": "2019-01-01", "data_fim": "2019-01-31"}
        raspador.raspar(**periodo)
        ontem = time.time() - VALIDADE_DO_ANO_CORRENTE - 1
        for lista in raspador.cache_path.glob("*.html"):
            os.utime(lista, (ontem, ontem))
        raspador.raspar(**periodo)
        assert _pedidos() == [URL_SESSOES, LISTA_ANTIGA, URL_SESSOES]

    def test_pasta_padrao(self, monkeypatch, tmp_path):
        monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
        assert raspe.cade_atas().cache_path == tmp_path / "raspe" / "cade"
        monkeypatch.delenv("XDG_CACHE_HOME")
        assert raspe.cade_atas().cache_path == Path.home() / ".cache" / "raspe" / "cade"


class TestFalhas:
    @responses.activate
    def test_ata_que_falha_fica_fora_com_aviso_e_e_pedida_de_novo(self, raspador):
        urls = [f"{_ARQUIVOS}/a.pdf", f"{_ARQUIVOS}/b.pdf", f"{_ARQUIVOS}/c.pdf"]
        responses.add(responses.GET, urls[0], status=404)
        responses.add(responses.GET, urls[1], body="<html>não é PDF</html>")
        responses.add(responses.GET, urls[2], body=b"%PDF-1.4")
        with pytest.warns(UserWarning, match=r"2 atas não foram baixadas .*HTTP 404.*não é um PDF"):
            arquivos = raspador._baixar_atas(urls)
        assert list(arquivos) == [urls[2]]
        with pytest.warns(UserWarning, match="2 atas"):
            raspador._baixar_atas(urls)
        assert _pedidos()[3:] == urls[:2]

    @responses.activate
    @pytest.mark.parametrize("falha", [{"status": 403}, {"body": requests.ReadTimeout("lento")}])
    def test_falhas_seguidas_param_o_download(self, raspador, falha):
        urls = [f"{_ARQUIVOS}/{n}.pdf" for n in range(5)]
        for url in urls:
            responses.add(responses.GET, url, **falha)
        with pytest.raises(ScraperError, match="3 falhas seguidas"):
            raspador._baixar_atas(urls)
        assert not set(urls[3:]) & set(_pedidos())

    @responses.activate
    def test_corpo_cortado_nao_entra_no_cache(self, raspador):
        responses.add(
            responses.GET, ATA_262, body=b"%PDF-1.4", headers={"Content-Length": "999"},
            auto_calculate_content_length=False,
        )
        with pytest.raises((requests.exceptions.ChunkedEncodingError, requests.ConnectionError)):
            raspador._pdf(ATA_262)
        assert not list(raspador.cache_path.rglob("*.pdf*"))

    @responses.activate
    def test_endereco_que_sai_do_cache_nao_e_pedido(self, raspador):
        with pytest.raises(ScraperError, match="fora do acervo"):
            raspador._pdf("https://cdn.cade.gov.br/%2e%2e/%2e%2e/a.pdf")
        assert not responses.calls

    @responses.activate
    def test_pdf_ilegivel_sozinho_levanta_e_com_outros_avisa(self, raspador, tmp_path):
        _registrar(antiga=True, de_2026=True)
        responses.add(responses.GET, ATA_144, body=b"%PDF-1.4 quebrado")
        with pytest.raises(ScraperError, match="nenhuma ata pôde ser lida"):
            raspador.raspar(data_inicio="2019-01-01", data_fim="2019-12-31")
        # O PDF ilegível está no cache; com outra ata legível no período, ele fica fora com aviso.
        boa = {"data_sessao": "2026-03-18", "sessao": "262ª", "url_ata": ATA_262}
        ruim = {"data_sessao": "2019-06-11", "sessao": "144ª", "url_ata": ATA_144}
        responses.add(responses.GET, ATA_262, body=_amostra("ata_262.pdf"))
        raspador._sessoes = lambda **_: [ruim, boa]
        with pytest.warns(UserWarning, match=r"1 atas não puderam ser lidas .*ata-da-144a-soj\.pdf"):
            assert len(raspador.raspar()) == 4


# Trechos de atas de outros anos, com o que elas têm de diferente.
_CABECALHO = "Representante: Cade ex officio\nRepresentado: Fulano S.A.\nRelator: Conselheiro Beltrano\n"


def _ler(texto: str) -> list[dict]:
    return [_processo(titulo, bloco) for titulo, bloco in _blocos(_linhas(texto))]


class TestLeituraDaAta:
    def test_titulo_em_duas_linhas_e_sem_espaco_depois_do_numero(self):
        (processo,) = _ler(
            f"5.Embargos de Declaração no Processo Administrativo\nn° 08012.005009/2010-60\n{_CABECALHO}"
        )
        assert (processo["item"], processo["classe"], processo["processo"]) == (
            5, "Embargos de Declaração no Processo Administrativo", "08012.005009/2010-60"
        )

    def test_processo_citado_no_texto_nao_vira_linha(self):
        processos = _ler(
            f"1. Consulta nº 08700.000001/2021-01\n{_CABECALHO}O Conselheiro citou o\n"
            "Processo Administrativo nº 08700.000002/2020-02\n"
            "e a aprovação do\nAto de Concentração, condicionado a Acordo em Controle de Concentrações, nos\n"
            "termos do voto.\n"
            f"2. Consulta nº 08700.000003/2021-03\n{_CABECALHO}"
        )
        assert [p["processo"] for p in processos] == ["08700.000001/2021-01", "08700.000003/2021-03"]
        assert processos[0]["texto"].endswith("termos do voto.")

    def test_processo_depois_dos_referendos_entra_e_os_despachos_nao(self):
        processos = _ler(
            f"1. Consulta nº 08700.000001/2023-01\n{_CABECALHO}Decisão: O Plenário indeferiu a Consulta.\nREFERENDOS\n"
            "Despacho nº 9/2023 (Processo nº 08700.000009/2023-09).\n"
            "Inquérito Administrativo nº 08700.000002/2023-02\nRepresentados: Fulano S.A.\n"
            "Advogados: Sicrano e outros.\n"
            "Decisão: O Plenário aprovou a avocação.\nAPROVAÇÃO DA ATA\nO Plenário, por unanimidade, aprovou a ata.\n"
        )
        assert [p["decisao"] for p in processos] == [
            "O Plenário indeferiu a Consulta.", "O Plenário aprovou a avocação."
        ]
        assert processos[1]["relator"] is None
        assert processos[1]["partes"][-1] == {"papel": "Advogados", "nomes": "Sicrano e outros."}

    def test_margens_da_impressao_saem_do_meio_do_texto(self):
        (processo,) = _ler(
            f"1. Consulta nº 08700.000001/2021-01\n{_CABECALHO}O Conselheiro manifestou-\n"
            "13/10/2021 09:26 SEI/CADE - 0965589 - Ata de Sessão de Julgamento\n"
            "https://sei.cade.gov.br/sei/controlador.php?acao=documento_imprimir_web… 1/7\n"
            "Boletim de Serviço Eletrônico em\n22/10/2018\n2 of 5 17/06/2019 14:35\nse pela  aprovação.\n"
        )
        assert processo["texto"].endswith("O Conselheiro manifestou-se pela aprovação.")

    def test_voto_que_fala_em_decisao_nao_e_a_decisao(self):
        (processo,) = _ler(
            f"1. Consulta nº 08700.000001/2021-01\n{_CABECALHO}O Relator propôs a seguinte decisão:\n"
            "multa de R$ 1,00.\nO julgamento foi suspenso.\n"
        )
        assert processo["decisao"] is None

    def test_numero_pulado_na_pauta_avisa(self, raspador, mocker):
        blocos = "".join(f"{n}. Consulta nº 08700.00000{n}/2021-01\n{_CABECALHO}" for n in (1, 2, 4))
        mocker.patch("raspe.scrapers.cade_atas.texto_do_pdf", return_value=blocos)
        with pytest.warns(UserWarning, match=r"pula \[3\]"):
            assert len(raspador._parse_page("ata.pdf")) == 3

    def test_letra_sem_caractere_avisa(self, raspador, mocker):
        texto = f"1. Consulta nº 08700.000001/2021-01\n{_CABECALHO}Ofi\ufffdo."
        mocker.patch("raspe.scrapers.cade_atas.texto_do_pdf", return_value=texto)
        with pytest.warns(UserWarning, match="1 letras que o PDF não identifica"):
            raspador._parse_page("ata.pdf")

    def test_pdf_sem_processos_levanta(self, raspador, mocker):
        mocker.patch("raspe.scrapers.cade_atas.texto_do_pdf", return_value="")
        with pytest.raises(ScraperError, match="nenhum processo"):
            raspador._parse_page("ata.pdf")
