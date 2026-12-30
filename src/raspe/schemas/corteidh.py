"""Schemas da Corte Interamericana: casos (``corteidh.casos()``) e catálogo (``corteidh.documentos()``)."""

from typing import Annotated, Any, ClassVar, Literal

from pydantic import BeforeValidator, Field

from .base import IntervaloDatasMixin, OutputRaiz, TextoAparado, na_grafia_do_portal

SituacaoCorteIDH = Literal["supervisao", "supervisao_artigo_65", "arquivado"]
TipoDocumentoCorteIDH = Literal[
    "sentenca", "supervisao", "medidas_provisorias", "pedido_medidas_provisorias", "rejeicao_medidas_provisorias",
    "opiniao_consultiva", "pedido_opiniao_consultiva", "rejeicao_opiniao_consultiva", "provas_e_audiencias",
    "fundo_de_assistencia", "outras_resolucoes",
]
PaisCorteIDH = Literal[
    "", "Argentina", "Barbados", "Bolivia", "Brasil", "Chile", "Colombia", "Costa Rica", "Ecuador", "El Salvador",
    "Guatemala", "Haití", "Honduras", "México", "Nicaragua", "Panamá", "Paraguay", "Perú", "República Dominicana",
    "Surinam", "Trinidad y Tobago", "Uruguay", "Venezuela",
]


