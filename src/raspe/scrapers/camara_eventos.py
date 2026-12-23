"""Eventos da Câmara dos Deputados (sessões, reuniões, audiências...) pela API oficial de Dados Abertos.

Cinco tabelas:

- ``raspe.camara_eventos()``: os eventos de um período (``/eventos``), de um
  deputado (``/deputados/{id}/eventos``) ou de um órgão (``/orgaos/{id}/eventos``),
  uma linha por evento e órgão;
- ``raspe.camara_eventos_detalhes()``: cada evento, com os órgãos e os requerimentos em lista;
- ``raspe.camara_eventos_deputados()``: a presença de deputados em cada evento;
- ``raspe.camara_eventos_orgaos()``: os órgãos de cada evento, sem repetição;
- ``raspe.camara_eventos_pauta()``: a pauta de cada evento, um item por linha.

O ``id`` da lista é o ``id_evento`` das demais e o de ``raspe.camara_votacoes(id_evento=...)``.

Regras da API, vistas ao vivo em 2026-12-23:

- Sem ``dataInicio``, as três listas devolvem só uma janela em volta de hoje (8
  eventos em ``/eventos``, 1 do deputado, nenhum do órgão), sem avisar. O raspador
  exige ``data_inicio``; sem ``data_fim``, a API traz também os eventos marcados
  para depois de hoje. Não há limite de período (``/eventos`` de 2000 a 2024 dá
  59.952 vínculos).
- O ``X-Total-Count`` e o tamanho da página contam vínculos entre evento e órgão,
  e não eventos. A página de ``/eventos`` agrupa os 100 vínculos por evento e
  traz menos de 100 eventos (junho de 2024: 404 vínculos em 379 eventos), e um
  evento pode sair partido entre duas páginas, cada parte com alguns órgãos.
- O cadastro repete vínculos: o evento 74417 aparece 7 vezes ligado ao Plenário,
  e 8 reuniões da CCJC em 2024 listam a CCJC duas vezes. Em ``/orgaos/{id}/eventos``,
  o total conta linhas, e o evento com mais de um vínculo costuma sair repetido,
  com a lista de órgãos em cada vez (Plenário em 2024: 266 linhas, 253 eventos;
  Comissão da Mulher em junho de 2024: 14 linhas, 9 eventos, 5 deles duas vezes).
- Por isso, a lista sai em pares (evento, órgão) sem repetição: cada órgão do
  evento numa linha, nas buscas por período e por deputado; o órgão pedido, na
  busca por órgão. A conferência do total conta os vínculos na resposta crua.
- Filtros: ``/eventos`` aceita ``codTipoEvento``, ``codSituacao`` e ``codTipoOrgao``;
  ``/orgaos/{id}/eventos``, só o tipo de evento (como ``idTipoEvento``);
  ``/deputados/{id}/eventos``, só as datas. Parâmetro que a rota não conhece é 400.
- Órgão inexistente responde 404; deputado inexistente, lista vazia.
- ``/eventos/{id}`` e seus sub-recursos respondem 400 a ``itens`` e 404 a evento
  inexistente. ``/eventos/{id}`` às vezes repete o órgão em ``orgaos`` (a 72163
  lista a CCJC duas vezes); ``/eventos/{id}/orgaos`` traz a lista sem repetição.
  ``uriDeputados``, ``uriConvidados`` e ``fases`` vieram nulos em todos os eventos
  consultados.
- A lista e os detalhes podem dar horas de início diferentes para o mesmo evento:
  a 73020 começa às 14:28 na lista e às 14:00 nos detalhes; 7 das 8 reuniões da
  CCJC com o órgão repetido começam à tarde na lista (13:59 na 72163) e às 10:00
  nos detalhes, e vêm sem o vídeo, que os detalhes trazem. A API não diz qual
  hora é a marcada e qual a de abertura.

Exemplo:
    >>> import raspe
    >>> audiencias = raspe.camara_eventos().raspar(cod_tipo_evento=120, data_inicio="2024-06-01", data_fim="2024-06-30")
    >>> pauta = raspe.camara_eventos_pauta().raspar(id_evento=72163)
"""

from typing import Any

import pandas as pd

from ..api_scraper import API_CAMARA, FILTROS_DE_DATA, APIScraper, Rota
from ..schemas.camara_eventos import (
    InputCamaraEventos,
    InputCamaraPorEvento,
    OutputCamaraEventos,
    OutputCamaraEventosDeputados,
    OutputCamaraEventosDetalhes,
    OutputCamaraEventosOrgaos,
    OutputCamaraEventosPauta,
)

