"""ANS (Agência Nacional de Saúde Suplementar)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class ANS(Orgao):
    """ANS, a Agência Nacional de Saúde Suplementar."""

    @coleta(scrapers.ScraperANS)
    def normas(self):
        """Atos normativos da ANS, no portal ANSLegis.

        Abre um navegador (Playwright) e pede ``pip install raspe[browser]``. Lê até 100 páginas de
        resultado; para outro limite, use a opção ``max_paginas`` de ``raspe.scraper("ans")``.

        Examples:
            >>> ans = raspe.scraper("ans")
            >>> df = ans.normas(pesquisa="doença rara")
            >>> amostra = raspe.scraper("ans", max_paginas=2).normas(pesquisa="saúde")
        """
