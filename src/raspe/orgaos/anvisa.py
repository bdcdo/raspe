"""ANVISA (Agência Nacional de Vigilância Sanitária)."""

from raspe import scrapers
from raspe.orgao import OrgaoComNavegador, coleta


class ANVISA(OrgaoComNavegador):
    """ANVISA, a Agência Nacional de Vigilância Sanitária."""

    @coleta(scrapers.ScraperANVISA)
    def normas(self):
        """Atos normativos da ANVISA, no portal ANVISALegis.

        Abre um navegador (Playwright) e pede ``pip install raspe[browser]``.

        Examples:
            >>> anvisa = raspe.scraper("anvisa")
            >>> df = anvisa.normas(pesquisa="doença rara")
        """
