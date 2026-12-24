"""Schemas das listas de referência da API de Dados Abertos do Senado.

Servem a ``raspe.senado_referencias()``: tipos, siglas, classes e códigos que as
demais tabelas do Senado usam (tipos de colegiado, partidos, tipos de norma,
legislaturas, assuntos e entes dos processos). Cada lista tem colunas próprias, e a
tabela junta todas: a coluna que a lista não traz fica vazia.

As listas de ``processo/`` e de ``composicao/lideranca/`` vêm em JSON com os números
como números; as demais, em XML convertido, com os números como texto (``"587"``),
que o raspador converte nas colunas declaradas ``int``. Os demais valores vêm como a
API os escreve, inclusive ``"S"``/``"N"`` e as datas (AAAA-MM-DD, às vezes com a hora).
"""

from typing import Any, Literal

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

_SIM_NAO = "S ou N."

#: Listas do Senado, pelo caminho na API.
TabelaDoSenado = Literal[
    "comissao/lista/tiposColegiado",
    "composicao/lideranca/tipos",
    "composicao/lideranca/tipos-unidade",
    "composicao/lista/partidos",
    "composicao/lista/tiposCargo",
    "legislacao/classes",
    "legislacao/tiposNorma",
    "legislacao/tiposPublicacao",
    "legislacao/tiposVide",
    "legislacao/tiposdeclaracao/detalhe",
    "plenario/lista/legislaturas",
    "plenario/lista/tiposComparecimento",
    "plenario/tiposSessao",
    "processo/assuntos",
    "processo/classes",
    "processo/destinos",
    "processo/documento/tipos",
    "processo/documento/tipos-conteudo",
    "processo/entes",
    "processo/prazo/tipos",
    "processo/siglas",
    "processo/tipos-atualizacao",
    "processo/tipos-autor",
    "processo/tipos-decisao",
    "processo/tipos-situacao",
    "senador/lista/tiposUsoPalavra",
]


class InputSenadoReferencias(InputBase):
    """Parâmetros de ``ScraperSenadoReferencias.raspar()``."""

    tabela: TabelaDoSenado | list[TabelaDoSenado] = campo_de_ids(
        "Lista, pelo caminho na API (`processo/siglas`); uma lista de listas faz uma consulta por lista.",
        "processo/siglas",
        obrigatorio=True,
    )


class OutputSenadoReferencias(OutputRaiz):
    """Itens de uma lista de referência do Senado, um por linha."""

    tabela: str = Field(description="Lista pedida em `tabela`.", examples=["@@"])
    codigo: int | None = Field(
        default=None, description="Código do item, nas listas em XML e em `processo/classes`.", examples=["@@"]
    )
    id: int | None = Field(
        default=None,
        description="Código do item, nas demais listas de `processo/` e de `composicao/lideranca/`.",
        examples=["@@"],
    )
    sigla: str | None = Field(default=None, description="Sigla.", examples=["@@"])
    nome: str | None = Field(default=None, description="Nome.", examples=["@@"])
    descricao: str | None = Field(default=None, description="Descrição.", examples=["@@"])
    casa: str | None = Field(default=None, description="Casa: SF, CD ou CN.", examples=["@@"])
    sigla_casa: str | None = Field(
        default=None, description="Casa do tipo de sessão (`plenario/tiposSessao`): SF ou CN.", examples=["@@"]
    )
    ativo: str | None = Field(default=None, description=_SIM_NAO, examples=["@@"])
    indicador_ativo: str | None = Field(
        default=None, description=f"{_SIM_NAO} O `ativo` de `senador/lista/tiposUsoPalavra`.", examples=["@@"]
    )
    data_inicio: str | None = Field(
        default=None, description="Início da vigência do item, ou da legislatura.", examples=["@@"]
    )
    data_fim: str | None = Field(
        default=None, description="Fim da vigência do item, ou da legislatura; vazio no item vigente.", examples=["@@"]
    )
    tipo_sessao: str | None = Field(
        default=None, description="Sigla do tipo de sessão (`plenario/tiposSessao`).", examples=["@@"]
    )
    codigo_natureza: int | None = Field(
        default=None, description="Código da natureza do colegiado.", examples=["@@"]
    )
    descricao_natureza: str | None = Field(
        default=None, description="Natureza do colegiado (permanente, temporária...).", examples=["@@"]
    )
    data_criacao: str | None = Field(default=None, description="Criação do partido.", examples=["@@"])
    data_extincao: str | None = Field(
        default=None, description="Extinção do partido; vazio no partido ativo.", examples=["@@"]
    )
    iri: str | None = Field(
        default=None, description="Identificador do tipo no vocabulário do LexML.", examples=["@@"]
    )
    instanciavel: str | None = Field(
        default=None, description="1 se há normas do tipo, 0 se o tipo só agrupa outros.", examples=["@@"]
    )
    codigo_pai: int | None = Field(default=None, description="Código do tipo que agrupa este.", examples=["@@"])
    arvore: str | None = Field(
        default=None, description="Classe e as que a contêm, da mais geral à mais específica.", examples=["@@"]
    )
    caminho: str | None = Field(default=None, description="Caminho da classe na árvore.", examples=["@@"])
    nivel: int | None = Field(default=None, description="Profundidade da classe na árvore (1 na raiz).", examples=["@@"])
    definicao: str | None = Field(default=None, description="Definição da classe.", examples=["@@"])
    filhos: list[dict[str, Any]] | None = Field(
        default=None,
        description="Subclasses (`processo/classes`), cada uma com `codigo`, `nome` e os próprios `filhos`.",
        examples=["@@"],
    )
    numero_legislatura: int | None = Field(default=None, description="Número da legislatura.", examples=["@@"])
    data_eleicao: str | None = Field(default=None, description="Eleição da legislatura.", examples=["@@"])
    sessoes_legislativas: list[dict[str, Any]] | None = Field(
        default=None,
        description="Sessões legislativas da legislatura, com número, tipo, início e fim; vazio na legislatura futura.",
        examples=["@@"],
    )
    assunto_geral: str | None = Field(default=None, description="Assunto geral do processo.", examples=["@@"])
    assunto_especifico: str | None = Field(
        default=None, description="Assunto específico, dentro do geral.", examples=["@@"]
    )
    id_tipo_superior: int | None = Field(
        default=None, description="`id` do tipo que agrupa este, na mesma lista.", examples=["@@"]
    )
    sigla_tipo: str | None = Field(default=None, description="Sigla do tipo do ente.", examples=["@@"])
    descricao_tipo: str | None = Field(default=None, description="Tipo do ente.", examples=["@@"])
    tipo_atualizacao: str | None = Field(
        default=None, description="Tipo de atualização de processo (`processo/tipos-atualizacao`).", examples=["@@"]
    )
