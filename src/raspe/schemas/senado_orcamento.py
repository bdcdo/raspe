"""Schemas das emendas ao orçamento na API de Dados Abertos do Senado.

Servem a ``raspe.senado_orcamento_lotes()`` (os lotes de emendas que cada autor
apresentou aos projetos de lei orçamentária) e a ``raspe.senado_orcamento_oficios()``
(os ofícios de apoio às emendas, com as emendas apoiadas).

Os lotes são XML convertido e mandam os números como texto (``"2024"``), que o
raspador converte nas colunas declaradas ``int``. Os ofícios são JSON e mandam os
números como número. Os demais valores vêm como a API os escreve.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, OutputRaiz, TextoMaiusculo, campo_de_ids

# ---------------------------------------------------------------- entradas


class InputSenadoOrcamentoLotes(InputBase):
    """Parâmetros de ``ScraperSenadoOrcamentoLotes.raspar()``: nenhum, a lista é a completa."""


class InputSenadoOrcamentoOficios(InputBase):
    """Parâmetros de ``ScraperSenadoOrcamentoOficios.raspar()``: sem protocolo nem código, todos os ofícios."""

    protocolo: TextoMaiusculo | list[TextoMaiusculo] | None = campo_de_ids(
        "Protocolo de apresentação do ofício, como `numero_protocolo_apresentacao`.", "CD261249149000"
    )
    codigo: int | list[int] | None = campo_de_ids(
        "Código do ofício sem protocolo de apresentação, como `id`; o ofício com protocolo só vai por `protocolo`.",
        1322,
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoOrcamentoLotes(OutputRaiz):
    """Lotes de emendas ao orçamento (``/orcamento/lista``), um por linha."""

    sigla_tipo_pl_orcamento: str = Field(description="Tipo do projeto: LOA, LDO ou PPA.", examples=["LOA"])
    descricao_tipo_pl_orcamento: str = Field(
        description="Nome do tipo do projeto.", examples=["Lei Orçamentária Anual"]
    )
    numero_materia: int = Field(description="Número do projeto de lei orçamentária.", examples=[29])
    ano_materia: int = Field(description="Ano do projeto.", examples=[2023])
    ano_execucao: int = Field(description="Ano em que o orçamento é executado.", examples=[2024])
    codigo_autor_orcamento: int = Field(description="Código do autor das emendas.", examples=[4290])
    nome_autor_orcamento: str = Field(
        description="Autor: parlamentar, bancada estadual ou comissão.", examples=["Abilio Brunini"]
    )
    email_autor_orcamento: str | None = Field(
        default=None,
        description="E-mail institucional do autor; falta em parte dos lotes.",
        examples=["dep.abiliobrunini@camara.leg.br"],
    )
    indicador_ativo: str = Field(description="Se o autor está ativo (Sim ou Não).", examples=["Não"])
    quantidade_emendas: int = Field(description="Emendas do lote.", examples=[10])
    data_operacao: str = Field(description="Dia da apresentação do lote (AAAA-MM-DD).", examples=["2023-11-29"])


class OutputSenadoOrcamentoOficios(OutputRaiz):
    """Ofícios de apoio às emendas (``/orcamento/oficios`` e ``/oficios/{protocolo ou codigo}``), um por linha."""

    protocolo: str | None = Field(
        description="Protocolo pedido em `protocolo`, em maiúsculas, ou nulo.", examples=["CD261249149000"]
    )
    codigo: int | None = Field(description="Código pedido em `codigo`, ou nulo.", examples=[1322])
    id: int = Field(description="Código do ofício.", examples=[9085])
    tratamento: str = Field(
        description="Cargo de quem assina, como escrito no ofício (Deputado(a), Senador(a), Prefeito...).",
        examples=["Deputado(a)"],
    )
    nome: str | None = Field(default=None, description="Nome de quem assina.", examples=["Igor Timo"])
    numero_protocolo_apresentacao: str | None = Field(
        default=None, description="Protocolo de apresentação; falta em parte dos ofícios.", examples=["CD261249149000"]
    )
    numero_protocolo_retirada: str | None = Field(
        default=None, description="Protocolo de retirada, no ofício retirado.", examples=["CD262625147800"]
    )
    data_inclusao: str = Field(
        description="Data e hora da inclusão (ISO 8601).", examples=["2026-12-21T18:48:12.000+00:00"]
    )
    emendas: list[dict[str, Any]] = Field(
        description=(
            "Emendas apoiadas, com número, ano, autor, tipo (como RP8 ou RP9), favorecido (nome e CNPJ), órgão, "
            "unidade orçamentária, ação e nota de empenho, como a API as escreve; parte delas só com tipo, "
            "favorecido e órgão."
        ),
        examples=[
            [
                {
                    "id": 2835,
                    "numero": "202360110003",
                    "ano": "2023",
                    "autor": "COM. DESENV REGIONAL E TURISMO",
                    "tipo": "RP8",
                    "cnpjFavorecido": "17963083000117",
                    "nomeFavorecido": "MUNICIPIO DE ARACUAI",
                    "codOrgaoUge": 56000,
                    "nomeOrgaoUge": "MINISTERIO DAS CIDADES",
                    "codUnidadeOrcamentaria": 56101,
                    "nomeUnidadeOrcamentaria": "MINISTERIO DAS CIDADES",
                    "acaoOrcamentaria": "00T1",
                    "notaEmpenho": "175004000012023NE001262",
                }
            ]
        ],
    )
