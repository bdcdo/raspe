"""BCB (Banco Central do Brasil)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class BCB(Orgao):
    """BCB, o Banco Central do Brasil."""

    @coleta(scrapers.ScraperBcbJurosDiarios)
    def juros_diarios(self):
        """As taxas de juros por instituição financeira, em janelas de cinco dias úteis.

        A taxa é a média de cada instituição na modalidade de crédito, desde 2012. A busca precisa da
        modalidade, da instituição ou de ``data_inicio``, e a lista de instituições ou de modalidades vai numa
        consulta só. O financiamento imobiliário, que só tem taxa mensal, está em ``bcb.juros_mensais()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.juros_diarios(
            ...     codigo_modalidade="204101", cnpj8=["27098060", "00000000"],
            ...     data_inicio="2024-01-01", data_fim="2024-12-31",
            ... )
        """

    @coleta(scrapers.ScraperBcbJurosMensais)
    def juros_mensais(self):
        """As taxas de juros mensais do financiamento imobiliário, por instituição financeira.

        O financiamento imobiliário não tem taxa diária. Os meses de ``data_inicio`` e de ``data_fim`` entram
        inteiros.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.juros_mensais(data_inicio="2024-01-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperBcbJurosModalidades)
    def juros_modalidades(self):
        """As modalidades de crédito com taxa de juros publicada.

        Traz os códigos que ``bcb.juros_diarios()`` recebe em ``codigo_modalidade`` e ``codigo_segmento``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.juros_modalidades(tipo_modalidade="D")
        """

    @coleta(scrapers.ScraperBcbJurosPeriodos)
    def juros_periodos(self):
        """Os períodos com taxa de juros publicada.

        São as janelas de cinco dias úteis das taxas diárias e os meses das mensais.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.juros_periodos(tipo_modalidade="D", data_inicio="2024-01-01")
        """
