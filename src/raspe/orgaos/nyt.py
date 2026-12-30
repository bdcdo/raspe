"""The New York Times."""

from typing import Any

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class NYT(Orgao):
    """The New York Times, pela Article Search API.

    A API pede uma chave gratuita, de https://developer.nytimes.com/get-started.

    Args:
        **opcoes: As opções de :class:`raspe.orgao.Orgao` e ``api_key``, a chave da API. Sem ela, vale a
            variável de ambiente ``NYT_API_KEY``.

    Raises:
        APIKeyError: Se a chave não vier nem estiver na variável de ambiente.
    """

    def __init__(self, **opcoes: Any) -> None:
        super().__init__(**opcoes)
        # Cria já o raspador, para a falta da chave aparecer aqui, e não na primeira busca.
        self._raspador('noticias')

    @coleta(scrapers.ScraperNYT)
    def noticias(self):
        """Artigos do New York Times.

        Examples:
            >>> nyt = raspe.scraper("nyt", api_key="sua-api-key")
            >>> df = nyt.noticias(pesquisa="supreme court", ano=2024)
        """
