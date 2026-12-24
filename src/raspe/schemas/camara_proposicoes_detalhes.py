"""Schemas das tabelas por proposição da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_proposicoes_detalhes()``, ``camara_proposicoes_autores()``,
``camara_proposicoes_relacionadas()``, ``camara_proposicoes_temas()`` e
``camara_proposicoes_tramitacoes()``. As tabelas não têm busca por termo: a
coluna ``id_proposicao`` diz de qual proposição veio cada linha. A lista de
proposições, com busca por termo, é ``raspe.camara_proposicoes()``
(:mod:`raspe.schemas.camara_proposicoes`).
"""

from typing import Any

from pydantic import Field

from raspe.utils import API_CAMARA

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids

_URI_PL_696 = f"{API_CAMARA}/proposicoes/2239462"
_URI_PLEN = f"{API_CAMARA}/orgaos/180"
_INTEIRO_TEOR = "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127"


def _id_proposicao() -> Any:
    """Campo obrigatório ``id_proposicao``, que aceita valor ou lista."""
    return campo_de_ids(
        "Identificador da proposição, como o `id` de `raspe.camara_proposicoes()`.", 2239462, obrigatorio=True
    )


def _coluna_id_proposicao() -> Any:
    """Coluna ``id_proposicao`` das tabelas por proposição."""
    return Field(description="Proposição pedida em `id_proposicao`.", examples=[2239462])


