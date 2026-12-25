"""Schemas da folha de pagamento e das horas extras do Senado (API de Dados Abertos Administrativos).

Servem a ``raspe.senado_remuneracoes()`` (a remuneração de cada pessoa na folha de um mês) e a
``raspe.senado_horas_extras()`` (as horas extras pagas num mês).

A API escreve os valores como texto com vírgula decimal (``"11.018,24"``), no JSON e no CSV; as
tabelas os devolvem como número.
"""

from typing import Annotated, Any, Literal

from pydantic import Field

from .base import AnoMixin, FormatoCsvMixin, OutputRaiz, campo_de_ids

Mes = Annotated[int, Field(ge=1, le=12)]
GrupoDaFolha = Literal["servidores", "servidores/pensionistas"]

# ---------------------------------------------------------------- entradas


class _FolhaMensal(AnoMixin, FormatoCsvMixin):
    """O mês da folha, em ``ano`` e ``mes``, os dois obrigatórios, e o formato."""

    ano: int | None = Field(
        default=None,
        description=(
            "Ano do pagamento, obrigatório, um por vez. A série começa em janeiro de 2013; o mês sem dados (anterior a "
            "ela, futuro) sai vazio."
        ),
        examples=[2026],
    )
    mes: Mes | list[Mes] = campo_de_ids(
        "Mês do pagamento, de 1 a 12 (`list(range(1, 13))` traz o ano inteiro).", 11, obrigatorio=True
    )


class InputSenadoRemuneracoes(_FolhaMensal):
    """Parâmetros de ``ScraperSenadoRemuneracoes.raspar()``: o mês, o grupo e o formato."""

    grupo: GrupoDaFolha = Field(
        default="servidores",
        description=(
            "Rota da folha, como a API a escreve no caminho: `servidores` ou `servidores/pensionistas`. Em 24/12/2026, "
            "a API devolvia nas duas a mesma folha, a dos servidores, e a busca avisa quando isso acontece."
        ),
        examples=["servidores"],
    )


class InputSenadoHorasExtras(_FolhaMensal):
    """Parâmetros de ``ScraperSenadoHorasExtras.raspar()``: o mês do pagamento e o formato."""


# ---------------------------------------------------------------- saídas


class OutputSenadoRemuneracoes(OutputRaiz):
    """Remunerações da folha do Senado num mês (``/servidores/remuneracoes/{ano}/{mes}``).

    Uma linha por pessoa e tipo de folha. Os valores são em reais, com os descontos negativos. Os campos que
    podem faltar na resposta são os que a documentação da API não prevê na folha de pensionistas.
    """

    grupo: str = Field(description="Rota pedida em `grupo`.", examples=["servidores"])
    sequencial: int = Field(
        description=(
            "Código da pessoa na folha, o mesmo de um mês para outro. Não é o `sequencial` do cadastro de servidores "
            "nem o das horas extras: a folha só cruza com eles pelo nome."
        ),
        examples=[2240769],
    )
    nome: str = Field(description="Nome da pessoa.", examples=["SERVIDOR 1"])
    mes: int = Field(description="Mês da folha.", examples=[11])
    ano: int = Field(description="Ano da folha.", examples=[2026])
    tipo_folha: str = Field(description="Tipo da folha: Normal ou Suplementar.", examples=["Suplementar"])
    remuneracao_basica: float | None = Field(description="Remuneração básica, em reais.", examples=[11018.24])
    vantagens_pessoais: float | None = Field(description="Vantagens pessoais, em reais.", examples=[269.83])
    funcao_comissionada: float | None = Field(description="Função ou cargo em comissão, em reais.", examples=[0.0])
    gratificacao_natalina: float | None = Field(
        description="Gratificação natalina (13º salário), em reais.", examples=[5937.09]
    )
    horas_extras: float | None = Field(default=None, description="Horas extras, em reais.", examples=[0.0])
    outras_eventuais: float | None = Field(
        default=None, description="Outras remunerações eventuais, em reais.", examples=[0.0]
    )
    abono_permanencia: float | None = Field(default=None, description="Abono de permanência, em reais.", examples=[0.0])
    reversao_teto_constitucional: float | None = Field(
        description="Desconto do que passa do teto constitucional, em reais.", examples=[0.0]
    )
    imposto_renda: float | None = Field(description="Desconto do imposto de renda, em reais.", examples=[0.0])
    previdencia: float | None = Field(description="Desconto da previdência, em reais.", examples=[-407.83])
    faltas: float | None = Field(default=None, description="Desconto de faltas, em reais.", examples=[0.0])
    remuneracao_liquida: float | None = Field(
        description="Remuneração líquida, em reais, sem as diárias, os auxílios e as vantagens indenizatórias.",
        examples=[16817.33],
    )
    diarias: float | None = Field(default=None, description="Diárias, em reais.", examples=[0.0])
    auxilios: float | None = Field(default=None, description="Auxílios, em reais.", examples=[0.0])
    vantagens_indenizatorias: float | None = Field(description="Vantagens indenizatórias, em reais.", examples=[0.0])


class OutputSenadoHorasExtras(OutputRaiz):
    """Horas extras pagas num mês (``/servidores/horas-extras/{ano}/{mes}``).

    Uma linha por pagamento: um servidor e um mês de prestação.
    """

    sequencial: int = Field(
        description="Código do servidor, o `sequencial` do cadastro de servidores (e não o da folha).",
        examples=[3633225],
    )
    nome: str = Field(description="Nome do servidor.", examples=["SERVIDOR 1"])
    valor_total: float | None = Field(
        description="Valor pago pelas horas do mês de prestação, em reais; negativo quando é acerto.",
        examples=[1331.12],
    )
    mes_ano_prestacao: str = Field(description="Mês em que as horas foram feitas (MM/AAAA).", examples=["10/2026"])
    mes_ano_pagamento: str = Field(description="Mês do pagamento, o pedido (MM/AAAA).", examples=["11/2026"])
    horas_extras: list[dict[str, Any]] = Field(
        description=(
            "As horas de cada dia: `dia` (DD/MM/AAAA), `quantidade` (`02h00`) e `setor_prestacao` (`sigla`, `nome`)."
        ),
        examples=[
            [
                {
                    "dia": "15/10/2026",
                    "quantidade": "02h00",
                    "setor_prestacao": {
                        "sigla": "GSVENEZI", "nome": "Gabinete do Senador Veneziano Vital do Rêgo",
                    },
                }
            ]
        ],
    )
