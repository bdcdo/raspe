"""Contratos offline das notas taquigráficas, dos vídeos e do indicador de notas de sessões e reuniões.

Samples reais, de ``tests/fixtures/capture/senado_taquigrafia.py``. O 404 do encontro sem notas
ou sem vídeo e a conferência de que ele existe (ver o módulo do raspador) são simulados; a
conferência usa os samples reais de ``senado_sessoes_detalhes`` e de ``senado_reunioes_notas``.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoNotasTaquigraficas, OutputSenadoReunioesNotas, OutputSenadoVideos
from raspe.scrapers.senado_taquigrafia import (
    ScraperSenadoNotasTaquigraficas,
    ScraperSenadoReunioesNotas,
    ScraperSenadoVideos,
)
from tests._helpers import registrar_api

RAIZ = "https://legis.senado.leg.br/dadosabertos"
API = f"{RAIZ}/taquigrafia"
INDICADOR = f"{RAIZ}/comissao/reuniao/notas"
# (encontro, existe) -> conferência: endereço e sample (scraper, amostra), ou None para o 404.
_CONFERENCIA = {
    ("sessao", True): (f"{RAIZ}/plenario/encontro", ("senado_sessoes", "senado_sessoes_detalhes/3469")),
    ("sessao", False): (f"{RAIZ}/plenario/encontro", None),
    ("reuniao", True): (INDICADOR, ("senado_taquigrafia", "senado_reunioes_notas/sem_notas")),
    ("reuniao", False): (INDICADOR, ("senado_taquigrafia", "senado_reunioes_notas/no_results")),
}


def _registrar(caminho: str, tabela: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", "senado_taquigrafia", f"{tabela}/{amostra}")


def _registrar_404(url: str, detalhe: str | None = None) -> None:
    """O 404 do Senado, com ``instance`` (o caminho pedido) e, na rota que o servidor não conhece, ``detail``."""
    corpo = {"instance": url.removeprefix("https://legis.senado.leg.br"), "status": 404, "title": "Not Found"}
    if detalhe:
        corpo["detail"] = detalhe
    responses.add(responses.GET, url, status=404, content_type="application/problem+json", json=corpo)


def _registrar_conferencia(encontro: str, codigo: int, existe: bool) -> None:
    raiz, amostra = _CONFERENCIA[(encontro, existe)]
    if amostra is None:
        _registrar_404(f"{raiz}/{codigo}", detalhe="Encontro Legislativo não encontrado.")
    else:
        registrar_api(f"{raiz}/{codigo}", *amostra)


class TestNotas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoNotasTaquigraficas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_sessao(self, scraper):
        _registrar("notas/sessao/597365", "senado_notas_taquigraficas", "sessao")

        df = scraper.raspar(id_sessao=597365)

        assert list(df.columns) == OutputSenadoNotasTaquigraficas.colunas()
        # Um quarto por linha, com os campos da sessão repetidos.
        assert df["codigo"].tolist() == [3817069, 3817070, 3817071]
        assert (df["id_sessao"] == 597365).all() and df["id_reuniao"].isna().all()
        assert df.loc[0, ["dados_sessao_codigo", "dados_sessao_codigo_encontro_anterior"]].tolist() == [597365, 594175]
        assert df["dados_reuniao_siglas_comissoes"].isna().all()
        # A fala única do quarto vem como objeto e sai lista de um.
        assert [len(itens) for itens in df["itens"]] == [1, 3, 1]
        assert df.loc[0, "texto"].startswith("O SR. PRESIDENTE")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_reuniao(self, scraper):
        _registrar("notas/reuniao/15066", "senado_notas_taquigraficas", "reuniao")

        df = scraper.raspar(id_reuniao=15066)

        assert list(df.columns) == OutputSenadoNotasTaquigraficas.colunas()
        assert df["sequencia"].tolist() == sorted(df["sequencia"]) and (df["id_reuniao"] == 15066).all()
        assert (df["dados_reuniao_siglas_comissoes"] == "CDH").all() and df["dados_sessao_codigo"].isna().all()
        assert df.loc[0, "itens"][0]["nomeOrador"] == "Damares Alves"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_quarto_unico(self, scraper):
        """O quarto único vem como objeto, e não como lista."""
        _registrar("notas/reuniao/15014", "senado_notas_taquigraficas", "quarto_unico")

        df = scraper.raspar(id_reuniao=15014)

        assert list(df.columns) == OutputSenadoNotasTaquigraficas.colunas()
        assert df["codigo"].tolist() == [3813373] and len(df.loc[0, "itens"]) == 3

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_com_reuniao_sem_notas_e_inexistente(self, scraper, mocker):
        """A reunião sem notas não dá linha nem aviso; a inexistente fica de fora, com aviso."""
        mocker.patch("time.sleep")
        _registrar("notas/reuniao/15014", "senado_notas_taquigraficas", "quarto_unico")
        _registrar_404(f"{API}/notas/reuniao/15032")
        _registrar_conferencia("reuniao", 15032, existe=True)
        _registrar_404(f"{API}/notas/reuniao/99999999")
        _registrar_conferencia("reuniao", 99999999, existe=False)

        with pytest.warns(UserWarning, match="1 de 3 valores de 'id_reuniao' falharam"):
            df = scraper.raspar(id_reuniao=[15014, 15032, 99999999])

        assert df["id_reuniao"].tolist() == [15014]


class TestVideos:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoVideos(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_sessao(self, scraper):
        _registrar("videos/sessao/594169", "senado_videos", "sessao")

        df = scraper.raspar(id_sessao=594169)

        assert list(df.columns) == OutputSenadoVideos.colunas()
        assert len(df) == 3 and df["codigo"].is_unique and (df["id_sessao"] == 594169).all()
        assert df.loc[0, ["descricao", "duracao_video"]].tolist() == ["Abertura", 126]
        assert str(df["duracao_audio"].dtype) == "Int64"
        assert df["endereco_video"].str.endswith(".MP4").all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_reuniao(self, scraper):
        _registrar("videos/reuniao/15014", "senado_videos", "reuniao")

        df = scraper.raspar(id_reuniao=15014)

        assert list(df.columns) == OutputSenadoVideos.colunas()
        assert len(df) == 2 and df["id_sessao"].isna().all()
        assert df.loc[0, "nome_orador"] == "Randolfe Rodrigues (Presidente Senador PT-AP)"


_TABELAS = pytest.mark.parametrize(
    "classe, tabela, saida",
    [
        (ScraperSenadoNotasTaquigraficas, "notas", OutputSenadoNotasTaquigraficas),
        (ScraperSenadoVideos, "videos", OutputSenadoVideos),
    ],
)
_ENCONTROS = pytest.mark.parametrize("encontro", ["sessao", "reuniao"])


@_TABELAS
@_ENCONTROS
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_encontro_sem_dados(classe, tabela, saida, encontro, mocker):
    """O encontro que existe sem notas ou sem vídeo sai sem linhas, sem erro nem aviso."""
    mocker.patch("time.sleep")
    _registrar_404(f"{API}/{tabela}/{encontro}/3341")
    _registrar_conferencia(encontro, 3341, existe=True)

    df = classe(debug=False).raspar(**{f"id_{encontro}": 3341})

    assert df.empty and list(df.columns) == saida.colunas()


@_TABELAS
@_ENCONTROS
@responses.activate(assert_all_requests_are_fired=True)
def test_encontro_inexistente_levanta_erro(classe, tabela, saida, encontro, mocker):
    mocker.patch("time.sleep")
    _registrar_404(f"{API}/{tabela}/{encontro}/99999999")
    _registrar_conferencia(encontro, 99999999, existe=False)

    with pytest.raises(APIError, match=f"id_{encontro}=99999999 não existe na API"):
        classe(debug=False).raspar(**{f"id_{encontro}": 99999999})


@responses.activate(assert_all_requests_are_fired=True)
def test_404_com_detail_e_erro_sem_conferencia():
    """O 404 com ``detail`` (a rota que o servidor não conhece) não passa por encontro sem notas."""
    _registrar_404(f"{API}/notas/sessao/3341", detalhe="No static resource dadosabertos/taquigrafia/notas/sessao/3341.")

    with pytest.raises(APIError, match="HTTP 404.*No static resource"):
        ScraperSenadoNotasTaquigraficas(debug=False).raspar(id_sessao=3341)


@responses.activate(assert_all_requests_are_fired=True)
def test_conferencia_que_falha_levanta_erro(mocker):
    """A conferência recusada ou fora do formato (página de manutenção) não vira encontro sem notas."""
    mocker.patch("time.sleep")
    _registrar_404(f"{API}/notas/sessao/1")
    responses.add(responses.GET, f"{RAIZ}/plenario/encontro/1", status=403, body=b"bloqueado")
    _registrar_404(f"{API}/notas/sessao/2")
    responses.add(responses.GET, f"{RAIZ}/plenario/encontro/2", body=b"<html>manutencao</html>")
    scraper = ScraperSenadoNotasTaquigraficas(debug=False)

    with pytest.raises(APIError, match="HTTP 403") as erro:
        scraper.raspar(id_sessao=1)
    assert erro.value.status_code == 403
    with pytest.raises(APIError, match="não é JSON"):
        scraper.raspar(id_sessao=2)


@pytest.mark.parametrize("classe", [ScraperSenadoNotasTaquigraficas, ScraperSenadoVideos])
def test_sem_sessao_nem_reuniao_levanta_erro(classe):
    with pytest.raises(ValidationError, match="id_sessao"):
        classe(debug=False).raspar()


class TestReunioesNotas:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoReunioesNotas(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_lista_com_e_sem_notas(self, scraper, mocker):
        mocker.patch("time.sleep")
        for codigo, amostra in ((15061, "com_notas"), (15032, "sem_notas")):
            registrar_api(f"{INDICADOR}/{codigo}", "senado_taquigrafia", f"senado_reunioes_notas/{amostra}")

        df = scraper.raspar(id_reuniao=[15061, 15032])

        assert list(df.columns) == OutputSenadoReunioesNotas.colunas()
        assert df[["id_reuniao", "indicador_notas_taquigraficas"]].values.tolist() == [[15061, "S"], [15032, "N"]]
        assert df.loc[0, "url_notas_taquigraficas"].endswith("/notas/r/15061")
        assert df["url_notas_taquigraficas"].isna().tolist() == [False, True]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        registrar_api(f"{INDICADOR}/15032", "senado_taquigrafia", "senado_reunioes_notas/sem_notas")

        df = scraper.raspar(id_reuniao=15032)

        assert df["indicador_notas_taquigraficas"].tolist() == ["N"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_reuniao_inexistente(self, scraper):
        """A reunião inexistente responde 200 sem corpo."""
        registrar_api(f"{INDICADOR}/99999999", "senado_taquigrafia", "senado_reunioes_notas/no_results")

        df = scraper.raspar(id_reuniao=99999999)

        assert df.empty and list(df.columns) == OutputSenadoReunioesNotas.colunas()

    def test_sem_reuniao_levanta_erro(self, scraper):
        with pytest.raises(ValidationError, match="id_reuniao"):
            scraper.raspar()
