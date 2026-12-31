"""Schemas do cadastro das instituições financeiras e dos pontos de atendimento, do Banco Central (Olinda).

Servem a ``bcb.instituicoes()``, ``bcb.instituicoes_dominios()``, ``bcb.entidades*()``, ``bcb.agencias()``,
``bcb.correspondentes()``, ``bcb.postos_atendimento()``, ``bcb.postos_eletronicos()``, ``bcb.consorcios_filiais()`` e
``bcb.tomadores_baas()``.
"""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BeforeValidator, Field

from .base import (
    FRASE_DA_LISTA_DE_IDS,
    Dia,
    InputBase,
    OutputRaiz,
    TextoAparado,
    TextoMaiusculo,
    campo_de_ids,
    na_grafia_do_portal,
)
from .bcb_juros import RaizCNPJ
from .capes_docentes import UF

#: As listas de ``/Sedes<tipo>``.
TipoDeInstituicao = Literal["BancoComMultCE", "Sociedades", "Consorcios", "Cooperativas"]

#: Tabelas de referência do BcBase, com o nome do endereço na API.
TabelaDeEntidades = Literal[
    "TipoSituacaoPessoaJuridica", "TipoEntidadeSupervisionada", "NaturezaJuridica", "EsferaPublica",
    "ClasseCooperativa", "TipoCooperativa", "CategoriaCooperativa",
]


def _municipio(codigo: str) -> str:
    """Recusa o que não é o código do IBGE com 7 dígitos, que a API compararia por igualdade sem achar nada."""
    if not re.fullmatch(r"\d{7}", codigo):
        raise ValueError(f"{codigo!r} não é um código de município do IBGE, que tem 7 dígitos.")
    return codigo


MunicipioIBGE = Annotated[TextoAparado, AfterValidator(_municipio)]
SiglaUF = Annotated[UF, BeforeValidator(na_grafia_do_portal(UF))]

_RAIZ = "Raiz do CNPJ {} (8 dígitos, com os zeros à esquerda)."


class _Instituicao(InputBase):
    """Filtros de instituição."""

    cnpj8: RaizCNPJ | list[RaizCNPJ] | None = campo_de_ids(
        _RAIZ.format("da instituição"), "00000000", numa_consulta=True
    )
    nome: TextoMaiusculo | list[TextoMaiusculo] | None = campo_de_ids(
        "Nome da instituição, ou parte dele, sem contar a caixa. Os acentos contam.", "BANCO DO BRASIL",
        numa_consulta=True,
    )


class _Lugar(InputBase):
    """Filtros de lugar."""

    uf: SiglaUF | list[SiglaUF] | None = campo_de_ids("Sigla do estado.", "SP", numa_consulta=True)
    municipio_ibge: MunicipioIBGE | list[MunicipioIBGE] | None = campo_de_ids(
        "Código do município no IBGE (7 dígitos).", "3550308", numa_consulta=True
    )


class InputBcbInstituicoes(_Lugar, _Instituicao):
    """Parâmetros de ``ScraperBcbInstituicoes.raspar()``: sem filtro, todas as instituições em funcionamento."""

    tipo: TipoDeInstituicao | list[TipoDeInstituicao] = Field(
        default=["BancoComMultCE", "Sociedades", "Consorcios", "Cooperativas"],
        description="Lista de instituições, com o nome dela na API: `BancoComMultCE` são os bancos e a Caixa; "
        "`Sociedades`, as financeiras, corretoras, instituições de pagamento e outras; sem ele, vêm as quatro."
        + FRASE_DA_LISTA_DE_IDS,
        examples=["BancoComMultCE", ["BancoComMultCE"]],
    )


class InputBcbInstituicoesDominios(InputBase):
    """``ScraperBcbInstituicoesDominios.raspar()`` não tem parâmetros: a API recusa filtro, e a lista vem inteira."""


class InputBcbTomadoresBaas(InputBase):
    """``ScraperBcbTomadoresBaas.raspar()`` não tem parâmetros: a API recusa filtro, e a lista vem inteira."""


