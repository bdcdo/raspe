"""Base declarativa das tabelas dos serviços do Banco Central na plataforma Olinda.

O Olinda publica cada serviço (taxas de juros, expectativas de mercado, PTAX, Pix...) como
uma API OData própria, com a especificação em ``$metadata``. A tabela herda de
:class:`OlindaAPIScraper`, diz o serviço e a versão e declara as rotas como as demais tabelas
das APIs (:mod:`raspe.api_scraper`). O que muda é o que vai em ``Rota.filtros``: a condição
OData, com ``{}`` no lugar do valor, ou ``{dia}`` na coluna que a especificação declara ``Edm.Date``,
que a API só compara com a data sem aspas. A função com parâmetro leva o valor no caminho
(``/Processos(dataBase='{id}')``)::

    class ScraperBcbJurosDiarios(OlindaAPIScraper):
        nome = "BCB_JUROS_DIARIOS"
        servico = "taxaJuros"
        versao = "v2"
        schema_entrada = InputBcbJurosDiarios
        schema_saida = OutputBcbJurosDiarios
        rotas = {None: Rota(
            "/ConsultaUnificada", paginada=True,
            filtros={"data_inicio": "InicioPeriodo ge {}", "cnpj8": "cnpj8 eq {}"},
            fixos={"$orderby": "InicioPeriodo,Posicao"},
        )}

A base junta as condições num ``$filter`` só. A lista de valores também vai numa consulta só,
com ``or`` (ou em poucas, se o endereço passar do limite do servidor), ao contrário das tabelas da
Câmara e do Senado, cuja API pede um valor por consulta.
"""

import json
import re
import warnings
from collections.abc import Collection, Mapping
from typing import Any, ClassVar, Literal
from urllib.parse import quote, urlencode

import pandas as pd
import requests

from .api_scraper import APIScraper, Rota, _tem_valor
from .corpo_json import exigir_json
from .exceptions import APIError
from .utils import API_OLINDA, nivel_de_pilha_fora_do_pacote

#: Tamanho máximo do endereço. O servidor aceitou 8.105 caracteres e recusou 10.905 com HTTP 414 (2026-12-27).
TAMANHO_DO_ENDERECO = 8_000


def literal_odata(valor: Any) -> str:
    """Escreve um valor como literal OData: o texto entre aspas simples, o número como está.

    Args:
        valor: Texto ou número.

    Returns:
        str: O literal, com a aspa simples do texto dobrada.

    Examples:
        >>> literal_odata("CAIXA D'ÁGUA")
        "'CAIXA D''ÁGUA'"
        >>> literal_odata(2024)
        '2024'
    """
    if not isinstance(valor, str):
        return str(valor)
    texto: str = valor
    return "'" + texto.replace("'", "''") + "'"


