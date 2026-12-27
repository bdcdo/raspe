"""Schemas de ``raspe.cade_atas().raspar()``: processos julgados nas sessões do Tribunal do Cade."""

from typing import Any

from pydantic import Field

from .base import IntervaloDatasMixin, OutputRaiz


class InputCadeAtas(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCadeAtas.raspar()``. O período filtra a data da sessão."""

    atualizar: bool = Field(
        default=False,
        description="Se verdadeiro, pede de novo as listas de sessões, mesmo que as do cache ainda valham.",
        examples=[True],
    )


class OutputCadeAtas(OutputRaiz):
    """Um processo numa sessão de julgamento do Cade; o mesmo processo volta em cada sessão que o examinou."""

    data_sessao: str = Field(description="Data da sessão, em YYYY-MM-DD.", examples=["2026-03-18"])
    sessao: str = Field(description="Nome da sessão no site.", examples=["262ª Sessão Ordinária"])
    item: int | None = Field(
        description="Número do processo na pauta; nulo se a ata não o numera.", examples=[1]
    )
    classe: str = Field(
        description="Tipo do processo ou do recurso, como a ata o escreve.",
        examples=["Processo Administrativo", "Recurso Voluntário"],
    )
    processo: str = Field(description="Número do processo no SEI.", examples=["08700.003251/2017-17"])
    partes: list[dict[str, Any]] = Field(
        description=(
            "Partes e advogados, na ordem da ata: cada item tem `papel` (`Representados`, `Advogados`...) e `nomes`, o "
            "texto corrido com os nomes."
        ),
        examples=[
            [{"papel": "Requerente", "nomes": "Sindicato Nacional da Indústria de Produtos de Cimento - Sinaprocim."}]
        ],
    )
    relator: str | None = Field(description="Relator, como a ata o escreve.", examples=["Conselheira Paula Azevedo"])
    decisao: str | None = Field(
        description=(
            "A decisão do Plenário, como a ata a escreve. Nulo se a ata não a traz, como no julgamento adiado ou "
            "suspenso por pedido de vista: nesse caso, votos e multas que apareçam em `texto` não são a decisão."
        ),
        examples=["O Plenário, por unanimidade, homologou a proposta de compromisso de cessação de conduta"],
    )
    texto: str = Field(
        description="Texto inteiro do processo na ata, com votos, sustentações orais, multas e decisão.",
        examples=["1. Processo Administrativo nº 08700.003251/2017-17"],
    )
    url_ata: str = Field(
        description="Endereço do PDF da ata.",
        examples=[
            "https://cdn.cade.gov.br/Portal/assuntos/sessoes/sessoes-de-julgamento/2026/262/Atas%20262%202026.pdf"
        ],
    )
    arquivo_ata: str = Field(description="Caminho do PDF da ata no cache.", examples=["~/.cache/raspe/cade/ata.pdf"])
