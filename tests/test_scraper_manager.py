"""Testes de ``raspe.scraper()``, que acha o órgão pelo nome do módulo em ``raspe.orgaos``.

Os construtores não fazem rede.
"""

import pytest

from raspe.orgao import Orgao
from raspe.orgaos.camara import Camara
from raspe.orgaos.presidencia import Presidencia
from raspe.scraper_manager import classe_do_orgao, nomes_dos_orgaos, scraper


def test_devolve_o_objeto_do_orgao():
    assert isinstance(scraper("camara"), Camara)


def test_nome_nao_diferencia_maiusculas():
    assert isinstance(scraper("Presidencia"), Presidencia)


@pytest.mark.parametrize("nome", ["desconhecido", "camara_votos", "__init__", ""])
def test_nome_invalido_levanta_value_error_com_a_lista(nome):
    with pytest.raises(ValueError, match=f"'{nome}' não existe no raspe") as erro:
        scraper(nome)
    listados = str(erro.value).split("Disponíveis: ", 1)[1].removesuffix(".").split(", ")
    assert listados == nomes_dos_orgaos()
    assert {"camara", "senado", "cfm"} <= set(listados)


def test_opcao_desconhecida_levanta_type_error():
    with pytest.raises(TypeError, match="headless"):
        scraper("camara", headless=False)


@pytest.mark.parametrize("nome", nomes_dos_orgaos())
def test_cada_modulo_define_um_orgao_com_coletas_e_docstring(nome):
    classe = classe_do_orgao(nome)
    assert issubclass(classe, Orgao)
    assert classe.__doc__
    assert classe.coletas()
