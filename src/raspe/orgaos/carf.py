"""CARF (Conselho Administrativo de Recursos Fiscais)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Carf(Orgao):
    """CARF, o Conselho Administrativo de Recursos Fiscais, e os antigos Conselhos de Contribuintes."""

    @coleta(scrapers.ScraperCarf)
    def acordaos(self):
        """Os acórdãos do CARF, com a ementa e o texto da decisão.

        A base cobre também os antigos Conselhos de Contribuintes e a Câmara Superior de
        Recursos Fiscais. O PDF do inteiro teor sai de ``carf.inteiro_teor()``.

        Examples:
            >>> carf = raspe.scraper("carf")
            >>> df = carf.acordaos(pesquisa='"stock options"', data_fim="2023-04-20")
        """

    @coleta(scrapers.ScraperCarfInteiroTeor)
    def inteiro_teor(self):
        """O inteiro teor, em PDF, dos acórdãos do CARF.

        Uma linha por arquivo, com o PDF em bytes na coluna ``conteudo``, fora do invólucro em
        que o portal o entrega.

        Examples:
            >>> carf = raspe.scraper("carf")
            >>> acordaos = carf.acordaos(processo="10925.723207/2011-49")
            >>> df = carf.inteiro_teor(arquivo_pdf=list(acordaos["arquivo_pdf"].dropna()))
        """
