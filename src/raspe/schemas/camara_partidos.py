"""Schemas dos partidos e dos blocos partidários da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_partidos()``, ``camara_partidos_detalhes()``,
``camara_partidos_membros()``, ``camara_partidos_lideres()``, ``camara_blocos()`` e
``camara_blocos_partidos()``. O ``id`` de ``camara_partidos()`` é o ``id_partido``
das tabelas por partido; o de ``camara_blocos()``, o ``id_bloco``.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids
from .camara_deputados import OutputCamaraDeputados

_API = "https://dadosabertos.camara.leg.br/api/v2"


def _id_partido() -> Any:
    """Campo obrigatório ``id_partido``, que aceita valor ou lista."""
    return campo_de_ids("Identificador do partido, como o `id` de `raspe.camara_partidos()`.", 36898, obrigatorio=True)


def _id_legislatura(descricao: str) -> Any:
    """Filtro opcional por uma legislatura."""
    return Field(default=None, ge=1, description=descricao, examples=[57])


class InputCamaraPartidos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraPartidos.raspar()``.

    Sem filtro, só os partidos com deputados em exercício hoje (regras em
    :mod:`raspe.scrapers.camara_partidos`).
    """

    sigla: str | None = Field(
        default=None, description="Sigla do partido; várias separadas por vírgula somam os resultados.",
        examples=["PT", "PT,PL"],
    )
    id_legislatura: int | None = _id_legislatura("Legislatura: os partidos que tiveram deputados nela.")


