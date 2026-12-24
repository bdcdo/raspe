"""Schemas dos grupos interparlamentares da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_grupos()``, ``camara_grupos_detalhes()``,
``camara_grupos_historico()`` e ``camara_grupos_membros()``. O ``id`` da lista é
o ``id_grupo`` das demais.
"""

from typing import Any

from pydantic import Field

from raspe.utils import API_CAMARA

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids


def _id_grupo() -> Any:
    """Campo obrigatório ``id_grupo``, que aceita valor ou lista."""
    return campo_de_ids("Identificador do grupo, como o `id` de `raspe.camara_grupos()`.", 4, obrigatorio=True)


class InputCamaraGrupos(InputBase):
    """Parâmetros de ``ScraperCamaraGrupos.raspar()``: não há filtro, vêm todos os grupos."""


class InputCamaraPorGrupo(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de um grupo sem filtro (detalhes, histórico)."""

    id_grupo: int | list[int] = _id_grupo()


class InputCamaraGruposMembros(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraGruposMembros.raspar()``.

    Pede ``data_inicio``: sem ela, a API devolve só os membros de hoje.
    """

    id_grupo: int | list[int] = _id_grupo()


class _PorGrupo(OutputRaiz):
    """Coluna ``id_grupo``; vem antes das demais nas tabelas que a põem à direita na lista de bases."""

    id_grupo: int = Field(description="Grupo pedido em `id_grupo`.", examples=[4])


class OutputCamaraGrupos(OutputRaiz):
    """Grupos interparlamentares da Câmara (``/grupos``), um por linha, com a última mudança de estado."""

    id: int = Field(description="Identificador do grupo.", examples=[4])
    uri: str = Field(description="Endereço do grupo na API.", examples=[f"{API_CAMARA}/grupos/4"])
    nome: str = Field(description="Países do grupo.", examples=["Brasil/Alemanha"])
    ano_criacao: int | None = Field(description="Ano de criação, ou nulo.", examples=[2013])
    resolucao_titulo: str | None = Field(description="Resolução que criou o grupo, ou nulo.", examples=["34/2013"])
    resolucao_uri: str | None = Field(description="Resolução na API (a API manda nulo).", examples=[None])
    subvencionado: int = Field(description="1 se o grupo recebe subvenção, 0 se não.", examples=[0])
    grupo_misto: int = Field(description="1 se é grupo misto (Câmara e Senado), 0 se não.", examples=[1])
    ativo: int = Field(description="1 se o grupo está ativo, 0 se não.", examples=[1])
    observacoes: str | None = Field(
        description="Observações, ou vazio.",
        examples=["Grupo criado por Publicação no Diário do Congresso Nacional. Não há Resolução."],
    )
    ultimo_status_id_legislatura: int | None = Field(description="Legislatura da última mudança.", examples=[57])
    ultimo_status_data_status: str | None = Field(
        description="Data da última mudança, em ISO 8601 sem fuso.", examples=["2023-02-02T00:00:00"]
    )
    ultimo_status_presidente_nome: str | None = Field(
        description="Presidente do grupo depois da última mudança.", examples=["JULIO CESAR RIBEIRO"]
    )
    ultimo_status_presidente_uri: str | None = Field(
        description="Presidente na API, ou nulo.", examples=[f"{API_CAMARA}/deputados/204372"]
    )
    ultimo_status_oficio_titulo: str | None = Field(description="Ofício da mudança, ou nulo.", examples=["2/2023"])
    ultimo_status_oficio_uri: str | None = Field(description="Ofício na API (em geral nulo).", examples=[None])


class OutputCamaraGruposDetalhes(OutputCamaraGrupos, _PorGrupo):
    """Detalhes de um grupo interparlamentar (``/grupos/{id}``), com o ofício da última mudança."""

    projeto_titulo: str | None = Field(description="Projeto de resolução do grupo, ou nulo.", examples=[None])
    projeto_uri: str | None = Field(description="Projeto na API, ou nulo.", examples=[None])
    ultimo_status_documento: str | None = Field(description="Documento da última mudança.", examples=["236/2023"])
    ultimo_status_oficio_autor_tipo: str | None = Field(
        description="Tipo de autor do ofício.", examples=["Deputado(a)"]
    )
    ultimo_status_oficio_autor_nome: str | None = Field(
        description="Autor do ofício.", examples=["Julio Cesar Ribeiro"]
    )
    ultimo_status_oficio_autor_uri: str | None = Field(
        description="Autor do ofício na API, ou nulo.", examples=[f"{API_CAMARA}/deputados/204372"]
    )
    ultimo_status_oficio_data_apresentacao: str | None = Field(
        description="Apresentação do ofício.", examples=["2023-02-02T00:00:00"]
    )
    ultimo_status_oficio_data_publicacao: str | None = Field(
        description="Publicação do ofício.", examples=["2023-02-02T00:00:00"]
    )


class OutputCamaraGruposHistorico(_PorGrupo):
    """Mudanças de estado de um grupo interparlamentar (``/grupos/{id}/historico``), uma por linha."""

    id_legislatura: int = Field(description="Legislatura da mudança.", examples=[50])
    data_status: str = Field(description="Data da mudança, em ISO 8601 sem fuso.", examples=["1995-03-08T00:00:00"])
    documento_sgm: str | None = Field(
        description="Documento da Secretaria-Geral da Mesa, ou nulo.", examples=["236/2023"]
    )
    oficio_titulo: str | None = Field(description="Ofício, ou nulo.", examples=["52/2003"])
    oficio_autor_tipo: str | None = Field(description="Tipo de autor do ofício.", examples=["Deputado(a)"])
    oficio_autor: str | None = Field(description="Autor do ofício.", examples=["WERNER WANDERER"])
    oficio_autor_uri: str | None = Field(
        description="Autor na API, ou nulo.", examples=[f"{API_CAMARA}/deputados/73792"]
    )
    oficio_data_apresentacao: str | None = Field(
        description="Apresentação do ofício.", examples=["1995-03-08T00:00:00"]
    )
    oficio_data_publicacao: str | None = Field(description="Publicação do ofício.", examples=["1995-03-11T00:00:00"])
    presidente: str | None = Field(description="Presidente do grupo depois da mudança.", examples=["WERNER WANDERER"])
    presidente_uri: str | None = Field(
        description="Presidente na API, ou nulo (senador, por exemplo).", examples=[f"{API_CAMARA}/deputados/73792"]
    )
    observacao: str | None = Field(description="Observação, ou vazio.", examples=[""])


class OutputCamaraGruposMembros(_PorGrupo):
    """Membros de um grupo interparlamentar (``/grupos/{id}/membros``), um por cargo e período."""

    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    ordem_entrada: int | None = Field(description="Ordem de entrada no grupo, ou nulo.", examples=[4])
    data_inicio: str = Field(description="Início, em ISO 8601 sem fuso.", examples=["2023-02-02T00:00:00"])
    data_fim: str | None = Field(description="Fim, ou nulo se segue no grupo.", examples=[None])
    nome: str = Field(description="Nome do parlamentar.", examples=["JULIO CESAR RIBEIRO"])
    tipo: str = Field(description="Tipo de parlamentar.", examples=["Deputado(a)"])
    uri: str | None = Field(description="Parlamentar na API, ou nulo.", examples=[f"{API_CAMARA}/deputados/204372"])
    cargo: str | None = Field(description="Cargo no grupo, ou nulo.", examples=["Presidente"])
