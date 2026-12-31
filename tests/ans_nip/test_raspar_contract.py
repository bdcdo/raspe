"""Contratos offline das demandas NIP da ANS (``ans.nip()``).

Samples de ``tests/fixtures/capture/ans_nip.py``: a listagem da pasta e as primeiras linhas dos
arquivos de 2011 e 2012, com os dados do beneficiário trocados por valores fixos.
"""

from http import HTTPStatus

import pytest
import requests
import responses

from raspe.exceptions import APIError, ScraperError, ValidationError
from raspe.schemas import OutputANSNip
from raspe.scrapers.ans_nip import ScraperANSNip
from tests._helpers import load_sample_bytes

PASTA = "https://dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/"
DOIS_ANOS = {"data_inicio": "2011-01-01", "data_fim": "2012-12-31"}


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


@pytest.fixture
def raspador(tmp_path):
    return ScraperANSNip(debug=False, pasta_cache=tmp_path)


def _amostra(nome: str) -> bytes:
    return load_sample_bytes("ans_nip", f"raspar/{nome}")


def _url(ano: int) -> str:
    return f"{PASTA}pda-013-demandas_dos_consumidores_nip-{ano}.csv"


def registrar(*anos: int, listagem: bytes | None = None, amostra: str | bytes | None = None) -> None:
    """Registra a listagem da pasta e, uma vez, o arquivo de cada ano; ``amostra`` é o sample ou o corpo."""
    responses.add(responses.GET, PASTA, body=listagem or _amostra("pasta.html"), content_type="text/html")
    for ano in anos:
        corpo = amostra if isinstance(amostra, bytes) else _amostra(amostra or f"{ano}.csv")
        responses.add(responses.GET, _url(ano), body=corpo, content_type="text/csv")


def _pedidos() -> list[str]:
    return [str(chamada.request.url) for chamada in responses.calls]


@responses.activate(assert_all_requests_are_fired=True)
def test_typical_junta_os_anos_do_periodo(raspador):
    registrar(2011, 2012)

    df = raspador.raspar(**DOIS_ANOS)

    assert _pedidos() == [PASTA, _url(2011), _url(2012)]
    assert list(df.columns) == OutputANSNip.colunas()
    assert df["ano_referencia"].value_counts().to_dict() == {2011: 9, 2012: 8}
    bradesco = df[(df["ano_referencia"] == 2012) & (df["registro_operadora"] == "005711")].iloc[0]
    assert (bradesco["nr_demanda"], bradesco["mes_referencia"], bradesco["idade_beneficiario"]) == (1000015, 11, 40)
    assert bradesco["razao_social_operadora"] == "BRADESCO SAÚDE S.A."
    # Célula vazia vira nulo.
    assert df["natureza_nip"].isna().any() and not (df == "").any().any()


@responses.activate(assert_all_requests_are_fired=True)
def test_tira_o_espaco_que_divide_a_categoria(raspador):
    registrar(2012)

    df = raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31")

    assert b'(rede conveniada) "' in _amostra("2012.csv")
    assert set(df["municipio_local_atendimento"].dropna()) == {"SAO PAULO"}
    assert not df["assunto"].str.endswith(" ").any()


@responses.activate(assert_all_requests_are_fired=True)
def test_single_page_corta_pelos_dias_do_periodo(raspador):
    registrar(2012)

    df = raspador.raspar(data_inicio="17/07/2012", data_fim="2012-09-13")

    assert sorted(df["dt_abertura_demanda"]) == ["2012-07-17", "2012-08-02", "2012-09-13"]


@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_so_com_cabecalho(raspador):
    registrar(2012, amostra="no_results.csv")

    df = raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31")

    assert df.empty and list(df.columns) == OutputANSNip.colunas()


