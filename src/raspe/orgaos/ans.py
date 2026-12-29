"""ANS (Agência Nacional de Saúde Suplementar)."""

from raspe import scrapers
from raspe.orgao import OrgaoComNavegador, coleta


class ANS(OrgaoComNavegador):
    """ANS, a Agência Nacional de Saúde Suplementar."""

    @coleta(scrapers.ScraperANS)
    def normas(self):
        """Atos normativos da ANS, no portal ANSLegis.

        Abre um navegador (Playwright) e pede ``pip install raspe[browser]``.

        Examples:
            >>> ans = raspe.scraper("ans")
            >>> df = ans.normas(pesquisa="doença rara")
        """
