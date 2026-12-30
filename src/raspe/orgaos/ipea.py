"""IPEA (Instituto de Pesquisa Econômica Aplicada)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Ipea(Orgao):
    """IPEA, o Instituto de Pesquisa Econômica Aplicada."""

    @coleta(scrapers.ScraperIpea)
    def publicacoes(self):
        """Publicações e estudos do IPEA, na busca do portal.

        Examples:
            >>> ipea = raspe.scraper("ipea")
            >>> df = ipea.publicacoes(pesquisa="desigualdade")
        """
