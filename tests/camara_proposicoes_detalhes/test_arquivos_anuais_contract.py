"""Contratos offline da lista longa em ``camara_proposicoes_autores()`` e ``camara_proposicoes_temas()``.

A lista longa sai dos arquivos anuais da Câmara, com o mesmo DataFrame de uma consulta por
proposição. Os CSVs são montados dos samples reais da API, com os nomes de coluna dos arquivos
reais (lidos em 2026-12-27): assim, os dois caminhos partem dos mesmos dados.
"""

import json
from datetime import date

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.api_scraper import ORDEM_POR_ID
from raspe.exceptions import RateLimitError
from raspe.scrapers.camara_lista_por_arquivo import _ListaPorArquivo
from raspe.scrapers.camara_proposicoes_detalhes import ScraperCamaraProposicoesAutores, ScraperCamaraProposicoesTemas
from tests._helpers import amostra_api, registrar_404_camara, registrar_csv_camara

RAIZ = "https://dadosabertos.camara.leg.br"
API = f"{RAIZ}/api/v2/proposicoes"
# Dois projetos reais e uma proposição sem temas, com os autores do primeiro.
PL_696, PL_2, SEM_TEMA = 2239462, 2350000, 2370000
IDS = [PL_2, PL_696, SEM_TEMA]
AMOSTRAS = {
    "autores": {PL_696: "proposicao_01", PL_2: "proposicao_02", SEM_TEMA: "proposicao_01"},
    "temas": {PL_696: "proposicao_01", PL_2: "proposicao_02", SEM_TEMA: "no_results"},
}
CLASSES = {"autores": ScraperCamaraProposicoesAutores, "temas": ScraperCamaraProposicoesTemas}


def _dados(tabela: str, id_proposicao: int) -> list[dict]:
    return json.loads(amostra_api(f"camara_proposicoes_{tabela}/{AMOSTRAS[tabela][id_proposicao]}.json"))["dados"]


def _registrar_csv(arquivo: str, linhas: list[dict], ano: int = 2020) -> None:
    registrar_csv_camara(arquivo, linhas, ano)


def _linhas_de_autores(ids: list[int]) -> list[dict]:
    """Os autores no formato do arquivo, na ordem de assinatura, que não é a da API."""
    linhas = [
        {
            "idProposicao": id_proposicao, "uriAutor": autor["uri"], "codTipoAutor": autor["codTipo"],
            "tipoAutor": autor["tipo"], "nomeAutor": autor["nome"], "ordemAssinatura": autor["ordemAssinatura"],
            "proponente": autor["proponente"],
        }
        for id_proposicao in ids for autor in _dados("autores", id_proposicao)
    ]
    return sorted(linhas, key=lambda linha: linha["ordemAssinatura"])


def _registrar_arquivos(ids: list[int] | None = None, ano: int = 2020) -> None:
    ids = ids or IDS
    _registrar_csv("proposicoesAutores", _linhas_de_autores(ids), ano)
    _registrar_csv("proposicoesTemas", [
        {"uriProposicao": f"{API}/{id_proposicao}", **tema}
        for id_proposicao in ids for tema in _dados("temas", id_proposicao)
    ], ano)


def _registrar_detalhe(id_proposicao: int, **campos: int | str) -> None:
    detalhe = json.loads(amostra_api("camara_proposicoes_detalhes/proposicao_01.json"))
    detalhe["dados"].update(id=id_proposicao, **campos)
    responses.add(responses.GET, f"{API}/{id_proposicao}", json=detalhe)


def _registrar_recentes(*ids: int) -> None:
    """A lista das proposições apresentadas desde 30/05/2024, por id."""
    itens = [{
        "id": id_proposicao, "uri": f"{API}/{id_proposicao}", "siglaTipo": "PL", "codTipo": 139, "numero": 1,
        "ano": 2024, "ementa": "", "dataApresentacao": "2024-05-30T10:00",
    } for id_proposicao in ids]
    responses.add(
        responses.GET, API, json={"dados": itens, "links": []}, headers={"X-Total-Count": str(len(ids))},
        match=[matchers.query_param_matcher(
            {"dataApresentacaoInicio": "2024-05-30", **ORDEM_POR_ID}, strict_match=False
        )],
    )


def _pedidas(tabela: str) -> list[int]:
    """As proposições pedidas uma a uma à API, na ordem."""
    urls = [str(chamada.request.url) for chamada in responses.calls]
    return [int(url.split("/")[-2]) for url in urls if url.endswith(f"/{tabela}")]


def _arquivos_pedidos() -> list[str]:
    urls = [str(chamada.request.url) for chamada in responses.calls]
    return [url.rsplit("/", 1)[1] for url in urls if "/arquivos/" in url]


