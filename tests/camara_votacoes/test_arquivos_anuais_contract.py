"""Contratos offline da lista longa em ``raspe.camara_votos()`` e ``raspe.camara_orientacoes()``.

A lista longa sai dos arquivos anuais da Câmara, com o mesmo DataFrame de uma consulta por
votação. Os CSVs são montados dos samples reais da API, com os cabeçalhos dos arquivos reais
(lidos em 2026-12-27): assim, os dois caminhos partem dos mesmos votos.
"""

import csv
import json
from datetime import date

import pandas as pd
import pytest
import responses
from responses import matchers

from raspe.exceptions import RateLimitError
from raspe.scrapers.camara_votacoes import ScraperCamaraOrientacoes, ScraperCamaraVotos
from tests._helpers import amostra_api, registrar_404_camara

RAIZ = "https://dadosabertos.camara.leg.br"
VOTACOES = f"{RAIZ}/api/v2/votacoes"
PRIMEIRA, SEGUNDA, SIMBOLICA = "1713431-120", "1713431-127", "2196833-397"
IDS = [SIMBOLICA, PRIMEIRA, SEGUNDA]
AMOSTRAS = {PRIMEIRA: "votacao_01", SEGUNDA: "votacao_02", SIMBOLICA: "no_results"}
VOTOS = {PRIMEIRA: 44, SEGUNDA: 53, SIMBOLICA: 0}


def _dados(tabela: str, id_votacao: str) -> list[dict]:
    return json.loads(amostra_api(f"{tabela}/{AMOSTRAS[id_votacao]}.json"))["dados"]


def _registrar_csv(arquivo: str, linhas: list[dict], ano: int = 2023) -> None:
    corpo = pd.DataFrame(linhas).to_csv(sep=";", index=False, quoting=csv.QUOTE_ALL).encode("utf-8-sig")
    responses.add(responses.GET, f"{RAIZ}/arquivos/{arquivo}/csv/{arquivo}-{ano}.csv", body=corpo)


def _registrar_votacoes(contagem: dict[str, int], data: str = "2023-05-30") -> None:
    _registrar_csv("votacoes", [
        {"id": id_votacao, "data": data, "votosSim": votos, "votosNao": 0, "votosOutros": 0}
        for id_votacao, votos in contagem.items()
    ])


def _registrar_arquivo_de_votos() -> None:
    """Os votos no formato do arquivo: nomes próprios, sem e-mail e em ordem alfabética, que não é a da API."""
    linhas = [
        {
            "idVotacao": id_votacao, "dataHoraVoto": voto["dataRegistroVoto"], "voto": voto["tipoVoto"],
            **{f"deputado_{campo}": valor for campo, valor in voto["deputado_"].items() if campo != "email"},
        }
        for id_votacao in IDS for voto in _dados("camara_votos", id_votacao)
    ]
    _registrar_csv("votacoesVotos", sorted(linhas, key=lambda linha: linha["deputado_nome"]))


def _registrar_deputados() -> None:
    """A lista da 57ª legislatura, com os deputados dos samples."""
    deputados = {
        voto["deputado_"]["id"]: voto["deputado_"] for id_votacao in IDS for voto in _dados("camara_votos", id_votacao)
    }
    responses.add(
        responses.GET, f"{RAIZ}/api/v2/deputados", json={"dados": list(deputados.values())},
        headers={"X-Total-Count": str(len(deputados))},
        match=[matchers.query_param_matcher({"idLegislatura": "57", "itens": "100", "pagina": "1"})],
    )


def _pedidos(sufixo: str) -> list[str]:
    """As votações pedidas uma a uma à API, na ordem."""
    prefixo = f"{VOTACOES}/"
    urls = [str(chamada.request.url) for chamada in responses.calls]
    return [url.removeprefix(prefixo).removesuffix(sufixo) for url in urls if url.endswith(sufixo)]


@pytest.fixture(autouse=True)
def api(mocker):
    """A API com as três votações e o detalhe da do meio da lista, que dá o ano; hoje é 01/06/2024."""
    mocker.patch("time.sleep")
    for modulo in ("camara_votacoes", "camara_lista_por_arquivo"):
        mocker.patch(f"raspe.scrapers.{modulo}.date", wraps=date).today.return_value = date(2024, 6, 1)
    with responses.mock:
        for tabela, sufixo in (("camara_votos", "votos"), ("camara_orientacoes", "orientacoes")):
            for id_votacao, amostra in AMOSTRAS.items():
                responses.add(
                    responses.GET, f"{VOTACOES}/{id_votacao}/{sufixo}", body=amostra_api(f"{tabela}/{amostra}.json"),
                    content_type="application/json",
                )
        responses.add(
            responses.GET, f"{VOTACOES}/{PRIMEIRA}", body=amostra_api("camara_votacoes_detalhes/votacao_01.json"),
            content_type="application/json",
        )
        yield
        responses.reset()