class InputCamaraPorProposicao(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de uma proposição sem filtro (detalhes, autores, temas...)."""

    id_proposicao: int | list[int] = _id_proposicao()


class InputCamaraTramitacoes(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraProposicoesTramitacoes.raspar()``.

    Sem datas, vêm todas as tramitações. Com elas, as do período (dias inteiros).
    """

    id_proposicao: int | list[int] = _id_proposicao()


class OutputCamaraProposicoesDetalhes(OutputRaiz):
    """Detalhes de uma proposição da Câmara (``/proposicoes/{id}``), com o status atual."""

    id_proposicao: int = _coluna_id_proposicao()
    id: int = Field(description="Identificador da proposição na Câmara.", examples=[2239462])
    uri: str = Field(description="Endereço da proposição na API.", examples=[_URI_PL_696])
    sigla_tipo: str = Field(description="Sigla do tipo de proposição.", examples=["PL"])
    cod_tipo: int = Field(description="Código numérico do tipo de proposição.", examples=[139])
    numero: int = Field(description="Número da proposição.", examples=[696])
    ano: int = Field(
        description="Ano da identificação da proposição, que pode diferir do ano de `data_apresentacao`.",
        examples=[2020],
    )
    ementa: str = Field(description="Ementa da proposição.", examples=["Dispõe sobre o uso da telemedicina"])
    data_apresentacao: str = Field(
        description="Data e hora de apresentação, em ISO 8601 sem fuso, como a API devolve.",
        examples=["2020-03-18T10:54"],
    )
    uri_orgao_numerador: str | None = Field(
        description="Endereço do órgão que numerou a proposição, ou nulo.", examples=[_URI_PLEN]
    )
    status_proposicao_data_hora: str | None = Field(
        description="Data e hora da última tramitação, ou nulo.", examples=["2020-08-18T00:00"]
    )
    status_proposicao_sequencia: int | None = Field(
        description="Número de sequência da última tramitação, ou nulo.", examples=[39]
    )
    status_proposicao_sigla_orgao: str | None = Field(
        description="Órgão da última tramitação, ou nulo.", examples=["MESA"]
    )
    status_proposicao_uri_orgao: str | None = Field(
        description="Endereço desse órgão na API, ou nulo.", examples=[f"{API_CAMARA}/orgaos/4"]
    )
    status_proposicao_uri_ultimo_relator: str | None = Field(
        description="Endereço do último relator na API, ou nulo.", examples=[f"{API_CAMARA}/deputados/204518"]
    )
    status_proposicao_regime: str | None = Field(
        description="Regime de tramitação, ou nulo.", examples=["Urgência (Art. 155, RICD)"]
    )
    status_proposicao_descricao_tramitacao: str | None = Field(
        description="Tipo da última tramitação, ou nulo.", examples=["Recebimento"]
    )
    status_proposicao_cod_tipo_tramitacao: str | None = Field(
        description="Código do tipo da última tramitação, como texto, ou nulo.", examples=["500"]
    )
    status_proposicao_descricao_situacao: str | None = Field(
        description="Situação da proposição, ou nulo.", examples=["Transformado em Norma Jurídica"]
    )
    status_proposicao_cod_situacao: int | None = Field(description="Código da situação, ou nulo.", examples=[1140])
    status_proposicao_despacho: str | None = Field(
        description="Despacho da última tramitação, ou nulo.", examples=["Recebimento do Ofício"]
    )
    status_proposicao_url: str | None = Field(
        description="Endereço do documento da última tramitação, ou nulo.",
        examples=[None],
    )
    status_proposicao_ambito: str | None = Field(description="Âmbito da tramitação, ou nulo.", examples=["Regimental"])
    status_proposicao_apreciacao: str | None = Field(
        description="Forma de apreciação, ou nulo.", examples=["Proposição Sujeita à Apreciação do Plenário"]
    )
    uri_autores: str = Field(description="Endereço dos autores na API.", examples=[f"{_URI_PL_696}/autores"])
    descricao_tipo: str = Field(description="Nome do tipo de proposição.", examples=["Projeto de Lei"])
    ementa_detalhada: str | None = Field(description="Ementa detalhada (em geral vazia), ou nulo.", examples=[""])
    keywords: str | None = Field(
        description="Palavras-chave, separadas por vírgula, ou nulo.", examples=["Autorização, Telemedicina"]
    )
    uri_prop_principal: str | None = Field(
        description="Endereço da proposição principal, se esta é acessória, ou nulo.", examples=[None]
    )
    uri_prop_anterior: str | None = Field(description="Endereço da proposição anterior, ou nulo.", examples=[None])
    uri_prop_posterior: str | None = Field(description="Endereço da proposição posterior, ou nulo.", examples=[None])
    url_inteiro_teor: str | None = Field(
        description="Endereço do inteiro teor, ou nulo.",
        examples=[_INTEIRO_TEOR],
    )
    urn_final: str | None = Field(description="URN LexML da norma gerada, ou nulo.", examples=[None])
    texto: str | None = Field(description="Texto da proposição; a API o deixa nulo.", examples=[None])
    justificativa: str | None = Field(description="Justificativa; a API a deixa nula.", examples=[None])


class OutputCamaraProposicoesAutores(OutputRaiz):
    """Autores de uma proposição da Câmara (``/proposicoes/{id}/autores``)."""

    id_proposicao: int = _coluna_id_proposicao()
    uri: str | None = Field(
        description="Endereço do autor na API (o deputado, o órgão...), ou nulo.",
        examples=[f"{API_CAMARA}/deputados/204528"],
    )
    nome: str = Field(description="Nome do autor.", examples=["Adriana Ventura"])
    cod_tipo: int = Field(description="Código do tipo de autor.", examples=[10000])
    tipo: str = Field(description="Tipo de autor.", examples=["Deputado(a)"])
    ordem_assinatura: int = Field(description="Ordem de assinatura.", examples=[1])
    proponente: int = Field(description="1 se é proponente, 0 se só apoiou.", examples=[1])


class OutputCamaraProposicoesRelacionadas(OutputRaiz):
    """Proposições relacionadas a uma proposição da Câmara (``/proposicoes/{id}/relacionadas``).

    A API manda ``cod_tipo``, ``numero`` e ``ano`` como texto nesta rota; o raspador os mantém assim.
    """

    id_proposicao: int = _coluna_id_proposicao()
    id: int = Field(description="Identificador da proposição relacionada.", examples=[2241901])
    uri: str = Field(
        description="Endereço da proposição relacionada na API.", examples=[f"{API_CAMARA}/proposicoes/2241901"]
    )
    sigla_tipo: str = Field(description="Sigla do tipo.", examples=["PPP"])
    cod_tipo: str = Field(description="Código do tipo, como texto.", examples=["192"])
    numero: str = Field(description="Número, como texto.", examples=["1"])
    ano: str = Field(description="Ano, como texto (\"0\" em pareceres e outros sem ano).", examples=["0"])
    ementa: str | None = Field(description="Ementa, ou nulo.", examples=["Parecer proferido em Plenário"])
    data_apresentacao: str | None = Field(
        description="Data e hora da apresentação, em ISO 8601 sem fuso, ou nulo.", examples=["2020-03-25T19:00"]
    )


class OutputCamaraProposicoesTemas(OutputRaiz):
    """Áreas temáticas de uma proposição da Câmara (``/proposicoes/{id}/temas``)."""

    id_proposicao: int = _coluna_id_proposicao()
    cod_tema: int = Field(
        description="Código do tema (ver `/referencias/proposicoes/codTema`).", examples=[56]
    )
    tema: str = Field(description="Tema.", examples=["Saúde"])
    relevancia: int | None = Field(description="Relevância do tema, como a API a registra, ou nulo.", examples=[0])


class OutputCamaraProposicoesTramitacoes(OutputRaiz):
    """Tramitações de uma proposição da Câmara (``/proposicoes/{id}/tramitacoes``)."""

    id_proposicao: int = _coluna_id_proposicao()
    data_hora: str = Field(
        description="Data e hora da tramitação, em ISO 8601 sem fuso.", examples=["2020-03-18T10:54"]
    )
    sequencia: int = Field(
        description="Número de sequência (pode repetir e pular números).", examples=[1]
    )
    sigla_orgao: str | None = Field(description="Órgão em que ocorreu, ou nulo.", examples=["PLEN"])
    uri_orgao: str | None = Field(description="Endereço do órgão na API, ou nulo.", examples=[_URI_PLEN])
    uri_ultimo_relator: str | None = Field(
        description="Endereço do relator na API, ou nulo.", examples=[f"{API_CAMARA}/deputados/204518"]
    )
    regime: str | None = Field(description="Regime de tramitação, ou nulo.", examples=["Urgência (Art. 155, RICD)"])
    descricao_tramitacao: str | None = Field(
        description="Tipo de tramitação, ou nulo.", examples=["Apresentação de Proposição"]
    )
    cod_tipo_tramitacao: str | None = Field(
        description="Código do tipo de tramitação, como texto, ou nulo.", examples=["100"]
    )
    descricao_situacao: str | None = Field(
        description="Situação da proposição depois da tramitação, ou nulo.",
        examples=["Transformado em Norma Jurídica"],
    )
    cod_situacao: int | None = Field(description="Código da situação, ou nulo.", examples=[1140])
    despacho: str | None = Field(
        description="Despacho, ou nulo.", examples=["Apresentação do Projeto de Lei n. 696/2020"]
    )
    url: str | None = Field(
        description="Endereço do documento da tramitação, ou nulo.",
        examples=[_INTEIRO_TEOR],
    )
    ambito: str | None = Field(description="Âmbito, ou nulo.", examples=["Regimental"])
    apreciacao: str | None = Field(
        description="Forma de apreciação, ou nulo.", examples=["Proposição Sujeita à Apreciação do Plenário"]
    )