class InputBcbCorrespondentes(_Lugar):
    """Parâmetros de ``ScraperBcbCorrespondentes.raspar()``: sem filtro, a lista inteira."""

    cnpj_contratante: RaizCNPJ | list[RaizCNPJ] | None = campo_de_ids(
        _RAIZ.format("da instituição contratante"), "00360305", numa_consulta=True
    )
    cnpj_correspondente: RaizCNPJ | list[RaizCNPJ] | None = campo_de_ids(
        _RAIZ.format("do correspondente"), "48630167", numa_consulta=True
    )


class InputBcbAgencias(_Lugar, _Instituicao):
    """Parâmetros de ``ScraperBcbAgencias.raspar()``: sem filtro, a lista inteira."""


class InputBcbPostosAtendimento(_Lugar, _Instituicao):
    """Parâmetros de ``ScraperBcbPostosAtendimento.raspar()``: sem filtro, a lista inteira."""


class InputBcbPostosEletronicos(_Lugar, _Instituicao):
    """Parâmetros de ``ScraperBcbPostosEletronicos.raspar()``: sem filtro, a lista inteira."""


class InputBcbConsorciosFiliais(_Lugar, _Instituicao):
    """Parâmetros de ``ScraperBcbConsorciosFiliais.raspar()``: sem filtro, a lista inteira."""


class _EntidadesNoDia(_Instituicao):
    """O dia do cadastro, que a API exige, e os filtros de instituição."""

    data: Dia | list[Dia] = campo_de_ids(
        "Dia do cadastro, em YYYY-MM-DD ou DD/MM/YYYY: as entidades como estavam nele.", "2026-11-30",
        obrigatorio=True,
    )


class InputBcbEntidades(_EntidadesNoDia):
    """Parâmetros de ``ScraperBcbEntidades.raspar()``."""


class InputBcbEntidadesCooperativas(_EntidadesNoDia):
    """Parâmetros de ``ScraperBcbEntidadesCooperativas.raspar()``."""


class InputBcbEntidadesReferencias(InputBase):
    """Parâmetros de ``ScraperBcbEntidadesReferencias.raspar()``."""

    tabela: TabelaDeEntidades | list[TabelaDeEntidades] = campo_de_ids(
        "Tabela de códigos, com o nome dela na API.", "TipoSituacaoPessoaJuridica", obrigatorio=True
    )


class _Endereco(OutputRaiz):
    """Endereço de uma agência, um posto ou uma filial."""

    endereco: str | None = Field(
        default=None, description="Endereço, às vezes já com o número.", examples=["PRESIDENTE KENNEDY"]
    )
    numero: str | None = Field(default=None, description="Número.", examples=["70"])
    complemento: str | None = Field(default=None, description="Complemento do endereço.", examples=["SALA"])
    bairro: str | None = Field(default=None, description="Bairro.", examples=["CENTRO"])
    cep: str | None = Field(default=None, description="CEP, com hífen.", examples=["93950-000"])
    municipio_ibge: str | None = Field(
        default=None, description="Código do município no IBGE (7 dígitos).", examples=["4306403"]
    )
    municipio: str | None = Field(default=None, description="Município, sem acento.", examples=["DOIS IRMAOS"])
    uf: str | None = Field(default=None, description="Sigla do estado.", examples=["RS"])


class _Agencia(OutputRaiz):
    """O que vem antes do endereço da agência."""

    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["00000000"])
    cnpj_sequencial: str | None = Field(
        default=None, description="Os 4 dígitos do CNPJ que identificam a agência.", examples=["2541"]
    )
    cnpj_dv: str | None = Field(
        default=None, description="Os 2 dígitos verificadores do CNPJ da agência.", examples=["00"]
    )
    nome_if: str = Field(description="Nome da instituição.", examples=["BANCO DO BRASIL S.A."])
    segmento: str | None = Field(default=None, description="Tipo de instituição.", examples=["Banco Múltiplo"])
    codigo_compe: str | None = Field(default=None, description="Código da agência na compensação.", examples=["02027"])
    nome_agencia: str | None = Field(default=None, description="Nome da agência.", examples=["DOIS IRMAOS"])


