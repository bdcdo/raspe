"""BDTD (Biblioteca Digital Brasileira de Teses e Dissertações), do IBICT."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class BDTD(Orgao):
    """BDTD, a Biblioteca Digital Brasileira de Teses e Dissertações, do IBICT."""

    @coleta(scrapers.ScraperBDTD)
    def teses(self):
        """Teses e dissertações das universidades brasileiras.

        A busca lê os metadados (título, resumo, assunto, autor), e não o texto do trabalho. O
        PDF fica no repositório de cada universidade, no endereço da coluna ``link``.

        Examples:
            >>> bdtd = raspe.scraper("bdtd")
            >>> df = bdtd.teses(
            ...     pesquisa='"ensino jurídico"', campo="titulo", tipo="tese", ano_inicio=2004, ano_fim=2014
            ... )
        """