class InputCorteIDH(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCorteIDH.raspar()``. O período filtra a data da sentença."""

    filtros_locais: ClassVar[frozenset[str]] = frozenset({"pais", "caso"})

    pais: TextoAparado | list[TextoAparado] = Field(
        default="",
        description=(
            "País condenado, em espanhol, como a Corte o escreve, ou uma lista de países; não diferencia caixa nem "
            "acentos. Texto vazio não filtra; lista vazia não traz nenhum caso. País que não está nas listas da Corte "
            "é recusado."
        ),
        examples=["Ecuador", ["Paraguay", "Honduras"]],
    )
    caso: TextoAparado | list[TextoAparado] = Field(
        default="",
        description=(
            "Nome do caso ou parte dele, ou uma lista de nomes (entra o caso que tem qualquer um deles); não "
            "diferencia caixa nem acentos. Texto vazio não filtra; lista vazia não traz nenhum caso."
        ),
        examples=["Yakye Axa", ["Yakye Axa", "Mayagna"]],
    )
    baixar_pdfs: bool = Field(
        default=False,
        description=(
            "Se verdadeiro, baixa para o cache os PDFs da sentença e das resoluções dos casos encontrados, um pedido "
            "por arquivo; o PDF que já está no cache não é pedido de novo."
        ),
        examples=[True],
    )
    atualizar: bool = Field(
        default=False,
        description="Se verdadeiro, pede as listas à Corte mesmo que as do cache tenham menos de um dia.",
        examples=[True],
    )


class OutputCorteIDH(OutputRaiz):
    """Casos com sentença da Corte Interamericana em supervisão de cumprimento ou já arquivados."""

    id_expediente: int = Field(description="Número do expediente de supervisão no site da Corte.", examples=[104])
    caso: str = Field(
        description="Nome do caso, como a Corte o escreve; só parte dos nomes traz o país (`Vs. Chile`).",
        examples=["Comunidad indígena Yakye Axa"],
    )
    pais: str = Field(description="País condenado, em espanhol.", examples=["Paraguay"])
    situacao: SituacaoCorteIDH = Field(
        description=(
            "Lista em que o caso está: `supervisao`, `supervisao_artigo_65` (a Corte informou o descumprimento à "
            "Assembleia Geral da OEA, pelo artigo 65 da Convenção) ou `arquivado` (sentença cumprida)."
        ),
        examples=["supervisao", "supervisao_artigo_65", "arquivado"],
    )
    data_sentenca: str = Field(
        description=(
            "Data da sentença que determinou as reparações, em YYYY-MM-DD. Nos casos com sentenças separadas, a de "
            "mérito é anterior e não está nas listas."
        ),
        examples=["2005-06-17"],
    )
    serie_c: int | None = Field(description="Número da sentença na Série C da jurisprudência.", examples=[125])
    url_sentenca: str = Field(
        description="Endereço do PDF da sentença, em espanhol.",
        examples=["https://www.corteidh.or.cr/docs/casos/articulos/seriec_125_esp.pdf"],
    )
    arquivo_sentenca: str | None = Field(
        description="Caminho do PDF da sentença no cache; nulo sem `baixar_pdfs` ou se o download falhou.",
        examples=[None],
    )
    resolucoes: list[dict[str, Any]] = Field(
        description=(
            "Resoluções da Corte sobre o caso, da mais recente para a mais antiga, cada uma com `data` (YYYY-MM-DD, "
            "nula se ilegível), `url` e `arquivo` (como em `arquivo_sentenca`). Lista vazia se não há nenhuma."
        ),
        examples=[
            [
                {
                    "data": "2007-12-14",
                    "url": "https://www.corteidh.or.cr/docs/supervisiones/sawhoyamaxa_14_12_07.pdf",
                    "arquivo": None,
                }
            ]
        ],
    )
    url_medidas_cumpridas: str | None = Field(
        description="Endereço do PDF com as reparações declaradas cumpridas.",
        examples=["https://www.corteidh.or.cr/docs/supervisiones/SCS/paraguay/yakyeaxa/yakyeaxac.pdf"],
    )
    url_medidas_pendentes: str | None = Field(
        description="Endereço do PDF com as reparações pendentes de cumprimento.",
        examples=["https://www.corteidh.or.cr/docs/supervisiones/SCS/paraguay/yakyeaxa/yakyeaxap.pdf"],
    )
    url_ficha: str | None = Field(
        description="Endereço da ficha técnica do caso, que os casos mais recentes ainda não têm.",
        examples=["https://www.corteidh.or.cr/ver_ficha_tecnica.cfm?nId_Ficha=258&lang=es"],
    )
    url_escritos: str | None = Field(
        description="Endereço dos escritos públicos da supervisão; nulo nos casos arquivados.",
        examples=["https://www.corteidh.or.cr/ver_supervision_escritos.cfm?nId_expediente=104&lang=es"],
    )


class InputCorteIDHDocumentos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCorteIDHDocumentos.raspar()``. O período filtra a data do portal."""

    tipo: TipoDocumentoCorteIDH | None = Field(
        default=None,
        description="Tipo de documento. Sem valor, traz todos, com uma busca por tipo.",
        examples=["sentenca", "opiniao_consultiva"],
    )
    pais: Annotated[PaisCorteIDH, BeforeValidator(na_grafia_do_portal(PaisCorteIDH))] = Field(
        default="",
        description=(
            "Estado do caso ou da medida, em espanhol; não diferencia caixa nem acentos. Texto vazio não filtra. O "
            "filtro deixa de fora as opiniões consultivas."
        ),
        examples=["Brasil"],
    )


class OutputCorteIDHDocumentos(OutputRaiz):
    """Documentos da base oficial de jurisprudência da Corte Interamericana."""

    id_documento: int = Field(description="Número do documento na base.", examples=[883975203])
    titulo: str | None = Field(
        description="Título, como a Corte o cita, com o caso, o tipo e a data; nulo se o portal não o tem.",
        examples=[
            "Corte IDH. Caso del Pueblo Saramaka Vs. Surinam. Excepciones Preliminares, Fondo, Reparaciones y Costas. "
            "Sentencia de 28 de noviembre de 2007. Serie C No. 172."
        ],
    )
    tipos: list[TipoDocumentoCorteIDH] = Field(
        description="Tipos em que o portal classifica o documento, entre os buscados; com o filtro `tipo`, só ele.",
        examples=[["supervisao", "medidas_provisorias"]],
    )
    data: str | None = Field(
        description=(
            "Data do documento, em YYYY-MM-DD, lida do título; a do portal, que às vezes difere, se o título não a tem."
        ),
        examples=["2007-11-28"],
    )
    data_portal: str | None = Field(
        description="Data que o portal informa, em YYYY-MM-DD: é a que o filtro de período usa. Nula se ele não a tem.",
        examples=["2007-11-28"],
    )
    pais: str | None = Field(
        description="Estado do caso ou da medida, em espanhol, lido do título; nulo se nem ele nem o filtro o traz.",
        examples=["Surinam"],
    )
    serie: Literal["A", "C"] | None = Field(
        description="Série da jurisprudência: `C` (sentenças) ou `A` (opiniões consultivas); nula nas resoluções.",
        examples=["C", "A"],
    )
    numero: int | None = Field(description="Número na série, como em `serie_c` de `corteidh.casos()`.", examples=[172])
    url: str = Field(
        description="Endereço do documento na base, com o texto integral.",
        examples=["https://jurisprudencia.corteidh.or.cr/es/vid/883975203"],
    )
