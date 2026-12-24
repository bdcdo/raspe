"""Contratos offline dos arquivos de dados abertos da Câmara (``raspe.camara_arquivos()``).

Samples reais de ``tests/fixtures/capture/camara_arquivos.py``: o cabeçalho e os primeiros
registros de cada arquivo. A tabela não tem schema de saída; as colunas são conferidas aqui,
por igualdade, contra o cabeçalho do sample.
"""

from http import HTTPStatus

import pandas as pd
import pytest
import requests
import responses
from responses.matchers import query_param_matcher

from raspe.exceptions import ScraperError, ValidationError
from raspe.scrapers.camara_arquivos import ScraperCamaraArquivos
from tests._helpers import load_sample_bytes

ARQUIVOS = "https://dadosabertos.camara.leg.br/arquivos"
PASTA = "camara_arquivos"

COLUNAS_VOTOS = [
    "ano_arquivo", "id_votacao", "uri_votacao", "data_hora_voto", "voto", "deputado_id", "deputado_uri",
    "deputado_nome", "deputado_sigla_partido", "deputado_uri_partido", "deputado_sigla_uf",
    "deputado_id_legislatura", "deputado_url_foto",
]


def registrar(url: str, amostra: str, status: int = HTTPStatus.OK) -> None:
    """Registra o arquivo, com a query vazia: o endereço já diz tudo."""
    responses.add(
        responses.GET, url, body=load_sample_bytes(PASTA, f"raspar/{amostra}"), status=status,
        match=[query_param_matcher({})],
    )


def raspar(**kwargs) -> pd.DataFrame:
    return ScraperCamaraArquivos(debug=False).raspar(**kwargs)


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_arquivo_anual():
    registrar(f"{ARQUIVOS}/votacoesVotos/csv/votacoesVotos-2024.csv", "votacoesVotos-2024.csv")

    df = raspar(arquivo="votacoesVotos", ano=2024)

    assert list(df.columns) == COLUNAS_VOTOS
    assert len(df) == 5 and (df["ano_arquivo"] == 2024).all()
    # Texto, como no arquivo: o id da votação tem hífen, e o do deputado não vira número.
    assert df.loc[0, ["id_votacao", "deputado_id", "voto"]].tolist() == ["1197773-140", "204379", "Não"]


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_arquivo_unico():
    registrar(f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv", "legislaturas.csv")

    df = raspar(arquivo="legislaturas")

    assert list(df.columns) == ["id_legislatura", "uri", "data_inicio", "data_fim", "ano_eleicao"]
    assert len(df) == 58 and df["id_legislatura"].iloc[0] == "58"


@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_so_com_cabecalho():
    registrar(f"{ARQUIVOS}/votacoes/csv/votacoes-2024.csv", "no_results.csv")

    df = raspar(arquivo="votacoes", ano=2024)

    assert df.empty
    assert list(df.columns[:4]) == ["ano_arquivo", "id", "uri", "data"]
    assert "ultima_apresentacao_proposicao_id_proposicao" in df.columns


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_sem_arquivo_levanta_em_vez_de_devolver_vazio():
    registrar(f"{ARQUIVOS}/votacoesVotos/csv/votacoesVotos-2000.csv", "404.html", status=HTTPStatus.NOT_FOUND)

    with pytest.raises(ScraperError, match=r"não publica .*votacoesVotos-2000\.csv \(HTTP 404\)"):
        raspar(arquivo="votacoesVotos", ano=2000)


@responses.activate(assert_all_requests_are_fired=True)
def test_arquivo_por_legislatura():
    registrar(f"{ARQUIVOS}/orgaosDeputados/csv/orgaosDeputados-L57.csv", "orgaosDeputados-L57.csv")

    df = raspar(arquivo="orgaosDeputados", legislatura=57)

    assert df.columns[:3].tolist() == ["legislatura_arquivo", "uri_orgao", "sigla_orgao"]
    assert len(df) == 5 and (df["legislatura_arquivo"] == 57).all()


@responses.activate(assert_all_requests_are_fired=True)
def test_cota_parlamentar_vem_do_zip_de_outro_endereco():
    registrar("https://www.camara.leg.br/cotas/Ano-2024.csv.zip", "Ano-2024.csv.zip")

    df = raspar(arquivo="cotas", ano=2024)

    assert df.columns[:3].tolist() == ["ano_arquivo", "tx_nome_parlamentar", "cpf"]
    assert len(df) == 6
    # "NA" é a UF das lideranças, e não nulo; a célula vazia é que vira nulo.
    assert df.loc[0, "sg_uf"] == "NA" and pd.isna(df.loc[0, "cpf"])
    assert df["txt_cnpjcpf"].iloc[-1] == "000.000.000-00"


@responses.activate(assert_all_requests_are_fired=True)
def test_conexao_que_cai_no_meio_do_arquivo_recomeca(mocker):
    mocker.patch("time.sleep")
    url = f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv"
    registrar(url, "legislaturas.csv")
    registrar(url, "legislaturas.csv")
    original = requests.Response.iter_content
    quebras = iter([True])

    def iter_content(self, *args, **kwargs):
        if next(quebras, False):
            raise requests.exceptions.ChunkedEncodingError("Connection broken: IncompleteRead")
        return original(self, *args, **kwargs)

    mocker.patch.object(requests.Response, "iter_content", iter_content)

    assert len(raspar(arquivo="legislaturas")) == 58
    assert len(responses.calls) == 2


@responses.activate(assert_all_requests_are_fired=True)
def test_pagina_html_com_200_nao_vira_dataframe():
    registrar(f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv", "404.html")

    with pytest.raises(ScraperError, match="não pôde ser lido como CSV .*HTML"):
        raspar(arquivo="legislaturas")


@responses.activate
@pytest.mark.parametrize(
    ("kwargs", "mensagem"),
    [
        ({"arquivo": "votacoesVotos"}, "'votacoesVotos' é separado por ano: informe ano"),
        ({"arquivo": "deputados", "ano": 2024}, "'deputados' não é separado por ano"),
        ({"arquivo": "votacoes", "ano": 2024, "legislatura": 57}, "'votacoes' é separado por ano, não por legislatura"),
        ({"arquivo": "orgaosDeputados"}, "separado por legislatura: informe legislatura"),
        ({"arquivo": "despesas", "ano": 2024}, "arquivo 'despesas' não existe; escolha um de: cotas, deputados"),
        ({"arquivo": "votacoes", "ano": 24}, "quatro dígitos"),
    ],
)
def test_parametros_errados_sao_recusados_antes_da_coleta(kwargs, mensagem):
    with pytest.raises(ValidationError, match=mensagem):
        raspar(**kwargs)
    assert not responses.calls