class _Posto(OutputRaiz):
    """O que vem antes do endereço do posto."""

    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["60746948"])
    nome_if: str = Field(description="Nome da instituição.", examples=["BANCO BRADESCO S.A."])
    segmento: str | None = Field(default=None, description="Tipo de instituição.", examples=["Banco Múltiplo"])
    nome_posto: str | None = Field(default=None, description="Nome do posto.", examples=["DOIS IRMAOS"])
    tipo_posto: str | None = Field(
        default=None, description="Tipo do posto.", examples=["Posto de Atendimento Bancário"]
    )


class _Filial(OutputRaiz):
    """O que vem antes do endereço da filial."""

    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["73235962"])
    nome_instituicao: str = Field(
        description="Nome da instituição.", examples=["BREITKOPF ADMINISTRADORA DE CONSÓRCIO LTDA."]
    )


class _Entidade(OutputRaiz):
    """Entidade ou cooperativa num dia do cadastro histórico."""

    data: str = Field(description="Dia pedido, em YYYY-MM-DD.", examples=["2026-11-30"])
    codigo_identificador_bacen: str = Field(
        description="Identificador da entidade no Banco Central.", examples=["Z9372356"]
    )
    codigo_sisbacen: str | None = Field(default=None, description="Código no Sisbacen.", examples=["32681"])
    sigla_iso3digitos: str | None = Field(
        default=None, description="País, na sigla ISO de três letras.", examples=["BRA"]
    )
    nome_do_pais: str | None = Field(default=None, description="País.", examples=["Brasil"])
    nome_da_unidade_federativa: str | None = Field(
        default=None, description="Estado, por extenso.", examples=["Mato Grosso"]
    )
    codigo_do_municipio_no_ibge: int | None = Field(
        default=None, description="Código do município no IBGE (7 dígitos).", examples=[5107909]
    )
    nome_do_municipio: str | None = Field(default=None, description="Município.", examples=["Sinop"])
    nome_entidade_interesse: str = Field(
        description="Nome da entidade.",
        examples=["COOPERATIVA DE CRÉDITO DE LIVRE ADMISSÃO DO NORTE DE MATO GROSSO - SICOOB NORTE MT"],
    )
    nome_entidade_interesse_nao_formatado: str | None = Field(
        default=None, description="Nome sem acentos nem pontuação, em parte das linhas.",
        examples=["COOPERATIVA DE CRÉDITO DE LIVRE ADMISSÃO DO NORTE DE MATO GROSSO - SICOOB NORTE MT"],
    )
    cnpj: str | None = Field(default=None, description="CNPJ da entidade (14 dígitos).", examples=["23623636000195"])
    cnpj8: str | None = Field(default=None, description="Raiz do CNPJ (8 dígitos).", examples=["23623636"])
    codigo_tipo_situacao_pessoa_juridica: int | None = Field(
        default=None, description="Código da situação.", examples=[3]
    )
    descricao_tipo_situacao_pessoa_juridica: str | None = Field(
        default=None, description="Situação naquele dia, como `Autorizada em Atividade` ou `Em Liquidação "
        "Extrajudicial`.",
        examples=["Autorizada em Atividade"],
    )


