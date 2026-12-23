"""Schemas dos discursos de deputados da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_discursos()``, que lê ``/deputados/{id}/discursos``. A
coluna ``id_deputado`` diz de qual deputado veio cada discurso e cruza com o
``id`` de ``raspe.camara_deputados()``.
"""

from pydantic import Field

from .base import IntervaloDatasMixin, OutputRaiz, campo_de_ids

_TEXTO = (
    "https://imagem.camara.gov.br/dc_20b.asp?largura=&altura=&tipoForm=diarios&selCodColecaoCsv=D&Datain=20%2F12%2F2023"
    "&txPagina=29&txSuplemento=&enviar=Pesquisar"
)


class InputCamaraDiscursos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraDiscursos.raspar()``.

    Pede ``data_inicio``: sem ela, a API devolve só os últimos sete dias. Sem
    ``data_fim``, vai até hoje. A legislatura N vai de 1º de fevereiro de
    ``1795 + 4 * N`` a 31 de janeiro, quatro anos depois (a 57ª, de 2023-02-01 a
    2027-01-31).
    """

    id_deputado: int | list[int] = campo_de_ids(
        "Identificador do deputado, como o `id` de `raspe.camara_deputados()`.", 74041, obrigatorio=True
    )


class OutputCamaraDiscursos(OutputRaiz):
    """Discursos de deputados da Câmara (``/deputados/{id}/discursos``), um por linha."""

    id_deputado: int = Field(description="Deputado pedido em `id_deputado`.", examples=[74041])
    data_hora_inicio: str = Field(
        description="Data e hora do início do discurso, em ISO 8601 sem fuso.", examples=["2023-12-19T16:52"]
    )
    data_hora_fim: str | None = Field(description="Data e hora do fim (a API manda nulo).", examples=[None])
    uri_evento: str = Field(
        description="Endereço do evento em que o discurso foi feito; vazio quando a API não o liga a um evento.",
        examples=[""],
    )
    fase_evento_titulo: str | None = Field(
        description="Fase do evento em que o discurso foi feito, ou nulo.", examples=["Breves Comunicações"]
    )
    fase_evento_data_hora_inicio: str | None = Field(
        description="Início da fase do evento (a API manda nulo).", examples=[None]
    )
    fase_evento_data_hora_fim: str | None = Field(
        description="Fim da fase do evento (a API manda nulo).", examples=[None]
    )
    tipo_discurso: str = Field(description="Tipo do discurso.", examples=["BREVES COMUNICAÇÕES", "PELA ORDEM"])
    url_texto: str | None = Field(
        description="Endereço da página do Diário da Câmara com o discurso, ou nulo.", examples=[_TEXTO]
    )
    url_audio: str | None = Field(description="Endereço do áudio (a API manda nulo).", examples=[None])
    url_video: str | None = Field(description="Endereço do vídeo (a API manda nulo).", examples=[None])
    keywords: str | None = Field(
        description="Palavras-chave do discurso, separadas por vírgula, ou nulo.",
        examples=["Ordenação (direito canônico),Igreja,Ordem religiosa,Data comemorativa"],
    )
    sumario: str | None = Field(
        description="Resumo do discurso (às vezes vazio), ou nulo.",
        examples=["O Deputado celebrou os 47 anos de sua ordenação presbiteral"],
    )
    transcricao: str = Field(
        description="Transcrição do discurso.",
        examples=["O SR. LUIZ COUTO (Bloco/PT - PB. Sem revisão do orador.) - Sr. Presidente"],
    )
