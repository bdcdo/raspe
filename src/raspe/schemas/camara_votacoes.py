"""Schemas das votações da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_votacoes()``, ``raspe.camara_votacoes_detalhes()``,
``raspe.camara_votos()`` e ``raspe.camara_orientacoes()``. As tabelas não têm
busca por termo: a coluna do id pedido diz de onde veio cada linha.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz

_URI_VOTACAO = "https://dadosabertos.camara.leg.br/api/v2/votacoes/1713431-120"
_URI_CCJC = "https://dadosabertos.camara.leg.br/api/v2/orgaos/2003"
_URI_EVENTO = "https://dadosabertos.camara.leg.br/api/v2/eventos/68223"


def _ids(descricao: str, exemplo: int) -> Any:
    """Campo de id numérico que aceita valor ou lista, opcional."""
    return Field(
        default=None,
        description=f"{descricao} Uma lista faz uma consulta por item.",
        examples=[exemplo, [exemplo]],
    )


class InputCamaraVotacoes(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraVotacoes.raspar()``.

    Um filtro de id por vez. Sem id, ou com ``id_orgao``, a busca precisa de
    ``data_inicio`` (sem ``data_fim``, vai até hoje); ``id_proposicao`` e
    ``id_evento`` não aceitam datas.
    """

    id_proposicao: int | list[int] | None = _ids(
        "Proposição cujas votações se quer (o `id` de `raspe.camara_proposicoes()`).", 2239462
    )
    id_orgao: int | list[int] | None = _ids("Órgão da Câmara em que as votações ocorreram (2003 é a CCJC).", 2003)
    id_evento: int | list[int] | None = _ids("Evento (sessão ou reunião) em que as votações ocorreram.", 85781)


class InputCamaraPorVotacao(InputBase):
    """Parâmetros de ``raspar()`` nos detalhes, votos e orientações de uma votação."""

    id_votacao: str | list[str] = Field(
        description=(
            "Identificador da votação, como o `id` de `raspe.camara_votacoes()`. Uma lista faz uma consulta por item."
        ),
        examples=["1713431-120", ["1713431-120", "1713431-127"]],
    )


class OutputCamaraVotacoes(OutputRaiz):
    """Votações da Câmara (``/votacoes`` e os sub-recursos de proposição, órgão e evento).

    As três primeiras colunas trazem o id pedido no filtro de mesmo nome e
    ficam nulas quando a busca não usou aquele filtro.
    """

    id_proposicao: int | None = Field(
        description="Proposição pedida em `id_proposicao`, ou nulo.", examples=[2239462]
    )
    id_orgao: int | None = Field(description="Órgão pedido em `id_orgao`, ou nulo.", examples=[2003])
    id_evento: int | None = Field(description="Evento pedido em `id_evento`, ou nulo.", examples=[85781])
    id: str = Field(description="Identificador da votação.", examples=["1713431-120"])
    uri: str = Field(description="Endereço da votação na API.", examples=[_URI_VOTACAO])
    data: str = Field(description="Dia da votação, em YYYY-MM-DD.", examples=["2023-05-30"])
    data_hora_registro: str | None = Field(
        description="Data e hora do registro da votação, em ISO 8601 sem fuso, ou nulo.",
        examples=["2023-05-30T15:21:30"],
    )
    sigla_orgao: str = Field(description="Sigla do órgão em que a votação ocorreu.", examples=["CCJC"])
    uri_orgao: str = Field(description="Endereço do órgão na API.", examples=[_URI_CCJC])
    uri_evento: str | None = Field(
        description="Endereço do evento (sessão ou reunião) na API, ou nulo.", examples=[_URI_EVENTO]
    )
    proposicao_objeto: str | None = Field(
        description="Proposição que foi objeto da votação, como a API a descreve, ou nulo.",
        examples=["REQ 25/2023 CCJC"],
    )
    uri_proposicao_objeto: str | None = Field(
        description="Endereço da proposição objeto da votação, ou nulo.",
        examples=["https://dadosabertos.camara.leg.br/api/v2/proposicoes/2360801"],
    )
    descricao: str = Field(
        description="Descrição do resultado, como a Câmara a registra.",
        examples=["Rejeitado o Requerimento de Retirada de Pauta."],
    )
    aprovacao: int | None = Field(
        description="1 se aprovada, 0 se rejeitada, ou nulo quando a Câmara não registra.", examples=[0, 1]
    )


