"""Acha o objeto de um órgão pelo nome, em :mod:`raspe.orgaos`."""

import importlib
import inspect
import pkgutil
from typing import Any

import raspe.orgaos
from raspe.orgao import Orgao


def nomes_dos_orgaos() -> list[str]:
    """Lista os nomes que :func:`scraper` aceita: os módulos de :mod:`raspe.orgaos`.

    Returns:
        Nomes em ordem alfabética.
    """
    return sorted(info.name for info in pkgutil.iter_modules(raspe.orgaos.__path__))


def classe_do_orgao(nome: str) -> type[Orgao]:
    """Acha a classe de um órgão, sem instanciá-la.

    Args:
        nome: Nome do órgão, sem diferenciar maiúsculas de minúsculas.

    Returns:
        A subclasse de :class:`raspe.orgao.Orgao` definida em ``raspe/orgaos/<nome>.py``.

    Raises:
        ValueError: Se não houver órgão com esse nome.
    """
    disponiveis = nomes_dos_orgaos()
    if nome.lower() not in disponiveis:
        raise ValueError(f"Órgão ou fonte '{nome}' não existe no raspe. Disponíveis: {', '.join(disponiveis)}.")
    modulo = importlib.import_module(f"{raspe.orgaos.__name__}.{nome.lower()}")
    [classe] = [
        classe for _, classe in inspect.getmembers(modulo, inspect.isclass)
        if issubclass(classe, Orgao) and classe.__module__ == modulo.__name__
    ]
    return classe


# Devolve Any, e não Orgao, para o verificador de tipos de quem usa não recusar os métodos de cada
# órgão. Uma overload por órgão os tiparia, mas faria deste arquivo um que toda fonte nova edita. Quem
# quer o tipo importa a classe: ``from raspe.orgaos.camara import Camara``.
def scraper(nome: str, **kwargs: Any) -> Any:
    """Cria o objeto de um órgão ou fonte, com um método por coleta.

    Args:
        nome: Nome do órgão ou da fonte, sem diferenciar maiúsculas de minúsculas (ex.: "camara").
        **kwargs: Opções do objeto: ``debug``, ``download_path``, ``timeout``, ``sleep_time`` e ``max_retries``
            (ver :class:`raspe.orgao.Orgao`), ``api_key`` no NYT e ``headless`` e
            ``max_paginas`` nas fontes com navegador.

    Returns:
        O objeto do órgão, como :class:`raspe.orgaos.camara.Camara` para ``"camara"``.

    Raises:
        ValueError: Se não houver órgão ou fonte com esse nome.
        TypeError: Se o órgão não aceitar uma das opções.

    Examples:
        >>> camara = raspe.scraper("camara")
        >>> df = camara.proposicoes(pesquisa="telemedicina", ano=2020)  # doctest: +SKIP
    """
    return classe_do_orgao(nome)(**kwargs)
