"""Schemas das sanções, dos regimes de resolução e dos processos de autorização do Banco Central (Olinda).

Servem a ``bcb.penalidades()``, ``bcb.inabilitados()``, ``bcb.proibidos()``, ``bcb.multas()``,
``bcb.regimes_resolucao()``, ``bcb.processos_autorizacao()`` e ``bcb.processos_autorizacao_situacao()``.
O CPF sai mascarado, como a API o publica.
"""

import re
from typing import Annotated

from pydantic import AfterValidator, Field

from ..utils import verificadores_de_cnpj_conferem, verificadores_de_cpf_conferem
from .base import AnoMixin, InputBase, IntervaloDatasMixin, OutputRaiz, TextoAparado, TextoMaiusculo, campo_de_ids


def _documento_como_na_api(documento: str) -> str:
    """Deixa o CNPJ só com os caracteres e o CPF com a máscara com que a API o publica (``***.827.945-**``)."""
    if re.fullmatch(r"\*{3}\.\d{3}\.\d{3}-\*{2}", documento):
        return documento
    limpo = re.sub(r"[.\-/\s]", "", documento).upper()
    # O CNPJ que perdeu três zeros à esquerda também tem 11 dígitos, e a busca por ele viria vazia.
    if re.fullmatch(r"\d{11}", limpo) and verificadores_de_cpf_conferem(limpo):
        return f"***.{limpo[3:6]}.{limpo[6:9]}-**"
    if re.fullmatch(r"[0-9A-Z]{12}\d{2}", limpo) and verificadores_de_cnpj_conferem(limpo):
        return limpo
    raise ValueError(f"{documento!r} não é CNPJ (14 caracteres) nem CPF (11 dígitos) válido, com os zeros à esquerda.")


def _cpf_como_na_api(cpf: str) -> str:
    """O CPF com a máscara da API; recusa o CNPJ, que o quadro de pessoas físicas não tem."""
    documento = _documento_como_na_api(cpf)
    if not documento.startswith("*"):
        raise ValueError(f"{cpf!r} é CNPJ, e o quadro só tem pessoas físicas.")
    return documento


def _mes(mes: str) -> str:
    """Passa o mês para YYYY-MM: a data com dia dá erro 500 na API."""
    ao_contrario = re.fullmatch(r"(\d{2})/(\d{4})", mes)
    iso = f"{ao_contrario[2]}-{ao_contrario[1]}" if ao_contrario else mes
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", iso):
        raise ValueError(f"{mes!r} não é um mês em YYYY-MM ou MM/YYYY.")
    return iso


Documento = Annotated[TextoAparado, AfterValidator(_documento_como_na_api)]
Cpf = Annotated[TextoAparado, AfterValidator(_cpf_como_na_api)]
Mes = Annotated[TextoAparado, AfterValidator(_mes)]


class _Sancionado(InputBase):
    """Filtros de pessoa e de processo dos quadros de penalidades."""

    nome: TextoMaiusculo | list[TextoMaiusculo] | None = campo_de_ids(
        "Nome da pessoa ou da empresa, ou parte dele, sem contar a caixa. Os acentos contam.", "CAIXA ECONOMICA",
        numa_consulta=True,
    )
    pas: TextoAparado | list[TextoAparado] | None = campo_de_ids(
        "Número do processo administrativo sancionador (PAS).", "63472", numa_consulta=True
    )


class _SancionadoComCnpj(_Sancionado):
    """Os filtros e o documento, nos quadros que também têm empresas."""

    cpf_cnpj: Documento | list[Documento] | None = campo_de_ids(
        "CNPJ ou CPF completo, com ou sem pontuação. A API só publica os seis dígitos do meio do CPF, e a busca é "
        "por eles: confira o nome.",
        "00360305000104", numa_consulta=True,
    )


class InputBcbPenalidades(_SancionadoComCnpj, IntervaloDatasMixin):
    """Parâmetros de ``ScraperBcbPenalidades.raspar()``. O período filtra a decisão de 1ª instância."""


class InputBcbInabilitados(_Sancionado):
    """Parâmetros de ``ScraperBcbInabilitados.raspar()``: sem filtro, o quadro inteiro. Só há pessoas físicas."""

    cpf: Cpf | list[Cpf] | None = campo_de_ids(
        "CPF completo, com ou sem pontuação. A API só publica os seis dígitos do meio, e a busca é por eles: confira "
        "o nome.",
        "***.220.888-**", numa_consulta=True,
    )


class InputBcbProibidos(_SancionadoComCnpj):
    """Parâmetros de ``ScraperBcbProibidos.raspar()``: sem filtro, o quadro inteiro."""


class InputBcbMultas(AnoMixin):
    """Parâmetros de ``ScraperBcbMultas.raspar()``."""

    ano: int | None = Field(default=None, description="Ano da multa, desde 2020.", examples=[2024])


class InputBcbRegimesResolucao(InputBase):
    """``ScraperBcbRegimesResolucao.raspar()`` não tem parâmetros: a lista é curta e vem inteira."""


