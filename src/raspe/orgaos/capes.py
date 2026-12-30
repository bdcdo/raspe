"""CAPES (Coordenação de Aperfeiçoamento de Pessoal de Nível Superior)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Capes(Orgao):
    """CAPES, a Coordenação de Aperfeiçoamento de Pessoal de Nível Superior."""

    @coleta(scrapers.ScraperCapes)
    def periodicos(self):
        """Metadados de artigos do Portal de Periódicos da CAPES.

        Traz título, autores, ano, revista, DOI e outros metadados da base acadêmica que a
        CAPES indexa pelo OpenAlex.

        Examples:
            >>> capes = raspe.scraper("capes")
            >>> df = capes.periodicos(pesquisa="natjus")
            >>> df = capes.periodicos(pesquisa="natjus", idioma="Português", ano_inicio=2020, tipo="Artigo")
        """
