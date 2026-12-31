"""Tarifas bancárias e ouvidorias das instituições, do Banco Central (serviços do Olinda).

Exemplo:
    >>> import raspe
    >>> bcb = raspe.scraper("bcb")
    >>> df = bcb.tarifas(cnpj8="00360305", pessoa="F")
    >>> ouvidorias = bcb.ouvidorias()
"""

from typing import Any, ClassVar

from ..api_scraper import Rota
from ..olinda_scraper import OlindaAPIScraper
from ..schemas.bcb_tarifas import (
    InputBcbOuvidorias,
    InputBcbOuvidoriasRanking,
    InputBcbOuvidoriasRankingPeriodos,
    InputBcbTarifas,
    InputBcbTarifasGrupos,
    InputBcbTarifasGruposInstituicoes,
    InputBcbTarifasPorServico,
    InputBcbTarifasServicos,
    InputBcbTarifasValores,
    OutputBcbOuvidorias,
    OutputBcbOuvidoriasRanking,
    OutputBcbOuvidoriasRankingPeriodos,
    OutputBcbTarifas,
    OutputBcbTarifasGrupos,
    OutputBcbTarifasGruposInstituicoes,
    OutputBcbTarifasPorServico,
    OutputBcbTarifasServicos,
    OutputBcbTarifasValores,
)


class ScraperBcbTarifas(OlindaAPIScraper):
    """Tarifas de uma instituição (``/ListaTarifasPorInstituicaoFinanceira``)."""

    nome = "BCB_TARIFAS"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbTarifas
    schema_saida = OutputBcbTarifas
    rotas = {'cnpj8': Rota("/ListaTarifasPorInstituicaoFinanceira(PessoaFisicaOuJuridica='{pessoa}',CNPJ='{id}')")}
    parametros_ecoados = ('pessoa',)


class ScraperBcbTarifasGrupos(OlindaAPIScraper):
    """Grupos de instituições das tabelas de tarifas (``/GruposConsolidados``).

    Os três serviços de tarifas publicam a mesma lista de 15 grupos (conferido em 2026-12-31).
    """

    nome = "BCB_TARIFAS_GRUPOS"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    schema_entrada = InputBcbTarifasGrupos
    schema_saida = OutputBcbTarifasGrupos
    rotas = {None: Rota("/GruposConsolidados")}


class ScraperBcbTarifasGruposInstituicoes(OlindaAPIScraper):
    """Instituições de um grupo (``/ListaInstituicoesDeGrupoConsolidado``)."""

    nome = "BCB_TARIFAS_GRUPOS_INSTITUICOES"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbTarifasGruposInstituicoes
    schema_saida = OutputBcbTarifasGruposInstituicoes
    rotas = {'codigo_grupo': Rota("/ListaInstituicoesDeGrupoConsolidado(CodigoGrupoConsolidado='{id}')")}
    RENOMEADOS = {'Cnpj': 'cnpj8'}


class ScraperBcbTarifasServicos(OlindaAPIScraper):
    """Serviços bancários com tarifa (``/ServicosBancarios``)."""

    nome = "BCB_TARIFAS_SERVICOS"
    servico: ClassVar[str] = "Informes_ListaTarifaPorValores"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    schema_entrada = InputBcbTarifasServicos
    schema_saida = OutputBcbTarifasServicos
    rotas = {None: Rota("/ServicosBancarios")}


class ScraperBcbTarifasPorServico(OlindaAPIScraper):
    """Tarifa de um serviço em cada instituição (``/ListaTarifasPorValores``)."""

    nome = "BCB_TARIFAS_POR_SERVICO"
    servico: ClassVar[str] = "Informes_ListaTarifaPorValores"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbTarifasPorServico
    schema_saida = OutputBcbTarifasPorServico
    rotas = {'codigo_servico': Rota(
        "/ListaTarifasPorValores(CodigoGrupoConsolidado='{codigo_grupo}',CodigoServico='{id}')"
    )}
    parametros_ecoados = ('codigo_grupo',)
    RENOMEADOS = {'Cnpj': 'cnpj8'}


class ScraperBcbTarifasValores(OlindaAPIScraper):
    """Menor, maior e média das tarifas de cada serviço num grupo (``/ListaValoresServicoBancario``).

    A média do serviço 1101 nos bancos privados (3135,93) é a soma das tarifas de ``bcb.tarifas_por_servico()``
    dividida pelas 116 instituições, 37 delas com 0 e sem valor informado (conferido em 2026-12-31).
    """

    nome = "BCB_TARIFAS_VALORES"
    servico: ClassVar[str] = "Informes_ListaValoresDeServicoBancario"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbTarifasValores
    schema_saida = OutputBcbTarifasValores
    rotas = {'codigo_grupo': Rota(
        "/ListaValoresServicoBancario(PessoaFisicaOuJuridica='{pessoa}',CodigoGrupoConsolidado='{id}')"
    )}
    parametros_ecoados = ('pessoa',)

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com a média nula onde o Banco Central não a calcula.

        Ela só existe na tarifa por evento. Na cobrada a cada 30 ou 360 dias, a API manda 0, até com o menor valor
        acima de 0.
        """
        itens = super()._itens(corpo)
        for item in itens:
            if item.get('ValorMaximo') and not item.get('ValorMedio'):
                item['ValorMedio'] = None
        return itens


class ScraperBcbOuvidorias(OlindaAPIScraper):
    """Ouvidoria de cada instituição (``/Ouvidorias``)."""

    nome = "BCB_OUVIDORIAS"
    servico: ClassVar[str] = "Informes_Ouvidorias"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    schema_entrada = InputBcbOuvidorias
    schema_saida = OutputBcbOuvidorias
    rotas = {None: Rota("/Ouvidorias", filtros={'cnpj8': "CNPJ eq {}", 'nome': "contains(toupper(Nome),{})"})}
    RENOMEADOS = {'CNPJ': 'cnpj8', 'WebSite': 'website'}


class ScraperBcbOuvidoriasRanking(OlindaAPIScraper):
    """Ranking das ouvidorias num período (``/Relatorios``), publicado de 2017 a 2021."""

    nome = "BCB_OUVIDORIAS_RANKING"
    servico: ClassVar[str] = "RankingOuvidorias"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbOuvidoriasRanking
    schema_saida = OutputBcbOuvidoriasRanking
    rotas = {None: Rota("/Relatorios(Ano={ano},Periodo={periodo},TipoPeriodo='{tipo_periodo}')")}
    RENOMEADOS = {'CnpjIf': 'cnpj8'}
    DECIMAL_COM_VIRGULA = True  # o tempo médio e as notas


class ScraperBcbOuvidoriasRankingPeriodos(OlindaAPIScraper):
    """Períodos com ranking das ouvidorias (``/Periodos``)."""

    nome = "BCB_OUVIDORIAS_RANKING_PERIODOS"
    servico: ClassVar[str] = "RankingOuvidorias"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    schema_entrada = InputBcbOuvidoriasRankingPeriodos
    schema_saida = OutputBcbOuvidoriasRankingPeriodos
    rotas = {None: Rota("/Periodos")}
