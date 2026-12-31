"""CAPES (Coordenação de Aperfeiçoamento de Pessoal de Nível Superior)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Capes(Orgao):
    """CAPES, a Coordenação de Aperfeiçoamento de Pessoal de Nível Superior."""

    @coleta(scrapers.ScraperCapes)
    def periodicos(self):
        """Metadados de artigos do Portal de Periódicos da CAPES.

        Traz título, autores, ano, revista, DOI e outros metadados da base acadêmica que a
        CAPES indexa pelo OpenAlex.

        Examples:
            >>> capes = raspe.scraper("capes")
            >>> df = capes.periodicos(pesquisa="natjus")
            >>> df = capes.periodicos(pesquisa="natjus", idioma="Português", ano_inicio=2020, tipo="Artigo")
        """

    @coleta(scrapers.ScraperCapesDocentes)
    def docentes(self):
        """Os docentes da pós-graduação stricto sensu, de 2013 em diante.

        Uma linha por vínculo entre docente e programa em cada ano: para contar pessoas, use
        ``id_pessoa``. Sai dos arquivos anuais de dados abertos, que ficam num cache local
        (``~/.cache/raspe``, ou a pasta da opção ``pasta_cache``).

        Examples:
            >>> capes = raspe.scraper("capes")
            >>> df = capes.docentes(ano_inicio=2016, ano_fim=2016, area_avaliacao="direito")
        """
