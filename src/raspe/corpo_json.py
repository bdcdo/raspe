"""Leitura do corpo JSON das respostas das APIs.

Os raspadores com ``type == 'JSON'`` conferem por aqui cada página antes de
gravá-la (``BaseScraper._baixar_paginas``), e os
raspadores de :mod:`raspe.api_scraper` leem as páginas gravadas com
:func:`ler_json`. Assim, uma página de manutenção em HTML com status 200 vira
erro com a URL e o começo do corpo, e não ``JSONDecodeError`` solto nem busca
vazia. Adaptado de ``juscraper.core.corpo_json``.
"""

import json
from typing import Any

import requests

from .exceptions import APIError

# Quanto do corpo vai para a mensagem de erro.
TRECHO = 200


def exigir_json(resposta: requests.Response, fonte: str) -> Any:
    """Devolve o corpo JSON decodificado da ``resposta``; o que não é JSON levanta com contexto.

    Args:
        resposta: A resposta a ler.
        fonte: Nome da fonte (``nome_buscador``), que abre a mensagem.

    Returns:
        Any: O corpo decodificado.

    Raises:
        APIError: Com o endereço (sem a query, que pode levar chave de API), o
            status e o começo do corpo, quando o corpo não é JSON.
    """
    try:
        return resposta.json()
    except ValueError as exc:  # json.JSONDecodeError herda de ValueError
        endereco = (resposta.url or "").split("?", 1)[0]
        raise APIError(
            f"{fonte}: a resposta de {endereco} (HTTP {resposta.status_code}) não é JSON, e a coleta parou. "
            f"Começo do corpo: {resposta.text[:TRECHO]!r}",
            status_code=resposta.status_code,
            response_text=resposta.text,
        ) from exc


def ler_json(caminho: str) -> Any:
    """Lê uma página JSON gravada em disco.

    Args:
        caminho: Arquivo gravado por ``BaseScraper._baixar_paginas``.

    Returns:
        Any: O conteúdo decodificado.

    Raises:
        json.JSONDecodeError: Se o arquivo não for JSON. Não acontece com página
            baixada pelo raspe, que confere o corpo com :func:`exigir_json` antes de gravar.
    """
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)
