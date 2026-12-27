"""Schemas das tabelas do CARF: acórdãos (``raspe.carf()``) e PDF (``raspe.carf_inteiro_teor()``)."""

import re
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, field_validator, model_validator

from ..utils import ler_busca
from .base import (
    Dia,
    InputBase,
    IntervaloDatasMixin,
    OutputBase,
    OutputRaiz,
    PaginasMixin,
    PesquisaComOperadoresMixin,
    TextoAparado,
    campo_de_ids,
    na_grafia_do_portal,
)

# As seções que o portal lista, na grafia dele (o "De" maiúsculo da Terceira é dele).
Secao = Literal[
    "",
    "Primeira Seção de Julgamento",
    "Segunda Seção de Julgamento",
    "Terceira Seção De Julgamento",
    "Câmara Superior de Recursos Fiscais",
    "Primeiro Conselho de Contribuintes",
    "Segundo Conselho de Contribuintes",
    "Terceiro Conselho de Contribuintes",
]


class InputCarf(PaginasMixin, IntervaloDatasMixin, PesquisaComOperadoresMixin):
    """Parâmetros de ``ScraperCarf.raspar()``.

    ``data_inicio`` e ``data_fim`` (do mixin) filtram pela data de publicação do acórdão. Os
    acórdãos sem a data (cerca de 8% da base) ficam fora desse filtro.
    """

    processo: TextoAparado = Field(
        default="",
        description="Número do processo, com ou sem pontuação; vazio não filtra.",
        examples=["10925.723207/2011-49"],
    )
    acordao: TextoAparado = Field(
        default="",
        description="Número do acórdão, com a pontuação do portal; vazio não filtra.",
        examples=["9202-009.783"],
    )
    secao: Annotated[Secao, BeforeValidator(na_grafia_do_portal(Secao))] = Field(
        default="",
        description="Seção de julgamento, ou o antigo Conselho de Contribuintes; vazio não filtra.",
        examples=["Primeira Seção de Julgamento"],
    )
    camara: TextoAparado = Field(
        default="",
        description="Nome da câmara, inteiro, sem diferenciar maiúsculas nem acentos; vazio não filtra.",
        examples=["Quarta Câmara"],
    )
    turma: TextoAparado = Field(
        default="",
        description="Nome da turma, inteiro, sem diferenciar maiúsculas nem acentos; vazio não filtra.",
        examples=["Primeira Turma Ordinária da Segunda Câmara da Terceira Seção"],
    )
    relator: TextoAparado = Field(
        default="",
        description=(
            "Nome do relator, inteiro, sem diferenciar maiúsculas nem acentos: a busca junta todas as grafias "
            "do nome no portal. Vazio não filtra."
        ),
        examples=["Maria Helena Cotta Cardozo"],
    )
    texto_decisao: TextoAparado = Field(
        default="",
        description=(
            "Palavras do texto da decisão (a coluna `decisao`), com os operadores de `pesquisa`; vazio não filtra."
        ),
        examples=["stock options"],
    )
    ano_sessao: int | None = Field(
        default=None,
        ge=1000,
        le=9999,
        description="Ano da sessão de julgamento; deixa de fora os acórdãos sem essa data.",
        examples=[2021],
    )
    ano_publicacao: int | None = Field(
        default=None,
        ge=1000,
        le=9999,
        description="Ano da publicação; deixa de fora os acórdãos sem essa data.",
        examples=[2021],
    )
    mes_publicacao: TextoAparado = Field(
        default="",
        description="Mês da publicação, em AAAAMM; deixa de fora os acórdãos sem essa data. Vazio não filtra.",
        examples=["202110"],
    )
    data_sessao_inicio: Dia | None = Field(
        default=None,
        description="Primeiro dia da sessão de julgamento, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.",
        examples=["2021-01-01"],
    )
    data_sessao_fim: Dia | None = Field(
        default=None,
        description="Último dia da sessão de julgamento, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.",
        examples=["2021-12-31"],
    )
    exportacao: bool = Field(
        default=False,
        description=(
            "Se verdadeiro, usa a exportação do portal: até 100 mil acórdãos num pedido só, sem `id`, "
            "`arquivo_pdf` nem `url_pdf`, que saem nulos. Exige `data_sessao_inicio` e `data_sessao_fim`, e deixa "
            "de fora os acórdãos sem data de sessão no período."
        ),
        examples=[True],
    )

    @field_validator("texto_decisao")
    @classmethod
    def _conferir_operadores_da_decisao(cls, texto: str) -> str:
        """Recusa a busca malformada, como em ``pesquisa``."""
        ler_busca(texto)
        return texto

    @field_validator("mes_publicacao")
    @classmethod
    def _mes_em_aaaamm(cls, mes: str) -> str:
        """Recusa o mês fora de AAAAMM, que o portal não acha."""
        if mes and not re.fullmatch(r"\d{4}(0[1-9]|1[0-2])", mes):
            raise ValueError(f"'mes_publicacao' vai em AAAAMM (ex.: 202110); veio {mes!r}.")
        return mes

    @model_validator(mode="after")
    def _conferir_busca(self) -> "InputCarf":
        """Recusa o período de sessão invertido, a exportação incompleta e a busca sem critério nenhum."""
        inicio, fim = str(self.data_sessao_inicio or "").strip(), str(self.data_sessao_fim or "").strip()
        if inicio and fim and inicio > fim:
            raise ValueError(f"'data_sessao_inicio' ({inicio}) não pode ser posterior a 'data_sessao_fim' ({fim}).")
        if self.exportacao and not (inicio and fim):
            raise ValueError("a exportação do portal exige 'data_sessao_inicio' e 'data_sessao_fim'.")
        if self.exportacao and self.paginas is not None:
            raise ValueError("'paginas' não vale com 'exportacao': o portal exporta a busca inteira.")
        termos = [self.pesquisa] if isinstance(self.pesquisa, str) else self.pesquisa
        filtros = self.model_dump(exclude={"pesquisa", "paginas", "exportacao"}).values()
        if any(not termo.strip() for termo in termos) and not any(str(filtro or "").strip() for filtro in filtros):
            raise ValueError("informe 'pesquisa' ou ao menos um filtro: a base inteira tem centenas de milhares de "
                             "acórdãos, e o portal só entrega os 20 mil primeiros de cada busca.")
        return self


