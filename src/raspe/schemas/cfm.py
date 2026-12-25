"""Schemas de ``raspe.cfm().raspar()``: normas do CFM e dos CRMs."""

from typing import Annotated, ClassVar, Literal

from pydantic import BeforeValidator, Field

from .base import AnoMixin, OutputBase, PaginasMixin, PesquisaOpcionalMixin


def _em_maiusculas(valor: object) -> object:
    """Apara e passa o texto para maiúsculas antes da checagem do ``Literal``; o resto passa como veio."""
    return valor.strip().upper() if isinstance(valor, str) else valor


# As opções dos filtros do formulário do portal. Ele diferencia a caixa e não avisa do valor que não conhece:
# uf=df volta vazia, e revogada=n ou revogada=sim voltam sem filtro (visto ao vivo em 2026-12-25). Diferente dos
# Literal estritos das APIs, estes passam o texto para maiúsculas antes, como o TextoMaiusculo que substituem.
UFDoPortal = Annotated[
    Literal[
        "", "BR", "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE",
        "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
    ],
    BeforeValidator(_em_maiusculas),
]
RevogacaoNoPortal = Annotated[Literal["", "S", "N", "U"], BeforeValidator(_em_maiusculas)]


class InputCFM(PaginasMixin, AnoMixin, PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperCFM.raspar()``."""

    aliases_deprecados: ClassVar[dict[str, str]] = {"texto": "pesquisa"}

    uf: UFDoPortal = Field(
        default="", description="Sigla da UF do CRM, ou BR para o próprio CFM; vazio busca em todos.", examples=["DF"]
    )
    revogada: RevogacaoNoPortal = Field(
        default="",
        description="Situação da norma: S (revogada), N (em vigor) ou U (suspensa); vazio não filtra.",
        examples=["N"],
    )
    numero: str = Field(default="", description="Número da norma.", examples=["2350"])
    ano: int | None = Field(default=None, description="Ano da norma, com quatro dígitos.", examples=[2023])


class OutputCFM(OutputBase):
    """Normas do Conselho Federal de Medicina e dos Conselhos Regionais.

    Campos que o card não traz chegam como texto vazio.
    """

    tipo: str = Field(
        description="Tipo da norma (Resolução, Parecer, Emenda, Norma ou Decisão).", examples=["Resolução"]
    )
    uf: str = Field(description="UF do conselho que emitiu a norma.", examples=["DF"])
    numero_ano: str = Field(description="Número e ano da norma, como `número/ano`.", examples=["2350/2023"])
    situacao: str = Field(description="Situação da norma.", examples=["Em vigor"])
    ementa: str = Field(
        description="Ementa da norma.", examples=["Define diretrizes para atendimento de doenças raras no SUS."]
    )
    link: str = Field(
        description="Endereço do texto da norma, como o portal o devolve.", examples=["/normas/2350-2023.pdf"]
    )
