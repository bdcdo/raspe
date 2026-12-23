"""Intervalo mínimo entre pedidos a um mesmo serviço.

Toda requisição dos raspadores HTTP passa por aqui (ver
``BaseScraper._request_with_retry``): entre duas páginas, entre as janelas de
um período dividido e entre os itens de uma busca por lista. Adaptado de
``juscraper.core.intervalo``.
"""

import threading
import time
from collections.abc import Generator
from contextlib import contextmanager
from time import monotonic  # importado: os testes trocam este relógio sem trocar o do processo


class IntervaloEntrePedidos:
    """Guarda o fim do último pedido e espera o que falta do intervalo antes do próximo.

    Cada raspador tem o seu, e ele separa só os pedidos daquela instância. Uma
    trava cobre a espera e o pedido: threads que dividem a instância fazem um
    pedido por vez.
    """

    def __init__(self) -> None:
        """Começa sem pedido anterior: o primeiro não espera."""
        self._ultimo: float | None = None
        self._trava = threading.RLock()

    def __getstate__(self) -> dict[str, float | None]:
        """O fim do último pedido, sem a trava, que não vai para ``pickle`` nem para ``copy.deepcopy``."""
        return {"_ultimo": self._ultimo}

    def __setstate__(self, estado: dict[str, float | None]) -> None:
        """A cópia espera a partir do mesmo último pedido, com uma trava própria, livre."""
        self._ultimo = estado["_ultimo"]
        self._trava = threading.RLock()

    @contextmanager
    def pedido(self, intervalo: float) -> Generator[None]:
        """Contexto de um pedido, a ``intervalo`` segundos ou mais do fim do anterior.

        A espera só completa o que falta: o processamento entre um pedido e
        outro abate dela, o tempo de resposta não. O pedido que falha também
        conta.

        Args:
            intervalo: Segundos mínimos entre o fim do pedido anterior e o início deste.

        Yields:
            None: O pedido roda dentro do contexto.
        """
        with self._trava:
            if self._ultimo is not None and intervalo:
                espera = intervalo - (monotonic() - self._ultimo)
                if espera > 0:
                    time.sleep(espera)
            try:
                yield
            finally:
                self._ultimo = monotonic()
