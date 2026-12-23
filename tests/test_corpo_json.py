"""Leitor único do corpo JSON (:mod:`raspe.corpo_json`)."""

import pytest
import requests
import responses

from raspe.corpo_json import exigir_json, ler_json
from raspe.exceptions import APIError

URL = "https://api.exemplo.invalid/dados"


@responses.activate
def test_corpo_json_e_decodificado():
    responses.add(responses.GET, URL, json={"dados": [1]})
    assert exigir_json(requests.get(URL, timeout=1), "FONTE") == {"dados": [1]}


@responses.activate
def test_corpo_que_nao_e_json_levanta_com_fonte_endereco_e_trecho_sem_a_query():
    """A query pode levar chave de API (o ``api-key`` do NYT): ela não vai para a mensagem."""
    responses.add(responses.GET, URL, body="<html>manutenção</html>", status=200)
    resposta = requests.get(URL, params={"api-key": "segredo"}, timeout=1)

    esperado = r"FONTE: a resposta de https://api\.exemplo\.invalid/dados \(HTTP 200\)"
    with pytest.raises(APIError, match=esperado) as erro:
        exigir_json(resposta, "FONTE")

    assert "segredo" not in str(erro.value)
    assert "manutenção" in str(erro.value)
    assert erro.value.status_code == 200


def test_ler_json_le_a_pagina_gravada(tmp_path):
    pagina = tmp_path / "pagina.json"
    pagina.write_text('{"dados": ["á"]}', encoding="utf-8")
    assert ler_json(str(pagina)) == {"dados": ["á"]}
