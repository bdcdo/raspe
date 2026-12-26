"""Schemas das tabelas de referência da Câmara (códigos e siglas) na API de Dados Abertos.

Servem a ``raspe.camara_referencias()``: os valores válidos dos filtros das
demais tabelas, como os tipos de evento (``cod_tipo_evento``) e de órgão
(``cod_tipo_orgao``), uma tabela por vez, uma área inteira ou um endereço curto.
"""

from typing import Literal

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

#: Tabelas de ``/referencias/<area>/<tabela>``, áreas de ``/referencias/<area>`` (todas as tabelas da área) e
#: endereços curtos de ``/referencias/<apelido>`` (as linhas de uma tabela).
TabelaDeReferencia = Literal[
    "deputados",
    "eventos",
    "orgaos",
    "proposicoes",
    "situacoesDeputado",
    "situacoesEvento",
    "situacoesOrgao",
    "situacoesProposicao",
    "tiposAutor",
    "tiposEvento",
    "tiposOrgao",
    "tiposProposicao",
    "tiposTramitacao",
    "uf",
    "deputados/codSituacao",
    "deputados/codTipoProfissao",
    "deputados/siglaUF",
    "deputados/tipoDespesa",
    "eventos/codSituacaoEvento",
    "eventos/codTipoEvento",
    "orgaos/codSituacao",
    "orgaos/codTipoOrgao",
    "proposicoes/codSituacao",
    "proposicoes/codTema",
    "proposicoes/codTipoAutor",
    "proposicoes/codTipoTramitacao",
    "proposicoes/siglaTipo",
]


class InputCamaraReferencias(InputBase):
    """Parâmetros de ``ScraperCamaraReferencias.raspar()``."""

    tabela: TabelaDeReferencia | list[TabelaDeReferencia] = campo_de_ids(
        "Tabela, como `area/parametro` da API (`eventos/codTipoEvento`); a área sozinha (`eventos`), as listas "
        "que a API põe nela numa consulta (a de `deputados` sem `tipoDespesa`); ou um endereço curto da API "
        "(`tiposEvento`, `uf`). Uma lista faz uma consulta por valor.",
        "eventos/codTipoEvento",
        obrigatorio=True,
    )


class OutputCamaraReferencias(OutputRaiz):
    """Códigos de uma tabela de referência da Câmara (``/referencias/<area>/<tabela>``), um por linha."""

    tabela: str = Field(description="Tabela pedida em `tabela`.", examples=["eventos/codTipoEvento"])
    cod: str = Field(description="Código, ou vazio onde a tabela usa a sigla.", examples=["110"])
    sigla: str = Field(description="Sigla, ou vazio.", examples=["A"])
    nome: str = Field(description="Nome.", examples=["Sessão Deliberativa"])
    descricao: str = Field(description="Descrição, quase sempre vazia.", examples=[""])
    lista: str | None = Field(
        default=None,
        description="Na consulta de uma área (`tabela=\"deputados\"`), a lista da área de onde veio a linha, com o "
        "nome que a API lhe dá (`siglaUF`, `siglaSituacao`); nula nas demais.",
        examples=["siglaUF"],
    )
