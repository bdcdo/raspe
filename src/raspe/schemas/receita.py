"""Schemas de ``raspe.receita().raspar()``: atos do portal de normas da Receita Federal."""

from pydantic import Field

from .base import AnoMixin, IntervaloDatasMixin, OutputBase, PaginasMixin, PesquisaOpcionalMixin


class InputReceita(PaginasMixin, AnoMixin, IntervaloDatasMixin, PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperReceita.raspar()``.

    ``data_inicio`` e ``data_fim`` (do mixin) filtram pela data de publicação do ato.
    """

    ano: int | None = Field(
        default=None,
        description=(
            "Ano do ato (o 2022 de IN RFB 2121/2022), com quatro dígitos. Pode não ser o ano de publicação, "
            "que se filtra com `data_inicio` e `data_fim`."
        ),
        examples=[2022],
    )
    numero: str = Field(
        default="",
        description="Número do ato, com ou sem ponto; vazio não filtra.",
        examples=["2121"],
    )
    tipo: str = Field(
        default="",
        description="Tipo de ato, pelo nome ou pela sigla que o portal usa; vazio não filtra.",
        examples=["Instrução Normativa", "IN"],
    )
    orgao: str = Field(
        default="",
        description=(
            "Sigla do órgão ou da unidade que editou o ato; vazio não filtra. A sigla que o portal dá a mais de "
            "um órgão (RFB, por exemplo) busca os atos de todos eles."
        ),
        examples=["RFB", "Cosit"],
    )
    apenas_vigentes: bool = Field(
        default=False,
        description="Se verdadeiro, traz só os atos vigentes na data da busca.",
        examples=[True],
    )


class OutputReceita(OutputBase):
    """Atos do portal de normas da Receita Federal (``normas.receita.fazenda.gov.br``)."""

    id: int = Field(description="Identificador do ato no portal.", examples=[113050])
    tipo: str = Field(description="Tipo do ato.", examples=["Instrução Normativa"])
    sigla_tipo: str = Field(description="Sigla do tipo do ato.", examples=["IN"])
    numero: str = Field(description="Número do ato.", examples=["1982"])
    ano: int = Field(
        description="Ano do ato, que pode diferir do ano de `data_publicacao`.",
        examples=[2020],
    )
    orgao: str = Field(
        description="Sigla do órgão que editou o ato; no ato conjunto, as siglas separadas por ponto e vírgula.",
        examples=["RFB"],
    )
    data_ato: str = Field(description="Data do ato, em YYYY-MM-DD.", examples=["2020-10-09"])
    data_publicacao: str = Field(description="Data de publicação do ato, em YYYY-MM-DD.", examples=["2020-10-13"])
    ementa: str = Field(
        description="Ementa do ato, sem as marcas de HTML.",
        examples=["Altera a Instrução Normativa RFB nº 1.702, de 21 de março de 2017"],
    )
    vigente: bool = Field(
        description="Se o ato estava vigente na data da coleta, segundo o portal.",
        examples=[True],
    )
    url: str = Field(
        description="Endereço da página do ato, com o texto integral.",
        examples=["https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/113050"],
    )
