"""Schemas de ``camara.proposicoes_busca()``: a busca de proposições do site da Câmara."""

from typing import Any

from pydantic import Field, field_validator, model_validator

from ..utils import ler_busca
from .base import AnoMixin, IntervaloDatasMixin, OutputBase, PaginasMixin, PesquisaComOperadoresMixin, TextoMaiusculo
from .camara_proposicoes import _Proposicao


class InputCamaraProposicoesBusca(PaginasMixin, AnoMixin, IntervaloDatasMixin, PesquisaComOperadoresMixin):
    """Parâmetros de ``ScraperCamaraProposicoesBusca.raspar()``.

    ``data_inicio`` e ``data_fim`` (do mixin) filtram pela data de apresentação da proposição.
    """

    ano: int | None = Field(
        default=None,
        description=(
            "Ano da proposição, com quatro dígitos. Para o ano de apresentação, use `data_inicio` e `data_fim`."
        ),
        examples=[2019],
    )
    sigla_tipo: TextoMaiusculo = Field(
        default="",
        description=(
            "Sigla do tipo de proposição; várias separadas por vírgula somam os resultados. Não diferencia "
            "maiúsculas, e vazio não filtra."
        ),
        examples=["PL", "PL,PDL"],
    )

    @field_validator("sigla_tipo")
    @classmethod
    def _sem_espacos_na_lista(cls, siglas: str) -> str:
        """Tira os espaços em volta das vírgulas, com que o site perde resultados, e recusa a lista sem sigla."""
        lista = ",".join(sigla.strip() for sigla in siglas.split(",") if sigla.strip())
        if siglas.strip() and not lista:
            raise ValueError(f"{siglas!r} não tem nenhuma sigla.")
        return lista

    @classmethod
    def _conferir_termo(cls, termo: str) -> None:
        """Recusa também o termo só com pontuação solta, que viraria uma busca sem texto."""
        if not ler_busca(termo) and termo.strip():
            raise ValueError(f"a busca {termo!r} não tem nenhuma palavra.")

    @model_validator(mode="after")
    def _conferir_busca(self) -> "InputCamaraProposicoesBusca":
        """Recusa a busca sem critério nenhum."""
        self._exigir_criterio("o site só entrega as 10 mil proposições mais recentes de cada busca.")
        return self


class OutputCamaraProposicoesBusca(OutputBase, _Proposicao):
    """Proposições da busca do site da Câmara, com a situação do dia da coleta."""

    titulo: str = Field(
        description="Título da proposição, com a identificação anterior, se ela foi renumerada.",
        examples=["PL 696/2020"],
    )
    explicacao_ementa: str | None = Field(
        description="Explicação da ementa, ou nulo.", examples=["Altera a Lei nº 7.210 de 1984."]
    )
    palavras_chave: str | None = Field(
        description="Termos com que a Câmara indexou a proposição, ou nulo.",
        examples=["Autorização, Telemedicina, período, pandemia, coronavírus, emergência social."],
    )
    temas: list[str] = Field(description="Temas da proposição no site.", examples=[["Saúde"]])
    situacao: str | None = Field(
        description="Situação no dia da coleta, por extenso, ou nulo.", examples=["Transformado em Norma Jurídica"]
    )
    tipo_situacao: str | None = Field(
        description="Tipo da situação no dia da coleta, ou nulo.", examples=["Tramitando em Conjunto"]
    )
    em_tramitacao: bool | None = Field(description="Se a proposição tramitava no dia da coleta.", examples=[True])
    data_ultima_tramitacao: str | None = Field(
        description="Data e hora da última tramitação, em ISO 8601 sem fuso.", examples=["2023-02-17T09:37"]
    )
    apreciacao: str | None = Field(
        description="Forma de apreciação, ou nulo.", examples=["Proposição Sujeita à Apreciação do Plenário"]
    )
    regime: str | None = Field(
        description="Regime de tramitação, ou nulo.", examples=["Ordinário (Art. 151, III, RICD)"]
    )
    autores: list[dict[str, Any]] = Field(
        description=(
            "Autores, na ordem da Câmara, cada um com `id` (o do deputado na API, nulo nos demais), `nome`, `tipo`, "
            "`sigla_partido` e `sigla_uf`."
        ),
        examples=[[{
            "id": 204528, "nome": "Adriana Ventura", "tipo": "Deputado(a)", "sigla_partido": "NOVO",
            "sigla_uf": "SP",
        }]],
    )
    relatores: list[dict[str, Any]] = Field(
        description=(
            "Relatores designados, cada um com `id` (o do deputado na API), `nome`, `sigla_partido`, `sigla_uf`, "
            "`comissao` e `data_inicio`. Vazia sem relator."
        ),
        examples=[[{
            "id": 204518, "nome": "Dr. Frederico", "sigla_partido": "PATRIOTA", "sigla_uf": "MG",
            "comissao": "CSAUDE", "data_inicio": "2020-03-25T19:00",
        }]],
    )
    encontrado_em: list[str] = Field(
        description=(
            "Campos em que o site destacou os termos da busca: `ementa`, `palavras_chave` e `inteiro_teor`. Vazia "
            "sem `pesquisa`, ou quando o site não destaca nada."
        ),
        examples=[["inteiro_teor"]],
    )
    trechos: list[str] = Field(
        description="Trechos do inteiro teor com os termos da busca, como o site os corta.",
        examples=[[
            "Ademais, \ntal direito é Constitucionalmente protegido, razão pela qual o agravamento da \n"
            "pena pela venda de produtos abortivos se justifica."
        ]],
    )
    url_inteiro_teor: str | None = Field(
        description="Endereço do inteiro teor, ou nulo se a Câmara não o tem.",
        examples=["https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127"],
    )
