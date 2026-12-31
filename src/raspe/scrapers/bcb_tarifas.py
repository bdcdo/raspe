"""Tarifas bancárias e ouvidorias das instituições, do Banco Central (serviços do Olinda).

Exemplo:
    >>> import raspe
    >>> bcb = raspe.scraper("bcb")
    >>> df = bcb.tarifas(cnpj8="00360305", pessoa="F")
    >>> ouvidorias = bcb.ouvidorias()
"""

from typing import Any, ClassVar

import pandas as pd

from ..api_scraper import Rota, _ponto_decimal
from ..olinda_scraper import OlindaAPIScraper, OlindaConfirmadoScraper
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


class _ScraperBcbTarifas(OlindaAPIScraper):
    """Base das tabelas deste módulo: o texto vazio vira nulo, e os campos de :attr:`RENOMEADOS` trocam de nome."""

    versao: ClassVar[str] = "v1"

    #: Campo da API -> nome no schema. Cada serviço dá um nome à raiz do CNPJ, que sai como ``cnpj8``, o nome das
    #: tabelas de juros.
    RENOMEADOS: ClassVar[dict[str, str]] = {}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com os nomes do schema e o ``cnpj8`` em 8 dígitos.

        O serviço das tarifas por serviço manda o CNPJ como número, sem os zeros à esquerda.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro.
        """
        itens = [{self.RENOMEADOS.get(campo, campo): None if valor == "" else valor for campo, valor in item.items()}
                 for item in super()._itens(corpo)]
        for item in itens:
            if item.get('cnpj8') is not None:
                item['cnpj8'] = str(item['cnpj8']).zfill(8)
        return itens


class ScraperBcbTarifas(_ScraperBcbTarifas):
    """Tarifas de uma instituição (``/ListaTarifasPorInstituicaoFinanceira``)."""

    nome = "BCB_TARIFAS"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    schema_entrada = InputBcbTarifas
    schema_saida = OutputBcbTarifas
    rotas = {'cnpj8': Rota("/ListaTarifasPorInstituicaoFinanceira(PessoaFisicaOuJuridica='{pessoa}',CNPJ='{id}')")}
    parametros_ecoados = ('pessoa',)


class ScraperBcbTarifasGrupos(_ScraperBcbTarifas, OlindaConfirmadoScraper):
    """Grupos de instituições das tabelas de tarifas (``/GruposConsolidados``).

    Os três serviços de tarifas publicam a mesma lista de 15 grupos (conferido em 2026-12-31).
    """

    nome = "BCB_TARIFAS_GRUPOS"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    schema_entrada = InputBcbTarifasGrupos
    schema_saida = OutputBcbTarifasGrupos
    rotas = {None: Rota("/GruposConsolidados")}


class ScraperBcbTarifasGruposInstituicoes(_ScraperBcbTarifas):
    """Instituições de um grupo (``/ListaInstituicoesDeGrupoConsolidado``)."""

    nome = "BCB_TARIFAS_GRUPOS_INSTITUICOES"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    schema_entrada = InputBcbTarifasGruposInstituicoes
    schema_saida = OutputBcbTarifasGruposInstituicoes
    rotas = {'codigo_grupo': Rota("/ListaInstituicoesDeGrupoConsolidado(CodigoGrupoConsolidado='{id}')")}
    RENOMEADOS = {'Cnpj': 'cnpj8'}


class ScraperBcbTarifasServicos(_ScraperBcbTarifas, OlindaConfirmadoScraper):
    """Serviços bancários com tarifa (``/ServicosBancarios``)."""

    nome = "BCB_TARIFAS_SERVICOS"
    servico: ClassVar[str] = "Informes_ListaTarifaPorValores"
    schema_entrada = InputBcbTarifasServicos
    schema_saida = OutputBcbTarifasServicos
    rotas = {None: Rota("/ServicosBancarios")}


class ScraperBcbTarifasPorServico(_ScraperBcbTarifas):
    """Tarifa de um serviço em cada instituição (``/ListaTarifasPorValores``)."""

    nome = "BCB_TARIFAS_POR_SERVICO"
    servico: ClassVar[str] = "Informes_ListaTarifaPorValores"
    schema_entrada = InputBcbTarifasPorServico
    schema_saida = OutputBcbTarifasPorServico
    rotas = {'codigo_servico': Rota(
        "/ListaTarifasPorValores(CodigoGrupoConsolidado='{codigo_grupo}',CodigoServico='{id}')"
    )}
    parametros_ecoados = ('codigo_grupo',)
    RENOMEADOS = {'Cnpj': 'cnpj8'}


class ScraperBcbTarifasValores(_ScraperBcbTarifas):
    """Menor, maior e média das tarifas de cada serviço num grupo (``/ListaValoresServicoBancario``).

    A média do serviço 1101 nos bancos privados (3135,93) é a soma das tarifas de ``bcb.tarifas_por_servico()``
    dividida pelas 116 instituições, 37 delas com 0 e sem valor informado (conferido em 2026-12-31).
    """

    nome = "BCB_TARIFAS_VALORES"
    servico: ClassVar[str] = "Informes_ListaValoresDeServicoBancario"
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


class ScraperBcbOuvidorias(_ScraperBcbTarifas, OlindaConfirmadoScraper):
    """Ouvidoria de cada instituição (``/Ouvidorias``)."""

    nome = "BCB_OUVIDORIAS"
    servico: ClassVar[str] = "Informes_Ouvidorias"
    schema_entrada = InputBcbOuvidorias
    schema_saida = OutputBcbOuvidorias
    rotas = {None: Rota("/Ouvidorias", filtros={'cnpj8': "CNPJ eq {}", 'nome': "contains(toupper(Nome),{})"})}
    RENOMEADOS = {'CNPJ': 'cnpj8', 'WebSite': 'website'}


class ScraperBcbOuvidoriasRanking(_ScraperBcbTarifas):
    """Ranking das ouvidorias num período (``/Relatorios``), publicado de 2017 a 2021."""

    nome = "BCB_OUVIDORIAS_RANKING"
    servico: ClassVar[str] = "RankingOuvidorias"
    schema_entrada = InputBcbOuvidoriasRanking
    schema_saida = OutputBcbOuvidoriasRanking
    rotas = {None: Rota("/Relatorios(Ano={ano},Periodo={periodo},TipoPeriodo='{tipo_periodo}')")}
    RENOMEADOS = {'CnpjIf': 'cnpj8'}

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Põe os dtypes como a base, com o tempo e as notas, que vêm em texto com vírgula, como número."""
        for coluna in ('tempo_medio_respostas', 'nota_prazo', 'nota_qualidade', 'nota_final'):
            df[coluna] = _ponto_decimal(df[coluna])
        return super()._tipar(df)


class ScraperBcbOuvidoriasRankingPeriodos(_ScraperBcbTarifas, OlindaConfirmadoScraper):
    """Períodos com ranking das ouvidorias (``/Periodos``)."""

    nome = "BCB_OUVIDORIAS_RANKING_PERIODOS"
    servico: ClassVar[str] = "RankingOuvidorias"
    schema_entrada = InputBcbOuvidoriasRankingPeriodos
    schema_saida = OutputBcbOuvidoriasRankingPeriodos
    rotas = {None: Rota("/Periodos")}