class OutputBcbInstituicoes(OutputRaiz):
    """Instituição em funcionamento, com a sede (``/Sedes<tipo>``)."""

    tipo: str = Field(description="Lista de onde veio a linha, como no parâmetro `tipo`.", examples=["BancoComMultCE"])
    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["17351180"])
    nome_instituicao: str = Field(description="Nome da instituição.", examples=["BANCO TRIANGULO S.A."])
    segmento: str | None = Field(
        default=None, description="Tipo de instituição, nos bancos e nas sociedades.", examples=["Banco Múltiplo"]
    )
    endereco: str | None = Field(default=None, description="Endereço.", examples=["AV CESARIO ALVIM 2209"])
    complemento: str | None = Field(
        default=None, description="Complemento do endereço.",
        examples=["EDIFÍCIO STATEMENT, 8, 11, 12, 13, 14 E 15 ANDARES"],
    )
    bairro: str | None = Field(default=None, description="Bairro.", examples=["APARECIDA"])
    cep: str | None = Field(default=None, description="CEP, só com os dígitos.", examples=["38400696"])
    municipio: str | None = Field(default=None, description="Município.", examples=["UBERLÂNDIA"])
    uf: str | None = Field(default=None, description="Sigla do estado.", examples=["MG"])
    ddd: str | None = Field(default=None, description="DDD do telefone.", examples=["34"])
    telefone: str | None = Field(default=None, description="Telefone.", examples=["32181421"])
    carteira_comercial: str | None = Field(
        default=None, description="Se o banco tem carteira comercial (`Sim` ou `Não`).", examples=["Sim"]
    )
    classe: str | None = Field(
        default=None, description="Classe da cooperativa: singular, central ou confederação.", examples=["Singular"]
    )
    associacao: str | None = Field(
        default=None, description="Quem pode se associar à cooperativa.", examples=["Livre Admissão"]
    )
    categcoopsing: str | None = Field(
        default=None, description="Categoria da cooperativa singular.", examples=["Clássica"]
    )
    filiacao: str | None = Field(
        default=None, description="Central a que a cooperativa é filiada.",
        examples=["CREDISIS - CENTRAL DE COOPERATIVAS DE CRÉDITO"],
    )
    email: str | None = Field(default=None, description="E-mail de contato.", examples=["COMPLIANCE@TRIBANCO.COM.BR"])
    sitio_na_internet: str | None = Field(
        default=None, description="Página na internet.", examples=["WWW.TRIBANCO.COM.BR"]
    )
    municipio_ibge: str | None = Field(
        default=None, description="Código do município no IBGE (7 dígitos).", examples=["3170206"]
    )


class OutputBcbInstituicoesDominios(OutputRaiz):
    """Domínio de internet de uma instituição (``/DominiosVerificados``)."""

    cnpj8: str = Field(description="Raiz do CNPJ da instituição (8 dígitos).", examples=["00000000"])
    instituicao_financeira: str = Field(description="Nome da instituição.", examples=["BANCO DO BRASIL S.A."])
    dominio: str | None = Field(
        default=None, description="Domínio; nulo se não há domínio verificado.", examples=["bb.com.br"]
    )
    tipo_de_dominio: str | None = Field(
        default=None, description="Se o domínio é próprio, de integrante do conglomerado ou se não há domínio "
        "verificado.",
        examples=["Dominio próprio"],
    )
    codigo_do_conglomerado: str | None = Field(
        default=None, description="Código do conglomerado.", examples=["C0080329"]
    )
    conglomerado: str | None = Field(default=None, description="Nome do conglomerado.", examples=["BB - PRUDENCIAL"])
    proprietario_do_dominio: str | None = Field(
        default=None, description="Titular do registro do domínio.", examples=["BANCO DO BRASIL S.A."]
    )
    cnpj_no_registro_do_dominio: str | None = Field(
        default=None, description="Raiz do CNPJ do titular do registro.", examples=["00000000"]
    )


class OutputBcbTomadoresBaas(OutputRaiz):
    """Contrato de *banking as a service* de uma instituição com uma empresa (``/TomadoresDeServicosBaas``)."""

    cnpj_instituicao_financeira: str = Field(
        description="Raiz do CNPJ da instituição que presta o serviço.", examples=["37715993"]
    )
    instituicao_financeira: str = Field(
        description="Nome da instituição que presta o serviço.",
        examples=["ACCREDITO - SOCIEDADE DE CRÉDITO DIRETO S.A."],
    )
    cnpj_tomador_de_servicos: str = Field(
        description="Raiz do CNPJ da empresa que contrata o serviço.", examples=["30699142"]
    )
    tomador_de_servicos: str = Field(
        description="Nome da empresa que contrata o serviço, com o CPF mascarado onde o traz.",
        examples=["B.FACIL SERVICOS E TECNOLOGIA S.A"],
    )
    data_inicio_vinculo: str | None = Field(
        default=None, description="Início do contrato (DD/MM/AAAA).", examples=["17/10/2024"]
    )
    data_fim_vinculo: str | None = Field(
        default=None, description="Fim do contrato (DD/MM/AAAA), ou `AINDA VIGENTE`.", examples=["AINDA VIGENTE"]
    )


