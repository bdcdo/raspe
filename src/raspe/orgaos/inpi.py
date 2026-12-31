"""INPI (Instituto Nacional da Propriedade Industrial)."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class INPI(Orgao):
    """INPI, o Instituto Nacional da Propriedade Industrial: os pedidos de patente e de marca, de 2000 em diante.

    As coletas leem as tabelas dos microdados anuais (BADEPI), e ``no_pedido`` liga umas às outras. Cada tabela é
    baixada inteira na primeira busca e fica num cache local (``~/.cache/raspe``, ou a pasta da opção
    ``pasta_cache``), sem o CPF, que o INPI publica mascarado.
    """

    @coleta(scrapers.ScraperINPIPatentes)
    def patentes(self):
        """Os pedidos de patente, um por linha, com o título e as datas de depósito e de entrada no INPI.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes(ano_inicio=2010, ano_fim=2013)
        """

    @coleta(scrapers.ScraperINPIPatentesDepositantes)
    def patentes_depositantes(self):
        """Os depositantes dos pedidos de patente, com o nome, o domicílio e o CNPJ.

        O nome vem também nas pessoas físicas, mas o documento delas fica fora.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes_depositantes(nome="universidade federal", uf="MG")
        """

    @coleta(scrapers.ScraperINPIPatentesInventores)
    def patentes_inventores(self):
        """Os inventores dos pedidos de patente, com o nome e o domicílio.

        São pessoas físicas: o CPF, que o INPI mascara, fica fora.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes_inventores(no_pedido="102012000290")
        """

    @coleta(scrapers.ScraperINPIPatentesDespachos)
    def patentes_despachos(self):
        """Os despachos dos pedidos de patente na Revista da Propriedade Industrial (RPI).

        A concessão tem o código 16.1. Como só entram pedidos feitos desde 2000, faltam concessões nos
        primeiros anos.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes_despachos(codigo_despacho="16.1", data_inicio="2020-01-01")
        """

    @coleta(scrapers.ScraperINPIPatentesIPC)
    def patentes_ipc(self):
        """As classificações (IPC) dos pedidos de patente, uma por linha, com o campo tecnológico.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes_ipc(ipc="A61K")
        """

    @coleta(scrapers.ScraperINPIPatentesPCT)
    def patentes_pct(self):
        """Os pedidos de patente que vieram pelo PCT, com o número e as datas do pedido internacional.

        Dispensa filtro.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes_pct()
        """

    @coleta(scrapers.ScraperINPIPatentesPrioridades)
    def patentes_prioridades(self):
        """As prioridades unionistas dos pedidos de patente: o número e o país do pedido de origem.

        A data não vem na base. Dispensa filtro.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.patentes_prioridades()
        """

    @coleta(scrapers.ScraperINPIMarcas)
    def marcas(self):
        """Os pedidos de registro de marca, um por linha, com o nome, a natureza, a apresentação e as datas.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.marcas(ano_inicio=2024, titulo="café")
        """

    @coleta(scrapers.ScraperINPIMarcasDepositantes)
    def marcas_depositantes(self):
        """Os depositantes dos pedidos de marca, com o nome, o domicílio e o CNPJ.

        O nome vem também nas pessoas físicas, mas o documento delas fica fora.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.marcas_depositantes(nome="sociedade esportiva palmeiras")
        """

    @coleta(scrapers.ScraperINPIMarcasDespachos)
    def marcas_despachos(self):
        """Os despachos dos pedidos de marca na RPI, só com o código, sem a descrição.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.marcas_despachos(data_inicio="2025-01-01", data_fim="2025-01-31")
        """

    @coleta(scrapers.ScraperINPIMarcasClasses)
    def marcas_classes(self):
        """As classes de Nice dos pedidos de marca, uma por linha, com a edição da classificação e a situação.

        Examples:
            >>> inpi = raspe.scraper("inpi")
            >>> df = inpi.marcas_classes(classe_nice=41)
        """
