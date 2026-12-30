"""SaudeLegis (Ministério da Saúde)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class SaudeLegis(Orgao):
    """SaudeLegis, a base de normas do Ministério da Saúde."""

    @coleta(scrapers.ScraperSaudeLegis)
    def normas(self):
        """Normas sanitárias do portal SaudeLegis.

        Abre um navegador (Playwright) e pede ``pip install raspe[browser]``. Lê até 50 páginas de
        resultado; para outro limite, use a opção ``max_paginas`` de ``raspe.scraper("saudelegis")``.

        Examples:
            >>> saudelegis = raspe.scraper("saudelegis")
            >>> df = saudelegis.normas(pesquisa="doença rara")
            >>> amostra = raspe.scraper("saudelegis", max_paginas=2).normas(pesquisa="saúde")
        """
