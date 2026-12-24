"""Schemas das contagens do que tramita hoje no Senado e no Congresso (API de Dados Abertos).

Servem a ``raspe.senado_autores()`` (os autores, com quantos processos de cada um
tramitam), a ``raspe.senado_processos_em_tramitacao()`` (quantos processos estão em
cada colegiado, por tipo e ano), a ``raspe.senado_distribuicao_autoria()`` (quantos
processos de cada senador estão em cada comissão) e a
``raspe.senado_distribuicao_relatoria()`` (quantos processos de uma comissão cada
senador relata). São um retrato do dia da consulta, sem período.

As quatro são XML convertido e mandam os números como texto (``"30"``), que o
raspador converte nas colunas declaradas ``int``. Os demais valores vêm como a API os
escreve.
"""

from typing import Annotated

from pydantic import Field, StringConstraints

from .base import AnoMixin, InputBase, OutputRaiz, TextoAparado, campo_de_ids

_SIGLA_COMISSAO = "Sigla da comissão (CCJ, CAE, CAS...); não diferencia maiúsculas."
#: Sigla de comissão em maiúsculas: a API não as diferencia, e a coluna da sigla pedida fica igual à da API.
_Sigla = Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True)]
_URL_PAGINA = "Página do parlamentar no portal do Senado."
_URL_FOTO = "Foto oficial do parlamentar."

# ---------------------------------------------------------------- entradas


class InputSenadoAutores(InputBase):
    """Parâmetros de ``ScraperSenadoAutores.raspar()``: nenhum, a lista é a de hoje."""


class InputSenadoProcessosEmTramitacao(AnoMixin):
    """Parâmetros de ``ScraperSenadoProcessosEmTramitacao.raspar()``: filtros opcionais."""

    sigla_tipo: TextoAparado | None = Field(
        default=None, description="Sigla do tipo de processo (PL, PEC, REQ...).", examples=["PEC"]
    )
    ano: int | None = Field(default=None, description="Ano do processo.", examples=[2023])
    sigla_comissao: TextoAparado | None = Field(
        default=None, description=f"{_SIGLA_COMISSAO} `PLEN` é o Plenário.", examples=["CCJ"]
    )


class InputSenadoDistribuicaoAutoria(InputBase):
    """Parâmetros de ``ScraperSenadoDistribuicaoAutoria.raspar()``: um id por vez, obrigatório.

    Para um senador numa comissão, peça a comissão e filtre o resultado por ``codigo``.
    """

    sigla_comissao: _Sigla | list[_Sigla] | None = campo_de_ids(_SIGLA_COMISSAO, "CCJ")
    id_senador: int | list[int] | None = campo_de_ids("Código do senador autor.", 5012)


class InputSenadoDistribuicaoRelatoria(InputBase):
    """Parâmetros de ``ScraperSenadoDistribuicaoRelatoria.raspar()``."""

    sigla_comissao: _Sigla | list[_Sigla] = campo_de_ids(_SIGLA_COMISSAO, "CCJ", obrigatorio=True)


# ---------------------------------------------------------------- saídas


class OutputSenadoAutores(OutputRaiz):
    """Autores de processos em tramitação (``/autor/lista/atual``), um por linha."""

    codigo_parlamentar: int = Field(description="Código do parlamentar no Senado.", examples=[4981])
    forma_tratamento: str | None = Field(
        default=None,
        description="Senador, Senadora, Deputado ou Deputada, com um espaço no fim, como a API manda.",
        examples=["Senador "],
    )
    nome_parlamentar: str = Field(description="Nome parlamentar.", examples=["Acir Gurgacz"])
    uf_parlamentar: str | None = Field(default=None, description="UF do senador.", examples=["RO"])
    url_pagina_parlamentar: str | None = Field(
        default=None,
        description=_URL_PAGINA,
        examples=["http://www25.senado.leg.br/web/senadores/senador/-/perfil/4981"],
    )
    url_foto_parlamentar: str | None = Field(
        default=None,
        description=_URL_FOTO,
        examples=["http://www.senado.leg.br/senadores/img/fotos-oficiais/senador4981.jpg"],
    )
    quantidade_materias: int = Field(description="Processos em tramitação de autoria do parlamentar.", examples=[30])


