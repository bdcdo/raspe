"""Leitura do ``robots.txt`` (``raspe.robots``)."""

import pytest

from raspe.robots import RegrasRobots
from tests._helpers import load_sample


def test_uerj_veda_o_site_e_libera_o_oai():
    regras = RegrasRobots.ler(load_sample("ojs", "raspar/robots_uerj.txt"))
    assert regras.permite("/index.php/redpenal/oai?verb=ListRecords")
    assert not regras.permite("/index.php/redpenal/search/search?query=x")
    # O Crawl-delay do arquivo é do grupo dos buscadores.
    assert regras.pausa == 0


def test_ufrgs_veda_so_a_busca():
    regras = RegrasRobots.ler(load_sample("ojs", "raspar/robots_ufrgs.txt"))
    assert regras.permite("/index.php/redppc/oai?verb=ListRecords")
    assert not regras.permite("/index.php/redppc/search/search?query=x")


@pytest.mark.parametrize("texto, alvo, esperado", [
    ("", "/a", True),
    ("User-agent: *\nDisallow:", "/a", True),
    ("User-agent: *\nDisallow: /", "/a", False),
    ("User-agent: X\nDisallow: /", "/a", True),
    ("User-agent: *\nUser-agent: X\nDisallow: /", "/a", False),
    ("User-agent: X\nUser-agent: *\nDisallow: /", "/a", False),
    ("User-agent: *\nAllow: /\nUser-agent: X\nDisallow: /", "/a", True),
    ("User-agent: X\nAllow: /\n\nUser-agent: *\nDisallow: /a # motivo", "/ab", False),
    ("User-agent: *\nDisallow: /a$", "/ab", True),
    ("User-agent: *\nDisallow: /a$", "/a", False),
    ("User-agent: *\nDisallow: /a\nAllow: /a", "/a", True),
    ("\ufeffUSER-AGENT: *\nDISALLOW: /a", "/a", False),
])
def test_regras(texto, alvo, esperado):
    assert RegrasRobots.ler(texto).permite(alvo) is esperado


def test_pausa_do_grupo_de_todos():
    assert RegrasRobots.ler("User-agent: *\nCrawl-delay: 2.5\nCrawl-delay: x").pausa == 2.5
