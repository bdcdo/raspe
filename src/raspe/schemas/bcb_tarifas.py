"""Schemas das tarifas bancárias e das ouvidorias das instituições, do Banco Central (Olinda).

Servem a ``bcb.tarifas()``, ``bcb.tarifas_valores()``, ``bcb.tarifas_por_servico()``, ``bcb.tarifas_servicos()``,
``bcb.tarifas_grupos()``, ``bcb.tarifas_grupos_instituicoes()``, ``bcb.ouvidorias()``, ``bcb.ouvidorias_ranking()``
e ``bcb.ouvidorias_ranking_periodos()``.
"""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, model_validator

from .base import AnoMixin, InputBase, OutputRaiz, TextoAparado, TextoMaiusculo, campo_de_ids
from .bcb_juros import RaizCNPJ


def _codigo(digitos: int) -> AfterValidator:
    """Recusa o código sem o zero à esquerda: a API responderia vazio, como se não houvesse tarifa."""
    def conferir(codigo: str) -> str:
        if not re.fullmatch(rf"\d{{{digitos}}}", codigo):
            raise ValueError(f"{codigo!r} não é um código de {digitos} dígitos, com os zeros à esquerda.")
        return codigo
    return AfterValidator(conferir)


CodigoGrupo = Annotated[TextoAparado, _codigo(2)]
CodigoServico = Annotated[TextoAparado, _codigo(4)]
Periodo = Annotated[int, Field(ge=1, le=4)]

_DESCRICAO_GRUPO = (
    "Código do grupo de instituições, com o zero à esquerda (`01` são os bancos privados, `15` é o conjunto de "
    "todas), de `bcb.tarifas_grupos()`."
)


class _ComPessoa(InputBase):
    """O tipo de cliente, que a API exige."""

    pessoa: Literal["F", "J"] = Field(
        description="Tipo de cliente: `F` para pessoa física, `J` para pessoa jurídica.", examples=["F"]
    )


class _ComGrupo(InputBase):
    """O grupo de instituições; sem ele, todas."""

    codigo_grupo: CodigoGrupo = Field(default="15", description=_DESCRICAO_GRUPO, examples=["01"])


class InputBcbTarifas(_ComPessoa):
    """Parâmetros de ``ScraperBcbTarifas.raspar()``."""

    cnpj8: RaizCNPJ | list[RaizCNPJ] = campo_de_ids(
        "Raiz do CNPJ da instituição (8 dígitos, com os zeros à esquerda).", "00360305", obrigatorio=True
    )


class InputBcbTarifasValores(_ComPessoa):
    """Parâmetros de ``ScraperBcbTarifasValores.raspar()``."""

    codigo_grupo: CodigoGrupo | list[CodigoGrupo] = campo_de_ids(_DESCRICAO_GRUPO, "01", obrigatorio=True)


class InputBcbTarifasPorServico(_ComGrupo):
    """Parâmetros de ``ScraperBcbTarifasPorServico.raspar()``."""

    codigo_servico: CodigoServico | list[CodigoServico] = campo_de_ids(
        "Código do serviço (4 dígitos, com o zero à esquerda), de `bcb.tarifas_servicos()`.", "1101",
        obrigatorio=True,
    )


class InputBcbTarifasServicos(InputBase):
    """``ScraperBcbTarifasServicos.raspar()`` não tem parâmetros: a lista é curta e vem inteira."""


class InputBcbTarifasGrupos(InputBase):
    """``ScraperBcbTarifasGrupos.raspar()`` não tem parâmetros: a lista é curta e vem inteira."""


class InputBcbTarifasGruposInstituicoes(InputBase):
    """Parâmetros de ``ScraperBcbTarifasGruposInstituicoes.raspar()``."""

    codigo_grupo: CodigoGrupo | list[CodigoGrupo] = campo_de_ids(_DESCRICAO_GRUPO, "01", obrigatorio=True)


class InputBcbOuvidorias(InputBase):
    """Parâmetros de ``ScraperBcbOuvidorias.raspar()``: sem filtro, a lista inteira."""

    cnpj8: RaizCNPJ | list[RaizCNPJ] | None = campo_de_ids(
        "Raiz do CNPJ da instituição (8 dígitos, com os zeros à esquerda).", "00360305", numa_consulta=True
    )
    nome: TextoMaiusculo | list[TextoMaiusculo] | None = campo_de_ids(
        "Nome da instituição, ou parte dele, sem contar a caixa. Os acentos contam.", "CAIXA ECONOMICA",
        numa_consulta=True,
    )


