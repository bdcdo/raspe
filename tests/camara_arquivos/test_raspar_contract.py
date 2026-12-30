"""Contratos offline dos arquivos de dados abertos da Câmara (``camara.arquivos()``).

Samples reais de ``tests/fixtures/capture/camara_arquivos.py``: o cabeçalho e os primeiros
registros de cada arquivo. A tabela não tem schema de saída; as colunas são conferidas aqui,
por igualdade, contra o cabeçalho do sample.
"""

import io
import zipfile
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
COLUNAS_VOTACOES = [
    "ano_arquivo", "id", "uri", "data", "data_hora_registro", "id_orgao", "uri_orgao", "sigla_orgao", "id_evento",
    "uri_evento", "aprovacao", "votos_sim", "votos_nao", "votos_outros", "descricao",
    "ultima_abertura_votacao_data_hora_registro", "ultima_abertura_votacao_descricao",
    "ultima_apresentacao_proposicao_data_hora_registro", "ultima_apresentacao_proposicao_descricao",
    "ultima_apresentacao_proposicao_id_proposicao", "ultima_apresentacao_proposicao_uri_proposicao",
]
COLUNAS_ORGAOS_DEPUTADOS = [
    "legislatura_arquivo", "uri_orgao", "sigla_orgao", "nome_orgao", "nome_publicacao_orgao", "uri_deputado",
    "nome_deputado", "sigla_partido", "sigla_uf", "cargo", "data_inicio", "data_fim",
]
COLUNAS_COTAS = [
    "ano_arquivo", "tx_nome_parlamentar", "cpf", "ide_cadastro", "nu_carteira_parlamentar", "nu_legislatura",
    "sg_uf", "sg_partido", "cod_legislatura", "num_sub_cota", "txt_descricao", "num_especificacao_sub_cota",
    "txt_descricao_especificacao", "txt_fornecedor", "txt_cnpjcpf", "txt_numero", "ind_tipo_documento",
    "dat_emissao", "vlr_documento", "vlr_glosa", "vlr_liquido", "num_mes", "num_ano", "num_parcela",
    "txt_passageiro", "txt_trecho", "num_lote", "num_ressarcimento", "dat_pagamento_restituicao",
    "vlr_restituicao", "nu_deputado_id", "ide_documento", "url_documento",
]