@pytest.mark.parametrize(("filtros", "demandas"), [
    ({"operadora": "005711"}, [1000015]),
    ({"operadora": "5711"}, [1000015]),
    ({"operadora": "bradesco saude"}, [1000015]),
    ({"operadora": "571"}, []),
    ({"assunto": "REEMBOLSO"}, [1000015]),
    ({"assunto": "rede de  atendimento", "operadora": "samp"}, [1000016]),
])
@responses.activate(assert_all_requests_are_fired=True)
def test_filtros_de_operadora_e_assunto(raspador, filtros, demandas):
    registrar(2012)

    df = raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31", **filtros)

    assert df["nr_demanda"].tolist() == demandas


@responses.activate(assert_all_requests_are_fired=True)
def test_blocos_pequenos_dao_o_mesmo_resultado(raspador):
    registrar(2011, 2012)
    inteiro = raspador.raspar(**DOIS_ANOS)
    raspador.LINHAS_POR_BLOCO = 2

    assert raspador.raspar(**DOIS_ANOS).equals(inteiro)


@responses.activate(assert_all_requests_are_fired=True)
def test_segunda_busca_so_pede_a_listagem(raspador, tmp_path):
    registrar(2011, 2012)
    primeira = raspador.raspar(**DOIS_ANOS)

    segunda = ScraperANSNip(debug=False, pasta_cache=tmp_path).raspar(**DOIS_ANOS)

    assert _pedidos() == [PASTA, _url(2011), _url(2012), PASTA]
    assert segunda.equals(primeira)


@responses.activate(assert_all_requests_are_fired=True)
def test_so_baixa_de_novo_o_ano_que_mudou(raspador):
    registrar(2011, 2012)
    raspador.raspar(**DOIS_ANOS)
    linha_2012 = b'nip-2012.csv">pda-013-demandas_dos..&gt;</a></td><td align="right">2026-12-07'
    assert linha_2012 in _amostra("pasta.html")
    responses.reset()
    registrar(
        2012, amostra="no_results.csv",
        listagem=_amostra("pasta.html").replace(linha_2012, linha_2012.replace(b"2026-12-07", b"2027-01-05")),
    )

    df = raspador.raspar(**DOIS_ANOS)

    assert set(df["ano_referencia"]) == {2011}


@responses.activate(assert_all_requests_are_fired=True)
def test_download_que_falha_nao_estraga_o_cache(raspador, tmp_path):
    registrar()
    responses.add(responses.GET, _url(2012), body=requests.ConnectionError("caiu"))

    with pytest.raises(requests.ConnectionError):
        raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31")

    assert not list((tmp_path / "ans_nip").iterdir())


@responses.activate(assert_all_requests_are_fired=True)
def test_ano_sem_arquivo_avisa_quando_ha_outros(raspador):
    registrar(2011)

    with pytest.warns(UserWarning, match="não publica arquivo de 2009, 2010;"):
        df = raspador.raspar(data_inicio="2009-06-01", data_fim="2011-12-31")

    assert len(df) == 9


@responses.activate(assert_all_requests_are_fired=True)
def test_periodo_sem_nenhum_arquivo_levanta(raspador):
    registrar()

    with pytest.raises(ScraperError, match="só publica arquivos de 2011 a 2026"):
        raspador.raspar(data_inicio="2008-01-01", data_fim="2009-12-31")


@responses.activate(assert_all_requests_are_fired=True)
def test_pasta_sem_arquivos_levanta(raspador):
    registrar(listagem=b"<html><body>Em manuten\xc3\xa7\xc3\xa3o</body></html>")

    with pytest.raises(ScraperError, match="não listou nenhum arquivo anual"):
        raspador.raspar(**DOIS_ANOS)


@responses.activate(assert_all_requests_are_fired=True)
def test_cabecalho_novo_levanta(raspador):
    corpo = _amostra("2012.csv").replace(b"NATUREZA_NIP", b"NATUREZA")
    registrar(2012, amostra=corpo)

    with pytest.raises(ScraperError, match="não pôde ser lido como CSV .*o cabeçalho mudou"):
        raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31")


