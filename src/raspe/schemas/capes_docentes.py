"""Schemas de ``raspe.capes_docentes()``: docentes da pós-graduação, dos dados abertos da CAPES."""

from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, model_validator

from .base import InputBase, OutputRaiz, TextoAparado, na_grafia_do_portal

Categoria = Literal["", "Permanente", "Colaborador", "Visitante"]
UF = Literal[
    "", "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE", "PI", "PR",
    "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
]


class InputCapesDocentes(InputBase):
    """Parâmetros de ``ScraperCapesDocentes.raspar()``."""

    ano_inicio: int = Field(
        ge=2013,
        description="Primeiro ano, de 2013 em diante. Obrigatório: cada ano é um arquivo de uns 50 MB a baixar.",
        examples=[2016],
    )
    ano_fim: int | None = Field(
        default=None, ge=2013, description="Último ano, incluído; sem ele, vai até o último publicado.", examples=[2016]
    )
    area_avaliacao: TextoAparado = Field(
        default="",
        description="Parte do nome da área de avaliação, sem contar caixa e acentos; vazio não filtra.",
        examples=["direito"],
    )
    instituicao: TextoAparado = Field(
        default="",
        description="Sigla da instituição do programa, inteira, ou palavras seguidas do nome dela; vazio não filtra.",
        examples=["USP", "universidade federal"],
    )
    uf: Annotated[UF, BeforeValidator(na_grafia_do_portal(UF))] = Field(
        default="", description="Sigla da UF do programa; vazio não filtra.", examples=["SP"]
    )
    categoria: Annotated[Categoria, BeforeValidator(na_grafia_do_portal(Categoria))] = Field(
        default="",
        description="Categoria do docente no programa: `Permanente`, `Colaborador` ou `Visitante`; vazio não filtra.",
        examples=["Permanente"],
    )

    @model_validator(mode="after")
    def _anos_em_ordem(self) -> "InputCapesDocentes":
        """Recusa o período invertido."""
        self._recusar_invertido("ano_inicio", "ano_fim")
        return self


class OutputCapesDocentes(OutputRaiz):
    """Vínculos entre docente e programa de pós-graduação, um por linha.

    O docente de dois programas sai em duas linhas: para contar pessoas, use ``id_pessoa``. As colunas têm o nome
    do arquivo da CAPES, em minúsculas.
    """

    an_base: int = Field(description="Ano a que o vínculo se refere, o do arquivo.", examples=[2016])
    cd_area_avaliacao: str = Field(description="Código da área de avaliação.", examples=["26"])
    nm_area_avaliacao: str = Field(description="Área de avaliação do programa na CAPES.", examples=["DIREITO"])
    nm_grande_area_conhecimento: str = Field(
        description="Grande área do conhecimento do programa.", examples=["CIÊNCIAS SOCIAIS APLICADAS"]
    )
    nm_area_conhecimento: str = Field(description="Área do conhecimento do programa.", examples=["DIREITO"])
    cd_programa_ies: str = Field(description="Código do programa na CAPES.", examples=["12008010002P5"])
    nm_programa_ies: str = Field(description="Nome do programa.", examples=["DIREITO AMBIENTAL"])
    nm_grau_programa: str = Field(description="Graus que o programa oferece.", examples=["MESTRADO"])
    nm_modalidade_programa: str = Field(description="Modalidade: ACADÊMICO ou PROFISSIONAL.", examples=["ACADÊMICO"])
    cd_conceito_programa: str = Field(description="Conceito do programa, de 1 a 7, ou A.", examples=["3"])
    cd_entidade_capes: str = Field(description="Código da instituição do programa na CAPES.", examples=["12008010"])
    cd_entidade_emec: str | None = Field(
        description="Código da instituição do programa no e-MEC, quando informado.", examples=["3172"]
    )
    sg_entidade_ensino: str = Field(description="Sigla da instituição do programa.", examples=["UEA"])
    nm_entidade_ensino: str = Field(
        description="Instituição do programa.", examples=["UNIVERSIDADE DO ESTADO DO AMAZONAS"]
    )
    ds_dependencia_administrativa: str = Field(description="PÚBLICA ou PRIVADA.", examples=["PÚBLICA"])
    cs_status_juridico: str = Field(
        description="Esfera da instituição: FEDERAL, ESTADUAL, MUNICIPAL, PARTICULAR ou ESTRANGEIRA.",
        examples=["ESTADUAL"],
    )
    nm_municipio_programa_ies: str = Field(description="Município do programa.", examples=["MANAUS"])
    sg_uf_programa: str = Field(description="UF do programa; no único do exterior visto (2024), IT19.", examples=["AM"])
    nm_regiao: str = Field(description="Região do programa.", examples=["NORTE"])
    id_pessoa: int = Field(
        description="Identificador do docente na CAPES, o mesmo nos vários programas do ano.", examples=[1000005]
    )
    nm_docente: str = Field(description="Nome do docente.", examples=["DOCENTE FICTÍCIO 5"])
    an_nascimento_docente: int | None = Field(description="Ano de nascimento.", examples=[1970])
    ds_faixa_etaria: str | None = Field(description="Faixa etária no ano do arquivo.", examples=["45 A 49 ANOS"])
    ds_tipo_nacionalidade_docente: str | None = Field(description="BRASILEIRO ou ESTRANGEIRO.", examples=["BRASILEIRO"])
    nm_pais_nacionalidade_docente: str | None = Field(description="País de nacionalidade.", examples=["BRASIL"])
    ds_categoria_docente: str = Field(
        description="Categoria no programa: PERMANENTE, COLABORADOR ou VISITANTE.", examples=["PERMANENTE"]
    )
    ds_tipo_vinculo_docente_ies: str | None = Field(
        description="Vínculo com a instituição.", examples=["SERVIDOR PÚBLICO"]
    )
    ds_regime_trabalho: str | None = Field(description="Regime de trabalho.", examples=["INTEGRAL"])
    cd_cat_bolsa_produtividade: str | None = Field(
        description="Nível da bolsa de produtividade do CNPq; `NA` quando não há.", examples=["NA"]
    )
    in_doutor: str | None = Field(description="Se o docente tem doutorado: S ou N.", examples=["S"])
    an_titulacao: int | None = Field(description="Ano da titulação.", examples=[2000])
    nm_grau_titulacao: str | None = Field(description="Grau da titulação.", examples=["DOUTORADO"])
    cd_area_basica_titulacao: str | None = Field(description="Código da área da titulação.", examples=["60100001"])
    nm_area_basica_titulacao: str | None = Field(description="Área da titulação.", examples=["DIREITO"])
    sg_ies_titulacao: str | None = Field(
        description="Sigla da instituição que titulou, quando informada.", examples=["USP"]
    )
    nm_ies_titulacao: str | None = Field(description="Instituição que titulou.", examples=["UNIVERSIDADE DE SÃO PAULO"])
    nm_pais_ies_titulacao: str | None = Field(description="País da instituição que titulou.", examples=["BRASIL"])
    id_add_foto_programa: int = Field(
        description="Identificador do programa na versão dos dados do ano.", examples=[60174]
    )
    id_add_foto_programa_ies: int = Field(
        description="Identificador do programa e da instituição na versão dos dados do ano.", examples=[124381]
    )
    ds_clientela_quadrienal_2017: str | None = Field(
        description="Situação do programa na avaliação quadrienal de 2017; nula de 2017 em diante.",
        examples=["AVALIAÇÃO"],
    )