class OutputCarf(OutputBase):
    """Acórdãos do CARF e dos antigos Conselhos de Contribuintes (``acordaos.economia.gov.br``)."""

    id: str | None = Field(
        description="Identificador do acórdão no portal; nulo com `exportacao=True`.", examples=["9000712"]
    )
    processo: str | None = Field(description="Número do processo.", examples=["10925.723207/2011-49"])
    acordao: str | None = Field(description="Número do acórdão.", examples=["9202-009.783"])
    secao: str | None = Field(description="Seção de julgamento.", examples=["Segunda Seção de Julgamento"])
    camara: str | None = Field(description="Câmara.", examples=["Quarta Câmara"])
    turma: str | None = Field(
        description="Turma.", examples=["Segunda Turma Ordinária da Quarta Câmara da Segunda Seção"]
    )
    relator: str | None = Field(
        description="Relator, na grafia do portal, que varia entre acórdãos da mesma pessoa.",
        examples=["MARIA HELENA COTTA CARDOZO"],
    )
    data_sessao: str | None = Field(
        description=(
            "Data da sessão de julgamento, em YYYY-MM-DD, como o portal a traz: há erros de cadastro, como "
            "`0001-01-01`."
        ),
        examples=["2021-08-25"],
    )
    data_publicacao: str | None = Field(description="Data da publicação, em YYYY-MM-DD.", examples=["2021-10-04"])
    ementa: str | None = Field(
        description="Ementa, com as quebras de linha.",
        examples=["PROCESSO ADMINISTRATIVO FISCAL. RECURSO ESPECIAL DE DIVERGÊNCIA."],
    )
    decisao: str | None = Field(
        description="Texto da decisão (o resultado do julgamento e a composição), com as quebras de linha.",
        examples=["Acordam os membros do colegiado, por unanimidade de votos, em não conhecer do Recurso Especial."],
    )
    texto_indexado: bool | None = Field(
        description="Se o portal extraiu o texto do PDF; sem isso, `pesquisa` não alcança o inteiro teor.",
        examples=[True],
    )
    sem_conteudo: bool | None = Field(
        description="Se o portal marca o acórdão como sem conteúdo.", examples=[False]
    )
    arquivo_pdf: str | None = Field(
        description="Nome do PDF do inteiro teor, que `raspe.carf_inteiro_teor()` recebe.",
        examples=["10925723207201149_6489966.pdf"],
    )
    url_pdf: str | None = Field(
        description=(
            "Endereço do PDF. O portal o entrega dentro de um invólucro que os leitores de PDF podem recusar; "
            "`raspe.carf_inteiro_teor()` o tira."
        ),
        examples=["https://acordaos.economia.gov.br/documentos/10925723207201149_6489966.pdf"],
    )


class InputCarfInteiroTeor(InputBase):
    """Parâmetros de ``ScraperCarfInteiroTeor.raspar()``."""

    arquivo_pdf: str | list[str] = campo_de_ids(
        "Nome do PDF, da coluna `arquivo_pdf` de `raspe.carf()`.", "10925723207201149_6489966.pdf", obrigatorio=True
    )


class OutputCarfInteiroTeor(OutputRaiz):
    """Inteiro teor dos acórdãos do CARF, em PDF, uma linha por arquivo pedido."""

    arquivo_pdf: str = Field(description="Nome do PDF pedido.", examples=["10925723207201149_6489966.pdf"])
    conteudo: bytes | None = Field(
        description="O PDF, em bytes, pronto para gravar em disco; nulo se o portal não tem o arquivo.",
        examples=[b"%PDF-1.5"],
    )
