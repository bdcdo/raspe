"""SaudeLegis (Ministério da Saúde)."""

from raspe import scrapers
from raspe.orgao import OrgaoComNavegador, coleta


class SaudeLegis(OrgaoComNavegador):
    """SaudeLegis, a base de normas do Ministério da Saúde."""

    @coleta(scrapers.ScraperSaudeLegis)
    def normas(self):
        """Normas sanitárias do portal SaudeLegis.

        Abre um navegador (Playwright) e pede ``pip install raspe[browser]``.

        Examples:
            >>> saudelegis = raspe.scraper("saudelegis")
            >>> df = saudelegis.normas(pesquisa="doença rara")
        """
