"""Schemas de ``raspe.camara_proposicoes().raspar()``: proposições na API de Dados Abertos da Câmara."""

from pydantic import Field

from raspe.utils import API_CAMARA

from .base import (
    AnoMixin,
    AutoriaMixin,
    IntervaloDatasMixin,
    OutputBase,
    OutputRaiz,
    PaginasMixin,
    PesquisaOpcionalMixin,
    TextoAparado,
    TextoMaiusculo,
)


class InputCamaraProposicoes(
    PaginasMixin, AnoMixin, IntervaloDatasMixin, AutoriaMixin, PesquisaOpcionalMixin
):
    """Parâmetros de ``ScraperCamaraProposicoes.raspar()``.

    ``data_inicio`` e ``data_fim`` (do mixin) filtram pela data de apresentação da proposição.
    """

    ano: int | None = Field(
        default=None,
        description=(
            "Ano da identificação da proposição (o 2020 de PL 696/2020), com quatro dígitos. Pode não ser o ano "
            "de apresentação, que se filtra com `data_inicio` e `data_fim`."
        ),
        examples=[2020],
    )
    sigla_tipo: TextoMaiusculo = Field(
        default="",
        description="Sigla do tipo de proposição; não diferencia maiúsculas, e vazio não filtra.",
        examples=["PL", "PEC"],
    )
    sigla_partido_autor: TextoAparado = Field(
        default="",
        description=(
            "Sigla do partido de algum dos autores; várias separadas por vírgula somam os resultados. "
            "Vazio não filtra."
        ),
        examples=["PT", "PT,PSOL"],
    )
    sigla_uf_autor: TextoMaiusculo = Field(
        default="",
        description=(
            "Sigla da UF pela qual algum dos autores foi eleito; várias separadas por vírgula somam os "
            "resultados. Vazio não filtra."
        ),
        examples=["SP", "PE,SP"],
    )
    cod_tema: int | None = Field(
        default=None,
        ge=1,
        description=(
            "Código da área temática da proposição, da lista em "
            "`dadosabertos.camara.leg.br/api/v2/referencias/proposicoes/codTema` (56 é Saúde)."
        ),
        examples=[56],
    )


class _Proposicao(OutputRaiz):
    """Campos de uma proposição comuns à lista (``/proposicoes``) e ao detalhe (``/proposicoes/{id}``)."""

    id: int = Field(description="Identificador da proposição na Câmara.", examples=[2239462])
    uri: str = Field(
        description="Endereço da proposição na API, que devolve os detalhes dela.",
        examples=[f"{API_CAMARA}/proposicoes/2239462"],
    )
    sigla_tipo: str = Field(description="Sigla do tipo de proposição.", examples=["PL"])
    cod_tipo: int = Field(description="Código numérico do tipo de proposição.", examples=[139])
    numero: int = Field(description="Número da proposição.", examples=[696])
    ano: int = Field(
        description="Ano da identificação da proposição, que pode diferir do ano de `data_apresentacao`.",
        examples=[2020],
    )
    ementa: str = Field(
        description="Ementa da proposição.",
        examples=["Dispõe sobre o uso da telemedicina durante a crise causada pelo coronavírus"],
    )
    data_apresentacao: str = Field(
        description="Data e hora de apresentação, em ISO 8601 sem fuso, como a API devolve.",
        examples=["2020-03-18T10:54"],
    )


class OutputCamaraProposicoes(OutputBase, _Proposicao):
    """Proposições da API de Dados Abertos da Câmara dos Deputados (``/proposicoes``)."""