class OlindaAPIScraper(APIScraper):
    """Base das tabelas do Olinda: monta o ``$filter``, pagina por ``$skip`` e lê a lista ``value``.

    O Olinda não informa o total de registros (ignora o ``$count``). A coleta segue até a página
    que vem com menos de :attr:`ITENS_POR_PAGINA` registros. A rota paginada precisa de uma
    ordenação sem empates em ``fixos`` (``$orderby``), para as páginas não repetirem nem
    pularem linhas, e a tabela, de ``coluna_id``: cada página começa no último registro da
    anterior, para acusar a base que mudou no meio da coleta, e a repetição sai pelo id.

    Atributos de classe (a subclasse declara):
        servico: Nome do serviço no endereço (``taxaJuros``).
        versao: Versão do serviço (``v2``).
    """

    servico: ClassVar[str]
    versao: ClassVar[str]

    # Medido em 2026-12-27 no serviço de juros: 20 mil registros (6,4 MB) levam cerca de 4 s; 50 mil
    # (15,6 MB), 95 s.
    ITENS_POR_PAGINA = 20_000

    CHAVE_DA_LISTA = 'value'

    #: O que fazer com a resposta sem registros. ``aceita``: é a busca sem resultado, a única opção nas funções
    #: com parâmetro, em que o vazio pode ser do valor pedido. ``recusa`` e ``avisa``: confirma a busca com filtro e,
    #: se a lista inteira vier vazia, levanta erro ou, na lista que pode esvaziar de fato, só avisa. Em 2026-12-30, os
    #: quadros de inabilitados e de proibidos responderam por instantes 200 com a lista vazia a filtros que acharam
    #: linhas logo depois.
    LISTA_VAZIA: ClassVar[Literal["aceita", "avisa", "recusa"]] = "aceita"

    #: Campo da API -> nome dele na coluna, onde o nome da API não serve: a sigla colada à palavra
    #: (``CNPJInteressado``) ou a raiz do CNPJ, que cada serviço chama de um jeito e aqui é ``cnpj8``.
    RENOMEADOS: ClassVar[Mapping[str, str]] = {}

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Monta ``api_raiz`` do serviço e da versão.

        Raises:
            TypeError: Se uma rota paginada não declarar ``$orderby`` em ``fixos`` ou a tabela não
                tiver ``coluna_id``, ou nos casos de :meth:`APIScraper.__init_subclass__`.
        """
        super().__init_subclass__(**kwargs)
        if hasattr(cls, 'servico'):
            cls.api_raiz = f"{API_OLINDA}/{cls.servico}/versao/{cls.versao}/odata"
        paginadas = [rota for rota in cls.rotas.values() if rota.paginada]
        if any('$orderby' not in rota.fixos for rota in paginadas) or (paginadas and not cls.coluna_id):
            raise TypeError(
                f"{cls.__name__}: rota paginada do Olinda precisa de '$orderby' em 'fixos', e a tabela, de 'coluna_id'."
            )

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self.sleep_time = 1
        # A busca por parte do nome da instituição em todo o período levou 27 s.
        self.timeout = (10, 120)
        # A página seguinte começa no último registro da anterior (ver _ha_mais_paginas).
        self.query_page_multiplier = self.ITENS_POR_PAGINA - 1
        self.query_page_increment = 1 - self.ITENS_POR_PAGINA
        self._ultimo_registro: dict[str, Any] | None = None

    @property
    def query_page_name(self) -> str:
        return '$skip'

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com os nomes de :attr:`RENOMEADOS`, o texto vazio como nulo e o ``cnpj8`` em 8 dígitos.

        Há serviço que manda a raiz do CNPJ como número, sem os zeros à esquerda.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro.
        """
        itens = [{self.RENOMEADOS.get(campo, campo): None if valor == "" else valor for campo, valor in item.items()}
                 for item in super()._itens(corpo)]
        for item in itens:
            if item.get('cnpj8') is not None:
                item['cnpj8'] = str(item['cnpj8']).zfill(8)
        return itens

    def _listas_numa_consulta(self, kwargs: dict[str, Any]) -> Collection[str]:
        """As listas dos filtros viram ``or`` no ``$filter``."""
        return self._escolher_rota(kwargs)[1].filtros

    def _dividir_busca(self, **kwargs) -> list[dict[str, Any]]:
        """Divide como :class:`APIScraper` e parte ao meio a maior lista da consulta que não cabe no endereço.

        Args:
            **kwargs: Parâmetros já validados.

        Returns:
            list[dict]: Uma consulta por janela e por parte da lista.
        """
        consultas: list[dict[str, Any]] = []
        fila = super()._dividir_busca(**kwargs)
        while fila:
            consulta = fila.pop(0)
            query = self._set_query_atual(self._set_query_base(**consulta), 1)
            listas = [nome for nome, valor in consulta.items() if isinstance(valor, list) and len(valor) > 1]
            if len(self._url) + len(self._codificar(query)) <= TAMANHO_DO_ENDERECO or not listas:
                consultas.append(consulta)
                continue
            maior = max(listas, key=lambda nome: len(consulta[nome]))
            valores = consulta[maior]
            meio = len(valores) // 2
            fila[:0] = [{**consulta, maior: valores[:meio]}, {**consulta, maior: valores[meio:]}]
        return consultas

    def _juntar_consultas(self, dfs: list[pd.DataFrame]) -> pd.DataFrame:
        """Junta como a base e, na tabela sem ``coluna_id``, tira a linha que veio em mais de uma parte da lista.

        Um nome pode casar com trechos que caíram em partes diferentes. As linhas iguais que a própria API manda
        numa consulta ficam: a comparação leva em conta a ordem da repetição dentro de cada consulta.

        Args:
            dfs: As linhas de cada consulta.

        Returns:
            pd.DataFrame: As linhas de todas as consultas.
        """
        cheias = [df for df in dfs if not df.empty]
        if self.colunas_id() or not cheias:
            return super()._juntar_consultas(dfs)
        numeradas = [df.assign(_vez=df.groupby(list(df), dropna=False).cumcount()) for df in cheias]
        return pd.concat(numeradas).drop_duplicates(ignore_index=True).drop(columns="_vez")

    def _montar_query(self, rota: Rota, valores: dict[str, Any]) -> dict[str, Any]:
        """Monta a consulta OData, com o ``$filter`` fixo da rota e as condições dos filtros.

        Args:
            rota: A rota da consulta.
            valores: Parâmetros de ``raspar()``, com as datas já no formato da API.

        Returns:
            dict: Parâmetros comuns a todas as páginas.
        """
        query: dict[str, Any] = {**rota.fixos, '$format': 'json'}
        condicoes = [query['$filter']] if '$filter' in query else []
        for nome, modelo in rota.filtros.items():
            valor = valores.get(nome)
            if not _tem_valor(valor):
                continue
            itens = valor if isinstance(valor, list) else [valor]
            alternativas = " or ".join(modelo.format(literal_odata(item), dia=item) for item in itens)
            condicoes.append(f"({alternativas})" if len(itens) > 1 else alternativas)
        if condicoes:
            query['$filter'] = " and ".join(condicoes)
        if rota.paginada:
            query['$top'] = self.ITENS_POR_PAGINA
        return query

    @staticmethod
    def _codificar(query: dict[str, Any]) -> str:
        """A query com o espaço em ``%20``: com o ``+`` do ``requests``, o Olinda recusa o ``$filter``."""
        return urlencode(query, quote_via=quote)

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Faz a requisição com a query de :meth:`_codificar`."""
        return self.session.get(self.api_base, params=self._codificar(query_atual), timeout=self.timeout)

    def _motivo_da_recusa(self, r0: requests.Response) -> Any:
        """A ``mensagem`` do Olinda, que vem em JSON dentro de um comentário; sem ela, o começo do corpo."""
        try:
            return json.loads(re.sub(r"^/\*|\*/$", "", r0.text.strip()))['mensagem']
        except (ValueError, KeyError, TypeError):
            return super()._motivo_da_recusa(r0)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Diz se a página 1 trouxe registros; as demais páginas saem por :meth:`_ha_mais_paginas`.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: 1, ou 0 sem registros.

        Raises:
            APIError: Se o Olinda recusar a consulta ou a resposta não for a esperada.
        """
        self._levantar_se_recusada(r0)
        self._ultimo_registro = None
        return 1 if self._itens(exigir_json(r0, self.nome_buscador)) else 0

    def _ha_mais_paginas(self, r: requests.Response) -> bool:
        """Segue até a página incompleta e confere se cada uma começa no último registro da anterior.

        Args:
            r: Resposta da última página baixada.

        Returns:
            bool: Se a página veio cheia, na rota paginada.

        Warns:
            UserWarning: Se a página não começa onde a anterior terminou: entrou ou saiu registro
                durante a coleta, e pode faltar linha.
        """
        if not self._paginada:
            return False
        itens = self._itens(exigir_json(r, self.nome_buscador))
        if self._ultimo_registro is not None and itens[:1] != [self._ultimo_registro]:
            warnings.warn(
                f"{self._metodo}: a base do Banco Central mudou durante a coleta, e o resultado pode estar "
                "incompleto; rode a busca de novo.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        self._ultimo_registro = itens[-1] if itens else None
        return len(itens) >= self.ITENS_POR_PAGINA

    def _vazia(self, r: requests.Response) -> bool:
        """Diz se a resposta foi aceita e não traz registro nenhum."""
        return r.status_code < 400 and not self._itens(exigir_json(r, self.nome_buscador))

    def _request_with_retry(self, query: dict, max_retries: int | None = None) -> requests.Response:
        """Pede como a base e confirma a resposta vazia, conforme :attr:`LISTA_VAZIA`.

        Com filtro, um pedido de uma linha diz se a lista tem dados, e a busca é refeita: só o segundo vazio vale.

        Args:
            query: Parâmetros da requisição.
            max_retries: Como na base.

        Returns:
            requests.Response: A resposta, ou a da busca refeita.

        Raises:
            APIError: Se a lista inteira vier vazia, com ``recusa``.

        Warns:
            UserWarning: Se a lista inteira vier vazia, com ``avisa``.
        """
        r = super()._request_with_retry(query, max_retries)
        if self.LISTA_VAZIA == "aceita" or not self._vazia(r):
            return r
        if '$filter' in query:
            lista = super()._request_with_retry({'$format': 'json', '$top': 1}, max_retries)
            if not self._vazia(lista):
                self._levantar_se_recusada(lista)
                return super()._request_with_retry(query, max_retries)
        motivo = (
            f"{self._metodo}: o Banco Central respondeu com a lista inteira vazia, e não dá para saber se a busca tem "
            "resultado. A base pode estar em atualização; tente de novo em alguns minutos."
        )
        if self.LISTA_VAZIA == "recusa":
            raise APIError(motivo)
        warnings.warn(motivo, stacklevel=nivel_de_pilha_fora_do_pacote())
        return r
