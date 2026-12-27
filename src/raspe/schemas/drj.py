"""Schemas de ``raspe.drj().raspar()``: atos decisórios da Receita Federal."""

import re

from pydantic import Field, field_validator, model_validator

from ..utils import com_aspas_retas, montar_busca
from .base import AnoMixin, IntervaloDatasMixin, OutputBase, PaginasMixin, PesquisaComOperadoresMixin, TextoAparado


class InputDRJ(PaginasMixin, AnoMixin, IntervaloDatasMixin, PesquisaComOperadoresMixin):
    """Parâmetros de ``ScraperDRJ.raspar()``.

    ``data_inicio`` e ``data_fim`` (do mixin) filtram pela data do ato.
    """

    ano: int | None = Field(default=None, description="Ano do ato, com quatro dígitos.", examples=[2023])
    numero: TextoAparado = Field(
        default="", description="Número do ato, só com dígitos; vazio não filtra.", examples=["36883"]
    )
    tipo: TextoAparado = Field(
        default="",
        description="Tipo de ato, pelo nome que o portal usa; vazio não filtra.",
        examples=["Acórdão", "Solução de Consulta"],
    )
    unidade: TextoAparado = Field(
        default="",
        description=(
            "Unidade que decidiu, pela sigla ou pelo nome do portal; vazio não filtra. As delegacias têm duas "
            "séries de siglas: as por cidade (`DRJ/SPO`) e as numeradas (`DRJ08`)."
        ),
        examples=["DRJ08", "Coordenação-Geral de Tributação"],
    )
    assunto: TextoAparado = Field(
        default="",
        description="Assunto do ato, pelo nome ou pela sigla do portal; vazio não filtra.",
        examples=["IRPF", "Processo Administrativo Fiscal"],
    )

    @field_validator("pesquisa")
    @classmethod
    def _recusar_o_que_o_portal_nao_entende(cls, pesquisa: str | list[str]) -> str | list[str]:
        """Recusa a pontuação fora das aspas e a negação sozinha: o portal responde zero atos, sem erro."""
        for termo in [pesquisa] if isinstance(pesquisa, str) else pesquisa:
            montar_busca(termo, so_negacao=False)
            achada = re.search(r"[][{}:]", re.sub('"[^"]*"', "", com_aspas_retas(termo)))
            if achada:
                raise ValueError(
                    f"{achada[0]!r} na busca {termo!r} faz o portal responder zero atos; tire-o ou ponha o trecho "
                    "entre aspas."
                )
        return pesquisa

    @model_validator(mode="after")
    def _exigir_criterio(self) -> "InputDRJ":
        """Recusa a busca sem critério nenhum, a que o portal responde zero atos."""
        termos = [self.pesquisa] if isinstance(self.pesquisa, str) else self.pesquisa
        filtros = self.model_dump(exclude={"pesquisa", "paginas"}).values()
        if any(not termo.strip() for termo in termos) and not any(str(filtro or "").strip() for filtro in filtros):
            raise ValueError("informe 'pesquisa' ou ao menos um filtro: sem nenhum, o portal responde zero atos.")
        return self


class OutputDRJ(OutputBase):
    """Atos decisórios da Receita Federal (``atosdecisorios.receita.fazenda.gov.br``)."""

    id: int = Field(description="Identificador do ato no portal.", examples=[2720831])
    tipo: str = Field(description="Tipo do ato.", examples=["Acórdão"])
    unidade: str = Field(description="Sigla da unidade que decidiu.", examples=["DRJ08"])
    numero: str = Field(
        description="Número do ato, que se repete entre unidades e anos.", examples=["36883"]
    )
    data_ato: str = Field(description="Data do ato, em YYYY-MM-DD.", examples=["2023-03-22"])
    ementa: str = Field(
        description="Ementa inteira, com o assunto e o período de apuração, sem as marcas de HTML.",
        examples=["Assunto: Processo Administrativo Fiscal"],
    )
