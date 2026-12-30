"""Schemas de ``bdtd.teses()``: teses e dissertações da BDTD, do IBICT."""

import re
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, model_validator

from .base import OutputBase, PaginasMixin, PesquisaComOperadoresMixin, na_grafia_do_portal

CampoDaBusca = Literal["todos", "titulo", "autor", "assunto"]
TipoDeTrabalho = Literal["", "Tese", "Dissertação"]


class InputBDTD(PaginasMixin, PesquisaComOperadoresMixin):
    """Parâmetros de ``ScraperBDTD.raspar()``."""

    campo: CampoDaBusca = Field(
        default="todos",
        description=(
            "Onde procurar `pesquisa`: `todos` (os metadados: título, resumo, assunto, autor e outros, e não o texto "
            "do trabalho), `titulo`, `autor` ou `assunto`."
        ),
        examples=["titulo"],
    )
    tipo: Annotated[TipoDeTrabalho, BeforeValidator(na_grafia_do_portal(TipoDeTrabalho))] = Field(
        default="", description="`Tese` ou `Dissertação`, sem contar caixa e acentos; vazio traz as duas.",
        examples=["Tese"],
    )
    ano_inicio: int | None = Field(
        default=None, ge=1000, le=9999, description="Primeiro ano de publicação.", examples=[2004]
    )
    ano_fim: int | None = Field(
        default=None, ge=1000, le=9999, description="Último ano de publicação, incluído.", examples=[2014]
    )

    @classmethod
    def _conferir_termo(cls, termo: str) -> None:
        """Recusa também o termo sem letra nem número: ``*`` ou ``-`` trariam a base inteira."""
        super()._conferir_termo(termo)
        if termo.strip() and not re.search(r'\w', termo):
            raise ValueError(f"a busca {termo!r} não tem nenhuma palavra.")

    @model_validator(mode="after")
    def _conferir_busca(self) -> "InputBDTD":
        """Recusa o período invertido e a busca sem critério, que traria a base inteira."""
        self._recusar_invertido("ano_inicio", "ano_fim")
        self._exigir_criterio("sem eles, a BDTD devolve a base inteira, com mais de um milhão de trabalhos.", "campo")
        return self


class OutputBDTD(OutputBase):
    """Teses e dissertações da BDTD, uma por linha.

    O mesmo trabalho sai em mais de uma linha quando mais de um repositório o informa, com ``id`` diferente.
    """

    id: str = Field(
        description="Identificador do registro na BDTD.", examples=["PUC_MINS_e572c6e973f3a6d5a2f95e9e26d03d54"]
    )
    tipo: str = Field(description="`Tese` ou `Dissertação`.", examples=["Tese", "Dissertação"])
    titulo: str | None = Field(
        description="Título do trabalho, quando informado.", examples=["O ensino jurídico na pós-modernidade"]
    )
    autor: str | None = Field(description="Autor, com o sobrenome na frente.", examples=["Ferreira, Mateus de Moura"])
    orientador: str | None = Field(
        description="Orientadores, separados por `; `. Nulo se o repositório não os identifica como tais.",
        examples=["Andrade, Vera Regina Pereira de"],
    )
    coorientador: str | None = Field(
        description="Coorientadores, separados por `; `, quando o repositório os informa.",
        examples=["Schiocchet, Taysa"],
    )
    ano: int | None = Field(description="Ano de publicação.", examples=[2013])
    instituicao: str | None = Field(
        description="Instituição do repositório de origem.",
        examples=["Pontifícia Universidade Católica de Minas Gerais (PUC Minas)"],
    )
    sigla_instituicao: str | None = Field(
        description="Sigla da instituição na BDTD.", examples=["PUC_MINS"]
    )
    programa: str | None = Field(
        description="Programa de pós-graduação, quando o repositório o informa.",
        examples=["Programa de Estudos Pós-Graduados em Educação: Currículo"],
    )
    assuntos: str | None = Field(
        description="Assuntos, separados por `; `.",
        examples=["Direito -; Educação; Extensão universitária"],
    )
    idioma: str | None = Field(
        description="Idioma, no código de três letras da BDTD; mais de um, separados por `; `.", examples=["por"]
    )
    resumo: str | None = Field(
        description="Resumo, ou a nota que o repositório pôs no lugar dele.",
        examples=[
            "Dissertação (mestrado) - Universidade Federal de Santa Catarina, Centro de Ciências Jurídicas, "
            "Programa de Pós-Graduação em Direito, Florianópolis, 2014."
        ],
    )
    link: str | None = Field(
        description="Endereço do trabalho no repositório de origem.",
        examples=["http://bib.pucminas.br/teses/Direito_FerreiraMM_1.pdf"],
    )
    outros_links: str | None = Field(
        description="Os demais endereços do trabalho, separados por espaço.",
        examples=["http://repositorio.unb.br/handle/10482/2671"],
    )
