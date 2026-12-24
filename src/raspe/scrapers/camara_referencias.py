"""Tabelas de referência da Câmara dos Deputados (códigos e siglas) pela API oficial de Dados Abertos.

``raspe.camara_referencias()`` traz os valores válidos dos filtros das demais
tabelas: os tipos de evento (``cod_tipo_evento`` de ``raspe.camara_eventos()``),
de órgão, de proposição, os temas, as situações...

Regras da API, vistas ao vivo em 2026-12-23:

- As 13 tabelas de ``/referencias/<area>/<tabela>`` têm as mesmas quatro colunas
  (``cod``, ``sigla``, ``nome``, ``descricao``), todas texto; a tabela que se
  identifica pela sigla deixa ``cod`` vazio (as situações de deputado).
- Dez endereços curtos (``/referencias/tiposEvento``, ``/referencias/uf``...)
  devolvem as mesmas linhas de uma destas tabelas, e ``/referencias/<area>``
  junta as tabelas da área num objeto: ficam de fora.
- As tabelas respondem 400 a ``itens``.

Exemplo:
    >>> import raspe
    >>> tipos = raspe.camara_referencias().raspar(tabela="eventos/codTipoEvento")
"""

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..schemas.camara_referencias import InputCamaraReferencias, OutputCamaraReferencias


class ScraperCamaraReferencias(APIScraper):
    """Tabelas de referência da Câmara (``/referencias/<area>/<tabela>``)."""

    nome = "CAMARA_REFERENCIAS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraReferencias
    schema_saida = OutputCamaraReferencias
    rotas = {'tabela': Rota("/referencias/{area}/{tabela}", padrao_id=r"(?P<area>[a-z]+)/(?P<tabela>[A-Za-z]+)")}
