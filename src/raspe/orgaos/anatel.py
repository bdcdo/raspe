"""Anatel (Agência Nacional de Telecomunicações)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Anatel(Orgao):
    """Anatel, a Agência Nacional de Telecomunicações: as resoluções, com a situação, o texto e as alterações."""

    @coleta(scrapers.ScraperAnatel)
    def normas(self):
        """As resoluções da Anatel, com a ementa e a situação de cada uma (vigente ou revogada).

        Vêm do índice que a Anatel publica nos dados abertos, num pedido só, que fica num cache local
        (``~/.cache/raspe``, ou a pasta da opção ``pasta_cache``). Sem filtro, vêm todas. A resolução alterada
        consta como vigente: as alterações saem de ``normas_textos()``.

        Examples:
            >>> anatel = raspe.scraper("anatel")
            >>> df = anatel.normas(situacao="Vigente")
            >>> df = anatel.normas(pesquisa="radiofrequência", ano=2019)
        """

    @coleta(scrapers.ScraperAnatelNormasTextos)
    def normas_textos(self):
        """O texto das resoluções da Anatel, com e sem os trechos riscados, e as resoluções que alteraram cada uma.

        É um pedido por resolução.

        Examples:
            >>> anatel = raspe.scraper("anatel")
            >>> normas = anatel.normas(numero=717)
            >>> df = anatel.normas_textos(url=normas["url"].tolist())
        """
