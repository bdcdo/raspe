"""Schemas dos blocos parlamentares e das lideranças na API de Dados Abertos do Senado.

Servem a ``raspe.senado_blocos()``, ``raspe.senado_blocos_detalhes()`` e
``raspe.senado_liderancas()``. As tabelas se cruzam pelo código do bloco
(``codigo_bloco``) e pelo código do parlamentar na base do Senado
(``codigo_parlamentar``, o mesmo das tabelas de senadores).

A lista de blocos é XML convertido: a API manda os números como texto (``"346"``), e o
raspador os converte nas colunas declaradas ``int``. Os detalhes do bloco e as
lideranças são JSON. Os valores vêm como a API os escreve, inclusive as datas, em
AAAA-MM-DD na lista e nas lideranças e DD/MM/AAAA nos detalhes do bloco.
"""

from typing import Any, Literal

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

# ---------------------------------------------------------------- entradas


class InputSenadoBlocos(InputBase):
    """Parâmetros de ``ScraperSenadoBlocos.raspar()``: nenhum, a API lista os blocos em atividade."""


class InputSenadoBlocosDetalhes(InputBase):
    """Parâmetros de ``ScraperSenadoBlocosDetalhes.raspar()``."""

    codigo_bloco: int | list[int] = campo_de_ids(
        "Código do bloco, como o `codigo_bloco` de `raspe.senado_blocos()` (346 é o Bloco Parlamentar Aliança).",
        346, obrigatorio=True,
    )