class OutputBcbCorrespondentes(OutputRaiz):
    """Ponto de atendimento de um correspondente bancário (``/Correspondentes``)."""

    cnpj_contratante: str = Field(description="Raiz do CNPJ da instituição contratante.", examples=["00360305"])
    nome_contratante: str = Field(description="Nome da instituição contratante.", examples=["CAIXA ECONOMICA FEDERAL"])
    cnpj_correspondente: str = Field(description="Raiz do CNPJ do correspondente.", examples=["46748581"])
    nome_correspondente: str = Field(
        description="Nome do correspondente, com o CPF mascarado (`***.456.789-**`) onde o traz.",
        examples=["E.S.FREITAS LTDA"],
    )
    tipo: str | None = Field(
        default=None, description="Tipo do ponto: `Sede`, `Filial`, `Posto` ou `Agência`.", examples=["Sede"]
    )
    ordem: str | None = Field(
        default=None, description="Ordem do ponto entre os do correspondente, como a API a escreve.",
        examples=["I00001"],
    )
    municipio_ibge: str | None = Field(
        default=None, description="Código do município no IBGE (7 dígitos).", examples=["1200401"]
    )
    municipio: str | None = Field(default=None, description="Município, sem acento.", examples=["RIO BRANCO"])
    uf: str | None = Field(default=None, description="Sigla do estado.", examples=["AC"])
    servicos_correspondentes: str | None = Field(
        default=None, description="Serviços que presta, pelos incisos da norma sobre correspondentes.",
        examples=["Inc. I, Inc. V, Inc. VIII"],
    )
    posicao: str = Field(description="Dia da posição dos dados (DD/MM/AAAA).", examples=["30/12/2026"])


class OutputBcbAgencias(_Endereco, _Agencia):
    """Agência bancária (``/Agencias``)."""

    data_inicio: str | None = Field(
        default=None, description="Início do funcionamento (DD/MM/AAAA).", examples=["17/10/1986"]
    )
    ddd: str | None = Field(default=None, description="DDD do telefone.", examples=["51"])
    telefone: str | None = Field(default=None, description="Telefone.", examples=["35641102"])
    posicao: str = Field(description="Dia da posição dos dados (DD/MM/AAAA).", examples=["30/12/2026"])


class OutputBcbPostosAtendimento(_Endereco, _Posto):
    """Posto de atendimento (``/PostosAtendimento``)."""

    ddd: str | None = Field(default=None, description="DDD do telefone.", examples=["11"])
    telefone: str | None = Field(default=None, description="Telefone.", examples=["30034828"])
    cnpj_assist: str | None = Field(
        default=None, description="CNPJ da instituição assistida, com pontuação; parte veio sem o zero à esquerda.",
        examples=["60.701.190/0001-04"],
    )
    nome_assist: str | None = Field(
        default=None, description="Nome da instituição assistida.", examples=["ITAÚ UNIBANCO S.A."]
    )
    posicao: str = Field(description="Dia da posição dos dados (DD/MM/AAAA).", examples=["30/12/2026"])


class OutputBcbPostosEletronicos(_Endereco, _Posto):
    """Posto de atendimento eletrônico (``/PostosAtendimentoEletronico``)."""

    cnpj_assist: str | None = Field(
        default=None, description="CNPJ da instituição assistida, com pontuação; parte veio sem o zero à esquerda.",
        examples=["00.000.000/0000-00"],
    )
    nome_assist: str | None = Field(
        default=None, description="Nome da instituição assistida.", examples=["SAA-PALOTINA"]
    )
    posicao: str = Field(description="Dia da posição dos dados (DD/MM/AAAA).", examples=["30/12/2026"])


