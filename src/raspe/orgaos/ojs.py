"""Revistas em Open Journal Systems (OJS)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class OJS(Orgao):
    """Revistas em Open Journal Systems (OJS), o sistema de muitas revistas acadêmicas brasileiras."""

    @coleta(scrapers.ScraperOJS)
    def artigos(self):
        """Os artigos de uma revista, por termo e período, com resumo, palavras-chave, DOI e link.

        Baixa os metadados da revista inteira pelo protocolo OAI-PMH, 100 artigos por pedido, e busca neles.
        A busca lê título, resumo e palavras-chave, em todos os idiomas, e não o texto do artigo. Outras
        buscas na mesma revista, com o mesmo objeto, não baixam nada de novo.

        Examples:
            >>> ojs = raspe.scraper("ojs")
            >>> rbccrim = "https://publicacoes.ibccrim.org.br/index.php/RBCCRIM"
            >>> df = ojs.artigos(revista=rbccrim, pesquisa="tráfico", data_inicio="2000-01-01")
            >>> todos = ojs.artigos(revista=rbccrim)
        """