def _raspar(classe, mocker, minimo: int, ids: list[str] | None = None) -> pd.DataFrame:
    mocker.patch.object(classe, "MINIMO_PARA_ARQUIVO", minimo)
    mocker.patch.object(ScraperCamaraVotos, "MINIMO_DE_NOMINAIS", minimo)
    return classe(debug=False).raspar(id_votacao=ids or IDS)


class TestVotos:
    def test_mesmo_dataframe_com_uma_votacao_conferida_na_api(self, mocker):
        _registrar_votacoes(VOTOS)
        _registrar_arquivo_de_votos()
        _registrar_deputados()

        do_arquivo = _raspar(ScraperCamaraVotos, mocker, minimo=2)
        assert _pedidos("/votos") == [SEGUNDA]

        pd.testing.assert_frame_equal(do_arquivo, _raspar(ScraperCamaraVotos, mocker, minimo=4))
        assert _pedidos("/votos") == [SEGUNDA, *IDS]
        assert len(do_arquivo) == 97

    def test_poucas_nominais_vao_a_api_sem_baixar_os_votos(self, mocker):
        """Com 3 votações e 2 nominais, só a lista de votações compensa: a simbólica não é pedida."""
        _registrar_votacoes(VOTOS)

        assert len(_raspar(ScraperCamaraVotos, mocker, minimo=3)) == 97
        assert _pedidos("/votos") == [PRIMEIRA, SEGUNDA]

    def test_arquivo_que_difere_da_api_nao_e_usado(self, mocker):
        """Sem o deputado na lista, o e-mail sairia nulo: a votação conferida acusa."""
        _registrar_votacoes(VOTOS)
        _registrar_arquivo_de_votos()
        responses.add(
            responses.GET, f"{RAIZ}/api/v2/deputados", headers={"X-Total-Count": "1"},
            json={"dados": [_dados("camara_votos", PRIMEIRA)[0]["deputado_"]]},
        )

        do_arquivo = _raspar(ScraperCamaraVotos, mocker, minimo=2)

        assert _pedidos("/votos") == [SEGUNDA, PRIMEIRA]
        pd.testing.assert_frame_equal(do_arquivo, _raspar(ScraperCamaraVotos, mocker, minimo=4))

    def test_votacao_com_votos_fora_da_contagem_vai_a_api(self, mocker):
        _registrar_votacoes({**VOTOS, PRIMEIRA: 45})
        _registrar_arquivo_de_votos()
        _registrar_deputados()

        assert len(_raspar(ScraperCamaraVotos, mocker, minimo=2)) == 97
        assert _pedidos("/votos") == [SEGUNDA, PRIMEIRA]

    def test_maior_votacao_sem_votos_no_arquivo_nao_impede_o_uso(self, mocker):
        """A votação secreta tem contagem e nenhum voto no arquivo (103 em 2009): a conferida é outra."""
        _registrar_votacoes({**VOTOS, SIMBOLICA: 500})
        _registrar_arquivo_de_votos()
        _registrar_deputados()

        assert len(_raspar(ScraperCamaraVotos, mocker, minimo=2)) == 97
        assert _pedidos("/votos") == [SEGUNDA, SIMBOLICA]

    def test_arquivo_de_votos_que_falha_nao_perde_as_simbolicas(self, mocker):
        _registrar_votacoes(VOTOS)
        registrar_404_camara(f"{RAIZ}/arquivos/votacoesVotos/csv/votacoesVotos-2023.csv")

        assert len(_raspar(ScraperCamaraVotos, mocker, minimo=2)) == 97
        assert _pedidos("/votos") == [PRIMEIRA, SEGUNDA]

    def test_rate_limit_no_arquivo_interrompe_a_coleta(self, mocker):
        responses.add(responses.GET, f"{RAIZ}/arquivos/votacoes/csv/votacoes-2023.csv", status=429)

        with pytest.raises(RateLimitError):
            _raspar(ScraperCamaraVotos, mocker, minimo=2)
        assert _pedidos("/votos") == []

    def test_id_invalido_no_meio_da_lista_nao_impede_o_uso(self, mocker):
        """O detalhe do id inexistente dá 404: o ano sai da próxima votação."""
        _registrar_votacoes(VOTOS)
        _registrar_arquivo_de_votos()
        _registrar_deputados()
        registrar_404_camara(f"{VOTACOES}/nao-existe")
        registrar_404_camara(f"{VOTACOES}/nao-existe/votos")

        with pytest.warns(UserWarning, match="nao-existe"):
            df = _raspar(ScraperCamaraVotos, mocker, minimo=2, ids=[SIMBOLICA, PRIMEIRA, "nao-existe", SEGUNDA])
        assert len(df) == 97
        assert _pedidos("/votos") == [SEGUNDA, "nao-existe"]

    def test_ano_com_poucos_ids_nao_impede_o_uso_do_seguinte(self, mocker):
        """A votação do meio é de 2022, só ela: o raspador segue e lê 2023."""
        _registrar_votacoes(VOTOS)
        _registrar_arquivo_de_votos()
        _registrar_deputados()
        detalhe = json.loads(amostra_api("camara_votacoes_detalhes/votacao_01.json"))
        detalhe["dados"].update(id="de-2022", data="2022-05-30")
        responses.add(responses.GET, f"{VOTACOES}/de-2022", json=detalhe)
        responses.add(responses.GET, f"{VOTACOES}/de-2022/votos", json={"dados": []})
        _registrar_csv("votacoes", [
            {"id": "de-2022", "data": "2022-05-30", "votosSim": 0, "votosNao": 0, "votosOutros": 0}
        ], ano=2022)

        df = _raspar(ScraperCamaraVotos, mocker, minimo=2, ids=[SIMBOLICA, PRIMEIRA, "de-2022", SEGUNDA])
        assert len(df) == 97
        assert _pedidos("/votos") == [SEGUNDA, "de-2022"]

    def test_arquivos_seguem_a_pasta_e_a_sessao_do_raspador(self, mocker, tmp_path):
        _registrar_votacoes(VOTOS)
        mocker.patch.object(ScraperCamaraVotos, "MINIMO_PARA_ARQUIVO", 2)
        raspador = ScraperCamaraVotos(debug=True)
        raspador.download_path = str(tmp_path)
        raspador.session.headers["X-Teste"] = "sim"

        raspador.raspar(id_votacao=IDS)

        assert list(tmp_path.glob("CAMARA_ARQUIVOS/*/votacoes-2023.csv"))
        assert all(chamada.request.headers.get("X-Teste") == "sim" for chamada in responses.calls)