class InputCamaraPorPartido(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de um partido sem filtro (detalhes, líderes)."""

    id_partido: int | list[int] = _id_partido()


class InputCamaraPartidosMembros(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraPartidosMembros.raspar()``.

    Sem filtro, os membros de hoje; as datas e a legislatura não dão o histórico
    (regras em :mod:`raspe.scrapers.camara_partidos`).
    """

    id_partido: int | list[int] = _id_partido()
    id_legislatura: int | None = _id_legislatura("Legislatura.")


class InputCamaraBlocos(InputBase):
    """Parâmetros de ``ScraperCamaraBlocos.raspar()``: sem filtro, os blocos em vigor."""

    id_bloco: int | list[int] | None = campo_de_ids("Bloco, como o `id` de `raspe.camara_blocos()`.", 584)
    id_legislatura: int | None = _id_legislatura("Legislatura: os blocos formados nela. Sem id.")


class InputCamaraPorBloco(InputBase):
    """Parâmetros de ``ScraperCamaraBlocosPartidos.raspar()``."""

    id_bloco: int | list[int] = campo_de_ids(
        "Identificador do bloco, como o `id` de `raspe.camara_blocos()`.", 589, obrigatorio=True
    )


class OutputCamaraPartidos(OutputRaiz):
    """Partidos da Câmara (``/partidos``), um por linha."""

    id: int = Field(description="Identificador do partido.", examples=[36898])
    sigla: str = Field(description="Sigla do partido.", examples=["AVANTE"])
    nome: str = Field(description="Nome do partido.", examples=["Avante"])
    uri: str = Field(description="Endereço do partido na API.", examples=[f"{_API}/partidos/36898"])


class _PorPartido(OutputRaiz):
    """Coluna ``id_partido``; vem antes das demais nas tabelas que a põem à direita na lista de bases."""

    id_partido: int = Field(description="Partido pedido em `id_partido`.", examples=[36898])


class OutputCamaraPartidosDetalhes(OutputCamaraPartidos, _PorPartido):
    """Detalhes de um partido da Câmara (``/partidos/{id}``), com a situação e o líder."""

    status_data: str | None = Field(description="Data da situação, ou nulo.", examples=["2026-04-15T21:26"])
    status_id_legislatura: int = Field(description="Legislatura da situação.", examples=[57])
    status_situacao: str = Field(description="Situação do partido na Câmara.", examples=["Ativo", "Inativo"])
    status_total_posse: int = Field(
        description="Deputados que tomaram posse pelo partido na legislatura.", examples=[7]
    )
    status_total_membros: int = Field(description="Deputados do partido em exercício.", examples=[3])
    status_uri_membros: str | None = Field(
        description="Busca dos deputados do partido na API; vazio no partido inativo.",
        examples=[f"{_API}/deputados?idLegislatura=57&siglaPartido=AVANTE"],
    )
    status_lider_uri: str | None = Field(
        description="Líder do partido na API; vazio sem líder.", examples=[f"{_API}/deputados/91228"]
    )
    status_lider_nome: str | None = Field(description="Nome do líder, ou nulo.", examples=["Waldemar Oliveira"])
    status_lider_sigla_partido: str | None = Field(description="Partido do líder, ou nulo.", examples=["AVANTE"])
    status_lider_uri_partido: str | None = Field(
        description="Partido do líder na API; vazio sem líder.", examples=[f"{_API}/partidos/36898"]
    )
    status_lider_uf: str | None = Field(description="Unidade da federação do líder, ou nulo.", examples=["PE"])
    status_lider_id_legislatura: int | None = Field(description="Legislatura do líder.", examples=[57])
    status_lider_url_foto: str | None = Field(
        description="Foto do líder; vazio sem líder.",
        examples=["https://www.camara.leg.br/internet/deputado/bandep/91228.jpg"],
    )
    numero_eleitoral: int | str | None = Field(
        description="Número eleitoral (a API manda nulo; o tipo não é documentado).", examples=[None]
    )
    url_logo: str | None = Field(
        description="Logotipo, ou nulo.",
        examples=["https://www.camara.leg.br/internet/Deputado/img/partidos/AVANTE.gif"],
    )
    url_web_site: str | None = Field(description="Página do partido, ou nulo.", examples=[None])
    url_facebook: str | None = Field(description="Página no Facebook, ou nulo.", examples=[None])


class OutputCamaraPartidosMembros(OutputCamaraDeputados, _PorPartido):
    """Deputados de um partido da Câmara (``/partidos/{id}/membros``)."""


class OutputCamaraPartidosLideres(_PorPartido):
    """Líderes e vice-líderes de um partido na legislatura atual (``/partidos/{id}/lideres``)."""

    id: int = Field(description="Identificador do deputado, o `id` de `raspe.camara_deputados()`.", examples=[178947])
    uri: str = Field(description="Endereço do deputado na API.", examples=[f"{_API}/deputados/178947"])
    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    nome: str = Field(description="Nome parlamentar.", examples=["Sóstenes Cavalcante"])
    sigla_partido: str | None = Field(description="Sigla do partido do deputado.", examples=["PL"])
    uri_partido: str | None = Field(description="Endereço do partido na API.", examples=[f"{_API}/partidos/37906"])
    sigla_uf: str | None = Field(description="Unidade da federação.", examples=["RJ"])
    email: str | None = Field(
        description="E-mail do gabinete, ou nulo.", examples=["dep.sostenescavalcante@camara.leg.br"]
    )
    url_foto: str | None = Field(
        description="Endereço da foto.",
        examples=["https://www.camara.leg.br/internet/deputado/bandep/178947.jpgmaior.jpg"],
    )
    titulo: str = Field(description="Cargo na liderança.", examples=["Líder", "Vice-Líder"])
    cod_titulo: int = Field(description="Código do cargo.", examples=[1001])
    data_inicio: str = Field(description="Início no cargo, AAAA-MM-DD.", examples=["2025-02-01"])
    data_fim: str | None = Field(description="Fim no cargo, ou nulo se segue nele.", examples=[None])


class OutputCamaraBlocos(OutputRaiz):
    """Blocos partidários e federações da Câmara (``/blocos``, ``/blocos/{id}``)."""

    id_bloco: int | None = Field(description="Bloco pedido em `id_bloco`, ou nulo.", examples=[584])
    id: int = Field(description="Identificador do bloco.", examples=[584])
    uri: str = Field(description="Endereço do bloco na API.", examples=[f"{_API}/blocos/584"])
    nome: str = Field(description="Nome do bloco.", examples=["Federação Brasil da Esperança - Fe Brasil"])
    id_legislatura: int = Field(description="Legislatura do bloco.", examples=[57])
    federacao: bool = Field(description="Se é uma federação de partidos.", examples=[True])


class OutputCamaraBlocosPartidos(OutputRaiz):
    """Partidos de um bloco da Câmara (``/blocos/{id}/partidos``)."""

    id_bloco: int = Field(description="Bloco pedido em `id_bloco`.", examples=[589])
    id: int = Field(
        description="Bloco ou federação pela qual o partido entra no bloco pedido: a API põe aqui esse id, e não o "
        "do partido.",
        examples=[585],
    )
    sigla: str = Field(description="Sigla do partido.", examples=["PSDB"])
    nome: str = Field(description="Nome do partido.", examples=["Partido da Social Democracia Brasileira"])
    uri: str = Field(
        description="Endereço montado pela API com o `id` acima; não é o do partido.", examples=[f"{_API}/partidos/585"]
    )
