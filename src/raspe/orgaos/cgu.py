"""CGU (Controladoria-Geral da União)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class CGU(Orgao):
    """CGU, a Controladoria-Geral da União: os pedidos de acesso à informação e os recursos do Fala.BR.

    As quatro coletas leem os arquivos anuais de dados abertos. Eles ficam num cache local (``~/.cache/raspe``, ou
    a pasta da opção ``pasta_cache``), sem os dados dos solicitantes que a CGU publica junto.
    """

    @coleta(scrapers.ScraperCGUPedidos)
    def pedidos(self):
        """Todos os pedidos de acesso à informação do Fala.BR, sem os textos, de 2012 em diante.

        O motivo da negativa está em ``especificacao_decisao``. Desde 2020 há também pedidos a
        órgãos estaduais e municipais: para a série federal, filtre ``esfera``.

        Examples:
            >>> cgu = raspe.scraper("cgu")
            >>> df = cgu.pedidos(data_inicio="2012-01-01", data_fim="2016-12-31")
        """

    @coleta(scrapers.ScraperCGURecursos)
    def recursos(self):
        """Todos os recursos e reclamações do Fala.BR, sem os textos, de 2012 em diante.

        O filtro ``orgao`` procura o órgão que recebeu o pedido, e não o que julgou o recurso.

        Examples:
            >>> cgu = raspe.scraper("cgu")
            >>> df = cgu.recursos(data_inicio="2016-01-01", data_fim="2016-12-31", orgao="inss")
        """

    @coleta(scrapers.ScraperCGUPedidosTextos)
    def pedidos_textos(self):
        """Os pedidos da Busca LAI, com o texto do pedido e da resposta, de 2015 em diante.

        São parte do total de ``cgu.pedidos()``, e o arquivo de um ano tem de 48 MB (2015) a 92 MB
        (2025). Os textos podem trazer dados pessoais que a CGU não tirou.

        Examples:
            >>> cgu = raspe.scraper("cgu")
            >>> df = cgu.pedidos_textos(data_inicio="2024-01-01", data_fim="2024-03-31")
        """

    @coleta(scrapers.ScraperCGURecursosTextos)
    def recursos_textos(self):
        """Os recursos da Busca LAI, com o texto do recurso e da resposta, de 2015 em diante.

        Lê o mesmo arquivo de ``cgu.pedidos_textos()``: quem já baixou um não baixa de novo.

        Examples:
            >>> cgu = raspe.scraper("cgu")
            >>> df = cgu.recursos_textos(data_inicio="2024-01-01", data_fim="2024-03-31")
        """