class InputBcbOuvidoriasRanking(AnoMixin):
    """Parâmetros de ``ScraperBcbOuvidoriasRanking.raspar()``."""

    ano: int | None = Field(default=None, description="Ano do ranking, de 2017 a 2021. Obrigatório.", examples=[2021])
    periodo: Periodo | list[Periodo] = campo_de_ids(
        "Número do trimestre (1 a 4) ou do semestre no ano.", 4, obrigatorio=True
    )
    tipo_periodo: Literal["T", "S"] = Field(
        default="T", description="`T` para trimestre; `S` para semestre, que só existe no primeiro de 2017.",
        examples=["T"],
    )

    @model_validator(mode="after")
    def _periodo_do_tipo(self) -> "InputBcbOuvidoriasRanking":
        """Recusa o semestre pedido como trimestre e o contrário, que a API responde vazio."""
        periodos = set(self.periodo if isinstance(self.periodo, list) else [self.periodo])
        if self.tipo_periodo == "S" and periodos - {1, 2}:
            raise ValueError("'periodo' do semestre (tipo_periodo='S') é 1 ou 2.")
        if self.tipo_periodo == "T" and self.ano == 2017 and periodos & {1, 2}:
            raise ValueError(
                "o primeiro semestre de 2017 não tem ranking por trimestre: use periodo=1 e tipo_periodo='S'."
            )
        return self


class InputBcbOuvidoriasRankingPeriodos(InputBase):
    """``ScraperBcbOuvidoriasRankingPeriodos.raspar()`` não tem parâmetros: a lista é curta e vem inteira."""


class OutputBcbTarifas(OutputRaiz):
    """Tarifa de um serviço numa instituição (``/ListaTarifasPorInstituicaoFinanceira``)."""

    cnpj8: str = Field(description="Raiz do CNPJ pedida.", examples=["00360305"])
    pessoa: str = Field(description="Tipo de cliente pedido: `F` ou `J`.", examples=["F"])
    codigo_servico: str = Field(description="Código do serviço.", examples=["1101"])
    servico: str = Field(
        description="Nome do serviço.", examples=["Confecção de cadastro para início de relacionamento - CADASTRO"]
    )
    unidade: str | None = Field(default=None, description="Unidade da cobrança.", examples=["Por cliente"])
    data_vigencia: str | None = Field(
        default=None, description="Dia em que o valor passou a valer, em YYYY-MM-DD.", examples=["2026-04-19"]
    )
    valor_maximo: float | None = Field(
        default=None, description="Maior valor que a instituição cobra: em reais ou em %, conforme `tipo_valor`.",
        examples=[8.5],
    )
    tipo_valor: str | None = Field(default=None, description="`Real` ou `Percentual`.", examples=["Real"])
    periodicidade: str | None = Field(
        default=None, description="Periodicidade da cobrança.", examples=["Por evento"]
    )


class OutputBcbTarifasValores(OutputRaiz):
    """Valores de um serviço num grupo de instituições (``/ListaValoresServicoBancario``)."""

    codigo_grupo: str = Field(description="Código do grupo pedido.", examples=["01"])
    pessoa: str = Field(description="Tipo de cliente pedido: `F` ou `J`.", examples=["F"])
    codigo_servico: str = Field(description="Código do serviço.", examples=["1101"])
    nome_servico: str = Field(
        description="Nome do serviço.", examples=["Confecção de cadastro para início de relacionamento - CADASTRO"]
    )
    valor_minimo: float | None = Field(
        default=None, description="Menor tarifa do grupo (0 se alguma instituição não informa valor).", examples=[0.0]
    )
    periodicidade_valor_minimo: str | None = Field(
        default=None, description="Periodicidade da menor tarifa (`-` quando ela é 0).", examples=["-"]
    )
    valor_maximo: float | None = Field(default=None, description="Maior tarifa do grupo.", examples=[99999.99])
    periodicidade_valor_maximo: str | None = Field(
        default=None, description="Periodicidade da maior tarifa.", examples=["Por Evento"]
    )
    valor_medio: float | None = Field(
        default=None, description="Média do grupo, em que a instituição sem valor informado conta como 0; nula na "
        "tarifa que não é por evento, em que o Banco Central não a calcula.",
        examples=[3135.93],
    )


class OutputBcbTarifasPorServico(OutputRaiz):
    """Tarifa de um serviço em cada instituição de um grupo (``/ListaTarifasPorValores``)."""

    codigo_servico: str = Field(description="Código do serviço pedido.", examples=["1101"])
    codigo_grupo: str = Field(description="Código do grupo pedido.", examples=["01"])
    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["00556603"])
    razao_social: str = Field(
        description="Nome da instituição.", examples=["BANCO BARI DE INVESTIMENTOS E FINANCIAMENTOS S.A."]
    )
    valor_maximo: float | None = Field(
        default=None, description="Maior valor que a instituição cobra (0, com a periodicidade `-`, se ela não "
        "informa valor).",
        examples=[99999.99],
    )
    periodicidade: str | None = Field(
        default=None, description="Periodicidade da cobrança.", examples=["Por evento"]
    )


