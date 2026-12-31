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


class _ScraperBcbCnpj8(OlindaAPIScraper):
    """Base das tabelas em que a raiz do CNPJ sai como ``cnpj8``, o nome das tabelas de juros.

    Cada serviço dá um nome a ela, e o das tarifas por serviço a manda como número, sem os zeros à esquerda.
    """

    versao: ClassVar[str] = "v1"

    #: O campo da API com a raiz do CNPJ.
    CAMPO_CNPJ: ClassVar[str]

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com a raiz do CNPJ em ``cnpj8`` (8 dígitos) e o texto vazio como nulo.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro.
        """
        itens = [{campo: None if valor == "" else valor for campo, valor in item.items()}
                 for item in super()._itens(corpo)]
        for item in itens:
            cnpj = item.pop(self.CAMPO_CNPJ)
            item['cnpj8'] = None if cnpj is None else str(cnpj).zfill(8)
        return itens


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
    schema_entrada = InputBcbTarifasGrupos
    schema_saida = OutputBcbTarifasGrupos
    rotas = {None: Rota("/GruposConsolidados")}


class ScraperBcbTarifasGruposInstituicoes(_ScraperBcbCnpj8):
    """Instituições de um grupo (``/ListaInstituicoesDeGrupoConsolidado``)."""

    nome = "BCB_TARIFAS_GRUPOS_INSTITUICOES"
    servico: ClassVar[str] = "Informes_ListaTarifasPorInstituicaoFinanceira"
    schema_entrada = InputBcbTarifasGruposInstituicoes
    schema_saida = OutputBcbTarifasGruposInstituicoes
    rotas = {'codigo_grupo': Rota("/ListaInstituicoesDeGrupoConsolidado(CodigoGrupoConsolidado='{id}')")}
    CAMPO_CNPJ = 'Cnpj'


class ScraperBcbTarifasServicos(OlindaAPIScraper):
    """Serviços bancários com tarifa (``/ServicosBancarios``)."""

    nome = "BCB_TARIFAS_SERVICOS"
    servico: ClassVar[str] = "Informes_ListaTarifaPorValores"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbTarifasServicos
    schema_saida = OutputBcbTarifasServicos
    rotas = {None: Rota("/ServicosBancarios")}


class ScraperBcbTarifasPorServico(_ScraperBcbCnpj8):
    """Tarifa de um serviço em cada instituição (``/ListaTarifasPorValores``)."""

    nome = "BCB_TARIFAS_POR_SERVICO"
    servico: ClassVar[str] = "Informes_ListaTarifaPorValores"
    schema_entrada = InputBcbTarifasPorServico
    schema_saida = OutputBcbTarifasPorServico
    rotas = {'codigo_servico': Rota(
        "/ListaTarifasPorValores(CodigoGrupoConsolidado='{codigo_grupo}',CodigoServico='{id}')"
    )}
    parametros_ecoados = ('codigo_grupo',)
    CAMPO_CNPJ = 'Cnpj'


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


class ScraperBcbOuvidorias(_ScraperBcbCnpj8):
    """Ouvidoria de cada instituição (``/Ouvidorias``)."""

    nome = "BCB_OUVIDORIAS"
    servico: ClassVar[str] = "Informes_Ouvidorias"
    schema_entrada = InputBcbOuvidorias
    schema_saida = OutputBcbOuvidorias
    rotas = {None: Rota("/Ouvidorias", filtros={'cnpj8': "CNPJ eq {}", 'nome': "contains(toupper(Nome),{})"})}
    CAMPO_CNPJ = 'CNPJ'

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com ``WebSite`` como ``website``, e não ``web_site``."""
        itens = super()._itens(corpo)
        for item in itens:
            item['website'] = item.pop('WebSite')
        return itens


class ScraperBcbOuvidoriasRanking(_ScraperBcbCnpj8):
    """Ranking das ouvidorias num período (``/Relatorios``), publicado de 2017 a 2021."""

    nome = "BCB_OUVIDORIAS_RANKING"
    servico: ClassVar[str] = "RankingOuvidorias"
    schema_entrada = InputBcbOuvidoriasRanking
    schema_saida = OutputBcbOuvidoriasRanking
    rotas = {None: Rota("/Relatorios(Ano={ano},Periodo={periodo},TipoPeriodo='{tipo_periodo}')")}
    CAMPO_CNPJ = 'CnpjIf'

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Põe os dtypes como a base, com o tempo e as notas, que vêm em texto com vírgula, como número."""
        for coluna in ('tempo_medio_respostas', 'nota_prazo', 'nota_qualidade', 'nota_final'):
            df[coluna] = _ponto_decimal(df[coluna])
        return super()._tipar(df)


class ScraperBcbOuvidoriasRankingPeriodos(OlindaAPIScraper):
    """Períodos com ranking das ouvidorias (``/Periodos``)."""

    nome = "BCB_OUVIDORIAS_RANKING_PERIODOS"
    servico: ClassVar[str] = "RankingOuvidorias"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbOuvidoriasRankingPeriodos
    schema_saida = OutputBcbOuvidoriasRankingPeriodos
    rotas = {None: Rota("/Periodos")}
