"""Listas de referência da API de Dados Abertos do Senado.

``raspe.senado_referencias()`` traz os tipos, siglas, classes e códigos que as demais
tabelas do Senado usam. Uma consulta por lista, sem paginação nem filtro.

Regras da API:

- As listas de ``processo/`` e de ``composicao/lideranca/`` são JSON (a resposta é a
  lista); as demais são XML convertido (``Lista* > coleção > item``), cada uma com os
  próprios nomes de coleção e de item.
- ``senador/partidos`` repete ``composicao/lista/partidos``, e
  ``plenario/legislatura/{data}`` traz a legislatura de uma data, uma linha de
  ``plenario/lista/legislaturas``: ficam fora.
- ``processo/entes`` é a maior lista (12 mil entes, 2,5 MB).

Example:
    >>> import raspe
    >>> siglas = raspe.senado_referencias().raspar(tabela="processo/siglas")
"""

from typing import Any

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_referencias import InputSenadoReferencias, OutputSenadoReferencias


class ScraperSenadoReferencias(SenadoAPIScraper):
    """Listas de referência do Senado (tipos, siglas, classes e códigos)."""

    nome = "SENADO_REFERENCIAS"
    schema_entrada = InputSenadoReferencias
    schema_saida = OutputSenadoReferencias
    listas = {"SessoesLegislativas": "SessaoLegislativa"}
    rotas = {'tabela': Rota("/{tabela}", padrao_id=r"(?P<tabela>[a-z]+(?:/[A-Za-z-]+)+)")}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os itens da lista, que vem em JSON (já é a lista) ou em XML convertido.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por item.
        """
        self.registros = () if isinstance(corpo, list) else ("*", "*", "*")
        return super()._itens(corpo)
