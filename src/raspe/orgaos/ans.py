"""ANS (Agência Nacional de Saúde Suplementar)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class ANS(Orgao):
    """ANS, a Agência Nacional de Saúde Suplementar: atos normativos e reclamações de consumidores."""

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

    @coleta(scrapers.ScraperANSNip)
    def nip(self):
        """Demandas de consumidores contra operadoras de planos de saúde, tratadas pela NIP.

        Lê os arquivos anuais de dados abertos da ANS, de 2011 em diante, e não abre navegador. Eles
        ficam num cache local (``~/.cache/raspe``, ou a pasta da opção ``pasta_cache``), e só o que
        mudou no portal é baixado de novo.

        Examples:
            >>> ans = raspe.scraper("ans")
            >>> df = ans.nip(data_inicio="2013-01-01", data_fim="2018-10-31")
            >>> df = ans.nip(data_inicio="2024-01-01", operadora="unimed", assunto="reembolso")
        """
