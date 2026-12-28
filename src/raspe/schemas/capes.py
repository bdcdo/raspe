"""Schemas de ``raspe.capes().raspar()``: metadados do Portal de Periódicos da CAPES."""

from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, model_validator

from .base import OutputBase, PaginasMixin, PesquisaObrigatoriaMixin, na_grafia_do_portal

# As opções dos filtros laterais do buscador, que só mostra as presentes no resultado: esta é a união das
# buscas por ``*`` (74.881.361 registros) e por ``saúde`` (29.075.264), em 2026-12-28. O portal não avisa do
# valor que não conhece: volta vazio.
OpcoesIdioma = Literal[
    "", "Africâner", "Albanês", "Alemão", "Basco", "Bretão", "Búlgaro", "Catalão", "Chinês", "Coreano", "Croata",
    "Dinamarquês", "Eslovaco", "Esloveno", "Espanhol", "Esperanto", "Estoniano", "Finlandês", "Francês", "Galego",
    "Galês", "Grego", "Hebraico", "Hindi", "Holandês", "Húngaro", "Indonésio", "Inglês", "Islandês", "Italiano",
    "Iídiche", "Japonês", "Latim", "Letão", "Lituano", "Macedônio", "Malaio", "Malayalam", "Malgaxe", "Mongol",
    "Múltiplos", "Norueguês", "Norueguês (Nynorsk)", "Não Identificado", "Persa", "Polonês", "Português", "Romeno",
    "Russo", "Somali", "Sueco", "Suaíli", "Sérvio", "Tagalog", "Tailandês", "Tcheco", "Turco", "Ucraniano", "Urdu",
    "Vietnamita", "Árabe",
]
OpcoesTipo = Literal[
    "", "Artigo", "Base", "Capítulo de livro", "Carta", "Conjunto de dados", "Dissertação", "Editorial",
    "Entrada de Referência", "Errata", "Livro", "Materiais Suplementares", "Norma", "Outro", "Periodico", "Pré-print",
    "Relatório", "Revisão", "Revisão por Pares",
]
IdiomaDoPortal = Annotated[OpcoesIdioma, BeforeValidator(na_grafia_do_portal(OpcoesIdioma))]
TipoDoPortal = Annotated[OpcoesTipo, BeforeValidator(na_grafia_do_portal(OpcoesTipo))]

# Primeiro ano que o filtro aceita. O portal monta um gráfico com todos os anos do intervalo e dá erro 500 no
# que começa em 1000; no que começa em 1800, responde (visto ao vivo em 2026-12-28).
PRIMEIRO_ANO = 1800


class InputCapes(PaginasMixin, PesquisaObrigatoriaMixin):
    """Parâmetros de ``ScraperCapes.raspar()``."""

    idioma: IdiomaDoPortal = Field(
        default="",
        description=(
            "Idioma do registro, sem contar caixa e acentos; vazio não filtra. Os poucos registros sem idioma no "
            "portal ficam de fora de qualquer idioma, e `Não Identificado` é uma das opções."
        ),
        examples=["Português"],
    )
    tipo: TipoDoPortal = Field(
        default="",
        description="Tipo do registro, como na coluna `tipo`, sem contar caixa e acentos; vazio não filtra.",
        examples=["Artigo"],
    )
    ano_inicio: int | None = Field(
        default=None,
        ge=PRIMEIRO_ANO,
        le=2100,
        description=f"Primeiro ano de publicação, a partir de {PRIMEIRO_ANO}.",
        examples=[2015],
    )
    ano_fim: int | None = Field(
        default=None,
        ge=PRIMEIRO_ANO,
        le=2100,
        description=f"Último ano de publicação, incluído. Sem `ano_inicio`, a busca começa em {PRIMEIRO_ANO}.",
        examples=[2020],
    )
    acesso_aberto: bool | None = Field(
        default=None,
        description="`True` traz só os registros de acesso aberto, e `False`, só os demais; sem valor, não filtra.",
        examples=[True],
    )
    producao_nacional: bool | None = Field(
        default=None,
        description=(
            "`True` traz só a produção nacional, e `False`, só a que o portal marca como não nacional; sem valor, "
            "não filtra. O registro sem essa marca fica fora dos dois."
        ),
        examples=[True],
    )
    revisado_por_pares: bool | None = Field(
        default=None,
        description="`True` traz só os revisados por pares, e `False`, só os demais; sem valor, não filtra.",
        examples=[True],
    )

    @model_validator(mode="after")
    def _anos_em_ordem(self) -> "InputCapes":
        """Recusa o período invertido."""
        self._recusar_invertido("ano_inicio", "ano_fim")
        return self


class OutputCapes(OutputBase):
    """Registros bibliográficos do buscador do Portal de Periódicos da CAPES.

    Campos que o card não traz chegam como texto vazio, não como nulo.
    """

    id: str = Field(description="Identificador do registro, o mesmo do OpenAlex.", examples=["W4387465478"])
    tipo: str = Field(description="Tipo do registro.", examples=["Artigo"])
    titulo: str = Field(
        description="Título do registro.",
        examples=["Judicialização de produtos à base de canabidiol no Brasil: uma análise de 2019 a 2022"],
    )
    link: str = Field(
        description="Endereço da página de detalhes no portal da CAPES.",
        examples=[
            "https://www.periodicos.capes.gov.br/index.php/acervo/buscador.html"
            "?task=detalhes&source=digital&id=W4387465478"
        ],
    )
    autores: str = Field(
        description="Autores separados por `; `.",
        examples=["Ronaldo Portela; Daniel Marques Mota; Paulo José Gonçalves Ferreira"],
    )
    ano: str = Field(description="Ano de publicação, com quatro dígitos, ou vazio.", examples=["2023"])
    revista: str = Field(description="Periódico em que o registro saiu.", examples=["Cadernos de Saúde Pública"])
    instituicao: str = Field(
        description="Instituição informada no card, ou vazio quando o card não traz instituição.",
        examples=["Escola Nacional de Saúde Pública, Fundação Oswaldo Cruz"],
    )
    topicos: str = Field(
        description="Tópico de pesquisa atribuído ao registro.", examples=["Cannabis and Cannabinoid Research"]
    )
    resumo: str = Field(
        description="Trechos do resumo que o buscador destaca, não o resumo inteiro.",
        # Recorte sem o termo destacado: o espaço em volta do <b> depende de como
        # o parser junta os nós de texto, e o exemplo não deve depender disso.
        examples=["... the Center for Technical Support of the Judiciary"],
    )
    doi: str = Field(description="DOI, sem o prefixo `https://doi.org/`.", examples=["10.1590/0102-311xpt024723"])
    link_editor: str = Field(
        description="Endereço do DOI na editora.", examples=["https://doi.org/10.1590/0102-311xpt024723"]
    )
    acesso_aberto: bool = Field(description="O card traz o selo de acesso aberto.", examples=[True])
    producao_nacional: bool = Field(description="O card traz o selo de produção nacional.", examples=[True])
    revisado_por_pares: bool = Field(description="O card traz o selo de revisão por pares.", examples=[True])
