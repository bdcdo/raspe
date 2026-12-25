"""Schemas dos quadros de pessoal e da gestão do Senado (API de Dados Abertos Administrativos).

Servem a ``raspe.senado_quantitativos_pessoal()``, ``raspe.senado_quantitativos_cargos_funcoes()``,
``raspe.senado_previsao_aposentadoria()``, ``raspe.senado_quadro_estabilidade()``,
``raspe.senado_diretores_coordenadores()``, ``raspe.senado_quadro_cargos_efetivos()``,
``raspe.senado_quadro_cargos_efetivos_categorias()`` e ``raspe.senado_quadro_funcoes_comissionadas()``.

Nos quadros que comparam duas datas, a API chama a mais antiga de ``Ant`` sem dizer qual é; no de
funções comissionadas, o mesmo par é ``totalAnoAnterior`` e ``totalHoje``. A entrada das tabelas sem
``formato`` é ``InputSenadoAdmSemFiltro``, de :mod:`raspe.schemas.senado_adm`.
"""

from typing import Any, Literal

from pydantic import Field

from .base import FormatoCsvMixin, InputBase, OutputRaiz

# ---------------------------------------------------------------- entradas


class InputSenadoQuantitativos(FormatoCsvMixin):
    """Parâmetros de ``raspar()`` nos quantitativos: só o formato, a lista é a completa."""


