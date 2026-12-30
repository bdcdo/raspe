"""Folha de São Paulo."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Folha(Orgao):
    """Folha de São Paulo."""

    @coleta(scrapers.ScraperFolha)
    def noticias(self):
        """Notícias e artigos da Folha de São Paulo, na busca do site.

        Examples:
            >>> folha = raspe.scraper("folha")
            >>> df = folha.noticias(pesquisa="educação", data_inicio="2024-01-01", data_fim="2024-12-31")
        """