class OutputBcbTarifasServicos(OutputRaiz):
    """Serviço bancário com tarifa informada ao Banco Central (``/ServicosBancarios``)."""

    codigo: str = Field(description="Código do serviço.", examples=["1101"])
    nome: str = Field(
        description="Nome do serviço.", examples=["Confecção de cadastro para início de relacionamento - CADASTRO"]
    )


class OutputBcbTarifasGrupos(OutputRaiz):
    """Grupo de instituições das tabelas de tarifas (``/GruposConsolidados``)."""

    codigo: str = Field(description="Código do grupo.", examples=["01"])
    nome: str = Field(description="Nome do grupo.", examples=["Bancos privados"])


class OutputBcbTarifasGruposInstituicoes(OutputRaiz):
    """Instituição de um grupo (``/ListaInstituicoesDeGrupoConsolidado``)."""

    codigo_grupo: str = Field(description="Código do grupo pedido.", examples=["01"])
    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["75647891"])
    nome: str = Field(description="Nome da instituição.", examples=["BANCO CRÉDIT AGRICOLE BRASIL S.A."])


class OutputBcbOuvidorias(OutputRaiz):
    """Ouvidoria de uma instituição (``/Ouvidorias``)."""

    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["00360305"])
    nome: str = Field(description="Nome da instituição.", examples=["CAIXA ECONOMICA FEDERAL"])
    ouvidor: str | None = Field(default=None, description="Nome do ouvidor.", examples=["ANDRESSA PESSOA LODI"])
    website: str | None = Field(
        default=None, description="Página da instituição.", examples=["https://www.caixa.gov.br/atendimentobacen/"]
    )
    telefone: str | None = Field(default=None, description="Telefone da ouvidoria.", examples=["08007257474"])
    site: str | None = Field(
        default=None, description="Página da ouvidoria.", examples=["https://www.caixa.gov.br/atendimentobacen/"]
    )


class OutputBcbOuvidoriasRankingPeriodos(OutputRaiz):
    """Período com ranking publicado (``/Periodos``)."""

    ano: int = Field(description="Ano.", examples=[2021])
    periodo: int = Field(description="Número do trimestre ou do semestre.", examples=[4])
    tipo_periodo: str = Field(description="`T` para trimestre, `S` para semestre.", examples=["T"])


class OutputBcbOuvidoriasRanking(OutputBcbOuvidoriasRankingPeriodos):
    """Ouvidoria de uma instituição ou conglomerado num período (``/Relatorios``)."""

    categoria: str = Field(
        description="Porte do grupo em que a instituição concorre; os nomes mudaram ao longo dos anos.",
        examples=["Demais Bancos, Financeiras e Instituições de Pagamento"],
    )
    tipo: str = Field(description="`Conglomerado` ou `Banco/financeira`.", examples=["Conglomerado"])
    cnpj8: str | None = Field(
        default=None, description="Raiz do CNPJ da instituição; nulo no conglomerado.", examples=["09464032"]
    )
    instituicao_financeira: str = Field(description="Nome da instituição ou do conglomerado.",
                                        examples=["ABC-BRASIL"])
    numero_respostas_fornecidas: int | None = Field(
        default=None, description="Respostas que a ouvidoria deu no período.", examples=[4]
    )
    numero_respostas_atrasadas: int | None = Field(
        default=None, description="Respostas dadas fora do prazo.", examples=[0]
    )
    tempo_medio_respostas: float | None = Field(
        default=None, description="Tempo médio de resposta, na unidade da API, que ela não informa.", examples=[0.0]
    )
    quantidade_reclamacoes_proc_qualid: int | None = Field(
        default=None, description="Campo `QuantidadeReclamacoesProcQualid`, que a API não explica.", examples=[0]
    )
    quantidade_reclamacoes_encerradas: int | None = Field(
        default=None, description="Reclamações encerradas no período.", examples=[2]
    )
    quantidade_reclamacoes_proc_ouvidoria: int | None = Field(
        default=None, description="Campo `QuantidadeReclamacoesProcOuvidoria`, que a API não explica.", examples=[0]
    )
    adesao_consumidor_gov: str | None = Field(
        default=None, description="Se a instituição aderiu ao consumidor.gov.br: `SIM` ou `NAO`.", examples=["SIM"]
    )
    nota_prazo: float | None = Field(default=None, description="Nota de prazo.", examples=[0.0])
    nota_qualidade: float | None = Field(default=None, description="Nota de qualidade.", examples=[0.0])
    nota_final: float | None = Field(default=None, description="Nota final.", examples=[0.0])
