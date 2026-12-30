"""Presidência da República."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Presidencia(Orgao):
    """Portal de legislação da Presidência da República."""

    @coleta(scrapers.ScraperPresidencia)
    def legislacao(self):
        """Leis, decretos e demais normas federais na busca do portal de legislação da Presidência.

        Entre aspas, a busca procura a expressão exata.

        Examples:
            >>> presidencia = raspe.scraper("presidencia")
            >>> df = presidencia.legislacao(pesquisa="meio ambiente")
        """
