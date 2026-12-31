"""Contratos offline das resoluções da Anatel (``raspe.scraper("anatel")``).

Samples de ``tests/fixtures/capture/anatel.py``: nove linhas do índice e quatro páginas de resolução.
"""

import io
import os
import time
import zipfile

import pytest
import responses

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas import OutputAnatel, OutputAnatelNormasTextos
from raspe.scrapers.anatel import URL_RESOLUCOES, ScraperAnatel, ScraperAnatelNormasTextos, _alterada_por, _linhas
from tests._helpers import load_sample_bytes

ZIP = "https://www.anatel.gov.br/dadosabertos/paineis_de_dados/regulamentacao/resolucoes.zip"
ALTERADA = f"{URL_RESOLUCOES}/2017/943-resolucao-682"
VIGENTE = f"{URL_RESOLUCOES}/2020/1444-resolucao-730"
REVOGADA = f"{URL_RESOLUCOES}/1999/301-resolucao-200"
CONJUNTA = f"{URL_RESOLUCOES}/resolucoes-conjuntas/84-resolucao-conjunta-1"


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture
def raspador(tmp_path):
    return ScraperAnatel(debug=False, pasta_cache=tmp_path)


@pytest.fixture
def textos():
    return ScraperAnatelNormasTextos(debug=False)


def _indice(nome: str = "resolucoes") -> bytes:
    return load_sample_bytes("anatel", f"raspar/{nome}.zip")


def _registrar_indice(corpo: bytes | None = None, **kwargs) -> None:
    responses.add(responses.GET, ZIP, body=_indice() if corpo is None else corpo,
                  content_type="application/x-zip-compressed", headers={"ETag": '"v1"'}, **kwargs)


def _zip(texto: str, membro: str = "resolucoes/Resolucoes.csv") -> bytes:
    corpo = io.BytesIO()
    with zipfile.ZipFile(corpo, "w") as z:
        z.writestr(membro, texto)
    return corpo.getvalue()


def _registrar_pagina(url: str, nome: str) -> None:
    responses.add(responses.GET, url, body=load_sample_bytes("anatel", f"anatel_normas_textos/{nome}.html"),
                  content_type="text/html; charset=utf-8")


