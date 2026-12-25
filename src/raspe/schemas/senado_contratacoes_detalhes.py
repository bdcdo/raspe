"""Schemas do que cada contratação do Senado traz por id, na API de Dados Abertos Administrativos.

Servem às tabelas de :mod:`raspe.scrapers.senado_contratacoes_detalhes`: os itens, as
garantias e os pagamentos de uma contratação (com os documentos fiscais e os empenhos de cada
pagamento), os aditivos de um contrato, os acionamentos de uma ata de registro de preços, os
detalhamentos de uma licitação, os terceirizados e os menores aprendizes.

Três formas de id: o número (``id_contrato``, ``id_ata``, ``id_licitacao``), onde a rota é de um
tipo só; ``<tipo>/<id>`` (``id_contratacao``), onde ela atende contratos, atas e notas de
empenho, que repetem números entre si; e ``<tipo>/<id>/<pagamento>`` (``id_pagamento``).
"""

import re
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, Field

from .base import FormatoCsvMixin, OutputRaiz, TextoAparado, campo_de_ids

_TIPOS = "`contratos`, `atas_registro_preco` ou `notas_empenho`"
_ATA_ENTRE_CONTRATOS = (
    "O id a partir de 10.000.000 na lista de contratos é de uma ata (o id dela mais esse número), e levanta "
    "`ValidationError`"
)
_DESLOCAMENTO_DA_ATA = 10_000_000


def _recusar_ata(contrato: int) -> int:
    """Recusa o id que a lista de contratos dá a uma ata: nenhuma rota daqui o acha, e a busca sairia vazia."""
    if contrato >= _DESLOCAMENTO_DA_ATA:
        raise ValueError(
            f"{contrato} é o id de uma ata de registro de preços na lista de contratos (o id da ata mais 10.000.000), "
            f"e não o de um contrato; na lista das atas, raspe.senado_atas_registro_preco(), ela é a "
            f"{contrato - _DESLOCAMENTO_DA_ATA}."
        )
    return contrato


def _recusar_ata_no_id_composto(valor: str) -> str:
    """Como :func:`_recusar_ata`, no ``contratos/<id>`` ou ``contratos/<id>/<pagamento>``."""
    if contrato := re.match(r"contratos/([0-9]+)(?:/|$)", valor):
        _recusar_ata(int(contrato[1]))
    return valor


_IdContrato = Annotated[int, AfterValidator(_recusar_ata)]
_IdComposto = Annotated[TextoAparado, AfterValidator(_recusar_ata_no_id_composto)]

# ---------------------------------------------------------------- entradas


class InputSenadoPorContratacao(FormatoCsvMixin):
    """Parâmetros de ``raspar()`` nos itens e nas garantias: a contratação e o formato."""

    id_contratacao: _IdComposto | list[_IdComposto] = campo_de_ids(
        f"Contratação, como `<tipo>/<id>`: o tipo é {_TIPOS}, e o id, o da lista daquele tipo. "
        f"{_ATA_ENTRE_CONTRATOS}: use `atas_registro_preco/<id - 10000000>`.",
        "contratos/9373",
        obrigatorio=True,
    )


class InputSenadoContratacoesPagamentos(InputSenadoPorContratacao):
    """Parâmetros de ``ScraperSenadoContratacoesPagamentos.raspar()``: a contratação e o formato."""

    formato: Literal["json", "csv"] = Field(
        default="json",
        description=(
            "Formato em que a API entrega a consulta: `json` ou `csv`. O CSV só traz o cabeçalho, mesmo nos contratos "
            "que têm pagamentos (visto em 25/12/2026): a busca sai vazia, com um aviso."
        ),
        examples=["json"],
    )


class InputSenadoPorPagamento(FormatoCsvMixin):
    """Parâmetros de ``raspar()`` nos documentos fiscais e nos empenhos de um pagamento."""

    id_pagamento: _IdComposto | list[_IdComposto] = campo_de_ids(
        f"Pagamento, como `<tipo>/<id>/<pagamento>`: o tipo é {_TIPOS}, o id, o da contratação, e o pagamento, o "
        "`id` de `raspe.senado_contratacoes_pagamentos()`.",
        "contratos/3931/3862",
        obrigatorio=True,
    )


