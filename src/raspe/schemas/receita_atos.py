"""Schemas das tabelas por ato do portal de normas da Receita Federal.

Servem a ``receita.normas_textos()`` e ``receita.normas_relacoes()``, que recebem em
``id_ato`` o ``id`` de ``receita.normas()`` e o devolvem como coluna.
"""

from typing import Literal

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

_ID_ATO = "Ato pedido em `id_ato`, o `id` de `receita.normas()`."


class InputReceitaPorAto(InputBase):
    """Parâmetros de ``raspar()`` nos textos e nas relações de um ato."""

    id_ato: int | list[int] = campo_de_ids(
        "Identificador do ato no portal, o `id` de `receita.normas()`.", 113050, obrigatorio=True
    )


class OutputReceitaTextos(OutputRaiz):
    """Texto integral de um ato do portal de normas da Receita Federal.

    Nas três colunas de texto há uma linha por dispositivo, a começar pela ementa.
    Tabela em HTML entra com o texto dela; anexo em PDF, Word ou imagem, só com o nome do arquivo.
    """

    id_ato: int = Field(description=_ID_ATO, examples=[15453])
    titulo: str = Field(
        description="Tipo, órgão, número e data do ato, por extenso.",
        examples=["Instrução Normativa SRF nº 537, de 18 de abril de 2005"],
    )
    publicacao: str = Field(
        description="Onde o ato foi publicado, como o portal descreve.",
        examples=["Publicado(a) no DOU de 20/04/2005, seção 1, página 24"],
    )
    data_publicacao: str = Field(description="Data de publicação, em YYYY-MM-DD.", examples=["2005-04-20"])
    data_vigencia_inicio: str = Field(
        description="Data em que o ato entrou em vigor, em YYYY-MM-DD.", examples=["2005-04-20"]
    )
    vigente: bool = Field(description="Se o ato estava vigente na data da coleta, segundo o portal.", examples=[False])
    texto_original: str = Field(
        description="Texto como foi publicado, sem alterações posteriores nem anotações.",
        examples=["Art. 2º Esta Instrução Normativa entra em vigor na data de sua publicação."],
    )
    texto_compilado: str = Field(
        description=(
            "Texto com a última redação de cada dispositivo, sem os que foram revogados nem anotações. No ato "
            "revogado, é a última redação antes da revogação."
        ),
        examples=["Art. 2º Esta Instrução Normativa entra em vigor na data de sua publicação."],
    )
    texto_anotado: str = Field(
        description=(
            "Todas as redações de cada dispositivo, inclusive as superadas e as revogadas, com as anotações do "
            "portal entre colchetes."
        ),
        examples=["[Revogado(a) pelo(a) Instrução Normativa SRF nº 577, de 5 de dezembro de 2005]"],
    )


class OutputReceitaRelacoes(OutputRaiz):
    """Relações de um ato com outros atos da Receita Federal: quem altera, revoga ou retifica quem."""

    id_ato: int = Field(description=_ID_ATO, examples=[15453])
    direcao: Literal["feita", "sofrida"] = Field(
        description="`feita` quando o ato pedido altera, revoga etc. o outro; `sofrida` quando é o outro que o faz.",
        examples=["feita", "sofrida"],
    )
    sigla: str = Field(description="Sigla da relação no portal.", examples=["ALT", "REV"])
    relacao: str = Field(description="Relação, por extenso.", examples=["Altera", "Revoga"])
    id_outro_ato: int = Field(description="Identificador do outro ato no portal.", examples=[15500])
    titulo_outro_ato: str = Field(
        description="Tipo, órgão e número do outro ato, abreviados.", examples=["IN SRF nº 577"]
    )
    data_outro_ato: str = Field(description="Data do outro ato, em YYYY-MM-DD.", examples=["2005-12-05"])
    data_publicacao_outro_ato: str = Field(
        description="Data de publicação do outro ato, em YYYY-MM-DD.", examples=["2005-12-20"]
    )
    data_vigencia: str | None = Field(
        description="Data em que a relação passou a valer, em YYYY-MM-DD, ou nulo quando o portal não informa.",
        examples=["2020-11-01"],
    )
