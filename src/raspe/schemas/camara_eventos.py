"""Schemas dos eventos da Câmara (sessões, reuniões, audiências...) na API de Dados Abertos.

Servem a ``raspe.camara_eventos()`` (a lista, por período, deputado ou órgão),
``camara_eventos_detalhes()``, ``camara_eventos_deputados()``,
``camara_eventos_orgaos()`` e ``camara_eventos_pauta()``. O ``id`` da lista é o
``id_evento`` das demais e o de ``raspe.camara_votacoes(id_evento=...)``.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids

_API = "https://dadosabertos.camara.leg.br/api/v2"
_CCJC = "Comissão de Constituição e Justiça e de Cidadania"
_CMULHER = "Comissão de Defesa dos Direitos da Mulher"
_URI_EVENTO = f"{_API}/eventos/73166"


def _id_evento() -> Any:
    """Campo obrigatório ``id_evento``, que aceita valor ou lista."""
    return campo_de_ids("Identificador do evento, como o `id` de `raspe.camara_eventos()`.", 72163, obrigatorio=True)


def _codigo(descricao: str, exemplo: int) -> Any:
    """Filtro opcional por código, de 1 em diante."""
    return Field(default=None, ge=1, description=descricao, examples=[exemplo])


class InputCamaraEventos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraEventos.raspar()``.

    Pede ``data_inicio``; sem ``data_fim``, vêm também os eventos já marcados para
    depois de hoje. Um filtro de id por vez (regras em :mod:`raspe.scrapers.camara_eventos`).
    """

    id_deputado: int | list[int] | None = campo_de_ids(
        "Deputado: os eventos de que ele participou, como o `id` de `raspe.camara_deputados()`.", 74041
    )
    id_orgao: int | list[int] | None = campo_de_ids(
        "Órgão: os eventos dele, como o `id` de `raspe.camara_orgaos()`.", 2003
    )
    cod_tipo_evento: int | None = _codigo(
        "Código do tipo de evento (110 é sessão deliberativa, 120 é audiência pública), da lista em "
        "https://dadosabertos.camara.leg.br/api/v2/referencias/eventos/codTipoEvento. Sem id ou com `id_orgao`.",
        120,
    )
    cod_situacao: int | None = _codigo(
        "Código da situação do evento (5 é cancelada, 8 é encerrada), da lista em "
        "https://dadosabertos.camara.leg.br/api/v2/referencias/eventos/codSituacaoEvento. Só sem id.",
        8,
    )
    cod_tipo_orgao: int | None = _codigo(
        "Código do tipo de órgão que promove o evento (2 é comissão permanente), da lista em "
        "https://dadosabertos.camara.leg.br/api/v2/referencias/orgaos/codTipoOrgao. Só sem id.",
        2,
    )