class TestIndice:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_traz_todas_com_a_situacao(self, raspador):
        _registrar_indice()

        df = raspador.raspar()

        assert list(df.columns) == OutputAnatel.colunas()
        assert df["situacao"].value_counts().to_dict() == {"Revogada": 5, "Vigente": 4}
        revogada = df[df["numero"] == 270].iloc[0]
        assert (revogada["revogada_por"], revogada["data_revogacao"]) == (612, "2013-05-02")
        vigentes = df[df["situacao"] == "Vigente"]
        assert vigentes[["revogada_por", "data_revogacao"]].isna().all(axis=None)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_pelo_numero(self, raspador):
        _registrar_indice()

        df = raspador.raspar(numero=717)

        assert df.iloc[0].drop(["palavras_chave", "revogada_por", "data_revogacao"]).to_dict() == {
            "id": 1371, "tipo": "Resolução", "numero": 717, "ano": 2019, "data": "2019-12-23",
            "titulo": "Resolução Anatel nº 717, de 23 de dezembro de 2019",
            "descricao": "Aprova o Regulamento de Qualidade dos Serviços de Telecomunicações - RQUAL.",
            "situacao": "Vigente", "tema": "Prestação dos serviços de telecomunicações",
            "data_publicacao": "2019-12-23", "url": f"{URL_RESOLUCOES}/2019/1371-resolucao-717", "termo_busca": "",
        }
        assert len(df) == 1

    @pytest.mark.parametrize("pesquisa", ["", "qualidade"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_indice_so_com_cabecalho(self, raspador, pesquisa):
        _registrar_indice(_indice("no_results"))

        df = raspador.raspar(pesquisa=pesquisa)

        assert df.empty and list(df.columns) == OutputAnatel.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_datas_e_enderecos_fora_do_comum(self, raspador):
        _registrar_indice()

        df = raspador.raspar().set_index("numero")

        assert not df["url"].str.contains("AAAA").any()
        # A pasta é a do ano da resolução, e não a do ano da publicação.
        assert (df.loc[200, "data_publicacao"], df.loc[200, "url"]) == ("2000-01-04", REVOGADA)
        assert (df.loc[1, "tipo"], df.loc[1, "url"]) == ("Resolução Conjunta", CONJUNTA)
        assert df.loc[792, "url"].endswith("/2026/2182-resolucao-anatel-792")
        assert df.loc[[76, 314, 786], "data"].tolist() == ["1998-12-16", "2002-09-19", "2026-04-01"]
        assert "realização de licitações para" in df.loc[786, "descricao"]

    @pytest.mark.parametrize(("filtros", "numeros"), [
        ({"pesquisa": "regulamento QUALIDADE"}, [717]),
        ({"pesquisa": '"regulamento de qualidade"'}, [717]),
        ({"pesquisa": "“regulamento de qualidade”"}, [717]),
        ({"pesquisa": '"qualidade regulamento"'}, []),
        # O fim do título e o começo da ementa não formam um trecho.
        ({"pesquisa": '"2019 aprova"'}, []),
        # Só nas palavras-chave.
        ({"pesquisa": '"banda larga"'}, [272]),
        ({"pesquisa": '"banda larga" OR (regulamento qualidade)'}, [272, 717]),
        ({"pesquisa": '"banda larga" -anexo', "numero": 272}, [272]),
        ({"pesquisa": 'NOT "banda larga"', "numero": 272}, []),
        ({"ano": 2026}, [786, 792]),
        ({"ano": 1999, "situacao": "vigente"}, [1]),
        ({"situacao": "REVOGADA", "tema": "gestao interna"}, [270]),
    ])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_filtros(self, raspador, filtros, numeros):
        _registrar_indice()

        assert raspador.raspar(**filtros)["numero"].tolist() == numeros

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_buscas_num_pedido_so(self, raspador):
        _registrar_indice()

        df = raspador.raspar(pesquisa=["qualidade", "guilhotina"])

        assert df[["numero", "termo_busca"]].values.tolist() == [[717, "qualidade"], [792, "guilhotina"]]
        assert len(responses.calls) == 1

    @responses.activate(assert_all_requests_are_fired=True)
    def test_depois_de_quatro_horas_confere_pelo_etag(self, raspador, tmp_path):
        _registrar_indice()
        primeira = raspador.raspar()
        registro = tmp_path / "anatel" / "resolucoes.zip.versao"
        velho = time.time() - 5 * 3600
        os.utime(registro, (velho, velho))
        responses.reset()
        responses.add(responses.GET, ZIP, status=304,
                      match=[responses.matchers.header_matcher({"If-None-Match": '"v1"'})])

        assert raspador.raspar().equals(primeira)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_celulas_irregulares(self, raspador):
        """Espaço nas pontas, "1°" com sinal de grau, revogação por resolução conjunta e título sem data."""
        with zipfile.ZipFile(io.BytesIO(_indice())) as z:
            texto = z.read("resolucoes/Resolucoes.csv").decode("utf-8-sig")
        for de, para in ((";270;", ";270 ;"), (";Revogada;", ";Revogada ;"), ("de 1º de abril", "de 1° de abril"),
                         (";612;", ";1,1;"), ("717, de 23 de dezembro de 2019", "717")):
            assert de in texto
            texto = texto.replace(de, para)
        _registrar_indice(_zip(texto))

        sem_data = "ler a data no título de 1 resoluções"
        with pytest.warns(UserWarning, match=sem_data):
            assert raspador.raspar(numero=270, situacao="Revogada")["revogada_por"].tolist() == [1]
        with pytest.warns(UserWarning, match=sem_data):
            assert raspador.raspar(ano=2026)["data"].tolist() == ["2026-04-01", "2026-10-14"]
        with pytest.warns(UserWarning, match=sem_data):
            assert raspador.raspar(numero=717)["url"].isna().all()

    @pytest.mark.parametrize(("corpo", "motivo"), [
        (_zip("a;b\r\n", "resolucoes/Itens.csv"), r"o zip não traz Resolucoes\.csv"),
        (_zip("id;title\r\n1;Resolução\r\n"), "o cabeçalho mudou: faltam"),
    ], ids=["sem_a_lista", "sem_as_colunas"])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_arquivo_diferente_do_esperado_e_erro(self, raspador, corpo, motivo):
        _registrar_indice(corpo)

        with pytest.raises(ScraperError, match=motivo):
            raspador.raspar()

    @pytest.mark.parametrize(("filtros", "motivo"), [
        ({"situacao": "alterada"}, "situacao"),
        ({"pesquisa": '"banda larga'}, "não fecham"),
        ({"pesquisa": '""'}, "não tem letra nem número"),
    ])
    def test_recusa_antes_do_pedido(self, raspador, filtros, motivo):
        with pytest.raises(ValidationError, match=motivo):
            raspador.raspar(**filtros)


class TestTextos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_uma_linha_por_endereco(self, textos):
        for url, nome in ((ALTERADA, "alterada"), (VIGENTE, "vigente"), (CONJUNTA, "conjunta")):
            _registrar_pagina(url, nome)

        df = textos.raspar(url=[ALTERADA, VIGENTE, CONJUNTA])

        assert list(df.columns) == OutputAnatelNormasTextos.colunas()
        assert df["url"].tolist() == [ALTERADA, VIGENTE, CONJUNTA]
        assert df["alterada_por"].tolist() == [["779/2025", "771/2024"], [], ["Conjunta 2/2001"]]
        alterada = df.iloc[0]
        assert (alterada["titulo"], alterada["data_atualizacao"]) == (
            "Resolução nº 682, de 31 de agosto de 2017", "2026-06-18"
        )
        assert alterada["texto"].startswith("Aprova o Regulamento do Processo Eletrônico na Anatel.\n")
        assert "Acessos:" not in alterada["texto"]
        assert len(alterada["texto_sem_riscados"]) < len(alterada["texto"])
        assert df.loc[1, "texto"] == df.loc[1, "texto_sem_riscados"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_revogada_sai_quase_toda_riscada(self, textos):
        _registrar_pagina(REVOGADA, "revogada")

        linha = textos.raspar(url=REVOGADA).iloc[0]

        # A revogação da norma inteira não é alteração.
        assert linha["alterada_por"] == []
        assert linha["texto"].endswith("Praia Grande | 255 | C | | |\nSanta Cruz das Palmeiras | 261E | B2 | | |")
        assert "RESOLVE:" in linha["texto"] and "RESOLVE:" not in linha["texto_sem_riscados"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_pagina_inexistente_sai_nula_com_aviso(self, textos):
        responses.add(responses.GET, VIGENTE, status=404, content_type="text/html; charset=utf-8",
                      body=load_sample_bytes("anatel", "anatel_normas_textos/no_results.html"))

        with pytest.warns(UserWarning, match="não tem 1 de 1 páginas"):
            df = textos.raspar(url=VIGENTE)

        assert list(df.columns) == OutputAnatelNormasTextos.colunas()
        assert df["url"].tolist() == [VIGENTE] and df.drop(columns="url").isna().all(axis=None)

    @pytest.mark.parametrize(("status", "erro"), [(200, ScraperError), (403, APIError)])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_pagina_que_nao_e_resolucao_e_erro(self, textos, status, erro):
        responses.add(responses.GET, VIGENTE, status=status, body="<title>Em manutenção</title>",
                      content_type="text/html")

        with pytest.raises(erro):
            textos.raspar(url=VIGENTE)

    @pytest.mark.parametrize("url", [
        "https://informacoes.anatel.gov.br/legislacao/sumulas/1-sumula", f"{URL_RESOLUCOES}/2020", "717",
    ])
    def test_recusa_endereco_de_outra_pagina(self, textos, url):
        with pytest.raises(ValidationError, match="fora do formato esperado"):
            textos.raspar(url=url)


@pytest.mark.parametrize(("texto", "esperado"), [
    ("(Parágrafo único renumerado pela Resolução nº 760, de 06 de fevereiro de 2023 )", ["760/2023"]),
    ("(Anexo Revogado pela Resolução nº 638/2014)", ["638/2014"]),
    ("(Alterado pelas Resoluções nº 1, de 2 de maio de 2001, e nº 3, de 4 de junho de 2004)", ["1/2001", "3/2004"]),
    ("(Redação dada pelo art. 2º da Resolução n.º 718, de 07 de fevereiro de 2020)", ["718/2020"]),
    ("(Revogado, a partir de 2/9/2023, pela Resolução Nº 765,de 6 de novembro de 2023)", ["765/2023"]),
    ("(Revogado pela Resolução Interna Anatel nº 300, de 1 de maio de 2024)", ["Interna 300/2024"]),
    ("(Alterado pelas Resoluções nº 1/2001 e 3/2004)", ["1/2001", "3/2004"]),
    ("(Redação dada pela Resolução 718, de 7 de fevereiro de 2020)", ["718/2020"]),
    ("(Redação dada pela Resolução nº 718/2020, de 7 de fevereiro de 2020)", ["718/2020"]),
    ("(Revogado parcialmente pela Resolução nº 718, de 7 de fevereiro de 2020 (DOU de 8/2/2020))", ["718/2020"]),
    # Cita outra norma, sem dizer que esta mudou.
    ("(Alterada pela Resolução nº 5/2005, que alterou a Resolução nº 3/2001)", ["5/2005"]),
    ("(Regulamento aprovado pela Resolução nº 73, de 25 de novembro de 1998)", []),
    ("(Artigo declarado nulo por meio do Ato nº 1.133, de 29 de fevereiro de 2012)", []),
    # No cabeçalho, a nota fala da norma inteira.
    ("(Revogado pela Resolução nº 638/2014) Este texto não substitui o publicado no DOU. (Incluído pela Resolução nº "
     "9/2009)", ["9/2009"]),
    ("(Revogada pela Resolução nº 638/2014) O CONSELHO RESOLVE: Art. 1º (Incluído pela Resolução nº 9/2009)",
     ["9/2009"]),
])
def test_notas_de_alteracao(texto, esperado):
    assert _alterada_por(texto) == esperado


def test_linhas_separa_paragrafos_e_celulas(textos):
    corpo = textos.soup_it(
        "<div><p>Art.\n 1º <b>Aprovar</b></p><table><tr><td><p>a</p><p>b</p></td><td></td><td>c</td></tr>"
        "<tr><td><table><tr><td>261E</td></tr><tr><td>273E</td></tr></table></td><td>d</td></tr></table>fim<br>x</div>"
    )

    antes = str(corpo)

    assert _linhas(corpo) == "Art. 1º Aprovar\na b | | c\n261E 273E | d\nfim\nx"
    assert str(corpo) == antes
