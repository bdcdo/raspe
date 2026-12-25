"""Schemas do cadastro de servidores do Senado na API de Dados Abertos Administrativos.

Servem a ``raspe.senado_servidores()`` (o cadastro de quem tem ou teve vínculo com o Senado),
``raspe.senado_servidores_ativos()`` (os ativos, com jornada e lotação na hierarquia),
``raspe.senado_servidores_aposentados()``, ``raspe.senado_servidores_cedidos_ao_senado()``,
``raspe.senado_servidores_cedidos_pelo_senado()``, ``raspe.senado_servidores_exonerados()``,
``raspe.senado_servidores_pensionistas()``, ``raspe.senado_servidores_referencias()`` (os
cargos e as lotações) e ``raspe.senado_estagiarios()``.

Os valores saem como a API os escreve: as datas em AAAA-MM-DD nos pensionistas e em
DD/MM/AAAA nas demais tabelas, e os nomes sem máscara.
"""

from typing import Any, Literal

from pydantic import Field

from .base import FormatoCsvMixin, InputBase, OutputRaiz, TextoMaiusculo, campo_de_ids

#: Recortes prontos do cadastro, de ``/servidores/servidores/<recorte>``.
RecorteDeServidores = Literal["ativos", "comissionados", "efetivos", "inativos"]
#: Vínculo dos aposentados, de ``/servidores/aposentados-<vinculo>``.
VinculoDoAposentado = Literal["efetivos", "comissionados"]
#: Grupos de servidores de outros órgãos no Senado, pelo caminho na API.
GrupoDeCedidos = Literal["cedidos/para-senado", "cedidos/infraero-para-senado", "exercicio-provisorio"]
#: Listas de referência, de ``/servidores/<tabela>``.
TabelaDeServidores = Literal["cargos", "lotacoes"]

_NOME = "Nome, como a API o publica."
_NOME_EXEMPLO = ["PESSOA FICTÍCIA 1"]
_MATRICULA = "Matrícula no Senado."
_SEQUENCIAL = "Código no cadastro da API, que não é a matrícula."

# ---------------------------------------------------------------- entradas


