"""Schemas de ``raspe.camara().raspar()``: legislação federal na busca da Câmara."""

from pydantic import Field

from .base import AnoMixin, OutputBase, PaginasMixin, PesquisaOpcionalMixin


class InputCamara(PaginasMixin, AnoMixin, PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperCamaraDeputados.raspar()``."""

    ano: int | None = Field(default=None, description="Ano da norma, com quatro dígitos.", examples=[2023])
    tipo_materia: str = Field(
        default="",
        description="Tipo de norma, escrito como no filtro da busca da Câmara; vazio não filtra.",
        examples=["Lei Ordinária"],
    )


class OutputCamara(OutputBase):
    """Normas na busca de legislação da Câmara dos Deputados."""

    link: str = Field(
        description="Endereço da norma no portal da Câmara.",
        examples=[
            "https://www2.camara.leg.br/legin/fed/decret/1910-1919/"
            "decreto-8332-3-novembro-1910-498462-norma-pe.html"
        ],
    )
    titulo: str = Field(
        description="Tipo, número e data da norma.",
        examples=["Decreto nº 8.332, de 3 de Novembro de 1910"],
    )
    ementa: str | None = Field(
        description="Ementa da norma, ou nulo quando o portal não a traz.",
        examples=["Approva o Codigo do Processo Civil e Commercial do Distrito Federal"],
    )
    situacao: str | None = Field(
        description="Situação da norma, ou nulo quando o portal não a preenche.",
        examples=["Revogada"],
    )