def registrar(url: str, amostra: str, status: int = HTTPStatus.OK, **kwargs) -> None:
    """Registra o arquivo, com a query vazia: o endereço já diz tudo."""
    responses.add(
        responses.GET, url, body=load_sample_bytes(PASTA, f"raspar/{amostra}"), status=status,
        match=[query_param_matcher({})], **kwargs,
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
    assert list(df.columns) == COLUNAS_VOTACOES


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_sem_arquivo_levanta_em_vez_de_devolver_vazio():
    registrar(f"{ARQUIVOS}/votacoesVotos/csv/votacoesVotos-2000.csv", "404.html", status=HTTPStatus.NOT_FOUND)

    with pytest.raises(ScraperError, match=r"não publica .*votacoesVotos-2000\.csv \(HTTP 404\)\. Os arquivos anuais"):
        raspar(arquivo="votacoesVotos", ano=2000)


@responses.activate(assert_all_requests_are_fired=True)
def test_legislatura_sem_arquivo_fala_da_legislatura():
    registrar(f"{ARQUIVOS}/orgaosDeputados/csv/orgaosDeputados-L99.csv", "404.html", status=HTTPStatus.NOT_FOUND)

    with pytest.raises(ScraperError, match=r"\(HTTP 404\)\. Confira a legislatura"):
        raspar(arquivo="orgaosDeputados", legislatura=99)


@responses.activate(assert_all_requests_are_fired=True)
def test_arquivo_por_legislatura():
    registrar(f"{ARQUIVOS}/orgaosDeputados/csv/orgaosDeputados-L57.csv", "orgaosDeputados-L57.csv")

    df = raspar(arquivo="orgaosDeputados", legislatura=57)

    assert list(df.columns) == COLUNAS_ORGAOS_DEPUTADOS
    assert len(df) == 5 and (df["legislatura_arquivo"] == 57).all()


@responses.activate(assert_all_requests_are_fired=True)
def test_cota_parlamentar_vem_do_zip_de_outro_endereco():
    registrar("https://www.camara.leg.br/cotas/Ano-2024.csv.zip", "Ano-2024.csv.zip")

    df = raspar(arquivo="cotas", ano=2024)

    assert list(df.columns) == COLUNAS_COTAS
    assert len(df) == 6
    # "NA" é a UF das lideranças, e não nulo; a célula vazia é que vira nulo.
    assert df.loc[0, "sg_uf"] == "NA" and pd.isna(df.loc[0, "cpf"])
    assert df["txt_cnpjcpf"].iloc[-1] == "000.000.000-00"


def _zip_estragado(compressao: int) -> bytes:
    """Um ZIP de índice íntegro, com o começo do conteúdo do CSV estragado."""
    nome = "Ano-2024.csv"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compressao) as z:
        z.writestr(nome, "sgUF;numMes\nSP;1\n" * 100)
    corpo = bytearray(buffer.getvalue())
    inicio = 30 + len(nome)  # O cabeçalho local tem 30 bytes, mais o nome.
    corpo[inicio:inicio + 10] = b"\xff" * 10
    return bytes(corpo)


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize(
    "corpo",
    [_zip_estragado(zipfile.ZIP_DEFLATED), _zip_estragado(zipfile.ZIP_STORED), b"isto nao e um zip"],
    ids=["conteudo comprimido", "soma de conferencia", "nao e zip"],
)
def test_zip_estragado_levanta_scraper_error_e_apaga_a_pasta(tmp_path, corpo):
    responses.add(responses.GET, "https://www.camara.leg.br/cotas/Ano-2024.csv.zip", body=corpo)
    raspador = ScraperCamaraArquivos(debug=False)
    raspador.download_path = str(tmp_path)

    with pytest.raises(ScraperError, match="não é zip ou está estragado"):
        raspador.raspar(arquivo="cotas", ano=2024)

    assert not list(tmp_path.glob("*/*"))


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
def test_corpo_menor_que_o_content_length_recomeca(mocker):
    mocker.patch("time.sleep")
    url = f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv"
    completo = load_sample_bytes(PASTA, "raspar/legislaturas.csv")
    responses.add(
        responses.GET, url, body=completo[:1000], headers={"Content-Length": str(len(completo))},
        auto_calculate_content_length=False, match=[query_param_matcher({})],
    )
    registrar(url, "legislaturas.csv")

    assert len(raspar(arquivo="legislaturas")) == 58
    assert len(responses.calls) == 2


