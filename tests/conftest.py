"""Configuração compartilhada do pytest para a suíte raspe.

Não inclui fixture autouse para mockar `time.sleep` — cada teste com
paginação deve usar `mocker.patch("time.sleep")` explicitamente para
deixar a intenção clara.

Duas guardas valem para todo teste fora do marker ``integration``:

- ``_sem_rede_externa``: conexão com host fora do loopback dá erro no teste
  (adaptada de ``juscraper/tests/conftest.py``);
- ``_relogio_do_intervalo_parado``: o relógio de :mod:`raspe.intervalo` fica
  parado, e a pausa entre pedidos sai sempre com o ``sleep_time`` inteiro. Sem
  isso, o ``time.sleep`` mockado receberia ``sleep_time`` menos os microssegundos
  entre um pedido e outro, e o teste não poderia conferir o valor.
"""

import ipaddress
import socket
from collections.abc import Iterator

import pytest

# ``pytester`` testa as guardas desta conftest numa sessão de pytest à parte (tests/test_sem_rede_externa.py).
pytest_plugins = ["pytester"]


def _loopback(host: object) -> bool:
    """``localhost`` ou IP de loopback (``127.0.0.1``, ``::1``, ``::ffff:127.0.0.1``)."""
    if host == "localhost":
        return True
    try:
        endereco = ipaddress.ip_address(str(host))
    except ValueError:
        return False
    mapeado = getattr(endereco, "ipv4_mapped", None)
    return (mapeado or endereco).is_loopback


def _offline(request: pytest.FixtureRequest) -> bool:
    return request.node.get_closest_marker("integration") is None


# Tentativas de rede do teste em curso; ``None`` nos de integração. Global, e não da fixture, porque a
# sessão ``pytester`` aberta dentro de um teste instala a guarda por cima da do teste de fora: as duas
# leem daqui, e a de dentro põe a sua lista enquanto roda.
_TENTATIVAS: list[list[str] | None] = [None]


@pytest.fixture(autouse=True)
def _sem_rede_externa(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Nos testes offline, barra a conexão com host fora do loopback e reprova o teste que a tentou.

    O erro sai no teardown, porque o raspador pode tratar a falha de rede (a
    busca por lista avisa e segue) e o teste passaria. ``responses`` intercepta
    antes do socket, então os contratos não passam por aqui.
    """
    tentativas: list[str] | None = [] if _offline(request) else None
    getaddrinfo = socket.getaddrinfo

    def barrar(alvo: object) -> None:
        if (lista := _TENTATIVAS[0]) is not None:
            lista.append(repr(alvo))
            raise OSError(f"teste offline tentou acessar a rede: {alvo!r}")

    def getaddrinfo_local(host, *args, **kwargs):
        if host is not None and not _loopback(host):
            barrar(host)
        return getaddrinfo(host, *args, **kwargs)

    def so_loopback(original):
        def conectar(sock, endereco):
            if isinstance(endereco, tuple) and not _loopback(endereco[0]):
                barrar(endereco)
            return original(sock, endereco)
        return conectar

    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo_local)
    monkeypatch.setattr(socket.socket, "connect", so_loopback(socket.socket.connect))
    monkeypatch.setattr(socket.socket, "connect_ex", so_loopback(socket.socket.connect_ex))
    anterior, _TENTATIVAS[0] = _TENTATIVAS[0], tentativas
    try:
        yield
    finally:
        _TENTATIVAS[0] = anterior
    if tentativas:
        pytest.fail(
            f"teste offline tentou acessar a rede ({', '.join(sorted(set(tentativas)))}); "
            "simule a resposta com ``responses`` ou marque o teste ``integration``.",
            pytrace=False,
        )


@pytest.fixture(autouse=True)
def _relogio_do_intervalo_parado(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Para o relógio de :mod:`raspe.intervalo` nos testes offline (ver a docstring do módulo)."""
    if _offline(request):
        monkeypatch.setattr("raspe.intervalo.monotonic", lambda: 0.0)
