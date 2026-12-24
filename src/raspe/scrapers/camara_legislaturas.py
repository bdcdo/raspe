"""Legislaturas, líderes e Mesa Diretora da Câmara dos Deputados pela API oficial de Dados Abertos.

Três tabelas:

- ``raspe.camara_legislaturas()``: as legislaturas, com início e fim (``/legislaturas``, ``/legislaturas/{id}``);
- ``raspe.camara_lideres()``: líderes, vice-líderes e representantes de cada legislatura;
- ``raspe.camara_mesa()``: os deputados da Mesa Diretora de cada legislatura.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/legislaturas`` traz as 57, da mais recente para a mais antiga; o raspador
  pede por ``id`` crescente. Com ``data``, só a legislatura em curso no dia.
- ``/legislaturas/{id}/lideres`` só tem dados da 52ª em diante (0 nas anteriores)
  e não aceita ordenação: a 57ª tem 3.157 linhas, uma por cargo e período. O
  cadastro repete linhas inteiras (15 na 57ª, 35 na 56ª), em geral na mesma
  página e na mesma ordem a cada coleta; o raspador as tira depois de conferir o
  total, que conta as linhas como vieram. Sem id nem ordenação, a conferência não
  pega uma troca de posição entre páginas, se a lista mudar durante a coleta.
- ``/legislaturas/{id}/mesa`` também só tem dados da 52ª em diante e responde
  400 a ``itens``. As datas da documentação filtram pelo início no cargo, e não
  pelo período no cargo (só ``dataFim`` dá vazio), e ficam de fora: a tabela
  traz a Mesa da legislatura inteira.
- Legislatura inexistente responde 404 nos detalhes e na Mesa, e lista vazia nos líderes.

Exemplo:
    >>> import raspe
    >>> lideres = raspe.camara_lideres().raspar(id_legislatura=57)
    >>> mesa = raspe.camara_mesa().raspar(id_legislatura=[56, 57])
"""

import pandas as pd

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..schemas.camara_legislaturas import (
    InputCamaraLegislaturas,
    InputCamaraPorLegislatura,
    OutputCamaraLegislaturas,
    OutputCamaraLideres,
    OutputCamaraMesa,
)


class ScraperCamaraLegislaturas(APIScraper):
    """Legislaturas da Câmara (``/legislaturas``, ``/legislaturas/{id}``)."""

    nome = "CAMARA_LEGISLATURAS"
    api_raiz = API_CAMARA
    coluna_id = 'id'
    schema_entrada = InputCamaraLegislaturas
    schema_saida = OutputCamaraLegislaturas
    rotas = {
        None: Rota(
            "/legislaturas", paginada=True, fixos={'ordenarPor': 'id', 'ordem': 'ASC'}, filtros={'data': 'data'}
        ),
        'id_legislatura': Rota("/legislaturas/{id}"),
    }


class ScraperCamaraLideres(APIScraper):
    """Líderes, vice-líderes e representantes de uma legislatura (``/legislaturas/{id}/lideres``)."""

    nome = "CAMARA_LIDERES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorLegislatura
    schema_saida = OutputCamaraLideres
    rotas = {'id_legislatura': Rota("/legislaturas/{id}/lideres", paginada=True)}

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a legislatura e tira as linhas que o cadastro repete inteiras.

        Args:
            **kwargs: Parâmetros já validados, com um valor só em cada id.

        Returns:
            pd.DataFrame: Uma linha por líder, cargo e período.
        """
        return super()._coletar(**kwargs).drop_duplicates(ignore_index=True)


class ScraperCamaraMesa(APIScraper):
    """Mesa Diretora de uma legislatura (``/legislaturas/{id}/mesa``)."""

    nome = "CAMARA_MESA"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorLegislatura
    schema_saida = OutputCamaraMesa
    rotas = {'id_legislatura': Rota("/legislaturas/{id}/mesa")}
