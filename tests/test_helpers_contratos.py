"""Os helpers de erro de ``tests/_helpers.py`` reproduzem as respostas reais capturadas."""

import json

import requests
import responses

from tests._helpers import amostra_api, registrar_erro_senado


@responses.activate
def test_registrar_erro_senado_reproduz_o_404_real():
    """O corpo é o do 404 real do pronunciamento sem texto (``senado_discursos_texto/sem_texto.json``)."""
    url = "https://legis.senado.leg.br/dadosabertos/discurso/texto-integral/511915"
    registrar_erro_senado(url)
    resposta = requests.get(url, timeout=1)
    assert resposta.json() == json.loads(amostra_api("senado_discursos_texto/sem_texto.json"))
