"""Schemas das normas federais e do catálogo de termos na API de Dados Abertos do Senado.

Servem a ``raspe.senado_normas()`` (a pesquisa de normas por tipo, número, ano ou dia
de assinatura), a ``raspe.senado_normas_detalhes()`` (uma norma por linha, com as
publicações, as alterações que fez e sofreu e a indexação) e a
``raspe.senado_termos()`` (o catálogo de termos que indexa as normas). O ``id`` de
``senado_normas()`` é o ``codigo`` de ``senado_normas_detalhes()``.

As três são XML convertido e mandam os números como texto (``"14133"``), que o
raspador converte nas colunas declaradas ``int``. Os demais valores vêm como a API os
escreve, inclusive as datas de assinatura em DD/MM/AAAA.
"""

from datetime import date
from typing import Any

from pydantic import Field, field_validator

from raspe.exceptions import ValidationError as ScraperValidationError
from raspe.utils import validar_data

from .base import (
    AnoMixin,
    InputBase,
    OutputBase,
    OutputRaiz,
    PesquisaOpcionalMixin,
    TextoAparado,
    TextoMaiusculo,
    campo_de_ids,
)

_ITENS_DAS_LISTAS = (
    "Os itens trazem os campos como a API os escreve, e as listas de dentro (`itens`, `refs`) "
    'ficam embrulhadas (`{"item": [...]}`).'
)

# ---------------------------------------------------------------- entradas


class InputSenadoNormas(AnoMixin):
    """Parâmetros de ``ScraperSenadoNormas.raspar()``: ``numero``, ``ano`` ou ``data``, ao menos um, e ``tipo``."""

    tipo: TextoAparado | None = Field(
        default=None,
        description=(
            "Sigla do tipo da norma (LEI, DEC, MPV, LCP, DLG...), como o começo de `norma`; não diferencia "
            "maiúsculas. Tipo inexistente devolve a tabela vazia."
        ),
        examples=["LEI"],
    )
    numero: int | None = Field(default=None, ge=1, description="Número da norma, de qualquer ano.", examples=[14133])
    ano: int | None = Field(default=None, description="Ano da assinatura.", examples=[2024])
    data: str | date | None = Field(
        default=None,
        description="Dia da assinatura, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.",
        examples=["2024-12-30"],
    )

    @field_validator("data")
    @classmethod
    def _data_da_api(cls, data: str | date | None) -> str | None:
        """Põe o dia em ``YYYYMMDD``, o único formato que a API aceita, e recusa dia impossível."""
        try:
            dia = validar_data(str(data) if isinstance(data, date) else data, "data")
        except ScraperValidationError as erro:
            raise ValueError(str(erro)) from erro
        return dia.replace("-", "") if dia else None


class InputSenadoNormasDetalhes(InputBase):
    """Parâmetros de ``ScraperSenadoNormasDetalhes.raspar()``: um id por vez, obrigatório."""

    codigo: int | list[int] | None = campo_de_ids("Código da norma, como `id` de `raspe.senado_normas()`.", 35577651)
    urn: str | list[str] | None = campo_de_ids(
        "URN da norma no normas.leg.br, como o fim de `url_documento`.", "urn:lex:br:federal:lei:2021-04-01;14133"
    )
    identificacao: TextoMaiusculo | list[TextoMaiusculo] | None = campo_de_ids(
        "Tipo, número e ano da norma (`LEI/14133/2021`), ou tipo, dia da assinatura em YYYYMMDD e sequencial, "
        "para a norma sem número (`AILEI/20240715/0`); não diferencia maiúsculas.",
        "LEI/14133/2021",
    )


