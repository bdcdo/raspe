"""Schemas das frentes parlamentares da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_frentes()``, ``camara_frentes_detalhes()`` e
``camara_frentes_membros()``. O ``id`` da lista é o ``id_frente`` das demais e
o de ``raspe.camara_deputados_frentes()``.
"""

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

_API = "https://dadosabertos.camara.leg.br/api/v2"
_FRENTE = "FRENTE PLURISSETORIAL EM DEFESA DAS FORÇAS ARMADAS"


class InputCamaraFrentes(InputBase):
    """Parâmetros de ``ScraperCamaraFrentes.raspar()``: sem filtro, as frentes de todas as legislaturas."""

    id_legislatura: int | None = Field(
        default=None, ge=1, description="Legislatura (57 é a de 2023 a 2027).", examples=[57]
    )


class InputCamaraPorFrente(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de uma frente (detalhes, membros)."""

    id_frente: int | list[int] = campo_de_ids(
        "Identificador da frente, como o `id` de `raspe.camara_frentes()`.", 55703, obrigatorio=True
    )


class OutputCamaraFrentes(OutputRaiz):
    """Frentes parlamentares da Câmara (``/frentes``), uma por linha."""

    id: int = Field(description="Identificador da frente.", examples=[52171])
    uri: str = Field(description="Endereço da frente na API.", examples=[f"{_API}/frentes/52171"])
    titulo: str = Field(description="Nome da frente.", examples=[_FRENTE])
    id_legislatura: int = Field(description="Legislatura da frente.", examples=[52])


class _PorFrente(OutputRaiz):
    """Coluna ``id_frente``; vem antes das demais nas tabelas que a põem à direita na lista de bases."""

    id_frente: int = Field(description="Frente pedida em `id_frente`.", examples=[55703])


class OutputCamaraFrentesDetalhes(OutputCamaraFrentes, _PorFrente):
    """Detalhes de uma frente parlamentar (``/frentes/{id}``), com o coordenador."""

    telefone: str | None = Field(description="Telefone, ou nulo.", examples=["3215-5344"])
    email: str | None = Field(description="E-mail, ou nulo.", examples=["dep.duartejr@camara.leg.br"])
    keywords: str | None = Field(description="Palavras-chave (a API manda nulo).", examples=[None])
    id_situacao: int | str | None = Field(
        description="Código da situação (a API manda nulo; o tipo não é documentado).", examples=[None]
    )
    situacao: str | None = Field(
        description="Andamento do registro da frente, em texto livre, ou nulo.",
        examples=["27/10/2025 - Recebidos REQ 4415/2025, ata, estatuto e adesões."],
    )
    url_website: str | None = Field(description="Página da frente, ou nulo.", examples=[None])
    url_documento: str | None = Field(
        description="Documento de criação, ou nulo.",
        examples=["https://www.camara.leg.br/internet/deputado/Frente_Parlamentar/55703-integra.pdf"],
    )
    coordenador_id: int | None = Field(
        description="Coordenador, o `id` de `raspe.camara_deputados()`, ou nulo.", examples=[220686]
    )
    coordenador_uri: str | None = Field(description="Coordenador na API.", examples=[f"{_API}/deputados/220686"])
    coordenador_nome: str | None = Field(description="Nome do coordenador.", examples=["Duarte Jr."])
    coordenador_sigla_partido: str | None = Field(description="Partido do coordenador.", examples=["AVANTE"])
    coordenador_uri_partido: str | None = Field(description="Partido na API.", examples=[f"{_API}/partidos/36898"])
    coordenador_sigla_uf: str | None = Field(description="Unidade da federação do coordenador.", examples=["MA"])
    coordenador_id_legislatura: int | None = Field(description="Legislatura do coordenador.", examples=[57])
    coordenador_url_foto: str | None = Field(
        description="Foto do coordenador.", examples=["https://www.camara.leg.br/internet/deputado/bandep/220686.jpg"]
    )
    coordenador_email: str | None = Field(description="E-mail do coordenador.", examples=["dep.duartejr@camara.leg.br"])


class OutputCamaraFrentesMembros(_PorFrente):
    """Deputados de uma frente parlamentar (``/frentes/{id}/membros``)."""

    id: int = Field(description="Deputado, o `id` de `raspe.camara_deputados()`.", examples=[220686])
    uri: str = Field(description="Endereço do deputado na API.", examples=[f"{_API}/deputados/220686"])
    nome: str = Field(description="Nome parlamentar.", examples=["Duarte Jr."])
    sigla_partido: str | None = Field(description="Sigla do partido.", examples=["AVANTE"])
    uri_partido: str | None = Field(description="Partido na API.", examples=[f"{_API}/partidos/36898"])
    sigla_uf: str | None = Field(description="Unidade da federação.", examples=["MA"])
    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    url_foto: str | None = Field(
        description="Endereço da foto.", examples=["https://www.camara.leg.br/internet/deputado/bandep/220686.jpg"]
    )
    email: str | None = Field(description="E-mail do gabinete, ou nulo.", examples=["dep.duartejr@camara.leg.br"])
    titulo: str = Field(description="Papel na frente.", examples=["Coordenador", "Membro"])
    cod_titulo: int = Field(description="Código do papel.", examples=[14])
    data_inicio: str | None = Field(description="Início (a API manda nulo).", examples=[None])
    data_fim: str | None = Field(description="Fim (a API manda nulo).", examples=[None])
