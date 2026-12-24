"""Contratos offline das notas taquigráficas e dos vídeos de sessões e reuniões.

Samples reais, de ``tests/fixtures/capture/senado_taquigrafia.py``. O encontro sem notas ou
sem vídeo responde 404, como o código inexistente, e por isso não há sample sem resultados.
"""

import pytest
import responses

from raspe.exceptions import APIError, ValidationError
from raspe.schemas import OutputSenadoNotasTaquigraficas, OutputSenadoVideos
from raspe.scrapers.senado_taquigrafia import ScraperSenadoNotasTaquigraficas, ScraperSenadoVideos
from tests._helpers import registrar_404_api, registrar_api

API = "https://legis.senado.leg.br/dadosabertos/taquigrafia"


def _registrar(caminho: str, tabela: str, amostra: str) -> None:
    registrar_api(f"{API}/{caminho}", "senado_taquigrafia", f"{tabela}/{amostra}")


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
    def test_lista_pula_o_encontro_sem_notas(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar("notas/reuniao/15014", "senado_notas_taquigraficas", "quarto_unico")
        registrar_404_api(f"{API}/notas/reuniao/15104")

        with pytest.warns(UserWarning, match="1 de 2 valores de 'id_reuniao' falharam"):
            df = scraper.raspar(id_reuniao=[15014, 15104])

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


@pytest.mark.parametrize("classe", [ScraperSenadoNotasTaquigraficas, ScraperSenadoVideos])
@pytest.mark.parametrize(
    "parametro, caminho", [("id_sessao", "sessao"), ("id_reuniao", "reuniao")], ids=["sessao", "reuniao"]
)
@responses.activate(assert_all_requests_are_fired=True)
def test_encontro_sem_dados_levanta_erro(classe, parametro, caminho):
    """O encontro inexistente, sem notas ou sem vídeo responde 404."""
    tabela = "notas" if classe is ScraperSenadoNotasTaquigraficas else "videos"
    registrar_404_api(f"{API}/{tabela}/{caminho}/99999999")

    with pytest.raises(APIError):
        classe(debug=False).raspar(**{parametro: 99999999})


@pytest.mark.parametrize("classe", [ScraperSenadoNotasTaquigraficas, ScraperSenadoVideos])
def test_sem_sessao_nem_reuniao_levanta_erro(classe):
    with pytest.raises(ValidationError, match="id_sessao"):
        classe(debug=False).raspar()
