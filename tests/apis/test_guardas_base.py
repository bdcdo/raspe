"""Guardas contra a volta das repetições que a base declarativa já resolve.

As tabelas da Câmara herdam a raiz de ``CamaraAPIScraper``, a ordenação estável vem de
``ORDEM_POR_ID``, o filtro de período de ``FILTROS_DE_DATA`` e a raiz da API de
``raspe.utils.API_CAMARA``. Nos testes, o 404 da Câmara sai de ``registrar_404_api``, o do Senado
de ``registrar_erro_senado`` (``registrar_404_senado_adm`` na API administrativa) e a ordenação,
de ``ORDEM_POR_ID``. Os testes abaixo reprovam a cópia local de qualquer um deles.
"""

import re
from pathlib import Path

import pytest

from raspe.api_scraper import API_CAMARA, FILTROS_DE_DATA, ORDEM_POR_ID, APIScraper, CamaraAPIScraper
from raspe.schemas.documentacao import descobrir_raspadores

_RAIZ = Path(__file__).resolve().parents[2]
_SRC = _RAIZ / "src" / "raspe"


def _ocorrencias(arquivos: str, padrao: str, fora: frozenset[Path] = frozenset()) -> list[str]:
    """``arquivo:linha`` de cada linha dos arquivos do glob ``arquivos`` (fora de ``fora``) que casa com ``padrao``."""
    regex = re.compile(padrao)
    return [
        f"{arquivo.relative_to(_RAIZ)}:{numero}"
        for arquivo in sorted(_RAIZ.glob(arquivos))
        if arquivo not in fora
        for numero, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1)
        if regex.search(linha)
    ]


def test_constantes_da_base():
    # Os contratos montam a query esperada com as constantes; aqui elas ficam por extenso.
    assert ORDEM_POR_ID == {"ordenarPor": "id", "ordem": "ASC"}
    assert FILTROS_DE_DATA == {"data_inicio": "dataInicio", "data_fim": "dataFim"}
    assert API_CAMARA == "https://dadosabertos.camara.leg.br/api/v2"


@pytest.mark.parametrize(
    ("padrao", "onde_fica"),
    [
        (r"""['"]ordenarPor['"]: ['"]id['"]""", "ORDEM_POR_ID"),
        (r"""['"]data_inicio['"]: ['"]dataInicio['"]""", "FILTROS_DE_DATA"),
        # Valor que é o endereço (a prosa das docstrings e descrições pode citá-lo).
        ("['\"]" + re.escape(API_CAMARA), "raspe.utils.API_CAMARA"),
    ],
)
def test_codigo_nao_repete_o_que_a_base_declara(padrao, onde_fica):
    fora = frozenset({_SRC / "api_scraper.py", _SRC / "utils.py"})
    assert _ocorrencias("src/raspe/**/*.py", padrao, fora) == [], f"use {onde_fica}"


@pytest.mark.parametrize(
    ("padrao", "onde_fica"),
    [
        (r"""['"]ordenarPor['"]: ['"]id['"]|ordenarPor=['"]id['"]""", "raspe.api_scraper.ORDEM_POR_ID"),
        # O corpo do 404 em registrar_404_api é o da Câmara.
        (r"status=404", "tests._helpers.registrar_404_api"),
    ],
)
def test_contratos_da_camara_nao_repetem_o_que_os_helpers_declaram(padrao, onde_fica):
    assert _ocorrencias("tests/camara_*/**/*.py", padrao) == [], f"use {onde_fica}"


def test_contratos_do_senado_usam_os_helpers_de_404():
    # O corpo do 404 (problem+json na API de Dados Abertos, statusCode e msg na administrativa) fica nos helpers.
    padrao = r"""status=404|['"]status(Code)?['"]: 404|problem\+json"""
    assert _ocorrencias("tests/senado_*/**/*.py", padrao) == [], (
        "use tests._helpers.registrar_erro_senado ou registrar_404_senado_adm"
    )


def test_toda_tabela_da_camara_herda_a_raiz_de_camara_api_scraper():
    soltas = [
        classe.__name__ for classe in descobrir_raspadores()
        if issubclass(classe, APIScraper) and classe.api_raiz == API_CAMARA
        and (not issubclass(classe, CamaraAPIScraper) or 'api_raiz' in vars(classe))
    ]
    assert soltas == []
