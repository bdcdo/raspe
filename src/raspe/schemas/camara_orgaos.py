"""Schemas dos órgãos da Câmara (comissões, Mesa, Plenário...) na API de Dados Abertos.

Servem a ``raspe.camara_orgaos()`` (a lista), ``camara_orgaos_detalhes()`` e
``camara_orgaos_membros()``. O ``id`` da lista é o ``id_orgao`` das demais e o
de ``raspe.camara_votacoes(id_orgao=...)``; o ``id`` dos membros é o do deputado.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids

_API = "https://dadosabertos.camara.leg.br/api/v2"
_CCJC = "Comissão de Constituição e Justiça e de Cidadania"
_URI_CCJC = f"{_API}/orgaos/2003"
_APELIDO_CCJC = "Constituição e Justiça e de Cidadania"
_RESUMIDO_CCJC = "Constituição e Justiça"


def _id_orgao() -> Any:
    """Campo obrigatório ``id_orgao``, que aceita valor ou lista."""
    return campo_de_ids("Identificador do órgão, como o `id` de `raspe.camara_orgaos()`.", 2003, obrigatorio=True)


def _coluna_id_orgao() -> Any:
    """Coluna ``id_orgao`` das tabelas por órgão."""
    return Field(description="Órgão pedido em `id_orgao`.", examples=[2003])


class InputCamaraOrgaos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraOrgaos.raspar()``.

    As datas filtram pela data de criação do órgão; sem elas, vêm os órgãos sem
    data de fim (regras em :mod:`raspe.scrapers.camara_orgaos`).
    """

    sigla: str | None = Field(
        default=None,
        description="Sigla do órgão; várias separadas por vírgula somam os resultados. Não combina com as datas.",
        examples=["CCJC", "CCJC,CFT"],
    )
    cod_tipo_orgao: int | None = Field(
        default=None,
        ge=1,
        description=(
            "Código do tipo de órgão (2 é comissão permanente, 4 é CPI), da lista em "
            "https://dadosabertos.camara.leg.br/api/v2/referencias/orgaos/codTipoOrgao."
        ),
        examples=[2],
    )


class InputCamaraPorOrgao(InputBase):
    """Parâmetros de ``ScraperCamaraOrgaosDetalhes.raspar()``."""

    id_orgao: int | list[int] = _id_orgao()


class InputCamaraOrgaosMembros(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraOrgaosMembros.raspar()``.

    Pede ``data_inicio``: sem ela, a API devolve só os membros de hoje. Sem
    ``data_fim``, vai até hoje. Vêm as participações que tocam o período.
    """

    id_orgao: int | list[int] = _id_orgao()


class OutputCamaraOrgaos(OutputRaiz):
    """Órgãos da Câmara (``/orgaos``), um por linha."""

    id: int = Field(description="Identificador do órgão.", examples=[2003])
    uri: str = Field(description="Endereço do órgão na API.", examples=[_URI_CCJC])
    sigla: str = Field(description="Sigla do órgão.", examples=["CCJC"])
    nome: str = Field(description="Nome do órgão.", examples=[_CCJC])
    apelido: str | None = Field(
        description="Nome curto do órgão, ou nulo.", examples=[_APELIDO_CCJC]
    )
    cod_tipo_orgao: int = Field(description="Código do tipo de órgão.", examples=[2])
    tipo_orgao: str = Field(description="Tipo de órgão.", examples=["Comissão Permanente"])
    nome_publicacao: str | None = Field(description="Nome do órgão na publicação, ou nulo.", examples=[_CCJC])
    nome_resumido: str | None = Field(
        description="Nome resumido do órgão, ou nulo.", examples=[_RESUMIDO_CCJC]
    )


class OutputCamaraOrgaosDetalhes(OutputRaiz):
    """Detalhes de um órgão da Câmara (``/orgaos/{id}``), com as datas e o local."""

    id_orgao: int = _coluna_id_orgao()
    id: int = Field(description="Identificador do órgão.", examples=[2003])
    uri: str = Field(description="Endereço do órgão na API.", examples=[_URI_CCJC])
    sigla: str = Field(description="Sigla do órgão.", examples=["CCJC"])
    nome: str = Field(description="Nome do órgão.", examples=[_CCJC])
    apelido: str | None = Field(
        description="Nome curto do órgão, ou nulo.", examples=[_APELIDO_CCJC]
    )
    cod_tipo_orgao: int = Field(description="Código do tipo de órgão.", examples=[2])
    tipo_orgao: str = Field(description="Tipo de órgão.", examples=["Comissão Permanente"])
    nome_publicacao: str | None = Field(description="Nome do órgão na publicação, ou nulo.", examples=[_CCJC])
    nome_resumido: str | None = Field(
        description="Nome resumido do órgão, ou nulo.", examples=[_RESUMIDO_CCJC]
    )
    data_inicio: str | None = Field(
        description="Data de criação do órgão, em ISO 8601 sem fuso, ou nulo.", examples=["2011-03-02T00:00"]
    )
    data_instalacao: str | None = Field(
        description="Data de instalação (a mais recente, nas comissões permanentes), ou nulo.",
        examples=["2026-02-10T00:00"],
    )
    data_fim: str | None = Field(description="Data de encerramento, ou nulo se o órgão segue ativo.", examples=[None])
    data_fim_original: str | None = Field(description="Data de encerramento prevista, ou nulo.", examples=[None])
    casa: str | None = Field(description="Casa do órgão (em geral vazio), ou nulo.", examples=[""])
    sala: str | None = Field(description="Sala de reunião, ou nulo.", examples=["Anexo II, Plenário 01"])
    url_website: str | None = Field(
        description="Página do órgão, ou nulo.", examples=["https://www.camara.leg.br/CCJC"]
    )


class OutputCamaraOrgaosMembros(OutputRaiz):
    """Membros de um órgão da Câmara (``/orgaos/{id}/membros``), um por cargo e período."""

    id_orgao: int = _coluna_id_orgao()
    id: int = Field(description="Identificador do deputado, o `id` de `raspe.camara_deputados()`.", examples=[73604])
    uri: str = Field(description="Endereço do deputado na API.", examples=[f"{_API}/deputados/73604"])
    nome: str = Field(description="Nome parlamentar.", examples=["Rui Falcão"])
    sigla_partido: str | None = Field(description="Sigla do partido, ou nulo.", examples=["PT"])
    uri_partido: str | None = Field(
        description="Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas "
        "diferentes do mesmo deputado.",
        examples=[f"{_API}/partidos/134"],
    )
    sigla_uf: str | None = Field(description="Unidade da federação do mandato, ou nulo.", examples=["SP"])
    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    url_foto: str | None = Field(
        description="Endereço da foto, ou nulo.",
        examples=["https://www.camara.leg.br/internet/deputado/bandep/73604.jpg"],
    )
    email: str | None = Field(
        description="E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual).",
        examples=["dep.ruifalcao@camara.leg.br"],
    )
    titulo: str = Field(description="Cargo no órgão.", examples=["Presidente", "Titular"])
    cod_titulo: int = Field(description="Código do cargo.", examples=[1])
    data_inicio: str = Field(description="Início no cargo, AAAA-MM-DD.", examples=["2023-03-15"])
    data_fim: str | None = Field(
        description="Fim no cargo, AAAA-MM-DD, ou nulo se segue nele.", examples=["2024-03-06"]
    )
