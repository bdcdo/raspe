"""Corte Interamericana de Direitos Humanos."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class CorteIDH(Orgao):
    """Corte Interamericana de Direitos Humanos."""

    @coleta(scrapers.ScraperCorteIDH)
    def casos(self):
        """Os casos em supervisão de cumprimento de sentença e os já arquivados, um por linha.

        Traz a sentença e as resoluções da Corte. **Casos sem supervisão não entram.** As listas e
        os PDFs ficam num cache local (``cache_path`` em ``raspe.scraper()``), e as chamadas
        seguintes baixam só o que falta.

        Examples:
            >>> corteidh = raspe.scraper("corteidh")
            >>> df = corteidh.casos(pais="Ecuador", data_inicio="2010-01-01")
            >>> df = corteidh.casos(caso="Yakye Axa", baixar_pdfs=True)
        """