class InputCamaraPorEvento(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de um evento (detalhes, deputados, órgãos, pauta)."""

    id_evento: int | list[int] = _id_evento()


class _PorEvento(OutputRaiz):
    """Coluna ``id_evento`` das tabelas por evento.

    Nas tabelas que herdam dela e de :class:`_Evento`, ela vem à direita na lista
    de bases: o pydantic põe primeiro os campos da última base.
    """

    id_evento: int = Field(description="Evento pedido em `id_evento`.", examples=[72163])


class _BuscaDeEventos(OutputRaiz):
    """Colunas dos ids da busca de :class:`OutputCamaraEventos`, que vêm antes dos campos do evento."""

    id_deputado: int | None = Field(description="Deputado pedido em `id_deputado`, ou nulo.", examples=[74041])
    id_orgao: int | None = Field(description="Órgão pedido em `id_orgao`, ou nulo.", examples=[2003])


class _Evento(OutputRaiz):
    """Campos do evento comuns à lista e aos detalhes."""

    id: int = Field(description="Identificador do evento.", examples=[73166])
    uri: str = Field(description="Endereço do evento na API.", examples=[_URI_EVENTO])
    data_hora_inicio: str = Field(
        description="Data e hora do início, em ISO 8601 sem fuso.", examples=["2024-06-03T18:00"]
    )
    data_hora_fim: str | None = Field(
        description="Data e hora do fim, ou nulo (evento não encerrado, ou sem o registro).",
        examples=["2024-06-03T20:00"],
    )
    situacao: str = Field(description="Situação do evento.", examples=["Encerrada (Final)"])
    descricao_tipo: str = Field(description="Tipo de evento.", examples=["Audiência Pública"])
    descricao: str | None = Field(
        description="Descrição do evento: o tema, os convidados, os requerimentos que o pediram.",
        examples=["O impacto da reforma tributária sobre questões de gênero"],
    )
    local_externo: str | None = Field(
        description="Local fora da Câmara, vazio ou nulo.", examples=["Câmara Municipal de São Paulo"]
    )
    local_camara_nome: str | None = Field(
        description="Local na Câmara, ou nulo.", examples=["Anexo II, Plenário 14"]
    )
    local_camara_predio: str | None = Field(description="Prédio (a API manda nulo).", examples=[None])
    local_camara_sala: str | None = Field(description="Sala (a API manda nulo).", examples=[None])
    local_camara_andar: str | None = Field(description="Andar (a API manda nulo).", examples=[None])
    url_registro: str | None = Field(
        description="Gravação em vídeo, ou nulo.", examples=["https://www.youtube.com/watch?v=9-j6A7NoNo4"]
    )


class OutputCamaraEventos(_Evento, _BuscaDeEventos):
    """Eventos da Câmara (``/eventos``, ``/deputados/{id}/eventos``, ``/orgaos/{id}/eventos``), um por órgão.

    Evento de mais de um órgão (a audiência conjunta) sai numa linha por órgão; na
    busca por ``id_orgao``, só com o órgão pedido.
    """

    orgao_id: int | None = Field(
        description="Órgão que promove o evento, o `id` de `raspe.camara_orgaos()`; nulo se o evento vier sem órgão.",
        examples=[2003],
    )
    orgao_uri: str | None = Field(description="Endereço do órgão na API.", examples=[f"{_API}/orgaos/2003"])
    orgao_sigla: str | None = Field(description="Sigla do órgão.", examples=["CCJC"])
    orgao_nome: str | None = Field(description="Nome do órgão.", examples=[_CCJC])
    orgao_apelido: str | None = Field(
        description="Nome curto do órgão.", examples=["Constituição e Justiça e de Cidadania"]
    )
    orgao_cod_tipo_orgao: int | None = Field(description="Código do tipo de órgão.", examples=[2])
    orgao_tipo_orgao: str | None = Field(description="Tipo de órgão.", examples=["Comissão Permanente"])
    orgao_nome_publicacao: str | None = Field(description="Nome do órgão na publicação.", examples=[_CCJC])
    orgao_nome_resumido: str | None = Field(
        description="Nome resumido do órgão.", examples=["Constituição e Justiça"]
    )


class OutputCamaraEventosDetalhes(_Evento, _PorEvento):
    """Detalhes de um evento da Câmara (``/eventos/{id}``), com os órgãos e os requerimentos."""

    orgaos: list[dict[str, Any]] = Field(
        description=(
            "Órgãos que promovem o evento, cada um com `id`, `uri`, `sigla`, `nome`, `apelido`, `codTipoOrgao`, "
            "`tipoOrgao`, `nomePublicacao` e `nomeResumido`. A API às vezes repete o órgão; a lista sem repetição "
            "está em `raspe.camara_eventos_orgaos()`."
        ),
        examples=[[{
            "id": 537870, "uri": f"{_API}/orgaos/537870", "sigla": "CMULHER", "nome": _CMULHER,
            "apelido": "Defesa dos Direitos da Mulher", "codTipoOrgao": 2, "tipoOrgao": "Comissão Permanente",
            "nomePublicacao": _CMULHER, "nomeResumido": "Mulher",
        }]],
    )
    requerimentos: list[dict[str, Any]] = Field(
        description="Requerimentos que pediram o evento, cada um com `titulo` e `uri` (da proposição).",
        examples=[[{"titulo": "REQ 123/2024 CE", "uri": f"{_API}/proposicoes/2433033"}]],
    )
    url_documento_pauta: str | None = Field(
        description="Endereço da pauta na API, ou nulo.", examples=[f"{_API}/eventos/73020/pauta"]
    )
    uri_deputados: str | None = Field(description="A API manda nulo.", examples=[None])
    uri_convidados: str | None = Field(description="A API manda nulo.", examples=[None])
    fases: list[Any] | None = Field(description="A API manda nulo.", examples=[None])


class OutputCamaraEventosDeputados(_PorEvento):
    """Deputados de um evento da Câmara (``/eventos/{id}/deputados``): a presença registrada."""

    id: int = Field(description="Identificador do deputado, o `id` de `raspe.camara_deputados()`.", examples=[74856])
    uri: str = Field(description="Endereço do deputado na API.", examples=[f"{_API}/deputados/74856"])
    nome: str = Field(description="Nome parlamentar.", examples=["Laura Carneiro"])
    sigla_partido: str | None = Field(description="Sigla do partido, ou nulo.", examples=["PSD"])
    uri_partido: str | None = Field(
        description="Endereço do partido na API, ou nulo.", examples=[f"{_API}/partidos/36834"]
    )
    sigla_uf: str | None = Field(description="Unidade da federação do mandato, ou nulo.", examples=["RJ"])
    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    url_foto: str | None = Field(
        description="Endereço da foto, ou nulo.",
        examples=["https://www.camara.leg.br/internet/deputado/bandep/74856.jpg"],
    )
    email: str | None = Field(description="E-mail do gabinete, ou nulo.", examples=["dep.lauracarneiro@camara.leg.br"])


class OutputCamaraEventosOrgaos(_PorEvento):
    """Órgãos de um evento da Câmara (``/eventos/{id}/orgaos``), sem repetição."""

    id: int = Field(description="Identificador do órgão, o `id` de `raspe.camara_orgaos()`.", examples=[2003])
    uri: str = Field(description="Endereço do órgão na API.", examples=[f"{_API}/orgaos/2003"])
    sigla: str = Field(description="Sigla do órgão.", examples=["CCJC"])
    nome: str = Field(description="Nome do órgão.", examples=[_CCJC])
    apelido: str | None = Field(
        description="Nome curto do órgão, ou nulo.", examples=["Constituição e Justiça e de Cidadania"]
    )
    cod_tipo_orgao: int = Field(description="Código do tipo de órgão.", examples=[2])
    tipo_orgao: str = Field(description="Tipo de órgão.", examples=["Comissão Permanente"])
    nome_publicacao: str | None = Field(description="Nome do órgão na publicação, ou nulo.", examples=[_CCJC])
    nome_resumido: str | None = Field(
        description="Nome resumido do órgão, ou nulo.", examples=["Constituição e Justiça"]
    )


class OutputCamaraEventosPauta(_PorEvento):
    """Pauta de um evento da Câmara (``/eventos/{id}/pauta``), um item por linha."""

    ordem: int = Field(description="Posição do item na pauta.", examples=[1])
    topico: str | None = Field(description="Bloco da pauta.", examples=["Prioridade"])
    regime: str | None = Field(description="Regime de tramitação.", examples=["Urgência (Art. 155, RICD)"])
    cod_regime: int | None = Field(description="Código do regime de tramitação.", examples=[21])
    titulo: str | None = Field(
        description="Proposição em pauta, por extenso.", examples=["PL 1366/2022 (Nº Anterior: PLS 214/2015)"]
    )
    proposicao_id: int | None = Field(
        description="Proposição em pauta (às vezes o parecer, e não o projeto), o `id_proposicao` das tabelas de "
        "proposição; nulo se o item vier sem ela.",
        examples=[2357149],
    )
    proposicao_uri: str | None = Field(
        description="Endereço da proposição na API.", examples=[f"{_API}/proposicoes/2357149"]
    )
    proposicao_sigla_tipo: str | None = Field(description="Sigla do tipo da proposição.", examples=["PRL"])
    proposicao_cod_tipo: int | None = Field(description="Código do tipo da proposição.", examples=[190])
    proposicao_numero: int | None = Field(description="Número da proposição.", examples=[2])
    proposicao_ano: int | None = Field(description="Ano da proposição (0 em parte dos pareceres).", examples=[0])
    proposicao_ementa: str | None = Field(description="Ementa da proposição.", examples=["Parecer do Relator"])
    proposicao_data_apresentacao: str | None = Field(
        description="Data e hora da apresentação, ou nulo.", examples=["2022-05-25T16:20"]
    )
    relator_id: int | None = Field(
        description="Relator, o `id` de `raspe.camara_deputados()`; nulo sem relator.", examples=[178963]
    )
    relator_uri: str | None = Field(description="Endereço do relator na API.", examples=[f"{_API}/deputados/178963"])
    relator_nome: str | None = Field(description="Nome parlamentar do relator.", examples=["Covatti Filho"])
    relator_sigla_partido: str | None = Field(description="Partido do relator.", examples=["PP"])
    relator_uri_partido: str | None = Field(
        description="Endereço do partido na API.", examples=[f"{_API}/partidos/37903"]
    )
    relator_sigla_uf: str | None = Field(description="Unidade da federação do relator.", examples=["RS"])
    relator_id_legislatura: int | None = Field(description="Legislatura do relator.", examples=[57])
    relator_url_foto: str | None = Field(
        description="Foto do relator.", examples=["https://www.camara.leg.br/internet/deputado/bandep/178963.jpg"]
    )
    relator_email: str | None = Field(description="E-mail do relator.", examples=["dep.covattifilho@camara.leg.br"])
    texto_parecer: str | None = Field(
        description="Texto do parecer em pauta, ou nulo.", examples=["Parecer do Relator, Dep. Covatti Filho (PP-RS)"]
    )
    proposicao_relacionada_id: int | None = Field(
        description="Projeto a que a proposição em pauta se refere (o PL do parecer), ou nulo.", examples=[2324721]
    )
    proposicao_relacionada_uri: str | None = Field(
        description="Endereço do projeto na API.", examples=[f"{_API}/proposicoes/2324721"]
    )
    proposicao_relacionada_sigla_tipo: str | None = Field(description="Sigla do tipo do projeto.", examples=["PL"])
    proposicao_relacionada_cod_tipo: int | None = Field(description="Código do tipo do projeto.", examples=[139])
    proposicao_relacionada_numero: int | None = Field(description="Número do projeto.", examples=[1366])
    proposicao_relacionada_ano: int | None = Field(description="Ano do projeto.", examples=[2022])
    proposicao_relacionada_ementa: str | None = Field(description="Ementa do projeto.", examples=["Altera a descrição"])
    proposicao_relacionada_data_apresentacao: str | None = Field(
        description="A API manda nulo.", examples=[None]
    )
    uri_votacao: str | None = Field(
        description="Votação do item na API, ou nulo.", examples=[f"{_API}/votacoes/2175977-108/"]
    )
    situacao_item: str | None = Field(
        description="O que aconteceu com o item.", examples=["Não deliberado em razão do cumprimento do prazo de vista"]
    )
