"""ANVISA (Agência Nacional de Vigilância Sanitária)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class ANVISA(Orgao):
    """ANVISA, a Agência Nacional de Vigilância Sanitária."""

    @coleta(scrapers.ScraperANVISA)
    def normas(self):
        """Atos normativos da ANVISA, no portal ANVISALegis.

        Abre um navegador (Playwright) e pede ``pip install raspe[browser]``. Lê até 100 páginas de
        resultado; para outro limite, use a opção ``max_paginas`` de ``raspe.scraper("anvisa")``.

        Examples:
            >>> anvisa = raspe.scraper("anvisa")
            >>> df = anvisa.normas(pesquisa="doença rara")
            >>> amostra = raspe.scraper("anvisa", max_paginas=2).normas(pesquisa="saúde")
        """
