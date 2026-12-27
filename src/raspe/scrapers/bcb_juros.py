"""Taxas de juros por instituição financeira do Banco Central (serviço ``taxaJuros`` do Olinda).

Quatro tabelas:

- ``raspe.bcb_juros_diarios()``: a taxa média de cada instituição por modalidade, em janelas de cinco dias úteis;
- ``raspe.bcb_juros_mensais()``: a taxa média mensal do financiamento imobiliário, que não tem taxa diária;
- ``raspe.bcb_juros_modalidades()``: os códigos das modalidades e dos segmentos;
- ``raspe.bcb_juros_periodos()``: as janelas e os meses com taxa publicada.

Exemplo:
    >>> import raspe
    >>> df = raspe.bcb_juros_diarios().raspar(
    ...     codigo_modalidade="204101", instituicao_financeira=["DIGIO", "BCO DO BRASIL"],
    ...     data_inicio="2024-01-01", data_fim="2024-03-31",
    ... )
"""

from typing import Any, ClassVar

from ..api_scraper import Rota
from ..exceptions import ValidationError
from ..olinda_scraper import OlindaAPIScraper
from ..schemas.bcb_juros import (
    InputBcbJurosDiarios,
    InputBcbJurosMensais,
    InputBcbJurosModalidades,
    InputBcbJurosPeriodos,
    OutputBcbJurosDiarios,
    OutputBcbJurosMensais,
    OutputBcbJurosModalidades,
    OutputBcbJurosPeriodos,
)

_INSTITUICAO = {
    'cnpj8': "cnpj8 eq {}",
    'instituicao_financeira': "contains(toupper(InstituicaoFinanceira),{})",
}


class _ScraperBcbJuros(OlindaAPIScraper):
    """Base das tabelas do serviço de taxas de juros."""

    servico: ClassVar[str] = "taxaJuros"
    versao: ClassVar[str] = "v2"


class ScraperBcbJurosDiarios(_ScraperBcbJuros):
    """Taxas de juros em janelas de cinco dias úteis (``/ConsultaUnificada``), uma linha por instituição.

    Regras da API, vistas ao vivo em 2026-12-27:

    - Há uma janela por dia útil, desde 2012-01-02: as janelas vizinhas se sobrepõem. O período de ``raspar()``
      filtra o primeiro dia da janela.
    - Um trimestre de todas as modalidades tem cerca de 48 mil linhas. A busca sem filtro, que baixaria a base
      inteira, é recusada.
    - O nome da instituição é o atual em todo o histórico (as taxas de 2015 do antigo CBSS vêm como ``BANCO
      DIGIO``).
    - ``/ConsultaUnificada`` traz também o financiamento imobiliário mensal (códigos que começam com 90), com as
      mesmas linhas de ``/TaxasJurosMensalPorMes`` (117 de 117 no primeiro trimestre de 2024). Aqui ele fica de
      fora, e sai em ``raspe.bcb_juros_mensais()``.
    - O endpoint só das taxas diárias (``/TaxasJurosDiariaPorInicioPeriodo``) respondeu HTTP 500 a toda consulta.
    """

    nome = "BCB_JUROS_DIARIOS"
    schema_entrada = InputBcbJurosDiarios
    schema_saida = OutputBcbJurosDiarios
    coluna_id = ('inicio_periodo', 'codigo_modalidade', 'codigo_segmento', 'cnpj8')
    rotas = {None: Rota(
        "/ConsultaUnificada",
        paginada=True,
        filtros={
            'data_inicio': "InicioPeriodo ge {}",
            'data_fim': "InicioPeriodo le {}",
            'codigo_modalidade': "codigoModalidade eq {}",
            'codigo_segmento': "codigoSegmento eq {}",
            **_INSTITUICAO,
        },
        fixos={
            '$filter': "not startswith(codigoModalidade,'90')",
            '$orderby': "InicioPeriodo,codigoModalidade,codigoSegmento,Posicao,cnpj8",
        },
    )}

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros e recusa a busca sem filtro.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados.

        Raises:
            ValidationError: Se algum parâmetro for inválido, ou se não vier nenhum.
        """
        kwargs = super()._validar_parametros(**kwargs)
        if all(valor is None for valor in kwargs.values()):
            raise ValidationError(
                f"{type(self).__name__}.raspar() precisa de ao menos um filtro: a base inteira tem milhões de linhas. "
                f"Filtros: {', '.join(kwargs)}."
            )
        return kwargs


class ScraperBcbJurosMensais(_ScraperBcbJuros):
    """Taxas de juros mensais do financiamento imobiliário (``/TaxasJurosMensalPorMes``), uma linha por instituição.

    A API não traz o código da modalidade nem o segmento, que é sempre pessoa física. O período vai à
    API em meses: ``data_inicio`` e ``data_fim`` em qualquer dia do mês o incluem inteiro.
    """

    nome = "BCB_JUROS_MENSAIS"
    schema_entrada = InputBcbJurosMensais
    schema_saida = OutputBcbJurosMensais
    coluna_id = ('ano_mes', 'modalidade', 'cnpj8')
    rotas = {None: Rota(
        "/TaxasJurosMensalPorMes",
        paginada=True,
        filtros={
            'data_inicio': "anoMes ge {}",
            'data_fim': "anoMes le {}",
            'modalidade': "Modalidade eq {}",
            **_INSTITUICAO,
        },
        fixos={'$orderby': "anoMes,Modalidade,Posicao,cnpj8"},
        formato_data="%Y-%m",
    )}


class ScraperBcbJurosModalidades(_ScraperBcbJuros):
    """Modalidades de crédito com taxa publicada (``/ParametrosConsulta``), uma linha por segmento."""

    nome = "BCB_JUROS_MODALIDADES"
    schema_entrada = InputBcbJurosModalidades
    schema_saida = OutputBcbJurosModalidades
    rotas = {None: Rota(
        "/ParametrosConsulta",
        filtros={'codigo_segmento': "codigoSegmento eq {}", 'tipo_modalidade': "tipoModalidade eq {}"},
    )}


class ScraperBcbJurosPeriodos(_ScraperBcbJuros):
    """Períodos com taxa publicada (``/ConsultaDatas``): as janelas de cinco dias úteis e os meses."""

    nome = "BCB_JUROS_PERIODOS"
    schema_entrada = InputBcbJurosPeriodos
    schema_saida = OutputBcbJurosPeriodos
    rotas = {None: Rota(
        "/ConsultaDatas",
        paginada=True,
        filtros={
            'data_inicio': "inicioPeriodo ge {}",
            'data_fim': "inicioPeriodo le {}",
            'tipo_modalidade': "tipoModalidade eq {}",
        },
        fixos={'$orderby': "inicioPeriodo,tipoModalidade"},
    )}
