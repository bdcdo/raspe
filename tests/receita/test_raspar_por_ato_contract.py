"""Contratos offline das tabelas por ato da Receita Federal: textos e relações.

``raspe.receita_textos()`` e ``raspe.receita_relacoes()`` pedem
``/{id}/visao/multivigente`` e ``/{id}/visao-relacional``: uma resposta por ato.
Samples reais de ``tests/fixtures/capture/receita.py``.
"""

import json

import pandas as pd
import pytest
import responses

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas.receita_atos import OutputReceitaRelacoes, OutputReceitaTextos
from raspe.scrapers.receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from tests._helpers import load_sample, registrar_resposta_api

API = "https://normasinternet2.receita.fazenda.gov.br/api/consulta-externa/ato"
# Corpo do 406 do portal, só com o campo que explica a recusa.
SEM_VISAO = {"message": "A visão solicitada não está disponível para este ato. Consulte a visão original"}


def _texto(ato: int, amostra: str, visao: str = "multivigente") -> None:
    registrar_resposta_api(f"{API}/{ato}/visao/{visao}", "receita", f"receita_textos/{amostra}")


def _relacoes(ato: int, amostra: str) -> None:
    registrar_resposta_api(f"{API}/{ato}/visao-relacional", "receita", f"receita_relacoes/{amostra}")


@pytest.fixture
def textos():
    return ScraperReceitaTextos(debug=False)


@pytest.fixture
def relacoes():
    return ScraperReceitaRelacoes(debug=False)