@pytest.fixture(autouse=True)
def api(mocker):
    """A API com as três proposições e o detalhe da do meio da lista, que dá o ano; hoje é 01/06/2024."""
    mocker.patch("time.sleep")
    mocker.patch("raspe.scrapers.camara_lista_por_arquivo.date", wraps=date).today.return_value = date(2024, 6, 1)
    with responses.mock:
        for tabela, amostras in AMOSTRAS.items():
            for id_proposicao, amostra in amostras.items():
                responses.add(
                    responses.GET, f"{API}/{id_proposicao}/{tabela}",
                    body=amostra_api(f"camara_proposicoes_{tabela}/{amostra}.json"), content_type="application/json",
                )
        _registrar_detalhe(PL_696)
        yield
        responses.reset()


def _raspar(tabela: str, mocker, minimo: int = 1, no_ano: int = 1, ids: list[int] | None = None) -> pd.DataFrame:
    mocker.patch.object(_ListaPorArquivo, "MINIMO_PARA_ARQUIVO", minimo)
    mocker.patch.object(CLASSES[tabela], "MINIMO_NO_ANO", no_ano)
    return CLASSES[tabela](debug=False).raspar(id_proposicao=ids or IDS)


@pytest.mark.parametrize("tabela", list(CLASSES))
class TestAutoresETemas:
    def test_mesmo_dataframe_com_uma_proposicao_conferida_na_api(self, tabela, mocker):
        _registrar_arquivos()
        _registrar_recentes()
        conferida = max(IDS, key=lambda id_proposicao: len(_dados(tabela, id_proposicao)))

        do_arquivo = _raspar(tabela, mocker)
        assert _pedidas(tabela) == [conferida]

        pd.testing.assert_frame_equal(do_arquivo, _raspar(tabela, mocker, minimo=4))
        assert _pedidas(tabela) == [conferida, *IDS]
        assert len(do_arquivo) == sum(len(_dados(tabela, id_proposicao)) for id_proposicao in IDS)

    def test_arquivo_que_difere_da_api_nao_e_usado(self, tabela, mocker):
        _registrar_arquivos()
        _registrar_recentes()
        for id_proposicao in IDS:
            dados = _dados(tabela, id_proposicao)
            if dados:
                dados[0]["nome" if tabela == "autores" else "tema"] = "Outro"
            responses.replace(responses.GET, f"{API}/{id_proposicao}/{tabela}", json={"dados": dados})

        do_arquivo = _raspar(tabela, mocker)

        assert sorted(_pedidas(tabela)) == sorted(IDS)
        pd.testing.assert_frame_equal(do_arquivo, _raspar(tabela, mocker, minimo=4))

    def test_apresentadas_nos_ultimos_dias_vao_a_api(self, tabela, mocker):
        """O arquivo não traz a data: o menor id apresentado desde anteontem separa as recentes."""
        _registrar_arquivos()
        _registrar_recentes(SEM_TEMA, SEM_TEMA + 1)

        _raspar(tabela, mocker)
        assert SEM_TEMA in _pedidas(tabela) and len(_pedidas(tabela)) == 2

    def test_proposicao_fora_dos_arquivos_vai_a_api(self, tabela, mocker):
        """Fora do arquivo de temas e do de autores, não se sabe se ela tem tema."""
        _registrar_arquivos([PL_2, PL_696])
        _registrar_recentes()

        assert len(_raspar(tabela, mocker)) == sum(len(_dados(tabela, id_proposicao)) for id_proposicao in IDS)
        assert _pedidas(tabela)[-1] == SEM_TEMA and len(_pedidas(tabela)) == 2

    @pytest.mark.parametrize("campos", [
        {"ano": 2021, "dataApresentacao": "2024-05-01T10:00"}, {"ano": 0, "dataApresentacao": "2021-05-01T10:00"},
    ], ids=["ano da proposição", "sem ano, vale a apresentação"])
    def test_ano_do_arquivo(self, tabela, campos, mocker):
        responses.remove(responses.GET, f"{API}/{PL_696}")
        _registrar_detalhe(PL_696, **campos)
        _registrar_arquivos(ano=2021)
        _registrar_recentes()

        _raspar(tabela, mocker)
        assert len(_pedidas(tabela)) == 1

    def test_detalhe_sem_ano_segue_pela_api(self, tabela, mocker):
        for id_proposicao in IDS:
            responses.remove(responses.GET, f"{API}/{id_proposicao}")
            _registrar_detalhe(id_proposicao, ano=None)

        _raspar(tabela, mocker)
        assert _pedidas(tabela) == IDS

    def test_ano_com_menos_ids_que_o_minimo_da_lista_aproveita_o_arquivo_ja_lido(self, tabela, mocker):
        _registrar_arquivos([PL_2, PL_696])
        _registrar_recentes()

        _raspar(tabela, mocker, minimo=3, no_ano=2)
        assert _pedidas(tabela)[1:] == [SEM_TEMA]

    def test_ano_com_poucos_ids_vai_a_api(self, tabela, mocker):
        _registrar_arquivos([PL_2, PL_696])

        _raspar(tabela, mocker, minimo=3, no_ano=3)
        assert _pedidas(tabela) == IDS

    def test_arquivo_ausente_segue_pela_api(self, tabela, mocker):
        for arquivo in ("proposicoesAutores", "proposicoesTemas"):
            registrar_404_camara(f"{RAIZ}/arquivos/{arquivo}/csv/{arquivo}-2020.csv")

        _raspar(tabela, mocker, minimo=3)
        assert _pedidas(tabela) == IDS

    def test_rate_limit_no_arquivo_interrompe_a_coleta(self, tabela, mocker):
        for arquivo in ("proposicoesAutores", "proposicoesTemas"):
            responses.add(responses.GET, f"{RAIZ}/arquivos/{arquivo}/csv/{arquivo}-2020.csv", status=429)

        with pytest.raises(RateLimitError):
            _raspar(tabela, mocker)
        assert not _pedidas(tabela)

    def test_lista_curta_nao_procura_arquivo(self, tabela, mocker):
        _raspar(tabela, mocker, minimo=4)
        assert len(responses.calls) == 3