class OutputBcbConsorciosFiliais(_Endereco, _Filial):
    """Filial de administradora de consórcio (``/Filiais``)."""

    data_inicio: str | None = Field(
        default=None, description="Início do funcionamento, em YYYY-MM-DD.", examples=["2021-01-11"]
    )
    ddd: str | None = Field(default=None, description="DDD do telefone.", examples=["47"])
    telefone: str | None = Field(default=None, description="Telefone.", examples=["35648400"])
    posicao: str = Field(description="Dia da posição dos dados (DD/MM/AAAA).", examples=["30/12/2026"])


class OutputBcbEntidades(_Entidade):
    """Entidade supervisionada num dia (``/EntidadesSupervisionadas``)."""

    codigo_tipo_entidade_supervisionada: int | None = Field(
        default=None, description="Código do tipo de entidade.", examples=[9]
    )
    descricao_tipo_entidade_supervisionada: str | None = Field(
        default=None, description="Tipo de entidade.", examples=["Cooperativa de Crédito"]
    )
    codigo_natureza_juridica: int | None = Field(default=None, description="Código da natureza jurídica.", examples=[4])
    descricao_natureza_juridica: str | None = Field(
        default=None, description="Natureza jurídica.", examples=["Sociedade Cooperativa"]
    )
    codigo_esfera_publica: int | None = Field(default=None, description="Código da esfera pública.", examples=[1])
    indicador_esfera_publica: int | None = Field(
        default=None, description="Campo `indicadorEsferaPublica`, que a API não explica.", examples=[2]
    )
    nome_reduzido: str | None = Field(
        default=None, description="Nome reduzido.", examples=["CCLA NORTE DE MATO GROSSO - SICOOB NORTE MT"]
    )
    sigla_da_pessoa_juridica: str | None = Field(default=None, description="Sigla.", examples=["SICOOB NORTE MT"])
    nome_fantasia: str | None = Field(default=None, description="Nome fantasia.", examples=["SICOOB NORTE MARANHENSE"])


class OutputBcbEntidadesCooperativas(_Entidade):
    """Cooperativa de crédito num dia (``/Cooperativas``)."""

    codigo_natureza_juridica: int | None = Field(default=None, description="Código da natureza jurídica.", examples=[4])
    descricao_natureza_juridica: str | None = Field(
        default=None, description="Natureza jurídica.", examples=["Sociedade Cooperativa"]
    )
    nome_reduzido: str | None = Field(default=None, description="Nome reduzido.", examples=["CCC DO NORTE DO BRASIL"])
    sigla_da_pessoa_juridica: str | None = Field(default=None, description="Sigla.", examples=["SICOOB NORTE"])
    nome_fantasia: str | None = Field(
        default=None, description="Nome fantasia.", examples=["CCC DO NORTE DO BRASIL - SICOOB NORTE"]
    )
    codigo_classe_cooperativa: int | None = Field(default=None, description="Código da classe.", examples=[1])
    descricao_classe_cooperativa: str | None = Field(
        default=None, description="Classe: singular, central ou confederação.", examples=["Central"]
    )
    codigo_tipo_cooperativa: int | None = Field(
        default=None, description="Código do tipo de associação.", examples=[21]
    )
    descricao_tipo_cooperativa: str | None = Field(
        default=None, description="Quem pode se associar.", examples=["Empresários"]
    )
    codigo_categoria_cooperativa: int | None = Field(default=None, description="Código da categoria.", examples=[2])
    descricao_categoria_cooperativa: str | None = Field(
        default=None, description="Categoria: plena, clássica ou de capital e empréstimo.", examples=["Clássica"]
    )


class OutputBcbEntidadesReferencias(OutputRaiz):
    """Código de uma tabela de referência das entidades."""

    tabela: str = Field(description="Tabela pedida.", examples=["TipoSituacaoPessoaJuridica"])
    codigo: int = Field(description="Código; os negativos marcam falta de informação.", examples=[15])
    descricao: str = Field(description="Descrição do código.", examples=["Arquivada"])