@responses.activate(assert_all_requests_are_fired=True)
def test_arquivo_ilegivel_nao_fica_no_cache(raspador):
    """A página de bloqueio servida como texto não pode valer como o arquivo do ano nas buscas seguintes."""
    registrar()
    responses.add(responses.GET, _url(2012), body=b"Acesso negado", content_type="text/plain")
    responses.add(responses.GET, _url(2012), body=_amostra("2012.csv"), content_type="text/csv")
    ano = {"data_inicio": "2012-01-01", "data_fim": "2012-12-31"}

    with pytest.raises(ScraperError, match="não pôde ser lido como CSV"):
        raspador.raspar(**ano)

    assert len(raspador.raspar(**ano)) == 8


@pytest.mark.parametrize("idade", [b"ND", b"40.5"])
@responses.activate(assert_all_requests_are_fired=True)
def test_valor_que_nao_e_inteiro_levanta_com_o_nome_do_arquivo(raspador, idade):
    corpo = _amostra("2012.csv").replace(b';"40";', b';"' + idade + b'";', 1)
    registrar(2012, amostra=corpo)

    with pytest.raises(ScraperError, match="nip-2012.csv não pôde ser lido como CSV"):
        raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31")


@pytest.mark.parametrize("data", ["17/07/2012", "2012-07-17 10:00:00", ""])
@responses.activate(assert_all_requests_are_fired=True)
def test_data_noutro_formato_levanta_em_vez_de_sumir(raspador, data):
    assert b'"2012-07-17"' in _amostra("2012.csv")
    corpo = _amostra("2012.csv").replace(b'"2012-07-17"', f'"{data}"'.encode())
    registrar(2012, amostra=corpo)

    with pytest.raises(ScraperError, match="dt_abertura_demanda fora do formato"):
        raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31")


@responses.activate(assert_all_requests_are_fired=True)
def test_registro_da_operadora_com_espaco_no_arquivo(raspador):
    corpo = _amostra("2012.csv").replace(b'"005711"', b'"005711 "')
    registrar(2012, amostra=corpo)

    df = raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31", operadora="5711")

    assert df["nr_demanda"].tolist() == [1000015]


@responses.activate(assert_all_requests_are_fired=True)
def test_operadora_com_espaco_repetido_no_arquivo(raspador):
    corpo = _amostra("2012.csv").replace("BRADESCO SAÚDE".encode(), "BRADESCO  SAÚDE".encode())
    registrar(2012, amostra=corpo)

    df = raspador.raspar(data_inicio="2012-01-01", data_fim="2012-12-31", operadora="bradesco saúde")

    assert df["nr_demanda"].tolist() == [1000015]


@responses.activate(assert_all_requests_are_fired=True)
def test_listagem_sem_data_levanta(raspador):
    """Sem a data, não há como saber se o arquivo mudou."""
    registrar(listagem=_amostra("pasta.html").replace(b"2026-12-07 08:2", b""))

    with pytest.raises(ScraperError, match="não listou nenhum arquivo anual"):
        raspador.raspar(**DOIS_ANOS)


@responses.activate(assert_all_requests_are_fired=True)
def test_erro_http_na_listagem(raspador):
    responses.add(responses.GET, PASTA, status=HTTPStatus.FORBIDDEN)

    with pytest.raises(APIError, match="HTTP 403"):
        raspador.raspar(**DOIS_ANOS)


@pytest.mark.parametrize(("parametros", "motivo"), [
    ({}, "informe 'data_inicio'"),
    ({"data_inicio": ""}, "informe 'data_inicio'"),
    ({"data_inicio": "9999-01-01"}, "está no futuro"),
    ({"data_inicio": "2012-02-01", "data_fim": "2012-01-01"}, "não pode ser posterior"),
])
def test_periodo_invalido_nao_chega_ao_portal(raspador, parametros, motivo):
    with pytest.raises(ValidationError, match=motivo):
        raspador.raspar(**parametros)


def test_cache_padrao_fica_na_pasta_do_usuario(mocker, tmp_path):
    mocker.patch("pathlib.Path.home", return_value=tmp_path)

    assert ScraperANSNip().pasta_cache == tmp_path / ".cache" / "raspe"
