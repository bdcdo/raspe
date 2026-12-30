"""Schemas de ``ojs.artigos()``: artigos de revistas em Open Journal Systems (OJS)."""

import re

from pydantic import Field, field_validator

from ..utils import avaliar_busca, ler_busca
from .base import IntervaloDatasMixin, OutputBase, PesquisaComOperadoresMixin


class InputOJS(IntervaloDatasMixin, PesquisaComOperadoresMixin):
    """Parâmetros de ``ScraperOJS.raspar()``.

    ``data_inicio`` e ``data_fim`` (do mixin) filtram pela data de publicação do artigo no site.
    """

    revista: str = Field(
        description=(
            "Endereço da revista no site dela, como aparece no navegador na página inicial da revista. "
            "Uma revista por busca."
        ),
        examples=["https://publicacoes.ibccrim.org.br/index.php/RBCCRIM", "https://revistas.usp.br/rfdusp"],
    )

    @field_validator("revista")
    @classmethod
    def _so_a_raiz_da_revista(cls, revista: str) -> str:
        """Tira do endereço a query, a barra e a página inicial (``/index``, ``/oai``) que vierem no fim."""
        revista = re.sub(r"[?#].*", "", revista.strip()).rstrip("/")
        revista = re.sub(r"(?<!/index\.php)/(index|oai)$", "", revista)
        if not re.fullmatch(r"https?://[^/\s]+(/\S*)?", revista):
            raise ValueError(
                "'revista' precisa ser o endereço completo da revista "
                "(ex.: https://publicacoes.ibccrim.org.br/index.php/RBCCRIM)."
            )
        return revista

    @classmethod
    def _conferir_termo(cls, termo: str) -> None:
        """Recusa também o termo sem letra nem número, que casaria com qualquer artigo."""

        def conferir(pedaco: str) -> bool:
            if not re.search(r"[^\W_]", pedaco):
                raise ValueError(f"o termo {pedaco!r} da busca {termo!r} não tem letra nem número.")
            return True

        avaliar_busca(termo, conferir)
        # Os sinais soltos ("-") não são termos: uma busca só com eles traria a revista inteira.
        if termo.strip() and not ler_busca(termo):
            conferir(termo)


class OutputOJS(OutputBase):
    """Artigos de uma revista em OJS, com os metadados que ela publica por OAI-PMH."""

    id_artigo: str = Field(
        description="Identificador do artigo no OAI-PMH da revista.", examples=["oai:seer.ufrgs.br:article/43911"]
    )
    titulo: str | None = Field(
        description="Título em português ou, se a revista não o cadastrou, no primeiro idioma que ela informa.",
        examples=["Verità e giustificazione nel processo penale"],
    )
    titulo_outros_idiomas: str | None = Field(
        description="Títulos nos demais idiomas, um por linha; nulo quando só há um.",
        examples=["Truth and justification in the criminal procedure"],
    )
    autores: str | None = Field(
        description="Autores, como a revista os escreve, separados por ponto e vírgula.",
        examples=["Bueno, Thiago Augusto; Aguiar, Julio Cesar"],
    )
    data: str | None = Field(
        description=(
            "Data de publicação do artigo no site, em YYYY-MM-DD. Em número antigo posto no ar depois, pode ser a "
            "data em que ele entrou no site; compare com `ano_edicao`."
        ),
        examples=["2017-03-11"],
    )
    edicao: str | None = Field(
        description="Edição, como a revista a escreve: nome, volume, número, ano e páginas.",
        examples=["Revista Brasileira de Direito Processual Penal; v. 3 n. 1 (2017); 317-342"],
    )
    ano_edicao: int | None = Field(
        description="Ano da edição, lido de `edicao`; nulo quando o texto dela não traz o ano.", examples=[2017]
    )
    secao: str | None = Field(
        description="Sigla da seção da revista (artigos, editorial, resenhas...), que cada revista define.",
        examples=["ART"],
    )
    resumo: str | None = Field(
        description="Resumo, no idioma escolhido como em `titulo`; nulo quando a revista não o cadastrou.",
        examples=["Depois de esclarecer que a única verdade que o juiz criminal deve declarar é a"],
    )
    resumo_outros_idiomas: str | None = Field(
        description="Resumos nos demais idiomas, um por linha; nulo quando só há um.",
        examples=["After clarifying that the only truth that criminal judge must declare is the"],
    )
    palavras_chave: str | None = Field(
        description="Palavras-chave em todos os idiomas, cada uma uma vez, separadas por ponto e vírgula.",
        examples=["Bitcoin; Lavagem de dinheiro; Regulação; Money laundering; Regulation"],
    )
    idioma: str | None = Field(
        description="Idioma do artigo, no código que a revista usa; mais de um, separados por ponto e vírgula.",
        examples=["por"],
    )
    doi: str | None = Field(
        description="DOI do artigo; nulo quando a revista não o informa.",
        examples=["10.22197/rbdpp.v3i1.30"],
    )
    link: str | None = Field(
        description="Página do artigo no site da revista.",
        examples=["https://revista.ibraspp.com.br/RBDPP/article/view/30"],
    )
    pdf: str | None = Field(
        description="Endereço para baixar o primeiro PDF do artigo; nulo quando a revista não informa um PDF.",
        examples=["https://revista.ibraspp.com.br/RBDPP/article/download/30/61"],
    )
