"""Schemas das taxas de juros por instituição financeira do Banco Central (serviço ``taxaJuros`` do Olinda).

Servem a ``raspe.bcb_juros_diarios()``, ``bcb_juros_mensais()``, ``bcb_juros_modalidades()`` e
``bcb_juros_periodos()``. O ``codigo_modalidade`` das taxas diárias é o da lista de modalidades.
"""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, TextoMaiusculo, campo_de_ids

#: Modalidades só com taxa mensal: ficam em ``raspe.bcb_juros_mensais()``, que as filtra pelo nome.
MODALIDADES_MENSAIS = {
    "903101": "Financiamento imobiliário com taxas de mercado - Prefixado",
    "903201": "Financiamento imobiliário com taxas de mercado - Pós-fixado referenciado em TR",
    "903203": "Financiamento imobiliário com taxas de mercado - Pós-fixado referenciado em IPCA",
    "905101": "Financiamento imobiliário com taxas reguladas - Prefixado",
    "905201": "Financiamento imobiliário com taxas reguladas - Pós-fixado referenciado em TR",
    "905203": "Financiamento imobiliário com taxas reguladas - Pós-fixado referenciado em IPCA",
}

ModalidadeMensal = Literal[
    "Financiamento imobiliário com taxas de mercado - Prefixado",
    "Financiamento imobiliário com taxas de mercado - Pós-fixado referenciado em TR",
    "Financiamento imobiliário com taxas de mercado - Pós-fixado referenciado em IPCA",
    "Financiamento imobiliário com taxas reguladas - Prefixado",
    "Financiamento imobiliário com taxas reguladas - Pós-fixado referenciado em TR",
    "Financiamento imobiliário com taxas reguladas - Pós-fixado referenciado em IPCA",
]


def _codigo_de_modalidade_diaria(codigo: str) -> str:
    """Recusa o que não é código de modalidade e as modalidades que só têm taxa mensal."""
    codigo = codigo.strip()
    if not re.fullmatch(r"\d{6,7}", codigo):
        raise ValueError(
            f"{codigo!r} não é código de modalidade (6 ou 7 dígitos, como '204101'); "
            "a lista está em raspe.bcb_juros_modalidades()."
        )
    if codigo in MODALIDADES_MENSAIS:
        raise ValueError(f"a modalidade {codigo!r} só tem taxa mensal: use raspe.bcb_juros_mensais().")
    return codigo


def _raiz_de_cnpj(cnpj8: str) -> str:
    """Recusa o que não são os 8 primeiros dígitos do CNPJ, que a API compararia por igualdade sem achar nada."""
    cnpj8 = cnpj8.strip()
    if not re.fullmatch(r"\d{8}", cnpj8):
        raise ValueError(f"{cnpj8!r} não é a raiz do CNPJ: são os 8 primeiros dígitos, com os zeros à esquerda.")
    return cnpj8


CodigoModalidadeDiaria = Annotated[str, AfterValidator(_codigo_de_modalidade_diaria)]
RaizCNPJ = Annotated[str, AfterValidator(_raiz_de_cnpj)]
CodigoSegmento = Literal["1", "2"]


class _InstituicaoMixin(InputBase):
    """Filtros de instituição das tabelas de taxas."""

    cnpj8: RaizCNPJ | list[RaizCNPJ] | None = campo_de_ids(
        "Raiz do CNPJ da instituição (8 dígitos, com os zeros à esquerda).", "27098060", numa_consulta=True
    )
    instituicao_financeira: TextoMaiusculo | list[TextoMaiusculo] | None = campo_de_ids(
        "Nome da instituição ou parte dele, sem contar a caixa. Os acentos contam (`ITAÚ` não acha `BCO ITAUCARD`), "
        "e o nome é o atual também nas taxas antigas.",
        "DIGIO", numa_consulta=True,
    )


class InputBcbJurosDiarios(_InstituicaoMixin, IntervaloDatasMixin):
    """Parâmetros de ``ScraperBcbJurosDiarios.raspar()``. O período filtra o início de cada janela."""

    codigo_modalidade: CodigoModalidadeDiaria | list[CodigoModalidadeDiaria] | None = campo_de_ids(
        "Modalidade de crédito, como o `codigo_modalidade` de `raspe.bcb_juros_modalidades()`.", "204101",
        numa_consulta=True,
    )
    codigo_segmento: CodigoSegmento | None = Field(
        default=None, description="Segmento: `1` é pessoa física, e `2`, pessoa jurídica.", examples=["1"]
    )


