"""Guardas contra a volta das repetições que a base declarativa já resolve.

As tabelas da Câmara herdam a raiz de ``CamaraAPIScraper``, a ordenação estável vem de
``ORDEM_POR_ID``, o filtro de período de ``FILTROS_DE_DATA`` e a raiz da API de
``raspe.utils.API_CAMARA``. Nos testes, o 404 da Câmara sai de ``registrar_404_api``, o do Senado
de ``registrar_erro_senado`` (``registrar_404_senado_adm`` na API administrativa) e a ordenação,
de ``ORDEM_POR_ID``. Os testes abaixo reprovam a cópia local de qualquer um deles.
"""

import json
import os
import re
from pathlib import Path
from typing import Any

import pytest

from raspe.api_scraper import (
    AAAAMMDD,
    API_CAMARA,
    FILTROS_DE_DATA,
    ORDEM_POR_ID,
    APIScraper,
    CamaraAPIScraper,
    SenadoAPIScraper,
    achatar,
)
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
    assert AAAAMMDD == "%Y%m%d"


@pytest.mark.parametrize(
    ("padrao", "onde_fica"),
    [
        (r"""['"]ordenarPor['"]: ['"]id['"]""", "ORDEM_POR_ID"),
        (r"""['"]data_inicio['"]: ['"]dataInicio['"]""", "FILTROS_DE_DATA"),
        # Valor que é o endereço (a prosa das docstrings e descrições pode citá-lo).
        ("['\"]" + re.escape(API_CAMARA), "raspe.utils.API_CAMARA"),
        (r"""['"]%Y%m%d['"]""", "raspe.api_scraper.AAAAMMDD"),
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
    # O corpo do 404 (problem+json na API de Dados Abertos, statusCode e msg na administrativa) fica nos helpers;
    # o de registrar_404_api é o da Câmara, que o Senado lê como rota inexistente.
    padrao = r"""status\s*=\s*404|['"]status(Code)?['"]\s*:\s*404|problem\+json|registrar_404_api"""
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


_SENADO = [classe for classe in descobrir_raspadores() if issubclass(classe, SenadoAPIScraper)]

# Os pares (campo, item) de embrulho que as tabelas do Senado declaram em ``listas`` e ``explodir``.
_EMBRULHOS_DECLARADOS = frozenset(
    (campo.rsplit(".", 1)[-1], item)
    for classe in _SENADO
    for campo, item in [*classe.listas.items(), *([classe.explodir] if classe.explodir else [])]
    if item is not None
)


def _embrulho(chave: str, dentro: Any) -> str | None:
    """A chave do item, se ``dentro`` é o embrulho de lista do XML convertido (``{"Suplente": ...}`` em ``Suplentes``).

    É o objeto de uma chave só que guarda uma lista; ou que guarda um objeto (o item único chega sem a lista), quando
    o par já está declarado em alguma tabela ou a chave do item tem a raiz do campo. ``encontroLegislativo`` >
    ``colegiado`` é objeto de verdade.
    """
    if not isinstance(dentro, dict) or len(dentro) != 1:
        return None
    item, valor = next(iter(dentro.items()))
    raiz_comum = len(os.path.commonprefix([chave.lower(), item.lower()])) >= 3
    declarado = (chave, item) in _EMBRULHOS_DECLARADOS
    return item if isinstance(valor, list) or (isinstance(valor, dict) and (raiz_comum or declarado)) else None


def _listas_embrulhadas(valor: Any, caminho: str) -> list[str]:
    """Caminhos, dentro de ``valor``, de cada embrulho de lista do XML convertido (ver :func:`_embrulho`)."""
    if isinstance(valor, list):
        return [achado for item in valor for achado in _listas_embrulhadas(item, caminho + "[]")]
    if not isinstance(valor, dict):
        return []
    achados = []
    for chave, dentro in valor.items():
        if (item := _embrulho(chave, dentro)) is not None:
            achados.append(f"{caminho}.{chave} > {item}")
        achados.extend(_listas_embrulhadas(dentro, f"{caminho}.{chave}"))
    return achados


@pytest.mark.parametrize("classe", _SENADO, ids=lambda classe: classe.__name__)
def test_colunas_de_lista_do_senado_nao_trazem_lista_embrulhada(classe):
    """A lista que o XML embrulha dentro dos itens de uma coluna de lista também é desembrulhada (``listas``).

    Embrulhada, ela chega como objeto quando tem um item só, e quem lê a coluna tem de tratar os dois casos.
    """
    raspador = classe(debug=False)
    raspador._url = "amostra"
    achados = set()
    for amostra in sorted(_RAIZ.glob(f"tests/*/samples/{classe.nome.lower()}/**/*.json")):
        texto = amostra.read_text(encoding="utf-8")
        if not texto.strip():
            continue  # a amostra do corpo vazio, sem registros
        for item in raspador._itens(json.loads(texto)):
            for coluna, valor in achatar(item).items():
                if coluna in classe.colunas and isinstance(valor, list):
                    achados.update(_listas_embrulhadas(valor, coluna))
    assert not achados, f"declare em 'listas' de {classe.__name__}: {sorted(achados)}"