class InputSenadoServidores(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoServidores.raspar()``: um recorte, ou os filtros; sem nada, todo o cadastro."""

    recorte: RecorteDeServidores | list[RecorteDeServidores] | None = campo_de_ids(
        "Recorte pronto da API, que não aceita os filtros: `ativos` (situação ATIVO), `inativos` (APOSENTADO), "
        "`comissionados` ou `efetivos` (o vínculo, em qualquer situação). Um de situação e um de vínculo se sobrepõem: "
        "juntos, repetem registros (o mesmo `sequencial`).",
        "ativos",
    )
    vinculo: Literal["EFETIVO", "COMISSIONADO", "REQUISITADO", "PARLAMENTAR", "EXERCICIO_PROVISORIO"] | None = Field(
        default=None, description="Vínculo com o Senado.", examples=["EFETIVO"]
    )
    situacao: Literal["ATIVO", "APOSENTADO", "DESLIGADO", "INATIVO"] | None = Field(
        default=None,
        description="Situação. Em 24/12/2026, nenhum registro tinha a situação INATIVO.",
        examples=["ATIVO"],
    )
    lotacao: TextoMaiusculo | None = Field(
        default=None,
        description="Sigla exata da lotação, sem diferença de maiúsculas; o nome da lotação não acha nada.",
        examples=["SEMID"],
    )
    cargo: TextoMaiusculo | None = Field(
        default=None, description="Nome exato do cargo, sem diferença de maiúsculas.", examples=["ADVOGADO"]
    )


class InputSenadoServidoresAposentados(InputBase):
    """Parâmetros de ``ScraperSenadoServidoresAposentados.raspar()``: um por vez, obrigatório."""

    vinculo: VinculoDoAposentado | list[VinculoDoAposentado] | None = campo_de_ids(
        "Lista completa dos aposentados de um vínculo: `efetivos` ou `comissionados`.", "efetivos"
    )
    matricula_efetivo: int | list[int] | None = campo_de_ids(
        "Matrícula de um efetivo aposentado. A que não está na lista sai sem linhas.", 38511
    )
    matricula_comissionado: int | list[int] | None = campo_de_ids(
        "Matrícula de um comissionado aposentado. A que não está na lista sai sem linhas.", 141796
    )


class InputSenadoServidoresCedidosAoSenado(InputBase):
    """Parâmetros de ``ScraperSenadoServidoresCedidosAoSenado.raspar()``."""

    grupo: GrupoDeCedidos | list[GrupoDeCedidos] = campo_de_ids(
        "Grupo: `cedidos/para-senado` (não inclui a Infraero), `cedidos/infraero-para-senado` ou "
        "`exercicio-provisorio` (vazio em 24/12/2026).",
        "cedidos/para-senado",
        obrigatorio=True,
    )


class InputSenadoServidoresPensionistas(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoServidoresPensionistas.raspar()``: só o formato, a lista é a completa."""


class InputSenadoServidoresReferencias(InputBase):
    """Parâmetros de ``ScraperSenadoServidoresReferencias.raspar()``."""

    tabela: TabelaDeServidores | list[TabelaDeServidores] = campo_de_ids(
        "Lista: `cargos` ou `lotacoes`.", "lotacoes", obrigatorio=True
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoServidores(OutputRaiz):
    """Cadastro de servidores e parlamentares do Senado (``/servidores/servidores``), um vínculo por linha."""

    recorte: str | None = Field(description="Recorte pedido em `recorte`, ou nulo.", examples=["ativos"])
    sequencial: int = Field(description=_SEQUENCIAL, examples=[3016498])
    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    vinculo: str = Field(
        description="Vínculo: EFETIVO, COMISSIONADO, REQUISITADO, PARLAMENTAR ou EXERCICIO_PROVISORIO.",
        examples=["COMISSIONADO"],
    )
    situacao: str | None = Field(
        default=None, description="Situação: ATIVO, APOSENTADO ou DESLIGADO.", examples=["DESLIGADO"]
    )
    cargo_nome: str | None = Field(
        default=None, description="Cargo.", examples=["TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO"]
    )
    padrao: str | None = Field(default=None, description="Padrão do cargo efetivo.", examples=["M36"])
    especialidade: str | None = Field(
        default=None,
        description="Especialidade (igual ao cargo em todos os registros vistos).",
        examples=["TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO"],
    )
    funcao_codigo: int | None = Field(
        default=None, description="Código da função. Nulo com `formato=\"csv\"`, que não o traz.", examples=[96]
    )
    funcao_nome: str | None = Field(
        default=None, description="Função comissionada.", examples=["AJUDANTE PARLAMENTAR JÚNIOR"]
    )
    lotacao_sigla: str | None = Field(default=None, description="Sigla da lotação.", examples=["NAPOSE"])
    lotacao_nome: str | None = Field(default=None, description="Lotação.", examples=["Aposentados - SEEP"])
    categoria_codigo: str = Field(description="Código da categoria.", examples=["TL"])
    categoria_nome: str = Field(description="Categoria.", examples=["TECNICO LEGISLATIVO"])
    cedido_tipo_cessao: str | None = Field(
        default=None, description="Sentido da cessão: `para SF` ou `pelo SF`.", examples=["pelo SF"]
    )
    cedido_orgao_origem: str | None = Field(
        default=None, description="Órgão de origem do cedido ao Senado.", examples=["CÂMARA DOS DEPUTADOS"]
    )
    cedido_orgao_destino: str | None = Field(
        default=None, description="Órgão de destino do cedido pelo Senado.", examples=["STF"]
    )
    ano_admissao: int = Field(description="Ano da admissão.", examples=[2011])


class OutputSenadoServidoresAtivos(OutputRaiz):
    """Servidores ativos (``/servidores``), com a jornada, o afastamento e a lotação na hierarquia, um por linha."""

    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    tipo_vinculo: str = Field(description="Vínculo: EFETIVO, COMISSIONADO ou REQUISITADO.", examples=["EFETIVO"])
    data_admissao: str = Field(description="Dia da admissão (DD/MM/AAAA).", examples=["02/12/2019"])
    cargo: str | None = Field(
        default=None,
        description="Cargo; só o efetivo o tem.",
        examples=["TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO"],
    )
    categoria: str | None = Field(
        default=None, description="Categoria; só o efetivo a tem.", examples=["TECNICO LEGISLATIVO"]
    )
    funcao: str | None = Field(default=None, description="Função comissionada.", examples=["CHEFE DE SERVIÇO"])
    afastamento: str | None = Field(
        default=None, description="Afastamento em curso (férias, licença, cessão).", examples=["SERVIDOR EM FÉRIAS"]
    )
    isencao_ponto: str | None = Field(
        default=None,
        description="Regime especial de frequência, com o ato que o concedeu.",
        examples=["Servidor sob regime especial de frequência"],
    )
    jornada_semanal: str = Field(description="Jornada semanal.", examples=["35 Horas"])
    hierarquia_completa: list[dict[str, Any]] = Field(
        description="Lotação, do Senado até a unidade: `nome` (sigla e nome), `prefixo` e `nivel` de cada degrau.",
        examples=[[{"nome": "SF - Senado Federal", "prefixo": "1.", "nivel": 1}]],
    )


class OutputSenadoServidoresAposentados(OutputRaiz):
    """Servidores aposentados (``/servidores/aposentados-efetivos`` e ``-comissionados``), um por linha."""

    vinculo: str | None = Field(description="Vínculo pedido em `vinculo`, ou nulo.", examples=["efetivos"])
    matricula_efetivo: int | None = Field(
        description="Matrícula pedida em `matricula_efetivo`, ou nulo.", examples=[38511]
    )
    matricula_comissionado: int | None = Field(
        description="Matrícula pedida em `matricula_comissionado`, ou nulo.", examples=[141796]
    )
    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    matricula: int = Field(description=_MATRICULA, examples=[38511])
    categoria: str = Field(description="Categoria.", examples=["TÉCNICO", "CARGO EM COMISSÃO"])
    cargo: str | None = Field(
        default=None, description="Cargo.", examples=["TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO"]
    )
    data_aposentadoria: str = Field(description="Dia da aposentadoria (DD/MM/AAAA).", examples=["20/12/2016"])
    tipo_aposentadoria: str | None = Field(
        default=None,
        description="Tipo; a API escreve a voluntária com e sem acento.",
        examples=["VOLUNTARIA", "VOLUNTÁRIA"],
    )


class OutputSenadoServidoresCedidosAoSenado(OutputRaiz):
    """Servidores de outros órgãos em exercício no Senado (``/servidores/<grupo>``), um por linha."""

    grupo: str = Field(description="Grupo pedido em `grupo`.", examples=["cedidos/para-senado"])
    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    matricula: int = Field(description=_MATRICULA, examples=[348603])
    data_exercicio: str = Field(description="Dia do início do exercício (DD/MM/AAAA).", examples=["15/02/2019"])
    lotacao: str = Field(description="Lotação no Senado.", examples=["Secretaria de Relações Internacionais"])
    orgao_origem: str | None = Field(
        default=None,
        description="Órgão de origem; só `cedidos/para-senado` o traz.",
        examples=["TRIBUNAL REGIONAL FEDERAL DA 1ª REGIÃO"],
    )


class OutputSenadoServidoresCedidosPeloSenado(OutputRaiz):
    """Servidores do Senado cedidos a outros órgãos (``/servidores/cedidos/pelo-senado``), um por linha."""

    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    matricula: int = Field(description=_MATRICULA, examples=[105081])
    cargo: str = Field(description="Cargo no Senado.", examples=["ANALISTA DE TECNOLOGIA DA INFORMAÇÃO"])
    categoria: str = Field(description="Categoria.", examples=["ANALISTA LEGISLATIVO"])
    orgao: str = Field(description="Órgão de destino, pelo nome ou pela sigla.", examples=["CÂMARA DOS DEPUTADOS"])


class OutputSenadoServidoresExonerados(OutputRaiz):
    """Exonerações (``/servidores/exonerados``), uma por linha: a mesma pessoa pode ter várias."""

    matricula: int = Field(description=_MATRICULA, examples=[407681])
    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    forma_vacancia: str = Field(
        description="EXONERAÇÃO ou EXONERAÇÃO A PEDIDO.", examples=["EXONERAÇÃO", "EXONERAÇÃO A PEDIDO"]
    )
    data_exercicio: str = Field(description="Dia do início do exercício (DD/MM/AAAA).", examples=["27/03/2023"])
    data_vacancia: str = Field(description="Dia da exoneração (DD/MM/AAAA).", examples=["23/12/2026"])


class OutputSenadoServidoresPensionistas(OutputRaiz):
    """Pensionistas (``/servidores/pensionistas``), um por linha, com quem instituiu a pensão."""

    sequencial: int = Field(description=_SEQUENCIAL, examples=[4221494])
    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    vinculo: str = Field(
        description="Vínculo do instituidor: EFETIVO, COMISSIONADO ou PARLAMENTAR.", examples=["EFETIVO"]
    )
    fundamento: str = Field(
        description="Fundamento legal da pensão.", examples=['L 8112/90-VITALICIA Art. 217, I, "c"']
    )
    categoria_codigo: str = Field(description="Código da categoria do instituidor.", examples=["TL"])
    categoria_nome: str = Field(description="Categoria do instituidor.", examples=["TECNICO LEGISLATIVO"])
    cargo_nome: str | None = Field(
        default=None, description="Cargo do instituidor.", examples=["ASSISTENTE DE PLENÁRIOS E PORTARIA"]
    )
    funcao_codigo: int | None = Field(default=None, description="Código da função do instituidor.", examples=[10018])
    funcao_nome: str | None = Field(
        default=None, description="Função do instituidor.", examples=["CHEFE DE SEÇÃO (APOSENTADO)"]
    )
    nome_instituidor: str = Field(
        description="Nome de quem instituiu a pensão, como a API o publica.", examples=["PESSOA FICTÍCIA 2"]
    )
    ano_exercicio: int = Field(description="Ano em que o instituidor entrou em exercício.", examples=[1974])
    data_obito: str | None = Field(
        default=None, description="Dia do óbito do instituidor (AAAA-MM-DD).", examples=["2014-08-22"]
    )
    data_inicio_pensao: str = Field(description="Dia do início da pensão (AAAA-MM-DD).", examples=["2014-08-22"])


class OutputSenadoServidoresReferencias(OutputRaiz):
    """Cargos (``/servidores/cargos``) e lotações (``/servidores/lotacoes``) do Senado, um item por linha."""

    tabela: str = Field(description="Lista pedida em `tabela`.", examples=["lotacoes"])
    sigla: str | None = Field(
        default=None, description="Sigla da lotação; nula nos cargos, que só têm nome.", examples=["ASCONT"]
    )
    nome: str = Field(
        description="Nome. Nas lotações, vem com espaços à esquerda, como a API os escreve.",
        examples=["ASSESSORIA AO COMITÊ DE CONTRATAÇÕES", "À DISPOSIÇÃO"],
    )


class OutputSenadoEstagiarios(OutputRaiz):
    """Estagiários do Senado (``/colaboradores/estagiarios``), um por linha."""

    nome: str = Field(description=_NOME, examples=_NOME_EXEMPLO)
    curso: str = Field(description="Curso.", examples=["Processos Gerenciais"])
    sigla_orgao: str = Field(description="Sigla da unidade do estágio.", examples=["NGCTI"])
    nome_orgao: str = Field(
        description="Unidade do estágio.",
        examples=["NÚCLEO DE GESTÃO DE CONTRATOS DE TECNOLOGIA DA INFORMAÇÃO"],
    )