class OutputCamaraVotacoesDetalhes(OutputRaiz):
    """Detalhes de uma votação da Câmara (``/votacoes/{id}``)."""

    id_votacao: str = Field(description="Votação pedida em `id_votacao`.", examples=["1713431-120"])
    efeitos_registrados: list[dict[str, Any]] = Field(
        description="Efeitos da votação registrados pela Câmara, cada um como um dicionário.", examples=[[]]
    )
    proposicoes_afetadas: list[dict[str, Any]] = Field(
        description=(
            "Proposições afetadas pela votação, cada uma com `id`, `uri`, `siglaTipo`, `codTipo`, `numero`, `ano`, "
            "`ementa` e `dataApresentacao`."
        ),
        examples=[[{
            "id": 2196833, "uri": "https://dadosabertos.camara.leg.br/api/v2/proposicoes/2196833", "siglaTipo": "PEC",
            "codTipo": 136, "numero": 45, "ano": 2019,
            "ementa": "Altera o Sistema Tributário Nacional e dá outras providências.  NOVA EMENTA: Altera o Sistema "
            "Tributário Nacional.",
            "dataApresentacao": "2019-04-03T21:31",
        }]],
    )
    id: str = Field(description="Identificador da votação.", examples=["1713431-120"])
    uri: str = Field(description="Endereço da votação na API.", examples=[_URI_VOTACAO])
    data: str = Field(description="Dia da votação, em YYYY-MM-DD.", examples=["2023-05-30"])
    data_hora_registro: str | None = Field(
        description="Data e hora do registro da votação, em ISO 8601 sem fuso, ou nulo.",
        examples=["2023-05-30T15:21:30"],
    )
    sigla_orgao: str = Field(description="Sigla do órgão em que a votação ocorreu.", examples=["CCJC"])
    uri_orgao: str = Field(description="Endereço do órgão na API.", examples=[_URI_CCJC])
    id_orgao: int = Field(description="Identificador do órgão.", examples=[2003])
    uri_evento: str | None = Field(description="Endereço do evento na API, ou nulo.", examples=[_URI_EVENTO])
    id_evento: int | None = Field(description="Identificador do evento, ou nulo.", examples=[68223])
    descricao: str = Field(
        description="Descrição do resultado, como a Câmara a registra.",
        examples=["Rejeitado o Requerimento de Retirada de Pauta."],
    )
    aprovacao: int | None = Field(
        description="1 se aprovada, 0 se rejeitada, ou nulo quando a Câmara não registra.", examples=[0]
    )
    desc_ultima_abertura_votacao: str | None = Field(
        description="O que estava em votação, na última abertura do painel, ou nulo.",
        examples=["Votação do Requerimento de Retirada de Pauta"],
    )
    data_hora_ultima_abertura_votacao: str | None = Field(
        description="Data e hora da última abertura do painel, ou nulo.", examples=["2023-05-30T15:04:08"]
    )
    ultima_apresentacao_proposicao_data_hora_registro: str | None = Field(
        description="Data e hora da última apresentação de proposição antes da votação, ou nulo.",
        examples=["2023-04-25T11:06:40"],
    )
    ultima_apresentacao_proposicao_descricao: str | None = Field(
        description="Descrição da última apresentação de proposição antes da votação, ou nulo.",
        examples=["Parecer do Relator"],
    )
    ultima_apresentacao_proposicao_uri_proposicao_citada: str | None = Field(
        description="Endereço da proposição citada nessa apresentação, ou nulo.",
        examples=["https://dadosabertos.camara.leg.br/api/v2/proposicoes/2372853"],
    )
    objetos_possiveis: list[dict[str, Any]] = Field(
        description="Proposições que poderiam ser objeto da votação, no mesmo formato de `proposicoes_afetadas`.",
        examples=[[{
            "id": 2366097, "uri": "https://dadosabertos.camara.leg.br/api/v2/proposicoes/2366097", "siglaTipo": "RPD",
            "codTipo": 328, "numero": 11, "ano": 0,
            "ementa": "Requerimento de Retirada de Matéria da Pauta - PL 2932/2015",
            "dataApresentacao": "2023-05-30T13:32",
        }]],
    )


class OutputCamaraVotos(OutputRaiz):
    """Votos dos deputados numa votação nominal da Câmara (``/votacoes/{id}/votos``)."""

    id_votacao: str = Field(description="Votação pedida em `id_votacao`.", examples=["1713431-120"])
    tipo_voto: str = Field(description="Voto do deputado.", examples=["Sim", "Não"])
    data_registro_voto: str = Field(
        description="Data e hora do registro do voto, em ISO 8601 sem fuso.", examples=["2023-05-30T15:21:30"]
    )
    deputado_id: int = Field(description="Identificador do deputado.", examples=[74041])
    deputado_uri: str = Field(
        description="Endereço do deputado na API.",
        examples=["https://dadosabertos.camara.leg.br/api/v2/deputados/74041"],
    )
    deputado_nome: str = Field(description="Nome parlamentar do deputado.", examples=["Luiz Couto"])
    deputado_sigla_partido: str = Field(description="Partido do deputado na data do voto.", examples=["PT"])
    deputado_uri_partido: str = Field(
        description="Endereço do partido na API.",
        examples=["https://dadosabertos.camara.leg.br/api/v2/partidos/36844"],
    )
    deputado_sigla_uf: str = Field(description="Unidade da federação do deputado.", examples=["PB"])
    deputado_id_legislatura: int = Field(description="Legislatura do mandato do deputado.", examples=[57])
    deputado_url_foto: str = Field(
        description="Endereço da foto do deputado.",
        examples=["https://www.camara.leg.br/internet/deputado/bandep/74041.jpg"],
    )
    deputado_email: str | None = Field(
        description="E-mail do gabinete do deputado, ou nulo.", examples=["dep.luizcouto@camara.leg.br"]
    )


class OutputCamaraOrientacoes(OutputRaiz):
    """Orientação de voto das lideranças numa votação da Câmara (``/votacoes/{id}/orientacoes``)."""

    id_votacao: str = Field(description="Votação pedida em `id_votacao`.", examples=["1713431-120"])
    orientacao_voto: str = Field(description="Voto recomendado pela liderança.", examples=["Não", "Sim"])
    cod_tipo_lideranca: str = Field(
        description="Tipo de liderança, como a API o codifica: P para partido, B para bloco, federação ou liderança "
        "como a Minoria.",
        examples=["P", "B"],
    )
    sigla_partido_bloco: str = Field(
        description="Sigla do partido, bloco ou liderança que orientou.", examples=["PL"]
    )
    cod_partido_bloco: int | None = Field(
        description="Identificador do partido ou bloco, ou nulo (blocos e lideranças de governo e minoria).",
        examples=[37906],
    )
    uri_partido_bloco: str | None = Field(
        description="Endereço do partido ou bloco na API, ou nulo.",
        examples=["https://dadosabertos.camara.leg.br/api/v2/partidos/37906"],
    )
