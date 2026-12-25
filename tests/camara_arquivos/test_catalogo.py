"""Guarda do catálogo de ``raspe.camara_arquivos()``, no lugar do schema de saída.

Sem schema de saída, o que pode mudar em silêncio é o catálogo: a Câmara publica um arquivo
novo, tira um ou muda o endereço. Os testes ``integration`` comparam
``raspe.schemas.camara_arquivos.ARQUIVOS`` com a página de arquivos da Câmara e pedem o
cabeçalho de cada arquivo (``pytest -m integration tests/camara_arquivos``).
"""

import re

import pytest
import requests

from raspe.schemas.camara_arquivos import ARQUIVOS
from raspe.scrapers.camara_arquivos import ScraperCamaraArquivos

PAGINA = "https://dadosabertos.camara.leg.br/swagger/arquivos.html"
# Um ano e uma legislatura que todo arquivo separado por eles tem.
PEDIDO = {'ano': {'ano': 2024}, 'legislatura': {'legislatura': 57}, None: {}}


def test_catalogo_tem_o_parametro_de_cada_arquivo():
    assert set(ARQUIVOS.values()) <= set(PEDIDO)
    assert [nome for nome, parametro in ARQUIVOS.items() if parametro == 'legislatura'] == ['orgaosDeputados']


@pytest.mark.integration
def test_catalogo_bate_com_a_pagina_da_camara():
    html = requests.get(PAGINA, timeout=30).text
    publicados = set(re.findall(r"/arquivos/(\w+)/\{formato\}", html))
    assert "camara.leg.br/cotas/Ano-{ano}" in html
    assert publicados == set(ARQUIVOS) - {'cotas'}


@pytest.mark.integration
@pytest.mark.parametrize("arquivo", list(ARQUIVOS))
def test_cada_arquivo_do_catalogo_existe(arquivo):
    url = ScraperCamaraArquivos.url(arquivo, **PEDIDO[ARQUIVOS[arquivo]])
    assert requests.head(url, timeout=30, allow_redirects=True).status_code == 200, url