def test_poucas_sem_tema_vao_a_api_sem_baixar_os_autores(mocker):
    _registrar_arquivos()
    _registrar_recentes()

    _raspar("temas", mocker, minimo=2)
    assert _arquivos_pedidos() == ["proposicoesTemas-2020.csv"]
    assert SEM_TEMA in _pedidas("temas")


@pytest.mark.parametrize("campos", [
    {"uriAutor": None}, {"nomeAutor": None}, {"nomeAutor": "ADRIANA VENTURA"},
], ids=["sem uri", "sem nome", "homônimo"])
def test_autor_sem_endereco_ou_repetido_vai_a_api(mocker, campos):
    """O arquivo deixa nulo o endereço do Senador(a), que a API preenche, e não diz a ordem entre nomes iguais."""
    linhas = _linhas_de_autores(IDS)
    do_pl = [linha for linha in linhas if linha["idProposicao"] == PL_696]
    outra = next(linha for linha in do_pl if linha["nomeAutor"] != "Adriana Ventura")
    outra.update(campos)
    _registrar_csv("proposicoesAutores", linhas)
    _registrar_recentes()

    _raspar("autores", mocker)
    assert _pedidas("autores") == [SEM_TEMA, PL_696]


def test_ordem_dos_autores_ignora_acento_e_caixa(mocker):
    """A ordem que a API deu a estes nomes em 2026-12-27 (proposições 2258339 e 2239462)."""
    nomes = ["Aécio Neves", "Airton Faleiro", "AJ Albuquerque", "Alan Rick", "Átila Lira", "Beto Faro",
             "Dr. Zacharias Calil", "Dra. Soraya Manato"]
    autores = [
        {"uri": f"{RAIZ}/api/v2/deputados/{i}", "nome": nome, "codTipo": 10000, "tipo": "Deputado(a)",
         "ordemAssinatura": i, "proponente": 1}
        for i, nome in enumerate(nomes)
    ]
    responses.replace(responses.GET, f"{API}/{PL_696}/autores", json={"dados": autores})
    _registrar_csv("proposicoesAutores", [
        {"idProposicao": PL_696, "uriAutor": autor["uri"], "codTipoAutor": 10000, "tipoAutor": "Deputado(a)",
         "nomeAutor": autor["nome"], "ordemAssinatura": autor["ordemAssinatura"], "proponente": 1}
        for autor in reversed(autores)
    ] + _linhas_de_autores([PL_2]))
    _registrar_recentes()

    df = _raspar("autores", mocker, ids=[PL_2, PL_696])
    assert _pedidas("autores") == [PL_696]
    assert df.loc[df["id_proposicao"] == PL_696, "nome"].tolist() == nomes


def test_lista_de_dois_anos_pede_as_recentes_uma_vez(mocker):
    _registrar_detalhe(PL_2, ano=2021)
    _registrar_csv("proposicoesAutores", _linhas_de_autores([PL_696, SEM_TEMA]))
    _registrar_csv("proposicoesAutores", _linhas_de_autores([PL_2]), ano=2021)
    _registrar_recentes()

    _raspar("autores", mocker)
    assert _arquivos_pedidos() == ["proposicoesAutores-2020.csv", "proposicoesAutores-2021.csv"]
    assert sum(str(chamada.request.url).startswith(f"{API}?") for chamada in responses.calls) == 1
