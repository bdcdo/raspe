"""Base declarativa das tabelas das APIs (:mod:`raspe.api_scraper`), fora dos contratos por tabela."""

import json

import pytest
import responses

from raspe.api_scraper import API_CAMARA, APIScraper, Rota, achatar, nome_de_coluna
from raspe.exceptions import ScraperError
from raspe.scrapers.camara_votacoes import ScraperCamaraOrientacoes, ScraperCamaraVotos
from tests._helpers import load_sample

URL_VOTOS = "https://dadosabertos.camara.leg.br/api/v2/votacoes/1713431-120/votos"


@pytest.mark.parametrize(
    ("chave", "coluna"),
    [
        ("dataHoraRegistro", "data_hora_registro"),
        ("siglaUF", "sigla_uf"),
        ("deputado_", "deputado"),
        ("CodigoParlamentar", "codigo_parlamentar"),
        ("id", "id"),
        ("urlWebSite", "url_web_site"),
    ],
)
def test_nome_de_coluna(chave, coluna):
    assert nome_de_coluna(chave) == coluna


def test_achatar_poe_prefixo_no_objeto_aninhado_e_deixa_a_lista():
    item = {"tipoVoto": "Sim", "deputado_": {"id": 1, "siglaUf": "SP"}, "temas": [{"cod": 1}], "nulo": None}
    assert achatar(item) == {
        "tipo_voto": "Sim", "deputado_id": 1, "deputado_sigla_uf": "SP", "temas": [{"cod": 1}], "nulo": None
    }


def _votos_sem(campo: str, quantos: int) -> bytes:
    """Votos de 1713431-120 com ``campo`` tirado do deputado dos ``quantos`` primeiros itens."""
    corpo = json.loads(load_sample("camara_votacoes", "camara_votos/votacao_01.json"))
    for item in corpo["dados"][:quantos]:
        del item["deputado_"][campo]
    return json.dumps(corpo).encode()


@responses.activate
def test_campo_obrigatorio_ausente_em_parte_dos_itens_avisa():
    """Campo que o schema declara sem nulo e some da resposta não vira coluna vazia: o item sai, com aviso."""
    responses.add(responses.GET, URL_VOTOS, body=_votos_sem("nome", 2))

    with pytest.warns(UserWarning, match=r"2 de 44 itens não puderam ser lidos .*deputado_nome"):
        df = ScraperCamaraVotos(debug=False).raspar(id_votacao="1713431-120")

    assert len(df) == 42


@responses.activate
def test_campo_obrigatorio_ausente_em_todos_os_itens_levanta():
    responses.add(responses.GET, URL_VOTOS, body=_votos_sem("nome", 44))

    with pytest.raises(ScraperError, match="nenhuma das 1 páginas baixadas rendeu resultados"):
        ScraperCamaraVotos(debug=False).raspar(id_votacao="1713431-120")


@responses.activate
def test_campo_que_aceita_nulo_pode_faltar():
    responses.add(responses.GET, URL_VOTOS, body=_votos_sem("email", 44))

    df = ScraperCamaraVotos(debug=False).raspar(id_votacao="1713431-120")

    assert len(df) == 44
    assert df["deputado_email"].isna().all()


def test_colunas_do_parser_sao_as_do_schema_sem_as_de_id():
    assert ScraperCamaraOrientacoes.colunas == [
        "orientacao_voto", "cod_tipo_lideranca", "sigla_partido_bloco", "cod_partido_bloco", "uri_partido_bloco"
    ]
    assert ScraperCamaraOrientacoes.parametros_lidos() == {"id_votacao"}


def test_rota_com_coluna_data_que_divide_o_periodo_exige_coluna_id():
    """Sem ``coluna_id``, a votação do dia seguinte, que entra em duas janelas, sairia repetida."""
    with pytest.raises(TypeError, match="exige 'coluna_id'"):
        type("SemColunaId", (APIScraper,), {
            "nome": "X", "api_raiz": API_CAMARA,
            "rotas": {None: Rota("/x", filtros={"data_fim": "dataFim"}, meses_por_consulta=3, coluna_data="data")},
        })