class OutputSenadoProcessosEmTramitacao(OutputRaiz):
    """Processos em tramitação (``/materia/lista/tramitacao``), uma linha por colegiado, tipo e ano."""

    codigo: int | None = Field(
        default=None, description="Código do colegiado; nulo nos processos fora de colegiado.", examples=[34]
    )
    sigla: str | None = Field(
        default=None,
        description="Sigla do colegiado (`PLEN` no Plenário do Senado e no do Congresso).",
        examples=["CCJ"],
    )
    comissao: str | None = Field(
        default=None, description="Nome do colegiado.", examples=["Comissão de Constituição, Justiça e Cidadania"]
    )
    sigla_tipo_proposicao: str = Field(description="Sigla do tipo de processo.", examples=["PEC"])
    descricao_tipo_proposicao: str = Field(
        description="Tipo de processo.", examples=["Proposta de Emenda à Constituição"]
    )
    ano: int = Field(description="Ano dos processos.", examples=[2023])
    quantidade: int = Field(description="Processos do tipo e do ano no colegiado.", examples=[23])


class OutputSenadoDistribuicaoAutoria(OutputRaiz):
    """Processos de cada senador em cada comissão (``/materia/distribuicao/autoria``), um par por linha."""

    sigla_comissao: str | None = Field(
        description="Comissão pedida em `sigla_comissao`, em maiúsculas, ou nulo.", examples=["CCJ"]
    )
    id_senador: int | None = Field(description="Senador pedido em `id_senador`, ou nulo.", examples=[5012])
    sigla: str = Field(description="Sigla da comissão.", examples=["CCJ"])
    comissao: str = Field(description="Nome da comissão.", examples=["Comissão de Constituição, Justiça e Cidadania"])
    codigo: int = Field(description="Código do senador.", examples=[5012])
    nome: str = Field(description="Nome parlamentar do senador.", examples=["Randolfe Rodrigues"])
    sigla_partido: str | None = Field(default=None, description="Partido do senador.", examples=["PT"])
    uf: str | None = Field(default=None, description="UF do senador.", examples=["AP"])
    url: str | None = Field(
        default=None,
        description=_URL_PAGINA,
        examples=["http://www25.senado.leg.br/web/senadores/senador/-/perfil/5012"],
    )
    foto: str | None = Field(
        default=None,
        description=_URL_FOTO,
        examples=["http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5012.jpg"],
    )
    quantidade: int = Field(description="Processos de autoria do senador em tramitação na comissão.", examples=[4])


class OutputSenadoDistribuicaoRelatoria(OutputRaiz):
    """Relatorias de uma comissão (``/materia/distribuicao/relatoria``), uma linha por senador e unidade atual."""

    sigla_comissao: str = Field(description="Comissão pedida em `sigla_comissao`, em maiúsculas.", examples=["CCDD"])
    comissao: str = Field(description="Nome da comissão.", examples=["Comissão de Comunicação e Direito Digital"])
    codigo_parlamentar: int = Field(description="Código do senador relator.", examples=[5953])
    parlamentar: str = Field(description="Senador relator, com o tratamento.", examples=["Senador Fabiano Contarato"])
    partido: str | None = Field(default=None, description="Partido do senador.", examples=["PT"])
    uf: list[str] | None = Field(
        default=None, description="UF do senador, que a API repete numa lista de duas.", examples=[["ES", "ES"]]
    )
    quantidade: int = Field(
        description="Processos da comissão relatados pelo senador que estão hoje na unidade da linha.",
        examples=[2],
    )
    sigla_unidade_tramitacao_atual: str | None = Field(
        default=None, description="Unidade em que os processos estão hoje; às vezes vazia.", examples=["PLEN"]
    )
    unidade_tramitacao_atual: str | None = Field(
        default=None, description="Nome da unidade.", examples=["Plenário do Senado Federal"]
    )
    url: str | None = Field(
        default=None,
        description=_URL_PAGINA,
        examples=["http://www25.senado.leg.br/web/senadores/senador/-/perfil/5953"],
    )
    foto: str | None = Field(
        default=None,
        description=_URL_FOTO,
        examples=["http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5953.jpg"],
    )