class TestOrientacoes:
    def test_so_pede_as_votacoes_com_orientacao(self, mocker):
        _registrar_votacoes(VOTOS)
        _registrar_csv("votacoesOrientacoes", [{"idVotacao": PRIMEIRA}, {"idVotacao": SEGUNDA}])

        do_arquivo = _raspar(ScraperCamaraOrientacoes, mocker, minimo=2)
        assert _pedidos("/orientacoes") == [PRIMEIRA, SEGUNDA]

        pd.testing.assert_frame_equal(do_arquivo, _raspar(ScraperCamaraOrientacoes, mocker, minimo=4))


@pytest.mark.parametrize("classe", [ScraperCamaraVotos, ScraperCamaraOrientacoes], ids=lambda c: c.__name__)
class TestSemArquivo:
    """O que os arquivos não resolvem sai da API, uma consulta por votação, como na lista curta."""

    @pytest.mark.parametrize(
        "contagem", [{PRIMEIRA: 44}, {"outra-1": 0}], ids=["um id do ano", "nenhum id do ano"]
    )
    def test_ano_com_poucos_ids_da_lista(self, classe, contagem, mocker):
        _registrar_votacoes(contagem)
        _raspar(classe, mocker, minimo=2)
        assert _pedidos("/votos" if classe is ScraperCamaraVotos else "/orientacoes") == IDS

    def test_votacoes_dos_ultimos_dias(self, classe, mocker):
        """O arquivo é refeito uma vez por dia: a votação de anteontem ainda pode faltar nele."""
        _registrar_votacoes(VOTOS, data="2024-05-30")
        _raspar(classe, mocker, minimo=2)
        assert _pedidos("/votos" if classe is ScraperCamaraVotos else "/orientacoes") == IDS

    @pytest.mark.parametrize("resposta", [{"status": 404}, {"body": '"id";"outra"\n"1";"2"\n'}], ids=["404", "colunas"])
    def test_arquivo_ausente_ou_com_outras_colunas(self, classe, resposta, mocker):
        responses.add(responses.GET, f"{RAIZ}/arquivos/votacoes/csv/votacoes-2023.csv", **resposta)
        df = _raspar(classe, mocker, minimo=2)
        assert _pedidos("/votos" if classe is ScraperCamaraVotos else "/orientacoes") == IDS
        assert not df.empty

    def test_lista_curta_nao_procura_arquivo(self, classe, mocker):
        _raspar(classe, mocker, minimo=4)
        assert len(responses.calls) == 3
