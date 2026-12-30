"""Receita Federal."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Receita(Orgao):
    """Receita Federal: o portal de normas e os atos decisórios das Delegacias de Julgamento (DRJ)."""

    @coleta(scrapers.ScraperReceita)
    def normas(self):
        """Atos do portal de normas da Receita Federal.

        Busca instruções normativas, portarias, atos declaratórios, soluções de
        consulta e os demais atos da Receita, inclusive os revogados.

        Examples:
            >>> receita = raspe.scraper("receita")
            >>> df = receita.normas(pesquisa="drawback", tipo="IN", ano=2022)
        """

    @coleta(scrapers.ScraperReceitaTextos)
    def normas_textos(self):
        """O texto integral dos atos do portal de normas da Receita Federal.

        Cada ato traz o texto original, o compilado (última redação) e o anotado
        (todas as redações, com as anotações do portal).

        Examples:
            >>> receita = raspe.scraper("receita")
            >>> atos = receita.normas(pesquisa="drawback", ano=2020)
            >>> df = receita.normas_textos(id_ato=list(atos["id"]))
        """

    @coleta(scrapers.ScraperReceitaRelacoes)
    def normas_relacoes(self):
        """As relações entre atos do portal de normas da Receita Federal.

        Traz os atos que cada ato altera, revoga ou retifica, e os que o alteram,
        revogam ou retificam.

        Examples:
            >>> receita = raspe.scraper("receita")
            >>> df = receita.normas_relacoes(id_ato=[15453, 113050])
        """

    @coleta(scrapers.ScraperDRJ)
    def decisoes_drj(self):
        """Os atos decisórios da Receita Federal, como os acórdãos das DRJ.

        Busca as ementas dos acórdãos das Delegacias de Julgamento, das câmaras e turmas
        recursais e do CEJUL, das decisões e das soluções de consulta e de divergência. O
        inteiro teor não vem, porque o portal pede captcha para abrir cada ato.

        Examples:
            >>> receita = raspe.scraper("receita")
            >>> df = receita.decisoes_drj(pesquisa='"stock options"', data_fim="2023-04-18")
        """
