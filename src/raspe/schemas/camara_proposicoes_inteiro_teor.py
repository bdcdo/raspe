"""Schemas de ``raspe.camara_proposicoes_inteiro_teor().raspar()``: o arquivo do inteiro teor das proposições."""

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

_URL = "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127"


class InputCamaraProposicoesInteiroTeor(InputBase):
    """Parâmetros de ``ScraperCamaraProposicoesInteiroTeor.raspar()``: um dos dois."""

    id_proposicao: int | list[int] | None = campo_de_ids(
        "Identificador da proposição, como o `id` de `raspe.camara_proposicoes()`. Custa um pedido a mais por "
        "proposição, para achar o endereço.",
        2239462,
    )
    url_inteiro_teor: str | list[str] | None = campo_de_ids(
        "Endereço do inteiro teor, como a coluna `url_inteiro_teor` de `raspe.camara_proposicoes_detalhes()` e do "
        "arquivo `proposicoes` de `raspe.camara_arquivos()`.",
        _URL,
    )


class OutputCamaraProposicoesInteiroTeor(OutputRaiz):
    """Inteiro teor das proposições da Câmara, uma linha por proposição ou endereço pedido."""

    id_proposicao: int | None = Field(
        description="Proposição pedida em `id_proposicao`, ou nulo.", examples=[2239462]
    )
    url_inteiro_teor: str | None = Field(
        description="Endereço do inteiro teor, o pedido ou o que a API dá; nulo se a proposição não o tem.",
        examples=[_URL],
    )
    situacao: str = Field(
        description=(
            "`arquivo` (a Câmara tem o arquivo, em `conteudo`), `diario` (o texto só está no Diário digitalizado, em "
            "`url_diario`), `sem_endereco` (a API não dá o endereço) ou `nao_encontrado` (o site não acha o arquivo)."
        ),
        examples=["arquivo", "diario"],
    )
    formato: str | None = Field(
        description="Formato visto no começo do arquivo: `pdf`, `doc`, `docx`, `rtf` ou `zip`; nulo sem arquivo.",
        examples=["pdf"],
    )
    conteudo: bytes | None = Field(
        description="O arquivo, em bytes, pronto para gravar em disco; nulo sem arquivo.", examples=[b"%PDF-1.5"]
    )
    url_diario: str | None = Field(
        description="Endereço da página do Diário digitalizado em que a proposição foi publicada, ou nulo.",
        examples=[
            "http://imagem.camara.gov.br/dc_20.asp?selCodColecaoCsv=D&Datain=07/01/2000&txpagina=151"
            "&altura=650&largura=800"
        ],
    )
