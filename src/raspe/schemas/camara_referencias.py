"""Schemas das tabelas de referência da Câmara (códigos e siglas) na API de Dados Abertos.

Servem a ``raspe.camara_referencias()``: os valores válidos dos filtros das
demais tabelas, como os tipos de evento (``cod_tipo_evento``) e de órgão
(``cod_tipo_orgao``).
"""

from typing import Literal

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

#: Tabelas de ``/referencias/<area>/<tabela>``.
TabelaDeReferencia = Literal[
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
        "Tabela, como `area/parametro` da API (`eventos/codTipoEvento`); uma lista faz uma consulta por tabela.",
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