class InputSenadoLiderancas(InputBase):
    """Parâmetros de ``ScraperSenadoLiderancas.raspar()``.

    Sem filtro de código (``casa`` e os de tipo não contam), vêm só as lideranças vigentes. Com ``codigo``,
    ``codigo_parlamentar``, ``codigo_partido`` ou ``codigo_bloco``, vêm vigentes e
    encerradas; ``vigente=["S", "N"]`` traz toda a história. Não há filtro de período:
    a API só devolveria as lideranças contidas inteiras nele (filtre ``data_designacao``).
    """

    codigo: int | list[int] | None = campo_de_ids("Código da designação, como a coluna `codigo`.", 15336)
    casa: Literal['SF', 'CD', 'CN'] | None = Field(
        default=None, description="Casa da liderança: SF (Senado), CD (Câmara) ou CN (Congresso).", examples=["SF"],
    )
    id_tipo_unidade_lideranca: int | None = Field(
        default=None,
        description="Tipo de unidade de liderança, como a coluna `id_tipo_unidade_lideranca` (1 é partido no Senado).",
        examples=[1],
    )
    codigo_parlamentar: int | list[int] | None = campo_de_ids(
        "Código do parlamentar na base do Senado (nos senadores, o `codigo_parlamentar`).", 5012
    )
    vigente: Literal['S', 'N'] | list[Literal['S', 'N']] | None = Field(
        default=None,
        description=(
            "S para só as vigentes, N para só as encerradas; [\"S\", \"N\"] faz as duas consultas, toda a "
            "história. Sem ele, as vigentes, ou as duas com um filtro de código."
        ),
        examples=["N"],
    )
    sigla_tipo_lideranca: str | None = Field(
        default=None,
        description="Tipo de liderança, como a coluna `sigla_tipo_lideranca` (L é líder).",
        examples=["L"],
    )
    codigo_partido: int | list[int] | None = campo_de_ids("Código do partido na base do Senado.", 71)
    codigo_bloco: int | list[int] | None = campo_de_ids(
        "Código do bloco, como o `codigo_bloco` de `raspe.senado_blocos()`.", 346
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoBlocos(OutputRaiz):
    """Saída de ``ScraperSenadoBlocos.raspar()``: um bloco em atividade por linha."""

    codigo_bloco: int = Field(description="Código do bloco.", examples=[346])
    nome_bloco: str = Field(description="Nome do bloco.", examples=["Bloco Parlamentar Aliança"])
    nome_apelido: str = Field(description="Apelido do bloco.", examples=["BLALIANÇA"])
    data_criacao: str = Field(description="Criação do bloco (YYYY-MM-DD).", examples=["2023-03-20"])
    membros: list[dict[str, Any]] = Field(
        description=(
            "Partidos que aderiram ao bloco, com a data de adesão e, nos que saíram, a de desligamento; "
            "vazia no bloco sem partidos."
        ),
        examples=[[
            {
                "Partido": {"CodigoPartido": "577", "SiglaPartido": "PODE", "NomePartido": "Podemos"},
                "DataAdesao": "2025-02-18",
            },
        ]],
    )


class OutputSenadoBlocosDetalhes(OutputRaiz):
    """Saída de ``ScraperSenadoBlocosDetalhes.raspar()``: um bloco por linha."""

    codigo_bloco: int = Field(description="Bloco pedido em `codigo_bloco`.", examples=[346])
    id: int = Field(description="Código do bloco, como a API o manda.", examples=[239])
    id_bloco: int = Field(description="Código do bloco, repetido pela API.", examples=[239])
    sigla_casa: str = Field(description="Casa do bloco: SF ou CD.", examples=["CD"])
    nome_bloco: str = Field(description="Nome do bloco.", examples=["PMDB, PSDB, PP, PSD, PTN, PHS, PV, PTdoB"])
    nome_apelido_bloco: str | None = Field(
        default=None, description="Apelido do bloco (nos do Senado e em alguns da Câmara).", examples=["BLALIANÇA"],
    )
    sigla_bloco: str | None = Field(
        default=None,
        description="Sigla do bloco (nos da Câmara).",
        examples=["PMDB, PSDB, PP, PSD, PTN, PHS, PV, PTdoB"],
    )
    data_criacao: str = Field(
        description="Criação do bloco, como a API a escreve (DD/MM/AAAA).", examples=["01/02/2017"],
    )
    composicao_bloco: list[dict[str, Any]] = Field(
        description="Partidos do bloco, com os dados do partido, a adesão e o desligamento; vazia sem partidos.",
        examples=[[
            {
                "id": "812",
                "idBloco": "346",
                "idPartido": "418",
                "partido": {
                    "idPartido": "418",
                    "siglaPartido": "PP",
                    "nomePartido": "Progressistas",
                    "dataCriacao": "26/02/2003",
                    "indicadorPartidoMate": "S",
                },
                "dataAdesao": "20/03/2023",
                "idComposicaoBloco": "812",
                "sequenciaOrdemDia": "1",
            },
        ]],
    )
    unidades_lideranca_bloco: list[dict[str, Any]] = Field(
        description=(
            "Unidades de liderança do bloco, cada uma com as lideranças, as encerradas também, como a API as "
            "aninha (`liderancas` > `lideranca`, objeto quando há uma só; ausente sem nenhuma). Em linhas, use "
            "`raspe.senado_liderancas(codigo_bloco=...)`."
        ),
        examples=[[{"id": "673", "idUnidadeLideranca": "673", "idBloco": "239", "sequenciaOrdem": "99"}]],
    )


class OutputSenadoLiderancas(OutputRaiz):
    """Saída de ``ScraperSenadoLiderancas.raspar()``: uma designação para liderança por linha."""

    codigo: int = Field(description="Código da designação.", examples=[2269])
    casa: str = Field(description="Casa da liderança: SF, CD ou CN.", examples=["SF"])
    sigla_tipo_lideranca: str = Field(description="Tipo de liderança (L, líder; V, vice-líder...).", examples=["L"])
    descricao_tipo_lideranca: str = Field(
        description="Descrição do tipo de liderança.", examples=["Líder do Senado Federal"],
    )
    id_tipo_unidade_lideranca: int = Field(description="Código do tipo de unidade de liderança.", examples=[1])
    sigla_tipo_unidade_lideranca: str = Field(
        description="Tipo de unidade (P, partido; B, bloco; G, governo...).", examples=["P"],
    )
    descricao_tipo_unidade_lideranca: str = Field(
        description="Descrição da unidade de liderança.", examples=["Liderança de Partido no Senado Federal"],
    )
    codigo_parlamentar: int = Field(
        description=(
            "Código do parlamentar na base do Senado, também para deputados (nos senadores, o "
            "`codigo_parlamentar`)."
        ),
        examples=[5012],
    )
    codigo_deputado: int | None = Field(
        default=None,
        description="Código do parlamentar na Câmara (o `id` das tabelas de deputados), se tiver.",
        examples=[160509],
    )
    nome_parlamentar: str = Field(description="Nome parlamentar.", examples=["Randolfe Rodrigues"])
    forma_tratamento_parlamentar: str = Field(
        description="Senador, Senadora, Deputado ou Deputada.", examples=["Deputado"],
    )
    uf: str | None = Field(default=None, description="UF do parlamentar.", examples=["AP"])
    codigo_partido_filiacao: int | None = Field(
        default=None, description="Partido de filiação do parlamentar (código na base do Senado).", examples=[557],
    )
    sigla_partido_filiacao: str | None = Field(
        default=None, description="Sigla do partido de filiação.", examples=["PSD"],
    )
    nome_partido_filiacao: str | None = Field(
        default=None, description="Nome do partido de filiação.", examples=["Partido Social Democrático"],
    )
    numero_ordem_vice_lider: int | None = Field(
        default=None, description="Ordem do vice-líder; nulo no líder.", examples=[3],
    )
    codigo_partido: int | None = Field(
        default=None, description="Partido liderado, na liderança de partido.", examples=[557],
    )
    sigla_partido: str | None = Field(default=None, description="Sigla do partido liderado.", examples=["PSD"])
    nome_partido: str | None = Field(
        default=None, description="Nome do partido liderado.", examples=["Partido Social Democrático"],
    )
    codigo_bloco: int | None = Field(
        default=None,
        description="Bloco liderado, na liderança de bloco (o `codigo_bloco` dos blocos).",
        examples=[274],
    )
    sigla_bloco: str | None = Field(
        default=None, description="Sigla do bloco liderado.", examples=["Bloco"],
    )
    nome_bloco: str | None = Field(
        default=None, description="Nome do bloco liderado.", examples=["Bloco Parlamentar Vanguarda"],
    )
    data_designacao: str = Field(description="Designação (YYYY-MM-DD).", examples=["2011-12-21"])
    data_termino: str | None = Field(
        default=None, description="Fim da liderança (YYYY-MM-DD); nulo na vigente.", examples=["2015-01-31"],
    )
    observacoes: list[dict[str, Any]] | None = Field(
        default=None,
        description="Observações da designação; nula sem observação.",
        examples=[[{"codigo": 5442, "observacao": "Conforme Of 5/2023 LidGovCN"}]],
    )
