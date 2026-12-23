"""Intervalo mínimo entre pedidos (:mod:`raspe.intervalo`)."""

import copy
import pickle

import pytest

from raspe.intervalo import IntervaloEntrePedidos


@pytest.fixture
def relogio(monkeypatch):
    """Relógio de mentira do intervalo: ``relogio[0]`` é o instante atual."""
    agora = [100.0]
    monkeypatch.setattr("raspe.intervalo.monotonic", lambda: agora[0])
    return agora


def test_primeiro_pedido_nao_espera(mocker, relogio):
    dormir = mocker.patch("time.sleep")
    with IntervaloEntrePedidos().pedido(2):
        pass
    dormir.assert_not_called()


def test_espera_so_o_que_falta_do_intervalo(mocker, relogio):
    dormir = mocker.patch("time.sleep")
    intervalo = IntervaloEntrePedidos()
    with intervalo.pedido(2):
        pass
    relogio[0] += 0.5  # processamento entre um pedido e outro
    with intervalo.pedido(2):
        pass
    dormir.assert_called_once_with(1.5)


def test_intervalo_cumprido_nao_espera(mocker, relogio):
    dormir = mocker.patch("time.sleep")
    intervalo = IntervaloEntrePedidos()
    with intervalo.pedido(2):
        pass
    relogio[0] += 3
    with intervalo.pedido(2):
        pass
    dormir.assert_not_called()


def test_pedido_que_falha_tambem_conta(mocker, relogio):
    dormir = mocker.patch("time.sleep")
    intervalo = IntervaloEntrePedidos()
    with pytest.raises(RuntimeError), intervalo.pedido(2):
        raise RuntimeError("falhou")
    with intervalo.pedido(2):
        pass
    dormir.assert_called_once_with(2)


def test_intervalo_zero_nao_espera_mas_conta(mocker, relogio):
    dormir = mocker.patch("time.sleep")
    intervalo = IntervaloEntrePedidos()
    with intervalo.pedido(0):
        pass
    with intervalo.pedido(0):
        pass
    dormir.assert_not_called()
    with intervalo.pedido(1):
        pass
    dormir.assert_called_once_with(1)


@pytest.mark.parametrize("copiar", [copy.deepcopy, lambda objeto: pickle.loads(pickle.dumps(objeto))])
def test_copia_guarda_o_ultimo_pedido_com_trava_propria(copiar, mocker, relogio):
    dormir = mocker.patch("time.sleep")
    intervalo = IntervaloEntrePedidos()
    with intervalo.pedido(1):
        pass
    copia = copiar(intervalo)
    assert copia._trava is not intervalo._trava  # pylint: disable=protected-access
    with copia.pedido(1):
        pass
    dormir.assert_called_once_with(1)
