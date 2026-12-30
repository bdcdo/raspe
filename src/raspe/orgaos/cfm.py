"""CFM (Conselho Federal de Medicina)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class CFM(Orgao):
    """CFM, o Conselho Federal de Medicina, e os Conselhos Regionais (CRMs)."""

    @coleta(scrapers.ScraperCFM)
    def normas(self):
        """Normas do CFM e dos CRMs.

        Examples:
            >>> cfm = raspe.scraper("cfm")
            >>> df = cfm.normas(pesquisa="telemedicina")
        """