class InputSenadoContratosAditivos(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoContratosAditivos.raspar()``: o contrato e o formato."""

    id_contrato: _IdContrato | list[_IdContrato] = campo_de_ids(
        f"Código do contrato. {_ATA_ENTRE_CONTRATOS}.", 9373, obrigatorio=True
    )


class InputSenadoAtasAcionamentos(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoAtasAcionamentos.raspar()``: a ata e o formato."""

    id_ata: int | list[int] = campo_de_ids("Código da ata de registro de preços.", 423, obrigatorio=True)


class InputSenadoLicitacoesDetalhamentos(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoLicitacoesDetalhamentos.raspar()``: a licitação ou um detalhamento dela."""

    id_licitacao: int | list[int] | None = campo_de_ids(
        "Código da licitação, para todos os detalhamentos dela.", 202
    )
    id_detalhamento: TextoAparado | list[TextoAparado] | None = campo_de_ids(
        "Um detalhamento, como `<licitação>/<detalhamento>`. Só sai em JSON.", "202/322"
    )


class InputSenadoTerceirizados(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoTerceirizados.raspar()``: nenhum (a lista toda) ou o contrato e a situação."""

    id_contrato: _IdContrato | list[_IdContrato] | None = campo_de_ids(
        "Código do contrato, para os terceirizados dele. Sem ele, vêm os de todos os contratos. "
        f"{_ATA_ENTRE_CONTRATOS}.",
        9373,
    )
    situacao: Literal["ATIVO", "SUBSTITUTO", "TODOS"] | None = Field(
        default=None, description="Situação do terceirizado. Só com `id_contrato`.", examples=["ATIVO"]
    )


# ---------------------------------------------------------------- saídas


class _OutputDeContratacao(OutputRaiz):
    """A contratação pedida, na frente das colunas de cada tabela."""

    id_contratacao: str = Field(
        description="Contratação pedida em `id_contratacao`, como `<tipo>/<id>`.", examples=["contratos/9373"]
    )


class OutputSenadoContratacoesItens(_OutputDeContratacao):
    """Itens de uma contratação (``/contratacoes/{tipo}/{id}/itens``), um por linha."""

    id: int = Field(description="Código do item.", examples=[53444])
    numero: int = Field(description="Número do item na contratação; pode se repetir nela.", examples=[1])
    descricao: str = Field(
        description="Descrição do item, com as quebras de linha da API.",
        examples=["Supervisor Técnico – Sistema Elétrico"],
    )
    quantidade: float = Field(description="Quantidade contratada, que pode ser fracionada.", examples=[2.0, 11.39])
    data_atualizacao: str | None = Field(
        description=(
            "Data de atualização, em YYYY-MM-DD: em todos os itens vistos, o dia da consulta. O CSV não a traz."
        ),
        examples=["2026-12-24"],
    )


class OutputSenadoContratacoesGarantias(_OutputDeContratacao):
    """Garantias de uma contratação (``/contratacoes/{tipo}/{id}/garantias``), uma por linha."""

    id: int = Field(description="Código da garantia.", examples=[2724])
    tipo: str = Field(description="Tipo da garantia.", examples=["Seguro garantia", "Depósito em caução"])
    valor: float | None = Field(description="Valor da garantia, em reais.", examples=[795722.11])
    data_vencimento: str | None = Field(
        description="Data de vencimento, em YYYY-MM-DD; nula em parte das garantias.", examples=["2029-05-14"]
    )


class OutputSenadoContratacoesPagamentos(_OutputDeContratacao):
    """Pagamentos de uma contratação (``/contratacoes/{tipo}/{id}/pagamentos``), um por linha."""

    id: int = Field(description="Código do pagamento.", examples=[835])
    observacao: str | None = Field(
        description="Observação do pagamento.",
        examples=["se refere à contribuição de iluminação pública"],
    )
    multa: float | None = Field(description="Multa, em reais.", examples=[0.0])
    glosa: float | None = Field(description="Glosa (valor recusado), em reais.", examples=[0.0])
    descricao_despesa: str | None = Field(
        description="Descrição da despesa.", examples=["Pagamento da COSERN, referente ao fornecimento de Energia"]
    )
    valor_cobrado: float | None = Field(description="Valor cobrado, em reais.", examples=[19187.39])
    documentos_fiscais: list[dict[str, Any]] | None = Field(
        description=(
            "Documentos fiscais da contratação inteira (`id`, `numero`, `data_emissao`, `data_vencimento`), que a API "
            "repete iguais em todos os pagamentos dela. Os de cada pagamento estão em "
            "`raspe.senado_contratacoes_pagamentos_documentos()`. O CSV não os traz."
        ),
        examples=[[{"id": 730, "numero": "0001196936", "data_emissao": None, "data_vencimento": "2015-12-21"}]],
    )


class _OutputDePagamento(OutputRaiz):
    """O pagamento pedido, na frente das colunas de cada tabela."""

    id_pagamento: str = Field(
        description="Pagamento pedido em `id_pagamento`, como `<tipo>/<id>/<pagamento>`.",
        examples=["contratos/3931/3862"],
    )


class OutputSenadoContratacoesPagamentosDocumentos(_OutputDePagamento):
    """Documentos fiscais de um pagamento (``.../pagamentos/{id_pagamento}/documentos_fiscais``), um por linha."""

    id: int = Field(description="Código do documento fiscal.", examples=[4933])
    numero: str | None = Field(description="Número do documento, como a API o escreve.", examples=["10601 (dez)"])
    data_emissao: str | None = Field(description="Data de emissão, em YYYY-MM-DD.", examples=["2017-01-03"])
    data_vencimento: str | None = Field(description="Data de vencimento, em YYYY-MM-DD.", examples=["2017-02-08"])


class OutputSenadoContratacoesPagamentosEmpenhos(_OutputDePagamento):
    """Empenhos de um pagamento (``.../pagamentos/{id_pagamento}/empenhos``), um por linha."""

    id: str = Field(description="Número da nota de empenho.", examples=["2016NE001170"])
    saldo: float | None = Field(description="Saldo do empenho, em reais.", examples=[0.0])
    natureza_despesa: str | None = Field(
        description="Natureza da despesa.", examples=["OUTROS SERVICOS DE TERCEIROS - PESSOA JURIDICA"]
    )
    valor_empenhado: float | None = Field(description="Valor empenhado, em reais.", examples=[2632069.51])
    valor_liquidado: float | None = Field(description="Valor liquidado, em reais.", examples=[2632069.51])


class OutputSenadoContratosAditivos(OutputRaiz):
    """Termos aditivos de um contrato (``/contratacoes/contratos/{id}/aditivos``), um por linha."""

    id_contrato: int = Field(description="Contrato pedido em `id_contrato`.", examples=[9373])
    id: int = Field(
        description=(
            "Código do aditivo. Em sete contratos, a API repete a linha inteira, e em seis deles o código e o valor do "
            "mesmo aditivo mudam de um dia para o outro; a busca avisa."
        ),
        examples=[7545],
    )
    numero: int = Field(description="Número do aditivo no contrato.", examples=[1])
    valor: float | None = Field(
        description="Valor do aditivo, em reais: negativo na supressão, nulo no aditivo sem valor.",
        examples=[-12333.74, 4267.08],
    )
    data_assinatura: str | None = Field(description="Data da assinatura, em YYYY-MM-DD.", examples=["2023-05-18"])
    data_publicacao: str | None = Field(
        description="Data da publicação, em YYYY-MM-DD; a API usa `9999-09-09` em alguns.", examples=["2023-05-23"]
    )
    data_atualizacao: str | None = Field(description="Data da atualização, em YYYY-MM-DD.", examples=["2024-05-15"])


class OutputSenadoAtasAcionamentos(OutputRaiz):
    """Acionamentos de uma ata de registro de preços (``/contratacoes/atas_registro_preco/{id}/acionamentos``).

    Uma contratação feita com base na ata por linha.
    """

    id_ata: int = Field(description="Ata pedida em `id_ata`.", examples=[423])
    id: int = Field(description="Código da contratação que acionou a ata.", examples=[510])
    numero: str = Field(
        description="Número da contratação: da nota de empenho, na maior parte, ou do contrato.",
        examples=["020001000012017NE800475"],
    )
    objeto: str | None = Field(
        description="Objeto da contratação.", examples=["fornecimento  de  medicamentos  para  uso  no  Serviço"]
    )


class OutputSenadoLicitacoesDetalhamentos(OutputRaiz):
    """Detalhamentos de uma licitação (``/contratacoes/licitacoes/{id}/detalhamentos``): os documentos publicados.

    Um comunicado, ata ou esclarecimento por linha, com os dados da licitação repetidos.
    """

    id_licitacao: int | None = Field(description="Licitação pedida em `id_licitacao`.", examples=[202])
    id_detalhamento: str | None = Field(
        description="Detalhamento pedido em `id_detalhamento`, como `<licitação>/<detalhamento>`.",
        examples=["202/322"],
    )
    id: int = Field(description="Código do detalhamento.", examples=[322])
    licitacao_id: int | None = Field(description="Código da licitação. O CSV não o traz.", examples=[202])
    licitacao_numero: str = Field(description="Número e ano da licitação.", examples=["16/2018"])
    licitacao_objeto: str | None = Field(
        description="Objeto da licitação. O CSV não o traz.",
        examples=["serviços de instalação e reparação de redes telefônicas"],
    )
    licitacao_abertura: str | None = Field(
        description="Data de abertura, em YYYY-MM-DD. O CSV não a traz.", examples=["2018-03-06"]
    )
    licitacao_situacao: str | None = Field(
        description="Situação da licitação. O CSV não a traz.", examples=["HOMOLOGADA"]
    )
    licitacao_edital: str | None = Field(
        description="Endereço do edital. O CSV não o traz.",
        examples=["https://www6g.senado.gov.br/transparencia/licitacoes-e-contratos/licitacoes/202/edital"],
    )
    licitacao_modalidade: str | None = Field(
        description="Modalidade da licitação. O CSV não a traz.", examples=["Pregão"]
    )
    licitacao_registro_preco: bool | None = Field(
        description="Se a licitação é para registro de preços. O CSV não o diz.", examples=[False]
    )
    licitacao_orgao_origem: str | None = Field(
        description="Órgão que fez a licitação. O CSV não o traz.", examples=["Senado Federal"]
    )
    tipo: str = Field(description="Comunicado, Ata ou Esclarecimento.", examples=["Comunicado"])
    criacao: str | None = Field(description="Data da publicação, em YYYY-MM-DD.", examples=["2018-03-06"])
    descricao: str | None = Field(
        description="Descrição do documento; nula em parte deles.",
        examples=["4ª Análise de Planilha - CONTATO ENGENHARIA"],
    )
    link: str | None = Field(
        description="Endereço do documento.",
        examples=["https://www6g.senado.gov.br/transparencia/licitacoes-e-contratos/licitacoes/202/detalhamento/322"],
    )


class OutputSenadoTerceirizados(OutputRaiz):
    """Terceirizados do Senado (``/contratacoes/terceirizados`` e ``/contratacoes/contratos/terceirizados/{id}``).

    Um por linha.
    """

    id_contrato: int | None = Field(
        description="Contrato pedido em `id_contrato`; nulo na lista completa (o contrato está em `cod_contrato`).",
        examples=[9373],
    )
    id: int = Field(
        description="O mesmo que `cod_item`: o item do contrato, que se repete entre os terceirizados, e não a pessoa.",
        examples=[42448],
    )
    cpf: str | None = Field(
        description="CPF, com os dígitos do meio ocultos pela API.", examples=["000.***.***-00"]
    )
    nome: str = Field(description="Nome do terceirizado.", examples=["PESSOA FICTÍCIA 1"])
    situacao: str = Field(description="Situação do terceirizado.", examples=["Ativo"])
    empresa: str | None = Field(description="Empresa contratada.", examples=["VINCORA SERVIÇOS LTDA"])
    lotacao_sigla: str | None = Field(description="Sigla da lotação.", examples=["SECONTE"])
    lotacao_nome: str | None = Field(
        description="Nome da lotação: um setor do Senado ou a própria empresa.",
        examples=["SERVIÇO DE CONTROLE DE EQUIPAMENTOS"],
    )
    cod_contrato: int = Field(description="Código do contrato.", examples=[8267])
    numero_contrato: str | None = Field(description="Número do contrato.", examples=["20250042"])
    cod_item: int | None = Field(
        description="Código do item do contrato que o terceirizado atende.", examples=[42448]
    )


class OutputSenadoMenoresAprendizes(OutputRaiz):
    """Menores aprendizes do Senado (``/contratacoes/menores_aprendizes``), um por linha."""

    nome: str = Field(description="Nome do aprendiz.", examples=["PESSOA FICTÍCIA 1"])
    cpf: str | None = Field(description="CPF, com os dígitos do meio ocultos pela API.", examples=["000******00"])
    situacao: str = Field(description="Situação do aprendiz.", examples=["Ativo"])
    fornecedor: str | None = Field(
        description="Entidade que contrata o aprendiz.",
        examples=["INSPETORIA SÃO JOÃO BOSCO - CENTRO SALESIANO DO MENOR - CESAM."],
    )
    orgao_sigla: str | None = Field(description="Sigla do setor em que ele trabalha.", examples=["SEMAIN"])
    orgao_nome: str | None = Field(
        description="Nome do setor em que ele trabalha.", examples=["SERVIÇO DE MANUTENÇÃO INDUSTRIAL"]
    )
