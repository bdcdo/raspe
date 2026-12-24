"""Contagens do que tramita hoje no Senado e no Congresso (API de Dados Abertos).

Quatro tabelas, retratos do dia da consulta, sem período:

- ``raspe.senado_autores()``: os parlamentares autores de processos em tramitação,
  com quantos processos de cada um tramitam.
- ``raspe.senado_processos_em_tramitacao()``: quantos processos estão em cada
  colegiado, por tipo e ano, com filtros de tipo, ano e comissão.
- ``raspe.senado_distribuicao_autoria()``: quantos processos de cada senador estão em
  cada comissão, por comissão ou por senador.
- ``raspe.senado_distribuicao_relatoria()``: quantos processos de uma comissão cada
  senador relata, pela unidade em que estão hoje.

Regras da API, vistas em 2026-12-24:

- Os autores repetem o parlamentar que é autor por mais de um mandato (Alan Rick, como
  deputado e como senador): uma linha por forma de tratamento, às vezes vazia.
- Em tramitação, os processos fora de colegiado vêm num grupo sem código nem sigla, e
  há dois ``PLEN``, o do Senado (1998) e o do Congresso (1999). O ``id`` repete o
  ``Codigo`` e fica fora. Filtro sem processo (sigla ou comissão inexistente) devolve
  a lista vazia, sem erro.
- A distribuição de autoria sem comissão nem senador vem vazia: a tabela exige um dos
  dois, a comissão no caminho e o senador na query. Comissão inexistente devolve a
  lista vazia.
- Na relatoria, o mesmo senador vem uma vez por unidade em que estão os processos que
  relata, e a unidade às vezes falta. ``QTD`` repete ``Quantidade`` e ``versao`` é a
  hora da consulta: ficam fora. A comissão sem relatoria (ou inexistente) devolve a
  lista vazia.
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_tramitacao import (
    InputSenadoAutores,
    InputSenadoDistribuicaoAutoria,
    InputSenadoDistribuicaoRelatoria,
    InputSenadoProcessosEmTramitacao,
    OutputSenadoAutores,
    OutputSenadoDistribuicaoAutoria,
    OutputSenadoDistribuicaoRelatoria,
    OutputSenadoProcessosEmTramitacao,
)


class ScraperSenadoAutores(SenadoAPIScraper):
    """Autores de processos em tramitação, com a quantidade de processos de cada um."""

    nome = "SENADO_AUTORES"
    schema_entrada = InputSenadoAutores
    schema_saida = OutputSenadoAutores
    registros = ("*", "Autores", "Autor")
    rotas = {None: Rota("/autor/lista/atual")}


class ScraperSenadoProcessosEmTramitacao(SenadoAPIScraper):
    """Processos em tramitação por colegiado, tipo e ano."""

    nome = "SENADO_PROCESSOS_EM_TRAMITACAO"
    schema_entrada = InputSenadoProcessosEmTramitacao
    schema_saida = OutputSenadoProcessosEmTramitacao
    registros = ("*", "Comissoes", "Comissao")
    explodir = ("TiposProposicao", "TipoProposicao")
    rotas = {
        None: Rota(
            "/materia/lista/tramitacao", filtros={"sigla_tipo": "sigla", "ano": "ano", "sigla_comissao": "comissao"}
        )
    }


class ScraperSenadoDistribuicaoAutoria(SenadoAPIScraper):
    """Processos de cada senador em tramitação em cada comissão."""

    nome = "SENADO_DISTRIBUICAO_AUTORIA"
    schema_entrada = InputSenadoDistribuicaoAutoria
    schema_saida = OutputSenadoDistribuicaoAutoria
    registros = ("*", "Comissoes", "Comissao")
    explodir = ("Parlamentares", "Parlamentar")
    rotas = {
        'sigla_comissao': Rota("/materia/distribuicao/autoria/{id}"),
        'id_senador': Rota("/materia/distribuicao/autoria", filtros={"id_senador": "codParlamentar"}),
    }


class ScraperSenadoDistribuicaoRelatoria(SenadoAPIScraper):
    """Relatorias dos processos de uma comissão, por senador e unidade atual."""

    nome = "SENADO_DISTRIBUICAO_RELATORIA"
    schema_entrada = InputSenadoDistribuicaoRelatoria
    schema_saida = OutputSenadoDistribuicaoRelatoria
    registros = ("*", "Totais", "Parlamentares")
    rotas = {'sigla_comissao': Rota("/materia/distribuicao/relatoria/{id}")}