_POR_ID = {'ordenarPor': 'id', 'ordem': 'ASC'}


def _lista(caminho: str, **filtros: str) -> Rota:
    """Rota de lista de eventos: paginada, ordenada por id e com ``data_inicio`` obrigatória."""
    return Rota(caminho, paginada=True, filtros={**FILTROS_DE_DATA, **filtros}, fixos=_POR_ID, exige_periodo=True)


class ScraperCamaraEventos(APIScraper):
    """Eventos da Câmara num período, de um deputado ou de um órgão, uma linha por evento e órgão."""

    nome = "CAMARA_EVENTOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraEventos
    schema_saida = OutputCamaraEventos
    rotas = {
        None: _lista(
            "/eventos", cod_tipo_evento='codTipoEvento', cod_situacao='codSituacao', cod_tipo_orgao='codTipoOrgao'
        ),
        'id_deputado': _lista("/deputados/{id}/eventos"),
        'id_orgao': _lista("/orgaos/{id}/eventos", cod_tipo_evento='idTipoEvento'),
    }

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self._orgao_pedido: int | None = None

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Guarda o órgão pedido, que :meth:`_itens` usa, e monta a consulta.

        Args:
            **kwargs: Parâmetros de uma consulta.

        Returns:
            dict: Parâmetros comuns a todas as páginas da consulta.
        """
        self._orgao_pedido = kwargs.get('id_orgao')
        return super()._set_query_base(**kwargs)

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Um registro por vínculo entre evento e órgão, com o órgão em ``orgao``.

        É a unidade que o ``X-Total-Count`` conta: cada órgão da lista do evento,
        com as repetições do cadastro, nas buscas por período e por deputado; o
        evento uma vez por linha da resposta, com o órgão pedido, na busca por
        órgão. Os pares repetidos saem em :meth:`_coletar`.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: O evento sem ``orgaos``, mais ``orgao`` (nulo se o evento vier sem órgão; na busca
            por órgão, ao menos o id do órgão pedido).
        """
        registros = []
        for evento in super()._itens(corpo):
            orgaos = evento.get('orgaos') or [None]
            if self._orgao_pedido is not None:
                # Sem o órgão pedido na lista, fica ao menos o id dele: a API ligou o evento a ele.
                pedido = {'id': self._orgao_pedido}
                orgaos = [next((o for o in orgaos if o and o.get('id') == self._orgao_pedido), pedido)]
            base = {chave: valor for chave, valor in evento.items() if chave != 'orgaos'}
            registros.extend({**base, 'orgao': orgao} for orgao in orgaos)
        return registros

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a busca e tira os pares (evento, órgão) repetidos pelo cadastro e pela paginação.

        Args:
            **kwargs: Parâmetros já validados, com um valor só em cada id.

        Returns:
            pd.DataFrame: Uma linha por evento e órgão.
        """
        return super()._coletar(**kwargs).drop_duplicates(subset=['id', 'orgao_id'], ignore_index=True)


class ScraperCamaraEventosDetalhes(APIScraper):
    """Detalhes de eventos da Câmara (``/eventos/{id}``), uma linha por evento."""

    nome = "CAMARA_EVENTOS_DETALHES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorEvento
    schema_saida = OutputCamaraEventosDetalhes
    rotas = {'id_evento': Rota("/eventos/{id}")}


class ScraperCamaraEventosDeputados(APIScraper):
    """Deputados presentes em eventos da Câmara (``/eventos/{id}/deputados``)."""

    nome = "CAMARA_EVENTOS_DEPUTADOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorEvento
    schema_saida = OutputCamaraEventosDeputados
    rotas = {'id_evento': Rota("/eventos/{id}/deputados")}


class ScraperCamaraEventosOrgaos(APIScraper):
    """Órgãos de eventos da Câmara (``/eventos/{id}/orgaos``), sem repetição."""

    nome = "CAMARA_EVENTOS_ORGAOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorEvento
    schema_saida = OutputCamaraEventosOrgaos
    rotas = {'id_evento': Rota("/eventos/{id}/orgaos")}


class ScraperCamaraEventosPauta(APIScraper):
    """Pauta de eventos da Câmara (``/eventos/{id}/pauta``), um item por linha."""

    nome = "CAMARA_EVENTOS_PAUTA"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorEvento
    schema_saida = OutputCamaraEventosPauta
    rotas = {'id_evento': Rota("/eventos/{id}/pauta")}