class InputBcbProcessosAutorizacao(InputBase):
    """Parâmetros de ``ScraperBcbProcessosAutorizacao.raspar()``."""

    mes: Mes | list[Mes] = campo_de_ids(
        "Mês da lista, em YYYY-MM ou MM/YYYY: os processos em aberto no último dia dele. O mês ainda não "
        "publicado vem vazio.", "2026-11", obrigatorio=True
    )


class InputBcbProcessosAutorizacaoSituacao(InputBase):
    """Parâmetros de ``ScraperBcbProcessosAutorizacaoSituacao.raspar()``."""

    numero_pe: int | list[int] = campo_de_ids(
        "Número do processo, como o `numero_pe` de `bcb.processos_autorizacao()`.", 319847, obrigatorio=True
    )


class OutputBcbPenalidades(OutputRaiz):
    """Penalidade de uma pessoa num processo sancionador (``/QuadroGeralProcessoAdministrativoSancionador``)."""

    pas: str = Field(description="Número do processo administrativo sancionador.", examples=["63472"])
    nome: str = Field(description="Nome da pessoa ou da empresa.", examples=["CAIXA ECONOMICA FEDERAL"])
    cpf_cnpj: str = Field(
        description="CNPJ sem pontuação, ou CPF só com os seis dígitos do meio.", examples=["00360305000104"]
    )
    data_da_citacao: str | None = Field(
        default=None, description="Dia da citação, em YYYY-MM-DD.", examples=["2014-03-25"]
    )
    numero_decisao_1_instancia: str | None = Field(
        default=None, description="Decisão de 1ª instância, do Banco Central.", examples=["DIORF - 2015 / 0189"]
    )
    data_da_decisao_1_instancia: str | None = Field(
        default=None, description="Dia da decisão de 1ª instância, em YYYY-MM-DD.", examples=["2015-06-30"]
    )
    tipo_penalidade_1_instancia: str | None = Field(
        default=None, description="Penalidade em 1ª instância (`NÃO HOUVE PENALIDADE` se não houve).",
        examples=["MULTA"],
    )
    duracao_da_pena_1_instancia: float | None = Field(
        default=None, description="Duração da pena em 1ª instância, em anos.", examples=[0.0]
    )
    valor_da_multa_1_instancia: float | None = Field(
        default=None, description="Valor da multa em 1ª instância.", examples=[100000.0]
    )
    apresentou_recurso: str | None = Field(default=None, description="Se houve recurso (`SIM` ou `NÃO`).",
                                           examples=["SIM"])
    numero_decisao_2_instancia: str | None = Field(
        default=None, description="Decisão de 2ª instância, do Conselho de Recursos do Sistema Financeiro (CRSFN).",
        examples=["CRSFN - 2020 / 0034"],
    )
    data_da_decisao_2_instancia: str | None = Field(
        default=None, description="Dia da decisão de 2ª instância, em YYYY-MM-DD.", examples=["2020-04-30"]
    )
    tipo_penalidade_2_instancia: str | None = Field(
        default=None, description="Penalidade em 2ª instância.", examples=["MULTA"]
    )
    duracao_da_pena_2_instancia: float | None = Field(
        default=None, description="Duração da pena em 2ª instância, em anos.", examples=[0.0]
    )
    valor_da_multa_2_instancia: float | None = Field(
        default=None, description="Valor da multa em 2ª instância.", examples=[100000.0]
    )
    situacao: str | None = Field(default=None, description="Situação da penalidade.", examples=["MULTA PAGA"])


class OutputBcbInabilitados(OutputRaiz):
    """Pessoa inabilitada para cargo de administração em instituição supervisionada (``/QuadroGeralInabilitados``)."""

    pas: str = Field(description="Número do processo administrativo sancionador.", examples=["58130"])
    nome: str = Field(description="Nome da pessoa.", examples=["ANTONIO CARLOS CONVERSANO"])
    cpf: str = Field(description="CPF, só com os seis dígitos do meio.", examples=["***.220.888-**"])
    penalidade: str = Field(description="Penalidade em cumprimento.", examples=["INABILITAÇÃO"])
    prazo_em_anos: float | None = Field(default=None, description="Prazo da penalidade, em anos.", examples=[10.0])
    inicio_do_cumprimento: str | None = Field(
        default=None, description="Início do cumprimento, em YYYY-MM-DD.", examples=["2018-05-08"]
    )
    prazo_final_penalidade: str | None = Field(
        default=None,
        description="Fim do cumprimento, em YYYY-MM-DD, ou `Consolidado`, no lugar da data, em parte das linhas.",
        examples=["2028-05-08"],
    )