class ServidorQueCorta:
    """Serve ``legislaturas.csv`` com ``Range`` e ``If-Range``, como a Câmara, e corta cada resposta em ``corte`` bytes.

    ``versoes`` são o ETag e o corpo de cada pedido; a última vale para os seguintes.
    """

    def __init__(self, corte: int, *versoes: tuple[str | None, bytes]):
        self.corte, self.versoes = corte, list(versoes)
        self.ranges: list[str | None] = []
        responses.add_callback(responses.GET, f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv", self.responder)

    def responder(self, pedido):
        etag, corpo = self.versoes.pop(0) if len(self.versoes) > 1 else self.versoes[0]
        faixa = pedido.headers.get("Range")
        self.ranges.append(faixa)
        inicio, status, cabecalhos = 0, HTTPStatus.OK, {"ETag": etag} if etag else {}
        if faixa and pedido.headers["If-Range"] == etag:
            inicio, status = int(faixa.removeprefix("bytes=").removesuffix("-")), HTTPStatus.PARTIAL_CONTENT
            cabecalhos["Content-Range"] = f"bytes {inicio}-{len(corpo) - 1}/{len(corpo)}"
        cabecalhos["Content-Length"] = str(len(corpo) - inicio)
        return status, cabecalhos, corpo[inicio:inicio + self.corte]


LEGISLATURAS = load_sample_bytes(PASTA, "raspar/legislaturas.csv")


@pytest.fixture
def corta(mocker):
    """Sem esperas, e com blocos que cabem no sample: o bloco incompleto na queda se perde."""
    mocker.patch("time.sleep")
    mocker.patch.object(ScraperCamaraArquivos, "BLOCO", 1)


@responses.activate
def test_download_cortado_continua_ate_o_fim(mocker, corta):
    """Mais cortes que ``max_retries``: cada pedido traz uma parte, e nenhum byte vem duas vezes."""
    mocker.patch.object(ScraperCamaraArquivos, "MINIMO_POR_RODADA", 1000)
    corte = len(LEGISLATURAS) // 7
    servidor = ServidorQueCorta(corte, ('"v1"', LEGISLATURAS))

    df = raspar(arquivo="legislaturas")

    assert servidor.ranges == [None, *(f"bytes={corte * i}-" for i in range(1, 8))]
    responses.reset()
    registrar(f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv", "legislaturas.csv")
    pd.testing.assert_frame_equal(df, raspar(arquivo="legislaturas"))


@responses.activate
def test_arquivo_que_muda_durante_o_download_vem_inteiro(corta):
    servidor = ServidorQueCorta(5000, ('"v1"', b"x" * 9000), ('"v2"', LEGISLATURAS[:4000]))

    assert raspar(arquivo="legislaturas")["id_legislatura"].iloc[0] == "58"
    assert servidor.ranges == [None, "bytes=5000-"]


@responses.activate
@pytest.mark.parametrize("etag", [None, 'W/"v1"'])
def test_sem_etag_forte_o_download_recomeca_e_desiste(mocker, corta, etag):
    mocker.patch.object(ScraperCamaraArquivos, "MINIMO_POR_RODADA", 1)
    servidor = ServidorQueCorta(1000, (etag, LEGISLATURAS))

    with pytest.raises(requests.exceptions.ChunkedEncodingError):
        raspar(arquivo="legislaturas")
    assert servidor.ranges == [None] * 3


@responses.activate
def test_download_que_quase_nao_avanca_desiste(corta):
    servidor = ServidorQueCorta(10, ('"v1"', LEGISLATURAS))

    with pytest.raises(requests.exceptions.ChunkedEncodingError):
        raspar(arquivo="legislaturas")
    assert servidor.ranges == [None, "bytes=10-", "bytes=20-"]


@responses.activate
@pytest.mark.parametrize(
    ("status", "faixa"), [(416, "bytes */1"), (206, "bytes 0-9/10")], ids=["416", "outro trecho"]
)
def test_trecho_que_nao_continua_o_gravado_recomeca_do_zero(corta, status, faixa):
    url = f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv"
    responses.add(
        responses.GET, url, body=LEGISLATURAS[:1000], auto_calculate_content_length=False,
        headers={"Content-Length": str(len(LEGISLATURAS)), "ETag": '"v1"'},
    )
    responses.add(responses.GET, url, body=b"0123456789", status=status, headers={"Content-Range": faixa})
    registrar(url, "legislaturas.csv")

    assert len(raspar(arquivo="legislaturas")) == 58
    assert [chamada.request.headers.get("Range") for chamada in responses.calls] == [None, "bytes=1000-", None]


@responses.activate(assert_all_requests_are_fired=True)
def test_pagina_html_anunciada_como_html_levanta_antes_de_gravar():
    registrar(f"{ARQUIVOS}/legislaturas/csv/legislaturas.csv", "404.html", content_type="text/html")

    with pytest.raises(ScraperError, match="página HTML em vez de"):
        raspar(arquivo="legislaturas")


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


@pytest.mark.parametrize(
    ("conteudo", "erro"),
    [
        ('"localCamara.nome";"localCamara_nome"\n"a";"b"\n', r"mesmo nome em snake_case: \['local_camara_nome'\]"),
        ("\n  <html><body>Manutenção</body></html>\n", "devolveu HTML"),
    ],
)
def test_parse_page_recusa_csv_que_nao_vira_tabela(tmp_path, conteudo, erro):
    caminho = tmp_path / "a.csv"
    caminho.write_text(conteudo, encoding="utf-8")

    with pytest.raises(ValueError, match=erro):
        ScraperCamaraArquivos(debug=False)._parse_page(str(caminho))
