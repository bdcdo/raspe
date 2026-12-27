"""Base declarativa das tabelas dos serviços do Banco Central na plataforma Olinda.

O Olinda publica cada serviço (taxas de juros, expectativas de mercado, PTAX, Pix...) como
uma API OData própria, com a especificação em ``$metadata``. A tabela herda de
:class:`OlindaAPIScraper`, diz o serviço e a versão e declara as rotas como as demais tabelas
das APIs (:mod:`raspe.api_scraper`). O que muda é o que vai em ``Rota.filtros``: a condição
OData, com ``{}`` no lugar do valor::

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
com ``or``, ao contrário das tabelas da Câmara e do Senado, cuja API pede um valor por consulta.
"""

import json
import re
from typing import Any, ClassVar
from urllib.parse import quote, urlencode

import requests

from .api_scraper import APIScraper
from .corpo_json import TRECHO, exigir_json
from .exceptions import APIError
from .utils import API_OLINDA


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
    que vem com menos de :attr:`ITENS_POR_PAGINA` registros, e a rota paginada precisa de uma
    ordenação sem empates em ``fixos`` (``$orderby``), para as páginas não repetirem nem
    pularem linhas.

    Atributos de classe (a subclasse declara):
        servico: Nome do serviço no endereço (``taxaJuros``).
        versao: Versão do serviço (``v2``).
    """

    servico: ClassVar[str]
    versao: ClassVar[str]

    # A lista de um filtro vira ``or`` no ``$filter``.
    listas_numa_consulta = True

    # Medido em 2026-12-27 no serviço de juros: 20 mil registros (6,4 MB) levam cerca de 4 s; 50 mil
    # (15,6 MB), 95 s.
    ITENS_POR_PAGINA = 20_000

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Monta ``api_raiz`` do serviço e da versão.

        Raises:
            TypeError: Se uma rota paginada não declarar ``$orderby`` em ``fixos``, ou nos casos de
                :meth:`APIScraper.__init_subclass__`.
        """
        super().__init_subclass__(**kwargs)
        if hasattr(cls, 'servico'):
            cls.api_raiz = f"{API_OLINDA}/{cls.servico}/versao/{cls.versao}/odata"
        if any(rota.paginada and '$orderby' not in rota.fixos for rota in cls.rotas.values()):
            raise TypeError(f"{cls.__name__}: rota paginada do Olinda precisa de '$orderby' em 'fixos'.")

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self.sleep_time = 1
        # A busca por parte do nome da instituição em todo o período levou 27 s.
        self.timeout = (10, 120)
        self.query_page_multiplier = self.ITENS_POR_PAGINA
        self.query_page_increment = -self.ITENS_POR_PAGINA

    @property
    def query_page_name(self) -> str:
        return '$skip'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta a URL da rota e a consulta OData, com as condições dos filtros em ``$filter``.

        Args:
            **kwargs: Parâmetros já validados.

        Returns:
            dict: Parâmetros comuns a todas as páginas.
        """
        query = super()._set_query_base(**kwargs)
        query.pop('itens', None)
        _, rota = self._escolher_rota(kwargs)
        condicoes = [query.pop('$filter')] if '$filter' in query else []
        for modelo in rota.filtros.values():
            if modelo not in query:
                continue
            valor = query.pop(modelo)
            valores = valor if isinstance(valor, list) else [valor]
            alternativas = " or ".join(modelo.format(literal_odata(item)) for item in valores)
            condicoes.append(f"({alternativas})" if len(valores) > 1 else alternativas)
        if condicoes:
            query['$filter'] = " and ".join(condicoes)
        if rota.paginada:
            query['$top'] = self.ITENS_POR_PAGINA
        query['$format'] = 'json'
        return query

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Faz a requisição com o espaço em ``%20``: com o ``+`` do ``requests``, o Olinda recusa o ``$filter``."""
        return self.session.get(self.api_base, params=urlencode(query_atual, quote_via=quote), timeout=self.timeout)

    def _levantar_se_recusada(self, r0: requests.Response) -> None:
        """Levanta ``APIError`` com a ``mensagem`` do Olinda, que vem em JSON dentro de um comentário.

        Args:
            r0: Resposta da página 1.

        Raises:
            APIError: Se o status for de erro (400 ou mais).
        """
        if r0.status_code < 400:
            return
        try:
            detalhe = json.loads(re.sub(r"^/\*|\*/$", "", r0.text.strip()))['mensagem']
        except (ValueError, KeyError, TypeError):
            detalhe = r0.text[:TRECHO]
        raise APIError(
            f"{self.nome_buscador}: o Olinda recusou a consulta (HTTP {r0.status_code}): {detalhe}",
            status_code=r0.status_code,
            response_text=r0.text,
        )

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros da resposta, na lista ``value``.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por registro.

        Raises:
            APIError: Se a resposta não tiver a lista.
        """
        valores = corpo.get('value') if isinstance(corpo, dict) else None
        if not isinstance(valores, list):
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} não traz a lista 'value', e a coleta parou. "
                f"Começo do corpo: {str(corpo)[:TRECHO]}"
            )
        return valores

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Diz se a página 1 trouxe registros; as demais páginas saem em :meth:`_baixar_paginas`.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: 1, ou 0 sem registros.

        Raises:
            APIError: Se o Olinda recusar a consulta ou a resposta não for a esperada.
        """
        self._levantar_se_recusada(r0)
        return 1 if self._itens(exigir_json(r0, self.nome_buscador)) else 0

    def _baixar_paginas(
        self, query_base: dict[str, Any], r0: requests.Response, n_pags: int, paginas: range | None = None
    ) -> str:
        """Grava a página 1 e, na rota paginada, pede as seguintes até a que vem incompleta.

        Args:
            query_base: Parâmetros de :meth:`_set_query_base`.
            r0: Resposta da página 1.
            n_pags: O de :meth:`_find_n_pags`.
            paginas: Sem uso: as tabelas das APIs não têm ``paginas``.

        Returns:
            str: Pasta com as páginas baixadas.

        Raises:
            ScraperError: Os erros de :meth:`BaseScraper._baixar_paginas`; a página que falha
                interrompe a coleta.
            requests.RequestException: Idem.
        """
        pasta = super()._baixar_paginas(query_base, r0, n_pags, paginas)
        if not (n_pags and self._paginada):
            return pasta
        resposta, pagina = r0, 1
        try:
            while len(self._itens(exigir_json(resposta, self.nome_buscador))) >= self.ITENS_POR_PAGINA:
                pagina += 1
                resposta = self._request_with_retry(self._set_query_atual(query_base, pagina))
                self._levantar_se_recusada(resposta)
                # O total múltiplo do tamanho da página só se descobre pela página seguinte, vazia.
                if self._itens(exigir_json(resposta, self.nome_buscador)):
                    self._gravar_pagina(resposta, f"{pasta}/{self.nome_buscador}_{pagina:05d}.json")
        except BaseException:
            self.logger.error(f"Coleta interrompida na página {pagina}. {self._onde_ficam_os_arquivos(pasta)}")
            self._apagar_sem_debug(pasta)
            raise
        return pasta
