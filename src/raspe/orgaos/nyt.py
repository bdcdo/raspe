"""The New York Times."""

from typing import Any

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class NYT(Orgao):
    """The New York Times, pela Article Search API.

    A API pede uma chave gratuita, de https://developer.nytimes.com/get-started.

    Args:
        api_key: Chave da API. ``None`` lê a variável de ambiente ``NYT_API_KEY``.
        **opcoes: As opções de :class:`raspe.orgao.Orgao`.

    Raises:
        APIKeyError: Se a chave não vier nem estiver na variável de ambiente.
    """

    def __init__(self, *, api_key: str | None = None, **opcoes: Any) -> None:
        super().__init__(**opcoes)
        self._opcoes['api_key'] = api_key
        # Cria já o raspador, para a falta da chave aparecer aqui, e não na primeira busca.
        self._raspador('noticias')

    @coleta(scrapers.ScraperNYT)
    def noticias(self):
        """Artigos do New York Times.

        Examples:
            >>> nyt = raspe.scraper("nyt", api_key="sua-api-key")
            >>> df = nyt.noticias(pesquisa="supreme court", ano=2024)
        """