class InputSenadoTermos(PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperSenadoTermos.raspar()``: sem filtro, o catálogo inteiro."""

    pesquisa: str | list[str] = Field(
        default="",
        description=(
            "Palavra procurada nos termos, inteira (`saude` acha SAUDE PUBLICA, `sau` não acha nada), sem "
            "diferenciar maiúsculas nem acentos. Uma lista faz uma busca por palavra, e `termo_busca` diz de "
            "qual veio cada linha. Vazio busca só pelo tipo, ou o catálogo inteiro."
        ),
        examples=["saude", ["saude", "aborto"]],
    )
    tipo: int | None = Field(
        default=None, description="Código do tipo de termo, como `codigo_tipo` (9 é Conceito).", examples=[31]
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoNormas(OutputRaiz):
    """Normas da pesquisa (``/legislacao/lista``), uma por linha."""

    id: int = Field(description="Código da norma, o `codigo` de `raspe.senado_normas_detalhes()`.", examples=[40035558])
    tipo: str = Field(
        description="Tipo da norma, com o sufixo da numeração quando há (`LEI-n`, `MPV-ss`; `AILEI` sem).",
        examples=["DEC-n"],
    )
    descricao: str = Field(description="Nome do tipo.", examples=["Decreto Numerado"])
    numero: int | None = Field(default=None, description="Número; nulo na norma sem número.", examples=[12344])
    sequencia: int | None = Field(
        default=None, description="Sequencial da assinatura no dia, na norma sem número.", examples=[0]
    )
    norma: str = Field(
        description="Identificação: tipo, número e dia da assinatura.", examples=["DEC-12344-2024-12-30"]
    )
    norma_nome: str = Field(description="Nome da norma.", examples=["Decreto nº 12.344 de 30/12/2024"])
    ementa: str | None = Field(
        default=None,
        description="Ementa.",
        examples=["Atualiza os valores estabelecidos na Lei nº 14.133, de 1º de abril de 2021."],
    )
    dataassinatura: str = Field(description="Dia da assinatura (DD/MM/AAAA).", examples=["30/12/2024"])
    anoassinatura: int = Field(description="Ano da assinatura.", examples=[2024])
    apelido: str | None = Field(
        default=None,
        description="Identificação seguida dos apelidos da norma, separados por vírgula.",
        examples=["DEC-12344-2024-12-30"],
    )


class OutputSenadoNormasDetalhes(OutputRaiz):
    """Detalhe de uma norma (``/legislacao/{codigo}``, ``/urn`` e ``/{tipo}/{numdata}/{anoseq}``), uma por linha."""

    codigo: int | None = Field(description="Código pedido em `codigo`, ou nulo.", examples=[35577651])
    urn: str | None = Field(
        description="URN pedida em `urn`, ou nula.", examples=["urn:lex:br:federal:lei:2024-12-30;15082"]
    )
    identificacao: str | None = Field(
        description="Identificação pedida em `identificacao`, ou nula.", examples=["LEI/14133/2021"]
    )
    id: int = Field(description="Código da norma.", examples=[33382036])
    tipo: str = Field(
        description="Tipo da norma, com o sufixo da numeração quando há (`LEI-n`; `AILEI` sem).", examples=["LEI-n"]
    )
    descricao: str = Field(description="Nome do tipo.", examples=["Lei Numerada"])
    numero: int | None = Field(default=None, description="Número; nulo na norma sem número.", examples=[14133])
    sequencia: int | None = Field(
        default=None, description="Sequencial da assinatura no dia, na norma sem número.", examples=[0]
    )
    norma: str = Field(
        description="Identificação: tipo, número e dia da assinatura.", examples=["LEI-14133-2021-04-01"]
    )
    norma_nome: str = Field(description="Nome da norma.", examples=["Lei nº 14.133 de 01/04/2021"])
    dataassinatura: str = Field(description="Dia da assinatura (DD/MM/AAAA).", examples=["01/04/2021"])
    apelido: str | None = Field(
        default=None,
        description="Identificação seguida dos apelidos da norma, separados por vírgula.",
        examples=["LEI-14133-2021-04-01 , Lei de Licitações e Contratos (2021)"],
    )
    url_documento: str | None = Field(
        default=None,
        description="Página da norma no normas.leg.br; na norma sem URN (os atos internacionais), termina em `urn=`.",
        examples=["https://normas.leg.br/?urn=urn:lex:br:federal:lei:2021-04-01;14133"],
    )
    ementa: str | None = Field(
        default=None, description="Ementa.", examples=["Lei de Licitações e Contratos Administrativos."]
    )
    observacao: str | None = Field(
        default=None,
        description="Observação sobre a norma.",
        examples=["1 - A LEI 7209, DOU DE 13/07/84, ALTERA, RENUMERA E DÁ NOVA"],
    )
    publicacoes: list[dict[str, Any]] = Field(
        description="Publicações da norma (original, retificação, veto), com fonte, página e link.",
        examples=[
            [
                {
                    "id": "39869806",
                    "tipo": "ATMVACD",
                    "dispositivo": "Compilação Monovigente na CD  ",
                    "idBinario": "39870011",
                    "mime": "application/msword",
                    "temTexto": "S",
                    "dataAtualizacao": "2026-09-25T11:32:08Z",
                }
            ]
        ],
    )
    vides: list[dict[str, Any]] = Field(
        description=(
            f"Normas posteriores que alteram, regulamentam ou vetam esta, com os dispositivos. {_ITENS_DAS_LISTAS}"
        ),
        examples=[
            [
                {
                    "codnormaposterior": "528327",
                    "datAssinatura": "08/05/1941",
                    "nomeNormaPosterior": "Decreto-Lei nº 3.240 de 08/05/1941",
                    "pagina": "9160",
                    "coluna": "1",
                    "edicao": "36414254",
                    "tipoEdicao": "750",
                    "datapub": "10/05/1941",
                    "nomePub": "Publicação Original   [Diário Oficial da União  de 10/05/1941] (p. 9160, col. 1)",
                    "comentario": "Declaração de Legislação Correlata",
                    "itens": {"item": [{"dispositivo": "Art. 312 ", "comentario": "Dispositivo Correlato"}]},
                }
            ]
        ],
    )
    edivs: list[dict[str, Any]] = Field(
        description=f"Normas anteriores que esta altera, com os dispositivos. {_ITENS_DAS_LISTAS}",
        examples=[
            [
                {
                    "codnormaAnterior": "548259",
                    "datAssinatura": "07/12/1976",
                    "nomeNormaAnterior": "Lei nº 6.383 de 07/12/1976",
                    "comentario": "Declaração de Legislação Correlata",
                    "itens": {"item": [{"dispositivo": "Art. 29 ", "comentario": "Dispositivo Correlato"}]},
                }
            ]
        ],
    )
    disps: list[dict[str, Any]] = Field(
        description=f"Dispositivos desta norma que outras normas citam ou alteram. {_ITENS_DAS_LISTAS}",
        examples=[
            [{"nomeDispositivo": "Art. 7 [Lei nº 14.133 de 01/04/2021]", "codItemDocumento": "41718355", "refs": None}]
        ],
    )
    catalogo: list[str] = Field(
        description="Frases de catalogação, termos separados por vírgula.", examples=[[" CODIGO PENAL ."]]
    )
    indexacao: list[str] = Field(
        description="Frases de indexação, termos separados por vírgula.", examples=[[" CODIGO PENAL ."]]
    )
    classes: list[str] = Field(
        description="Classes temáticas, níveis separados por ` / `.", examples=[["Jurídico / Direito de Trânsito"]]
    )
    data_atualizacao: str | None = Field(
        default=None, description="Última atualização (ISO 8601).", examples=["2025-11-24T18:54:24Z"]
    )


class OutputSenadoTermos(OutputBase):
    """Termos do catálogo (``/legislacao/termos``), um por linha, com o tipo."""

    codigo_tipo: int = Field(description="Código do tipo de termo.", examples=[9])
    nome_tipo: str = Field(
        description="Tipo de termo (Conceito, Órgão Público, Partido Político...).", examples=["Conceito"]
    )
    codigo: int = Field(description="Código do termo.", examples=[256553])
    descricao: str = Field(description="Termo.", examples=["ABORTO"])
