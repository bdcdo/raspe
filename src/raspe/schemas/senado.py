"""Schemas de ``raspe.senado().raspar()``: legislação federal na busca do Senado."""

from pydantic import Field

from .base import AnoMixin, OutputBase, PaginasMixin, PesquisaOpcionalMixin


class InputSenado(PaginasMixin, AnoMixin, PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperSenadoFederal.raspar()``."""

    ano: int | None = Field(default=None, description="Ano da norma, com quatro dígitos.", examples=[2023])
    tipo_materia: str = Field(
        default="",
        description='Tipo de norma, escrito como no filtro da busca do Senado ("sigla - nome"); vazio não filtra.',
        examples=["LEI - Lei"],
    )


class OutputSenado(OutputBase):
    """Normas na busca de legislação do Senado Federal. Cada linha é uma versão do texto de uma norma."""

    titulo: str = Field(
        description="Tipo, número e data da norma e, entre parênteses, a versão do texto.",
        examples=["Decreto nº 10.558 de 03/12/2020 (Publicação Original)"],
    )
    link_norma: str = Field(
        description="Endereço do texto da norma nessa versão.",
        examples=["https://legis.senado.leg.br/norma/32956034/publicacao/32957954"],
    )
    link_detalhes: str | None = Field(
        description="Endereço da ficha da norma, ou nulo quando o resultado não traz o botão da ficha.",
        examples=["https://legis.senado.leg.br/norma/32956034"],
    )
    ementa: str | None = Field(
        description="Ementa da norma, inteira (a página a mostra cortada quando é longa).",
        examples=["Institui o Comitê Interministerial de Doenças Raras."],
    )
    data_norma: str | None = Field(
        description="Data da norma, em DD/MM/AAAA.",
        examples=["03/12/2020"],
    )
    trecho: str | None = Field(
        description="Trecho do texto da norma que a busca mostra, em geral em volta do termo pesquisado.",
        examples=["Institui o Comitê Interministerial de Doenças Raras."],
    )
