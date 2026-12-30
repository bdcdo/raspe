"""IBAMA (Instituto Brasileiro do Meio Ambiente e dos Recursos Naturais Renováveis)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Ibama(Orgao):
    """IBAMA, o Instituto Brasileiro do Meio Ambiente e dos Recursos Naturais Renováveis."""

    @coleta(scrapers.ScraperIbamaAutos)
    def autos(self):
        """Os autos de infração do IBAMA desde 1977, pela camada de dados abertos do PAMGIA.

        São os dados de cada auto, com o número do processo, e não os documentos do processo. O nome e o
        CPF de pessoas físicas ficam de fora; o nome e o CNPJ de empresas vêm.

        Examples:
            >>> ibama = raspe.scraper("ibama")
            >>> df = ibama.autos(pesquisa="carvão", uf="BA", data_inicio="2024-01-01")
            >>> tudo = ibama.autos(base_inteira=True)
        """
