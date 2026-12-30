"""Listas de referência da API de Dados Abertos do Senado.

``senado.referencias()`` traz os tipos, siglas, classes e códigos que as demais
tabelas do Senado usam. Uma consulta por lista, sem paginação nem filtro.

Regras da API:

- As listas de ``processo/`` e de ``composicao/lideranca/`` são JSON (a resposta é a
  lista); as demais são XML convertido (``Lista* > coleção > item``), cada uma com os
  próprios nomes de coleção e de item.
- ``senador/partidos`` e ``composicao/lista/partidos`` redirecionam ao mesmo arquivo
  (``/dados/ListaPartidos.json``, visto em 2026-12-26): as duas dão as mesmas linhas.
  ``plenario/legislatura/{data}``, a legislatura de uma data (uma linha de
  ``plenario/lista/legislaturas``), é ``senado.legislaturas()``.
- ``processo/entes`` é a maior lista (12 mil entes, 2,5 MB).

Example:
    >>> import raspe
    >>> senado = raspe.scraper("senado")
    >>> siglas = senado.referencias(tabela="processo/siglas")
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

    def _registros_de(self, corpo: Any) -> tuple[str, ...]:
        """A lista em JSON já é a resposta; a em XML convertido vem em ``Lista* > coleção > item``.

        Args:
            corpo: Resposta decodificada.

        Returns:
            tuple[str, ...]: As chaves até os itens.
        """
        return () if isinstance(corpo, list) else ("*", "*", "*")