class InputSenadoDiretoresCoordenadores(InputBase):
    """Parâmetros de ``ScraperSenadoDiretoresCoordenadores.raspar()``: só o formato, a lista é a completa."""

    formato: Literal["json", "agrupado"] = Field(
        default="json",
        description=(
            "Rota da consulta: `json`, a lista, ou `agrupado`, a que a API publica com uma chave por setor superior. "
            "As linhas e as colunas são as mesmas."
        ),
        examples=["agrupado"],
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoQuantitativosPessoal(OutputRaiz):
    """Servidores efetivos, aposentados e pensões por padrão da carreira (``/servidores/quantitativos/pessoal``)."""

    grupo: str = Field(description="Letra do plano de carreira.", examples=["A"])
    plano_carreira: str = Field(
        description="Cargos do plano de carreira.",
        examples=["Cargos: Consultor Legislativo, Advogado do Senado Federal"],
    )
    padrao_nivel_referencia: str = Field(description="Padrão, nível ou referência.", examples=["S45"])
    nivel_escolaridade: str = Field(description="Nível de escolaridade do cargo.", examples=["Nível III"])
    classe: str = Field(description="Classe da carreira (`--` onde não há).", examples=["ESPECIAL"])
    estaveis: int = Field(description="Servidores estáveis no padrão.", examples=[253])
    nao_estaveis: int = Field(description="Servidores não estáveis no padrão.", examples=[1])
    subtotal: int = Field(description="Servidores ativos no padrão.", examples=[254])
    vagos: int = Field(
        description="Cargos vagos do `grupo` inteiro, repetidos em cada linha dele: não some entre as linhas.",
        examples=[61],
    )
    total_ativo: int = Field(
        description=(
            "Total de cargos, ocupados e vagos, do `grupo` inteiro, repetido em cada linha dele: não some entre as "
            "linhas."
        ),
        examples=[317],
    )
    aposentados: int = Field(description="Aposentados no padrão.", examples=[165])
    instituidores_pensao: int = Field(description="Instituidores de pensão no padrão.", examples=[31])
    total_inativo: int = Field(description="Aposentados e instituidores de pensão no padrão.", examples=[196])
    beneficiarios_pensao: int = Field(description="Beneficiários de pensão no padrão.", examples=[40])


class OutputSenadoQuantitativosCargosFuncoes(OutputRaiz):
    """Cargos em comissão e funções de confiança por nível (``/servidores/quantitativos/cargos-funcoes``)."""

    nivel: str = Field(description="Nível da função ou do cargo.", examples=["FC-5"])
    tab_venc: str = Field(
        description="Tabela de vencimento: funções comissionadas ou cargos em comissão.",
        examples=["FUNCAO COMISSIONADA"],
    )
    com_opcao: int = Field(description="Ocupados com opção (a API não diz qual).", examples=[2])
    sem_opcao: int = Field(description="Ocupados sem opção.", examples=[0])
    sem_vinculo: int = Field(description="Ocupados por quem não tem vínculo.", examples=[0])
    subtotal: int = Field(description="Total de ocupados.", examples=[2])
    vago: int = Field(description="Vagos.", examples=[0])
    total: int = Field(description="Ocupados e vagos.", examples=[2])


class OutputSenadoPrevisaoAposentadoria(OutputRaiz):
    """Servidores por mês em que adquirem o direito à aposentadoria (``/servidores/previsao-aposentadoria``)."""

    cargo: str = Field(description="Cargo (a especialidade).", examples=["ADVOGADO"])
    categoria: str = Field(description="Categoria do cargo.", examples=["ADVOGADO"])
    ano_direito: int = Field(description="Ano em que o direito é adquirido; pode ser passado.", examples=[2014])
    mes_direito: int = Field(description="Mês em que o direito é adquirido.", examples=[2])
    quantidade: int = Field(description="Quantidade de servidores.", examples=[1])


class OutputSenadoQuadroEstabilidade(OutputRaiz):
    """Servidores estáveis e não estáveis por cargo (``/servidores/quadro-servidores-estaveis-e-nao-estaveis``)."""

    cargo: str = Field(description="Cargo.", examples=["ANALISTA LEGISLATIVO"])
    qtd_estaveis_ant: int = Field(description="Estáveis na data anterior.", examples=[717])
    qtd_estaveis_hoje: int = Field(description="Estáveis hoje.", examples=[846])
    variacao_estaveis: float = Field(description="Variação dos estáveis, em %.", examples=[18.0])
    qtd_nao_estaveis_ant: int = Field(description="Não estáveis na data anterior.", examples=[528])
    qtd_nao_estaveis_hoje: int = Field(description="Não estáveis hoje.", examples=[452])
    variacao_nao_estaveis: float = Field(description="Variação dos não estáveis, em %.", examples=[-14.4])


class OutputSenadoDiretoresCoordenadores(OutputRaiz):
    """Titulares dos setores e seus substitutos (``/gestao/diretores-e-coordenadores``), um setor por linha."""

    sequencia: int = Field(description="Ordem do setor na lista.", examples=[1])
    sequencia_grupo: int = Field(description="Ordem do setor superior na lista.", examples=[1])
    setor_sigla_setor_superior: str | None = Field(
        default=None, description="Sigla do setor superior, que agrupa a lista.", examples=["SF"]
    )
    setor_nome_setor_superior: str | None = Field(
        default=None, description="Nome do setor superior.", examples=["SENADO FEDERAL"]
    )
    setor_sigla: str = Field(description="Sigla do setor.", examples=["TRSECR"])
    setor_nome: str = Field(description="Nome do setor.", examples=["TERCEIRA SECRETARIA"])
    setor_telefone: str | None = Field(default=None, description="Telefone do setor.", examples=["(61)3303-1874"])
    setor_endereco: str | None = Field(
        default=None, description="Endereço do setor.", examples=["SENADO FEDERAL BLOCO 02  2º PAVIMENTO  "]
    )
    setor_codigo: int | None = Field(
        default=None, description="Código do setor (0 em todos em 24/12/2026).", examples=[0]
    )
    titular_matricula: int | None = Field(default=None, description="Matrícula do titular.", examples=[400583])
    titular_nome: str | None = Field(
        default=None, description="Nome do titular.", examples=["ANA PAULA DIAS LOBATO NOVA ALVES"]
    )
    titular_cargo: str | None = Field(
        default=None, description="Cargo do titular no setor.", examples=["TERCEIRO SECRETÁRIO"]
    )
    titular_email: str | None = Field(
        default=None, description="E-mail do titular.", examples=["sen.anapaulalobato@senado.leg.br"]
    )
    titular_referencia_chefia: str | None = Field(
        default=None, description="Nível da função de chefia.", examples=["SN01"]
    )
    substituto_matricula: int | None = Field(
        default=None, description="Matrícula do substituto (nula sem substituição em curso).", examples=[225700]
    )
    substituto_nome: str | None = Field(
        default=None, description="Nome do substituto.", examples=["ANTONIO LISBOA DE QUEIROZ"]
    )
    substituto_data_inicio: str | None = Field(
        default=None, description="Início da substituição (DD/MM/AAAA).", examples=["14/12/2026"]
    )
    substituto_data_fim: str | None = Field(
        default=None, description="Fim da substituição (DD/MM/AAAA).", examples=["31/12/2026"]
    )


class _Especialidade(OutputRaiz):
    """A especialidade do cargo efetivo, antes dos totais."""

    categoria: str = Field(description="Categoria do cargo.", examples=["ADVOGADO"])
    nivel: str = Field(description="Nível do cargo.", examples=["III"])
    especialidade: str = Field(description="Especialidade.", examples=["ADVOGADO"])


class _CategoriaDeCargos(OutputRaiz):
    """A categoria da linha de totais, antes deles."""

    categoria: str | None = Field(
        default=None, description="Categoria do cargo; nula na linha do total geral.", examples=["ADVOGADO"]
    )


class _TotaisDeCargos(OutputRaiz):
    """Cargos efetivos ocupados e vagos, hoje e na data anterior, com a variação."""

    total_cargos_hoje: int = Field(description="Total de cargos hoje.", examples=[49])
    total_ocupados_ant: int = Field(description="Ocupados na data anterior.", examples=[44])
    total_ocupados_hoje: int = Field(description="Ocupados hoje.", examples=[48])
    total_vagos_ant: int = Field(description="Vagos na data anterior.", examples=[5])
    total_vagos_hoje: int = Field(description="Vagos hoje.", examples=[1])
    variacao_ocupados: float = Field(
        description="Variação dos ocupados, em % (0 quando não havia nenhum).", examples=[9.1]
    )
    variacao_vagos: float = Field(
        description="Variação dos vagos, em % (0 quando não havia nenhum).", examples=[-80.0]
    )


class OutputSenadoQuadroCargosEfetivos(_TotaisDeCargos, _Especialidade):
    """Cargos efetivos ocupados e vagos por especialidade (``/gestao/quadro-cargos-efetivos``)."""


class OutputSenadoQuadroCargosEfetivosCategorias(_TotaisDeCargos, _CategoriaDeCargos):
    """Totais dos cargos efetivos por categoria (``/gestao/quadro-cargos-efetivos/agrupado``).

    Uma linha por categoria e, na última, o total geral que a API calcula, com ``categoria`` nula.
    """

    cargos: list[dict[str, Any]] = Field(
        description=(
            "As especialidades da categoria, com os campos de `senado_quadro_cargos_efetivos` como a API os escreve; "
            "vazia no total geral."
        ),
        examples=[
            [
                {
                    "categoria": "ADVOGADO", "nivel": "III", "especialidade": "ADVOGADO", "totalCargosHoje": 49,
                    "totalOcupadosAnt": 44, "totalOcupadosHoje": 48, "totalVagosAnt": 5, "totalVagosHoje": 1,
                    "variacaoOcupados": 9.1, "variacaoVagos": -80,
                }
            ]
        ],
    )


class OutputSenadoQuadroFuncoesComissionadas(OutputRaiz):
    """Funções comissionadas ocupadas e livres por referência (``/gestao/quadro-funcoes-comissionadas``)."""

    referencia: str = Field(description="Referência da função.", examples=["FC-1"])
    total_ano_anterior: int = Field(description="Total de funções no ano anterior.", examples=[638])
    total_hoje: int = Field(description="Total de funções hoje.", examples=[563])
    ocupadas_e_bloqueadas_hoje: int = Field(description="Ocupadas e bloqueadas hoje.", examples=[359])
    livre_hoje: int = Field(description="Livres hoje.", examples=[204])