class InputBcbJurosMensais(_InstituicaoMixin, IntervaloDatasMixin):
    """Parâmetros de ``ScraperBcbJurosMensais.raspar()``. Os meses das duas datas entram inteiros."""

    modalidade: ModalidadeMensal | list[ModalidadeMensal] | None = Field(
        default=None,
        description="Modalidade de financiamento imobiliário, ou lista delas, numa consulta só.",
        examples=["Financiamento imobiliário com taxas de mercado - Prefixado"],
    )


class _TipoModalidadeMixin(InputBase):
    """Filtro das listas de modalidades e de períodos."""

    tipo_modalidade: Literal["D", "M"] | None = Field(
        default=None, description="`D` para as taxas diárias, e `M` para as mensais.", examples=["D"]
    )


class InputBcbJurosModalidades(_TipoModalidadeMixin):
    """Parâmetros de ``ScraperBcbJurosModalidades.raspar()``: sem filtro, todas as modalidades."""

    codigo_segmento: CodigoSegmento | None = Field(
        default=None, description="Segmento: `1` é pessoa física, e `2`, pessoa jurídica.", examples=["1"]
    )


class InputBcbJurosPeriodos(_TipoModalidadeMixin, IntervaloDatasMixin):
    """Parâmetros de ``ScraperBcbJurosPeriodos.raspar()``. O período filtra o início de cada janela."""


class _TipoModalidade(OutputRaiz):
    """Coluna comum às listas de modalidades e de períodos."""

    tipo_modalidade: str = Field(description="`D` para as taxas diárias, e `M` para as mensais.", examples=["D"])


class _Modalidade(OutputRaiz):
    """Colunas do segmento e da modalidade."""

    codigo_segmento: str = Field(
        description="Código do segmento (`1` é pessoa física, e `2`, pessoa jurídica).", examples=["1"]
    )
    segmento: str = Field(description="Segmento.", examples=["Pessoa Física"])
    codigo_modalidade: str = Field(description="Código da modalidade.", examples=["204101"])
    modalidade: str = Field(
        description="Nome da modalidade.", examples=["Cartão de crédito - rotativo total - Prefixado"]
    )


class _Taxa(OutputRaiz):
    """Colunas da instituição e da taxa, comuns às taxas diárias e às mensais."""

    posicao: int = Field(
        description="Posição da instituição na modalidade e no período, da menor para a maior taxa.", examples=[1]
    )
    instituicao_financeira: str = Field(
        description="Nome atual da instituição, também nas taxas antigas.", examples=["CAIXA ECONOMICA FEDERAL"]
    )
    taxa_juros_ao_mes: float = Field(
        description="Taxa média ao mês, em %, com os encargos fiscais e operacionais.", examples=[0.86]
    )
    taxa_juros_ao_ano: float = Field(description="Taxa média ao ano, em %.", examples=[10.43])
    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["00360305"])


class _Janela(OutputRaiz):
    """Janela de cinco dias úteis das taxas diárias."""

    inicio_periodo: str = Field(description="Primeiro dia da janela, em YYYY-MM-DD.", examples=["2017-06-01"])
    fim_periodo: str = Field(description="Último dia da janela, em YYYY-MM-DD.", examples=["2017-06-07"])


class OutputBcbJurosDiarios(_Taxa, _Modalidade, _Janela):
    """Taxa média de uma instituição numa modalidade e numa janela de cinco dias úteis (``/ConsultaUnificada``)."""


class _Mes(OutputRaiz):
    """Colunas do mês e da modalidade das taxas mensais."""

    ano_mes: str = Field(description="Mês, em YYYY-MM.", examples=["2024-01"])
    mes: str = Field(description="Mês, como o Banco Central o escreve.", examples=["Jan-2024"])
    modalidade: str = Field(
        description="Nome da modalidade.", examples=["Financiamento imobiliário com taxas de mercado - Prefixado"]
    )


class OutputBcbJurosMensais(_Taxa, _Mes):
    """Taxa média mensal de uma instituição no financiamento imobiliário (``/TaxasJurosMensalPorMes``)."""


class OutputBcbJurosModalidades(_TipoModalidade, _Modalidade):
    """Modalidades de crédito com taxa publicada (``/ParametrosConsulta``), uma linha por segmento."""


class OutputBcbJurosPeriodos(_TipoModalidade, _Janela):
    """Períodos com taxa publicada (``/ConsultaDatas``): as janelas diárias e os meses."""
