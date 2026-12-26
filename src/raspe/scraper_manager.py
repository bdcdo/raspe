"""Factory que resolve um raspador a partir do nome da fonte.

Permite escolher a fonte dinamicamente, a partir de uma string.
É uma alternativa às factories de `raspe` (`raspe.cfm()`, `raspe.ans()`, ...),
útil quando o nome da fonte vem de configuração ou entrada do usuário.
"""

from collections.abc import Callable
from typing import Any

import raspe

from .abstract_scraper import AbstractScraper

# Nome da fonte (em maiúsculas) para a factory pública de mesmo nome. Factory é a função de
# `raspe.__all__` definida no próprio `raspe/__init__.py`: utilitários e exceções vêm de outros módulos.
_FABRICAS: dict[str, Callable[..., AbstractScraper]] = {
    nome.upper(): getattr(raspe, nome)
    for nome in raspe.__all__
    if getattr(raspe, nome).__module__ == raspe.__name__
}


def scraper(nome_buscador: str, **kwargs: Any) -> AbstractScraper:
    """Retorna o raspador correspondente à fonte solicitada.

    Args:
        nome_buscador: Nome da fonte, sem diferenciar maiúsculas de minúsculas
            (ex.: "CFM", "cfm", "Folha").
        **kwargs: Repassados ao construtor do raspador (ex.: `api_key` para o
            NYT, `headless` para os raspadores com navegador).

    Returns:
        AbstractScraper: Instância do raspador correspondente.

    Raises:
        ValueError: Se a fonte não for suportada.

    Examples:
        >>> scraper("CFM").raspar(pesquisa="doença rara")  # doctest: +SKIP
        >>> scraper("ans", headless=False)  # doctest: +SKIP
    """

    try:
        fabrica = _FABRICAS[nome_buscador.upper()]
    except KeyError as exc:
        suportados = ", ".join(sorted(_FABRICAS))
        raise ValueError(
            f"Buscador '{nome_buscador}' ainda não é suportado. Disponíveis: {suportados}."
        ) from exc

    return fabrica(**kwargs)
