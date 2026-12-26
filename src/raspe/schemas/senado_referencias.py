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
    "senador/partidos",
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

    tabela: str = Field(description="Lista pedida em `tabela`.", examples=["processo/destinos"])
    codigo: int | None = Field(
        default=None, description="Código do item, nas listas em XML e em `processo/classes`.", examples=[33254494]
    )
    id: int | None = Field(
        default=None,
        description="Código do item, nas demais listas de `processo/` e de `composicao/lideranca/`.",
        examples=[81],
    )
    sigla: str | None = Field(default=None, description="Sigla.", examples=["PROMULGACAO"])
    nome: str | None = Field(default=None, description="Nome.", examples=["Classificação Temática Unificada"])
    descricao: str | None = Field(default=None, description="Descrição.", examples=["Ao arquivo"])
    casa: str | None = Field(default=None, description="Casa: SF, CD ou CN.", examples=["SF"])
    sigla_casa: str | None = Field(
        default=None, description="Casa do tipo de sessão (`plenario/tiposSessao`): SF ou CN.", examples=["CN"]
    )
    ativo: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    indicador_ativo: str | None = Field(
        default=None, description=f"{_SIM_NAO} O `ativo` de `senador/lista/tiposUsoPalavra`.", examples=["S"]
    )
    data_inicio: str | None = Field(
        default=None, description="Início da vigência do item, ou da legislatura.", examples=["2009-11-25"]
    )
    data_fim: str | None = Field(
        default=None,
        description="Fim da vigência do item, ou da legislatura; vazio no item vigente.",
        examples=["2009-12-22"],
    )
    tipo_sessao: str | None = Field(
        default=None, description="Sigla do tipo de sessão (`plenario/tiposSessao`).", examples=["CNJ"]
    )
    codigo_natureza: int | None = Field(default=None, description="Código da natureza do colegiado.", examples=[1])
    descricao_natureza: str | None = Field(
        default=None, description="Natureza do colegiado (permanente, temporária...).", examples=["Permanente"]
    )
    data_criacao: str | None = Field(default=None, description="Criação do partido.", examples=["1990-02-22"])
    data_extincao: str | None = Field(
        default=None, description="Extinção do partido; vazio no partido ativo.", examples=["1937-12-02"]
    )
    iri: str | None = Field(
        default=None,
        description="Identificador do tipo no vocabulário do LexML.",
        examples=["http://www.lexml.gov.br/sigen#AtoDoPresidenteDaCamaraDosDeputados"],
    )
    instanciavel: str | None = Field(
        default=None, description="1 ou 0. O tipo 0 só agrupa outros, que o trazem em `codigo_pai`.", examples=["1"]
    )
    codigo_pai: int | None = Field(default=None, description="Código do tipo que agrupa este.", examples=[412])
    arvore: str | None = Field(
        default=None,
        description="Nome da classe recuado com traços conforme o nível, para mostrar a árvore.",
        examples=["Classificação Temática Unificada"],
    )
    caminho: str | None = Field(
        default=None,
        description="Classes da raiz até esta, separadas por ` / `.",
        examples=["Classificação Temática Unificada"],
    )
    nivel: int | None = Field(default=None, description="Profundidade da classe na árvore (1 na raiz).", examples=[1])
    definicao: str | None = Field(
        default=None,
        description="Definição da classe.",
        examples=["Diz respeito a todas as modalidades de transporte aéreo de cargas e passageiros."],
    )
    filhos: list[dict[str, Any]] | None = Field(
        default=None,
        description="Subclasses (`processo/classes`), cada uma com `codigo`, `nome` e os próprios `filhos`.",
        examples=[[{"codigo": 33808987, "nome": "Cultura", "filhos": []}]],
    )
    numero_legislatura: int | None = Field(default=None, description="Número da legislatura.", examples=[59])
    data_eleicao: str | None = Field(default=None, description="Eleição da legislatura.", examples=["2030-10-06"])
    sessoes_legislativas: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Sessões legislativas da legislatura (número, tipo, início, fim e, em algumas, o intervalo), com as chaves "
            "da API; lista vazia na legislatura futura."
        ),
        examples=[[{"NumeroSessaoLegislativa": "1", "DataInicio": "2015-01-01", "DataFim": "2015-01-01"}]],
    )
    assunto_geral: str | None = Field(
        default=None, description="Assunto geral do processo.", examples=["Administrativo"]
    )
    assunto_especifico: str | None = Field(
        default=None, description="Assunto específico, dentro do geral.", examples=["Administrativo"]
    )
    id_tipo_superior: int | None = Field(
        default=None, description="`id` do tipo que agrupa este, na mesma lista.", examples=[21]
    )
    sigla_tipo: str | None = Field(default=None, description="Sigla do tipo do ente.", examples=["ENTE_JURIDICO"])
    descricao_tipo: str | None = Field(
        default=None, description="Tipo do ente.", examples=["Ente Jurídico - não categorizado"]
    )
    tipo_atualizacao: str | None = Field(
        default=None,
        description="Tipo de atualização de processo (`processo/tipos-atualizacao`).",
        examples=["ALTERACAO_GERAL"],
    )
