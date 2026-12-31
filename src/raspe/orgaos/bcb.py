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

    @coleta(scrapers.ScraperBcbPenalidades)
    def penalidades(self):
        """As penalidades aplicadas em processos administrativos sancionadores, com decisão desde 2013.

        Traz a decisão do Banco Central e, se houve recurso, a do Conselho de Recursos do Sistema Financeiro
        Nacional (CRSFN), com o tipo de penalidade, o valor da multa e a situação atual. O processo sem
        punição também é linha (``NÃO HOUVE PENALIDADE``): confira o tipo de penalidade nas duas instâncias antes
        de contar. O período filtra a decisão de 1ª instância. Sem filtro, vem a base inteira, num pedido só.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.penalidades(data_inicio="2024-01-01", data_fim="2024-12-31")
            >>> caixa = bcb.penalidades(cpf_cnpj="00.360.305/0001-04")
        """

    @coleta(scrapers.ScraperBcbInabilitados)
    def inabilitados(self):
        """As pessoas inabilitadas para cargos de administração em instituições supervisionadas.

        São as inabilitações em cumprimento; as já cumpridas, com decisão desde 2013, estão em
        ``bcb.penalidades()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.inabilitados()
        """

    @coleta(scrapers.ScraperBcbProibidos)
    def proibidos(self):
        """As pessoas proibidas de atuar no sistema financeiro, com a proibição em cumprimento.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.proibidos()
        """

    @coleta(scrapers.ScraperBcbMultas)
    def multas(self):
        """O número e o valor das multas do Banco Central por ano, fundamento legal e infração, desde 2020.

        São totais: a multa de cada pessoa em processo sancionador está em ``bcb.penalidades()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.multas(ano=2024)
        """

    @coleta(scrapers.ScraperBcbRegimesResolucao)
    def regimes_resolucao(self):
        """As instituições em regime de resolução, como a liquidação extrajudicial, e o responsável por cada um.

        A lista é a dos regimes em curso no dia da coleta: a API não guarda os encerrados.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.regimes_resolucao()
        """

    @coleta(scrapers.ScraperBcbProcessosAutorizacao)
    def processos_autorizacao(self):
        """Os pedidos de autorização para funcionar em aberto no fim de um mês.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.processos_autorizacao(mes="2026-11")
        """

    @coleta(scrapers.ScraperBcbProcessosAutorizacaoSituacao)
    def processos_autorizacao_situacao(self):
        """A situação atual de um processo de autorização e o setor em que ele está.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.processos_autorizacao_situacao(numero_pe=[319847, 319470])
        """

    @coleta(scrapers.ScraperBcbTarifas)
    def tarifas(self):
        """As tarifas que uma instituição cobra de pessoas físicas ou jurídicas, por serviço.

        É a tabela em vigor no dia da coleta, com o valor máximo e a data em que ele passou a valer.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tarifas(cnpj8=["00360305", "00000000"], pessoa="F")
        """

    @coleta(scrapers.ScraperBcbTarifasValores)
    def tarifas_valores(self):
        """O menor valor, o maior e a média das tarifas de cada serviço num grupo de instituições.

        O menor valor e a média contam como 0 a instituição que não informa a tarifa. Para uma média só das que
        informam, parta de ``bcb.tarifas_por_servico()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tarifas_valores(codigo_grupo="01", pessoa="F")
        """

    @coleta(scrapers.ScraperBcbTarifasPorServico)
    def tarifas_por_servico(self):
        """O valor que cada instituição cobra por um serviço.

        Sem ``codigo_grupo``, vêm todas as instituições. A que não informa valor vem com 0 e periodicidade ``-``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tarifas_por_servico(codigo_servico="1101", codigo_grupo="01")
        """

    @coleta(scrapers.ScraperBcbTarifasServicos)
    def tarifas_servicos(self):
        """Os serviços bancários com tarifa e o código de cada um.

        Traz os códigos que ``bcb.tarifas_por_servico()`` recebe em ``codigo_servico``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tarifas_servicos()
        """

    @coleta(scrapers.ScraperBcbTarifasGrupos)
    def tarifas_grupos(self):
        """Os grupos de instituições das tabelas de tarifas, como bancos privados e cooperativas de crédito.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tarifas_grupos()
        """

    @coleta(scrapers.ScraperBcbTarifasGruposInstituicoes)
    def tarifas_grupos_instituicoes(self):
        """As instituições de um grupo, com a raiz do CNPJ que ``bcb.tarifas()`` recebe.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tarifas_grupos_instituicoes(codigo_grupo="01")
        """

    @coleta(scrapers.ScraperBcbOuvidorias)
    def ouvidorias(self):
        """A ouvidoria de cada instituição, com o ouvidor, o telefone e a página.

        Sem filtro, vem a lista inteira, num pedido só.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.ouvidorias()
            >>> caixa = bcb.ouvidorias(cnpj8="00360305")
        """

    @coleta(scrapers.ScraperBcbOuvidoriasRanking)
    def ouvidorias_ranking(self):
        """O ranking de qualidade das ouvidorias num período, publicado de 2017 a 2021.

        Os períodos publicados estão em ``bcb.ouvidorias_ranking_periodos()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.ouvidorias_ranking(ano=2021, periodo=[1, 2, 3, 4])
        """

    @coleta(scrapers.ScraperBcbOuvidoriasRankingPeriodos)
    def ouvidorias_ranking_periodos(self):
        """Os períodos com ranking das ouvidorias.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.ouvidorias_ranking_periodos()
        """

    @coleta(scrapers.ScraperBcbInstituicoes)
    def instituicoes(self):
        """As instituições em funcionamento, com o endereço e o contato da sede.

        Sem ``tipo``, vêm os bancos, as sociedades (financeiras, corretoras, instituições de pagamento e outras), as
        administradoras de consórcio e as cooperativas de crédito, num pedido por lista.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.instituicoes()
            >>> bancos = bcb.instituicoes(tipo="BancoComMultCE", uf="SP")
        """

    @coleta(scrapers.ScraperBcbInstituicoesDominios)
    def instituicoes_dominios(self):
        """Os domínios de internet das instituições, com o titular do registro.

        Serve para conferir se um site é mesmo da instituição. A que não tem domínio verificado também é linha.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.instituicoes_dominios()
        """

    @coleta(scrapers.ScraperBcbTomadoresBaas)
    def tomadores_baas(self):
        """As empresas que oferecem serviços financeiros por meio de uma instituição (*banking as a service*).

        Traz os contratos vigentes e os encerrados, com o início e o fim.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.tomadores_baas()
        """

    @coleta(scrapers.ScraperBcbCorrespondentes)
    def correspondentes(self):
        """Os pontos de atendimento dos correspondentes bancários, com a instituição contratante e os serviços.

        Sem filtro, vem a lista inteira (mais de 200 mil linhas) num pedido só.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.correspondentes(cnpj_contratante="00360305", uf="AC")
        """

    @coleta(scrapers.ScraperBcbAgencias)
    def agencias(self):
        """As agências bancárias, com o endereço e o início do funcionamento.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.agencias(municipio_ibge="3550308")
        """

    @coleta(scrapers.ScraperBcbPostosAtendimento)
    def postos_atendimento(self):
        """Os postos de atendimento das instituições, como os bancários e os das cooperativas.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.postos_atendimento(uf="AC")
        """

    @coleta(scrapers.ScraperBcbPostosEletronicos)
    def postos_eletronicos(self):
        """Os postos de atendimento eletrônico, com o endereço e a instituição assistida.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.postos_eletronicos(uf="AC")
        """

    @coleta(scrapers.ScraperBcbConsorciosFiliais)
    def consorcios_filiais(self):
        """As filiais das administradoras de consórcio.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.consorcios_filiais()
        """

    @coleta(scrapers.ScraperBcbEntidades)
    def entidades(self):
        """As entidades supervisionadas como estavam num dia, com a situação: em atividade, em liquidação, encerrada.

        É o cadastro histórico: o mesmo CNPJ em duas datas mostra se a situação mudou. Inclui as já encerradas:
        para só as que funcionam hoje, use ``bcb.instituicoes()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.entidades(data="2026-11-30")
            >>> historico = bcb.entidades(data=["2020-12-31", "2026-11-30"], cnpj8="00000000")
        """

    @coleta(scrapers.ScraperBcbEntidadesCooperativas)
    def entidades_cooperativas(self):
        """As cooperativas de crédito como estavam num dia, com a situação, a classe e a categoria.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.entidades_cooperativas(data="2026-11-30")
        """

    @coleta(scrapers.ScraperBcbEntidadesReferencias)
    def entidades_referencias(self):
        """Os códigos das colunas de ``bcb.entidades()`` e de ``bcb.entidades_cooperativas()``.

        Examples:
            >>> bcb = raspe.scraper("bcb")
            >>> df = bcb.entidades_referencias(tabela="TipoSituacaoPessoaJuridica")
        """