class TestTextos:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_ids_vinda_da_busca(self, textos, mocker):
        """A coluna ``id`` de ``raspe.receita()`` é Int64, e os ids chegam como inteiros do numpy."""
        mocker.patch("time.sleep")
        _texto(15453, "ato_01")
        _texto(133059, "ato_02")

        df = textos.raspar(id_ato=list(pd.Series([15453, 133059], dtype="Int64")))

        assert list(df.columns) == OutputReceitaTextos.colunas()
        assert df["id_ato"].tolist() == [15453, 133059]
        assert df["vigente"].tolist() == [False, True]
        assert df["data_publicacao"].tolist() == ["2005-04-20", "2023-08-30"]
        assert df.loc[0, "titulo"] == "Instrução Normativa SRF nº 537, de 18 de abril de 2005"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_cada_coluna_traz_a_sua_redacao(self, textos):
        """O parágrafo único do art. 1º tem quatro redações: a original, uma retificada e duas alteradas."""
        _texto(133059, "ato_02")

        ato = textos.raspar(id_ato=133059).loc[0]

        def redacoes(coluna: str) -> list[str]:
            return [li for li in ato[coluna].split("\n") if li.startswith("Parágrafo único. A suspensão de que trata")]

        assert [r[-5:-1] for r in redacoes("texto_original")] == ["2024"]
        assert [r[-5:-1] for r in redacoes("texto_compilado")] == ["2025"]
        assert len(redacoes("texto_anotado")) == 4
        assert "[Redação dada pelo(a) Portaria SRRF09 nº 1002" in ato["texto_anotado"]
        assert "[" not in ato["texto_original"] + ato["texto_compilado"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_dispositivo_revogado_ou_oculto(self, textos):
        """O revogado fica fora só do compilado; o que o portal oculta (``omitir``), fora dos três."""
        corpo = json.loads(load_sample("receita", "receita_textos/ato_01.json"))
        artigos = [s for s in corpo["outrosSegmentos"] if (s["textoIntegra"] or "").startswith("Art.")]
        artigos[0]["compilado"] = False
        artigos[1]["omitir"] = True
        responses.add(responses.GET, f"{API}/15453/visao/multivigente", json=corpo)

        ato = textos.raspar(id_ato=15453).loc[0]

        assert "Art. 1º" in ato["texto_original"] and "Art. 1º" in ato["texto_anotado"]
        assert "Art. 1º" not in ato["texto_compilado"]
        assert not any("Art. 2º" in ato[c] for c in ("texto_original", "texto_compilado", "texto_anotado"))

    @responses.activate(assert_all_requests_are_fired=True)
    def test_anexos(self, textos, mocker):
        """Tabela em HTML entra com o texto, sem repetir ``textoIntegra`` nem trazer o script; PDF, com o nome."""
        mocker.patch("time.sleep")
        _texto(28613, "anexo_html")
        _texto(15453, "ato_01")

        com_tabela, com_pdf = textos.raspar(id_ato=[28613, 15453])["texto_original"]

        assert com_tabela.count("1º TRIMESTRE 2003 61.962 62.535 100,92") == 1
        assert "lnk_num" not in com_tabela
        assert com_pdf.endswith("\nAnexo Único.pdf")

    def test_texto_que_antecede_a_tabela_fica(self, textos):
        """``textoIntegra`` curto não é cópia da tabela: os dois entram."""
        corpo = json.loads(load_sample("receita", "receita_textos/anexo_html.json"))
        segmento = next(s for s in corpo["outrosSegmentos"] if (s["arquivoBinario"] or {}).get("idTipoArquivo"))
        segmento["textoIntegra"] = "Art. 2º"

        assert "\nArt. 2º PERÍODO META GDAT" in textos._itens(corpo)[0]["texto_original"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ato_so_com_a_visao_original(self, textos):
        """406 na multivigente: pede a original, em que os três textos trazem todos os dispositivos."""
        responses.add(responses.GET, f"{API}/14220/visao/multivigente", json=SEM_VISAO, status=406)
        _texto(14220, "so_original", visao="original")

        ato = textos.raspar(id_ato=14220).loc[0]

        assert ato["texto_original"] == ato["texto_compilado"]
        assert "1. Autorizar o pagamento" in ato["texto_original"]
        assert "[Revogado(a) pelo(a) Instrução Normativa SRF nº 79" in ato["texto_anotado"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_resposta_sem_um_campo_esperado_e_erro(self, textos):
        corpo = json.loads(load_sample("receita", "receita_textos/ato_01.json"))
        del corpo["outrosSegmentos"]
        responses.add(responses.GET, f"{API}/15453/visao/multivigente", json=corpo)

        with pytest.raises(ScraperError, match="outrosSegmentos"):
            textos.raspar(id_ato=15453)


class TestRelacoes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_feitas_e_sofridas(self, relacoes, mocker):
        mocker.patch("time.sleep")
        _relacoes(15453, "ato_01")
        _relacoes(113050, "ato_02")

        df = relacoes.raspar(id_ato=[15453, 113050])

        assert list(df.columns) == OutputReceitaRelacoes.colunas()
        assert df[["id_ato", "direcao", "sigla", "relacao", "id_outro_ato"]].values.tolist() == [
            [15453, "feita", "ALT", "Altera", 15405],
            [15453, "sofrida", "REV", "Revoga", 15500],
            [113050, "feita", "ALT", "Altera", 81483],
        ]
        assert df["data_publicacao_outro_ato"].tolist() == ["2005-01-17", "2005-12-20", "2017-03-23"]
        assert df["data_vigencia"].isna().tolist() == [True, True, False]
        assert df.loc[2, "data_vigencia"] == "2020-11-01"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ato_sem_relacoes(self, relacoes, mocker):
        """Listas vazias, ou 406 no ato sem visão relacional: zero linhas, sem erro nem aviso."""
        mocker.patch("time.sleep")
        _relacoes(110848, "no_results")
        responses.add(responses.GET, f"{API}/14220/visao-relacional", json=SEM_VISAO, status=406)

        df = relacoes.raspar(id_ato=[110848, 14220])

        assert df.empty
        assert list(df.columns) == OutputReceitaRelacoes.colunas()


@pytest.mark.parametrize("raspador, rota", [
    (ScraperReceitaTextos, "visao/multivigente"), (ScraperReceitaRelacoes, "visao-relacional"),
], ids=["textos", "relacoes"])
class TestErros:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_403_explica_que_o_ato_nao_abre(self, raspador, rota):
        """O portal responde 403 sem corpo ao id que não existe."""
        responses.add(responses.GET, f"{API}/99999999/{rota}", status=403)

        with pytest.raises(APIError, match="O ato não existe ou") as erro:
            raspador(debug=False).raspar(id_ato=99999999)
        assert erro.value.status_code == 403

    @responses.activate(assert_all_requests_are_fired=True)
    def test_outro_4xx_leva_a_explicacao_do_portal(self, raspador, rota):
        responses.add(responses.GET, f"{API}/1/{rota}", json={"detail": "pedido inválido"}, status=400)

        with pytest.raises(APIError, match="HTTP 400.*pedido inválido"):
            raspador(debug=False).raspar(id_ato=1)

    @responses.activate
    def test_sem_id_recusa_antes_de_pedir(self, raspador, rota):
        with pytest.raises(ValidationError, match="'id_ato': parâmetro obrigatório ausente"):
            raspador(debug=False).raspar()
