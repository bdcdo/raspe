"""Schemas das resoluções da Anatel (``raspe.scraper("anatel")``)."""

from typing import Annotated, Literal

from pydantic import BeforeValidator, Field

from .base import (
    AnoMixin,
    InputBase,
    OutputBase,
    OutputRaiz,
    PesquisaLocalMixin,
    TextoAparado,
    campo_de_ids,
    na_grafia_do_portal,
)

Situacao = Literal["", "Vigente", "Revogada"]


class InputAnatel(AnoMixin, PesquisaLocalMixin):
    """Parâmetros de ``anatel.normas()``. Sem nenhum, vêm todas as resoluções."""

    pesquisa: str | list[str] = Field(
        default="",
        description=(
            "Palavras do título, da ementa, do tema ou das palavras-chave, ou lista de buscas. A resolução precisa "
            "trazer todas; entre aspas, o trecho exato. Aceita `OR`, `NOT` (ou `-termo`) e parênteses. "
            "Não diferencia maiúsculas nem acentos, acha também parte de palavra e não lê o texto da norma. Vazio "
            "busca só pelos demais filtros."
        ),
        examples=["direitos do consumidor", ['"banda larga"', "satélite"]],
    )
    numero: int | None = Field(default=None, ge=1, description="Número da resolução.", examples=[717])
    ano: int | None = Field(
        default=None, description="Ano da resolução (o da data dela, e não o da publicação).", examples=[2019]
    )
    situacao: Annotated[Situacao, BeforeValidator(na_grafia_do_portal(Situacao))] = Field(
        default="", description="Situação da resolução; vazio não filtra.", examples=["Vigente"]
    )
    tema: TextoAparado = Field(
        default="", description="Tema da Anatel, ou parte dele; vazio não filtra.", examples=["Gestão Interna"]
    )


class OutputAnatel(OutputBase):
    """Resoluções da Anatel, do índice que ela publica nos dados abertos, uma por linha."""

    id: int = Field(description="Identificador da resolução no portal.", examples=[1371])
    tipo: str = Field(
        description="`Resolução` ou `Resolução Conjunta` (com a Aneel e a ANP), que tem numeração própria.",
        examples=["Resolução"],
    )
    numero: int = Field(description="Número da resolução.", examples=[717])
    ano: int | None = Field(description="Ano da resolução.", examples=[2019])
    data: str | None = Field(description="Data da resolução, em YYYY-MM-DD.", examples=["2019-12-23"])
    titulo: str = Field(
        description="Título, com o número e a data; nas revogadas, termina com `(REVOGADA)`.",
        examples=["Resolução Anatel nº 717, de 23 de dezembro de 2019"],
    )
    descricao: str | None = Field(
        description="Ementa.",
        examples=["Aprova o Regulamento de Qualidade dos Serviços de Telecomunicações - RQUAL."],
    )
    situacao: str = Field(
        description=(
            "`Vigente` ou `Revogada`. A Anatel não marca aqui a resolução alterada: ver `alterada_por` em "
            "`anatel.normas_textos()`."
        ),
        examples=["Vigente", "Revogada"],
    )
    revogada_por: int | None = Field(
        description="Número da resolução que a revogou (o da série das conjuntas, se for uma delas).", examples=[612]
    )
    data_revogacao: str | None = Field(
        description="Data da revogação informada pela Anatel, em YYYY-MM-DD.", examples=["2013-05-02"]
    )
    tema: str | None = Field(description="Tema, na classificação da Anatel.", examples=["Gestão Interna"])
    palavras_chave: str | None = Field(
        description="Palavras-chave da Anatel, separadas por vírgula.",
        examples=[
            "Aprovação, Regimento interno, Agência Nacional de Telecomunicações (Anatel), GestaoInterna, "
            "ResolucaoRevogada"
        ],
    )
    data_publicacao: str | None = Field(
        description="Data de publicação no portal, em YYYY-MM-DD; nem sempre é a do Diário Oficial.",
        examples=["2019-12-23"],
    )
    url: str | None = Field(
        description="Endereço do texto no portal.",
        examples=["https://informacoes.anatel.gov.br/legislacao/resolucoes/2019/1371-resolucao-717"],
    )


class InputAnatelNormasTextos(InputBase):
    """Parâmetros de ``anatel.normas_textos()``."""

    url: str | list[str] = campo_de_ids(
        "Endereço da resolução, da coluna `url` de `anatel.normas()`.",
        "https://informacoes.anatel.gov.br/legislacao/resolucoes/2019/1371-resolucao-717",
        obrigatorio=True,
    )


class OutputAnatelNormasTextos(OutputRaiz):
    """Texto das resoluções da Anatel, uma por linha."""

    url: str = Field(
        description="Endereço pedido.",
        examples=["https://informacoes.anatel.gov.br/legislacao/resolucoes/2017/943-resolucao-682"],
    )
    titulo: str | None = Field(
        description="Título da página; nulo, como as demais colunas, se o portal não tem a página.",
        examples=["Resolução nº 682, de 31 de agosto de 2017"],
    )
    data_atualizacao: str | None = Field(
        description="Dia da última atualização da página, em YYYY-MM-DD.", examples=["2026-06-18"]
    )
    alterada_por: list[str] | None = Field(
        description=(
            "Resoluções que mudaram algum dispositivo desta, como `número/ano`, lidas das notas do texto, como "
            "`(Redação dada pela Resolução nº 718, de 07 de fevereiro de 2020)`. Inclui as que só revogaram parte "
            "dela. As conjuntas e as internas saem como `Conjunta 2/2001` e `Interna 300/2024`. Lista vazia "
            "se o texto não traz nenhuma nota."
        ),
        examples=[["779/2025", "771/2024"]],
    )
    texto: str | None = Field(
        description=(
            "Texto como o portal o mostra, com ementa, notas e anexos, uma linha por parágrafo ou por linha de "
            "tabela, com as células separadas por `|`. Inclui os trechos riscados: dispositivos revogados e redações "
            "anteriores."
        ),
        examples=["Aprova o Regulamento do Processo Eletrônico na Anatel."],
    )
    texto_sem_riscados: str | None = Field(
        description=(
            "O mesmo texto sem os trechos que o portal mostra riscados. Na resolução vigente, é a redação em vigor; na "
            "revogada, costuma sobrar só a ementa e as notas."
        ),
        examples=["Aprova o Regulamento do Processo Eletrônico na Anatel."],
    )
