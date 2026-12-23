"""A guarda de rede dos testes offline (``_sem_rede_externa`` em ``tests/conftest.py``).

A sessão ``pytester`` reusa a fixture real, reexportada na conftest gerada.
"""

from tests.conftest import _loopback

_CONFTEST = "from tests.conftest import _sem_rede_externa  # noqa: F401\n"

_MODULO = """
import socket

import pytest
import requests


def test_falha_de_rede_tratada():
    try:
        requests.get("http://example.invalid/", timeout=5)
    except requests.ConnectionError:
        pass


def test_connect_ex_externo():
    with socket.socket() as sock, pytest.raises(OSError):
        sock.connect_ex(("203.0.113.5", 443))


def test_loopback():
    socket.getaddrinfo("127.0.0.1", 80)


@pytest.mark.integration
def test_integracao_nao_e_barrada():
    from tests.conftest import _TENTATIVAS
    assert _TENTATIVAS[0] is None
"""


def test_conexao_externa_reprova_mesmo_tratada(pytester):
    pytester.makeconftest(_CONFTEST)
    pytester.makepyfile(_MODULO)
    pytester.makeini("[pytest]\nmarkers =\n    integration: rede\n")

    resultado = pytester.runpytest_inprocess("-p", "no:cacheprovider", "-p", "no:randomly")

    # A tentativa barrada não reprova a chamada (o código tratou o erro), e sim o teardown.
    resultado.assert_outcomes(passed=4, errors=2)
    resultado.stdout.fnmatch_lines([
        "*ERROR at teardown of test_falha_de_rede_tratada*",
        "*teste offline tentou acessar a rede ('example.invalid')*",
        "*ERROR at teardown of test_connect_ex_externo*",
        "*teste offline tentou acessar a rede (('203.0.113.5', 443))*",
    ])


def test_loopback_reconhece_so_o_proprio_host():
    assert all(map(_loopback, ["localhost", "127.0.0.1", "127.1.2.3", "::1", "::ffff:127.0.0.1"]))
    assert not any(map(_loopback, ["localhost.example.com", "example.com", "10.0.0.1", "::ffff:10.0.0.1", ""]))