class OutputBcbProibidos(OutputRaiz):
    """Pessoa proibida de atuar no sistema financeiro (``/QuadroGeralProibidos``)."""

    pas: str = Field(description="Número do processo administrativo sancionador.", examples=["133259"])
    nome: str = Field(description="Nome da pessoa ou da empresa.", examples=["CARLOS ALBERTO BORGES BASTOS"])
    cpf_cnpj: str = Field(
        description="CNPJ sem pontuação, ou CPF só com os seis dígitos do meio.", examples=["***.457.207-**"]
    )
    penalidade: str = Field(description="Penalidade em cumprimento.", examples=["PROIBIÇÃO PARA ATUAR"])
    prazo_em_anos: float | None = Field(default=None, description="Prazo da penalidade, em anos.", examples=[6.0])
    inicio_do_cumprimento: str | None = Field(
        default=None, description="Início do cumprimento, em YYYY-MM-DD.", examples=["2022-07-27"]
    )
    prazo_final_penalidade: str | None = Field(
        default=None, description="Fim do cumprimento, em YYYY-MM-DD.", examples=["2028-07-27"]
    )


class OutputBcbMultas(OutputRaiz):
    """Total de multas de um ano por fundamento legal e fato gerador (``/ObterMultas``)."""

    ano_multa: int = Field(description="Ano da multa.", examples=[2020])
    fundamento_legal: str = Field(description="Lei que fundamenta a multa.", examples=["Lei 4.595, de 31.12.1964"])
    fato_gerador: str = Field(
        description="Infração, com a instância entre colchetes.",
        examples=["[1ª Instância] Atuação indevida como instituição financeira autorizada"],
    )
    qtde_multas: int = Field(description="Número de multas.", examples=[1])
    valor_total: float = Field(description="Soma das multas, em reais.", examples=[500000.0])


class OutputBcbRegimesResolucao(OutputRaiz):
    """Instituição em regime de resolução, como a liquidação extrajudicial (``/Regimes``)."""

    cnpj_instituicao: str = Field(description="CNPJ da instituição (14 caracteres).", examples=["33171211000146"])
    cnpj_raiz: str = Field(description="Raiz do CNPJ (8 dígitos).", examples=["33171211"])
    nome_instituicao: str = Field(
        description="Nome da instituição.", examples=["ACQIO ADQUIRENCIA INSTITUICAO DE PAGAMENTO S.A."]
    )
    inicio: str = Field(description="Início do regime, como a API o escreve (DD/MM/AAAA).", examples=["27/03/2026"])
    tipo: str = Field(description="Regime.", examples=["LIQUIDAÇÃO EXTRAJUDICIAL"])
    responsavel: str | None = Field(
        default=None, description="Liquidante, interventor ou administrador do regime.",
        examples=["CASSIO HAIG VARTANIAN"],
    )
    endereco: str | None = Field(
        default=None, description="Endereço do responsável.", examples=["Av. Paulista, 475 - 12º andar"]
    )
    municipio: str | None = Field(default=None, description="Município.", examples=["São Paulo"])
    uf: str | None = Field(default=None, description="Sigla da UF.", examples=["SP"])
    cep: str | None = Field(default=None, description="CEP.", examples=["01311-000"])
    emails: str | None = Field(default=None, description="E-mails de contato.", examples=["liquidacao@acqio.com.br"])
    telefones: str | None = Field(default=None, description="Telefones de contato.", examples=["(11)40001829"])


class OutputBcbProcessosAutorizacao(OutputRaiz):
    """Pedido de autorização para funcionar em aberto num mês (``/ProcessosAutorizacaoFuncionamentoEmAberto``)."""

    mes: str = Field(description="Mês pedido, em YYYY-MM.", examples=["2024-06"])
    data_base: str = Field(
        description="Último dia do mês, como a API o escreve (DD/MM/AAAA).", examples=["30/06/2024"]
    )
    numero_pe: int = Field(description="Número do processo eletrônico.", examples=[271208])
    nome_interessado: str = Field(
        description="Nome do interessado.", examples=["JA DIGITAL INSTITUICAO DE PAGAMENTOS S.A."]
    )
    cnpj_interessado: str | None = Field(
        default=None, description="Raiz do CNPJ do interessado, com pontos; vazio ou nulo se não informado.",
        examples=["36.656.138"],
    )
    cpf_interessado: str | None = Field(
        default=None, description="CPF do interessado, com máscara; vazio se não informado.",
        examples=["815.051.***-**"],
    )
    data_protocolo: str | None = Field(
        default=None, description="Dia do protocolo (DD/MM/AAAA); vazio na maior parte das listas recentes.",
        examples=["20/06/2024"],
    )
    segmento_pretendido: str | None = Field(
        default=None, description="Tipo de instituição pretendido.", examples=["Instituição de Pagamento"]
    )


class OutputBcbProcessosAutorizacaoSituacao(OutputRaiz):
    """Situação atual de um processo de autorização (``/SituacaoProcessosAutorizacao``)."""

    numero_pe: int = Field(description="Número do processo eletrônico.", examples=[319847])
    situacao: str | None = Field(default=None, description="Situação do processo.", examples=["Em Agenda"])
    subunidade_responsavel: str | None = Field(
        default=None, description="Setor do Banco Central com o processo.", examples=["DEORF/GEOF4/DIFIN"]
    )
