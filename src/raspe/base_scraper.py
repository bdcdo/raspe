"""
Módulo base para scrapers baseados em requisições HTTP.

Este módulo fornece a classe BaseScraper, que estende AbstractScraper
para scrapers que usam requisições HTTP (via requests). Gerencia tarefas como
gerenciamento de sessão, paginação via query params, tentativas com retry
e operações de arquivo.

Exemplo de uso:
    class MeuScraper(BaseScraper):
        def __init__(self):
            super().__init__("meu_scraper")
            self._api_base = "https://api.exemplo.com/dados"
            self._type = 'JSON'

        def _set_query_base(self, **kwargs) -> dict[str, Any]:
            return {"consulta": kwargs.get("termo_busca")}

        def _find_n_pags(self, response) -> int:
            return response.json().get("total_paginas", 1)

        def _parse_page(self, path: str) -> pd.DataFrame:
            # Implementação da análise dos dados baixados
            ...
"""

import time
import warnings
from abc import abstractmethod
from collections.abc import Callable, Collection
from typing import Any, ClassVar, Literal

import pandas as pd
import requests
from tqdm import tqdm

from raspe.abstract_scraper import AbstractScraper
from raspe.corpo_json import TRECHO, exigir_json
from raspe.exceptions import APIError, CaptchaError, RateLimitError, ScraperError
from raspe.intervalo import IntervaloEntrePedidos
from raspe.utils import dividir_periodo, nivel_de_pilha_fora_do_pacote, start_session

# Fora da classe, onde ``type`` é a propriedade do raspador.
_Erros = tuple[type[Exception], ...]


class BaseScraper(AbstractScraper):
    """Classe base para scrapers baseados em requisições HTTP.

    Estende AbstractScraper com funcionalidades específicas para web scraping
    via requisições HTTP, incluindo gerenciamento de sessão requests,
    paginação via query params e retry automático.

    Args:
        nome_buscador: Identificador único para a instância do scraper.
        debug: Se True, ativa logs de depuração e mantém arquivos baixados.

    Atributos:
        session: Instância de requests.Session para fazer requisições HTTP.
        api_base: URL base da API ou site a ser raspado.
        sleep_time: Intervalo mínimo, em segundos, entre duas requisições da instância: entre
            páginas, entre as consultas de um período dividido e entre os itens de uma busca por lista.
        query_page_name: Nome do parâmetro de consulta usado para paginação.
        query_page_multiplier: Multiplicador para números de página na paginação.
        query_page_increment: Valor a ser adicionado aos números de página.
        timeout: Tupla (connect_timeout, read_timeout) para requisições.
        api_method: Método HTTP a ser usado nas requisições ('GET' ou 'POST').
        old_page_name: Nome do parâmetro para a página anterior.
        max_retries: Número máximo de tentativas para rate limit, erros 5xx e falhas de rede.
        max_retry_after: Espera máxima, em segundos, pedida pelo header Retry-After de um 429.
    """

    # Coluna que identifica o registro na fonte, para o resultado não repetir linha entre
    # páginas nem entre as consultas de uma busca dividida (ver _coletar). Uma tupla de colunas
    # é a chave composta. ``None`` não tira repetição.
    coluna_id: ClassVar[str | tuple[str, ...] | None] = None
    # Como o aviso de contagem chama os registros da fonte (ver _conferir_total).
    unidade: ClassVar[str] = "registros"
    # O que se repete como falha de rede. Inclui o ConnectTimeout e o corpo que a conexão cortou no meio. O
    # ReadTimeout fica de fora: em geral o servidor recebeu o pedido e travou, e repetir só multiplicaria a espera.
    FALHAS_DE_REDE: ClassVar[_Erros] = (
        requests.ConnectionError, requests.exceptions.ChunkedEncodingError,
    )
    # Se o POST leva a consulta em JSON, e não como formulário.
    envia_json: ClassVar[bool] = False

    @classmethod
    def colunas_id(cls) -> list[str]:
        """As colunas de ``coluna_id``, em lista (vazia sem ela)."""
        if cls.coluna_id is None:
            return []
        return [cls.coluna_id] if isinstance(cls.coluna_id, str) else list(cls.coluna_id)

    def __init__(self, nome_buscador: str, debug: bool = True):
        """Inicializa o BaseScraper com configuração HTTP."""
        super().__init__(nome_buscador, debug)

        # Atributos específicos de HTTP
        self.session: requests.Session = start_session()
        self.sleep_time: float = 1
        self._intervalo = IntervaloEntrePedidos()
        self.query_page_multiplier: int = 1
        self.query_page_increment: int = 0
        self.timeout: tuple[int, int] = (10, 30)
        self.old_page_name: str | None = None
        self.max_retries: int = 3
        self.max_retry_after: int = 300
        # Registros que a consulta em curso deve trazer. A fonte que informa o total o põe aqui em
        # _find_n_pags, e _conferir_total o compara com o que veio; ``None`` não confere.
        self._total_esperado: int | None = None

        # Propriedades a serem definidas pelas subclasses
        self._api_base: str
        self._type: Literal['JSON', 'HTML']
        self._query_page_name: str
        self._api_method: Literal['GET', 'POST']

    @property
    @abstractmethod
    def api_base(self) -> str:
        ...

    @property
    @abstractmethod
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS', 'XML']:
        ...

    @property
    @abstractmethod
    def query_page_name(self) -> str:
        ...

    @property
    @abstractmethod
    def api_method(self) -> Literal['GET', 'POST']:
        ...

    def _raspar(self, **kwargs) -> pd.DataFrame:
        """Baixa e lê as páginas de resultado, uma busca por item quando um parâmetro é lista.

        A lista dos parâmetros de :meth:`_listas_numa_consulta` vai inteira na busca.

        A busca única segue o caminho de :meth:`AbstractScraper._raspar`. Exceções e
        avisos estão documentados em :meth:`AbstractScraper.raspar`.

        Args:
            **kwargs: Parâmetros já validados por :meth:`AbstractScraper.raspar`.

        Returns:
            pd.DataFrame: DataFrame combinado com todos os dados raspados.
        """
        self.logger.info(f"Iniciando raspagem com parâmetros {kwargs}")
        inteiras = self._listas_numa_consulta(kwargs)
        if any(kwargs.get(nome) == [] for nome in inteiras):
            return self._resultado_da_lista_vazia()
        # Suporte a lista de valores de busca
        filtros_locais = self.schema_entrada.filtros_locais if self.schema_entrada else set()
        sem_busca_por_item = {"paginas", *filtros_locais, *inteiras}
        list_keys = [k for k, v in kwargs.items() if isinstance(v, (list, tuple)) and k not in sem_busca_por_item]
        if list_keys:
            if len(list_keys) > 1:
                raise ValueError("raspar() só suporta lista de valores de busca para um parâmetro")
            key = list_keys[0]
            static_kwargs = {k: v for k, v in kwargs.items() if k != key}
            dfs: list[pd.DataFrame] = []
            erros: list[tuple[Any, Exception]] = []
            nao_tentados: list[Any] = []
            bloqueio: RateLimitError | CaptchaError | None = None
            prontos = self._preparar_lista(kwargs[key], **static_kwargs)
            for i, val in enumerate(kwargs[key]):
                self.logger.info(f"Iniciando raspagem para {key}={val}")
                loop_kwargs = {**static_kwargs, key: val}
                # Um termo que falha não descarta os já coletados: segue para os demais
                # e avisa no fim. Erros de programação (fora destas classes) sobem direto.
                try:
                    df = prontos.pop(val) if val in prontos else self._coletar(**loop_kwargs)
                except (ScraperError, requests.RequestException) as e:
                    self.logger.error(f"Raspagem de {key}={val} falhou: {e}")
                    erros.append((val, e))
                    if isinstance(e, (RateLimitError, CaptchaError)):
                        # Insistir nos demais valores só agravaria o bloqueio.
                        bloqueio = e
                        nao_tentados = list(kwargs[key][i + 1:])
                        break
                    continue

                if self._com_termo_busca():
                    df = df.assign(termo_busca=str(val))
                    self.logger.debug(f"Adicionada coluna termo_busca={val} aos resultados")
                dfs.append(df)
            if erros:
                if not dfs:
                    # Nenhum termo foi coletado: não há resultado parcial a preservar. O bloqueio, que
                    # parou a lista, vem antes dos outros erros.
                    raise bloqueio or erros[0][1]
                aviso = (
                    f"{self.nome_buscador}: {len(erros)} de {len(kwargs[key])} valores de '{key}' falharam "
                    "e ficaram fora do resultado: "
                    + "; ".join(f"{val!r} ({type(e).__name__}: {e})" for val, e in erros)
                )
                if nao_tentados:
                    motivo = "captcha" if isinstance(bloqueio, CaptchaError) else "rate limit"
                    aviso += f". Por causa do {motivo}, ficaram sem coletar: {nao_tentados!r}"
                warnings.warn(aviso, stacklevel=nivel_de_pilha_fora_do_pacote())
            if not dfs:
                return self._resultado_da_lista_vazia()
            # Termos sem resultados entram só se todos vierem vazios: concatenar um DataFrame
            # vazio (colunas object) com os demais alargaria os tipos das colunas.
            return pd.concat([df for df in dfs if not df.empty] or dfs, ignore_index=True)
        return super()._raspar(**kwargs)

    def _listas_numa_consulta(self, kwargs: dict[str, Any]) -> Collection[str]:  # pylint: disable=unused-argument
        """Os parâmetros cuja lista a fonte recebe numa consulta só; por padrão, nenhum (uma busca por item).

        Args:
            kwargs: Parâmetros já validados.

        Returns:
            Collection[str]: Os nomes dos parâmetros.
        """
        return ()

    def _preparar_lista(self, valores: list[Any] | tuple[Any, ...], **kwargs: Any) -> dict[Any, pd.DataFrame]:
        """O que a fonte dá de uma vez, antes da busca por lista; por padrão, nada.

        O erro levantado aqui encerra a busca, sem passar aos demais valores.

        Args:
            valores: Os valores da lista, na ordem em que vieram.
            **kwargs: Os demais parâmetros da busca, já validados.

        Returns:
            dict: Valor -> DataFrame, igual ao que :meth:`_coletar` daria. O valor que ficar de
            fora segue item a item.
        """
        return {}

    def _resultado_da_lista_vazia(self) -> pd.DataFrame:
        """O resultado da busca por lista sem nenhum DataFrame coletado (a lista vazia), sem linhas.

        Returns:
            pd.DataFrame: Vazio, com as colunas do parser e ``termo_busca`` quando há busca por termo.
        """
        return pd.DataFrame(columns=[*self.colunas, *(['termo_busca'] if self._com_termo_busca() else [])])

    def _dividir_busca(self, **kwargs) -> list[dict[str, Any]]:
        """Divide a busca nas consultas que a fonte aceita; por padrão, uma só.

        A subclasse sobrescreve quando a fonte limita o período de uma consulta
        (ver :meth:`_consultas_por_janela`).

        Args:
            **kwargs: Parâmetros já validados por :meth:`AbstractScraper.raspar`.

        Returns:
            list[dict]: Os parâmetros de cada consulta, na ordem em que saem; ao menos uma.
        """
        return [kwargs]

    @staticmethod
    def _consultas_por_janela(
        parametros: dict[str, Any], data_inicio: str, data_fim: str, meses: int
    ) -> list[dict[str, Any]]:
        """Repete a busca em janelas seguidas do período (ver :func:`raspe.utils.dividir_periodo`).

        Args:
            parametros: Parâmetros da busca.
            data_inicio: Primeiro dia do período, em YYYY-MM-DD.
            data_fim: Último dia do período, em YYYY-MM-DD, não anterior a ``data_inicio``.
            meses: Maior período que a fonte aceita numa consulta.

        Returns:
            list[dict]: Os parâmetros com ``data_inicio`` e ``data_fim`` de cada janela. O
            período de até ``meses`` meses exatos, que a fonte aceita inteiro, sai numa consulta só.
        """
        if pd.Timestamp(data_fim) <= pd.Timestamp(data_inicio) + pd.DateOffset(months=meses):
            return [{**parametros, 'data_inicio': data_inicio, 'data_fim': data_fim}]
        return [
            {**parametros, 'data_inicio': inicio, 'data_fim': fim}
            for inicio, fim in dividir_periodo(data_inicio, data_fim, meses)
        ]

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Baixa e lê cada consulta de :meth:`_dividir_busca` e junta as linhas sem repetir.

        A consulta que falha interrompe a busca: seguir sem ela devolveria um
        período com um buraco. A linha repetida sai com :meth:`_sem_repetidas`, também na
        consulta única: a paginação deslocada por registro novo repete linha.

        Args:
            **kwargs: Parâmetros já validados por :meth:`AbstractScraper.raspar`.

        Returns:
            pd.DataFrame: As linhas de todas as consultas.

        Warns:
            UserWarning: Se uma consulta inteira, sem ``paginas``, trouxer mais ou menos linhas do
                que o total que a fonte informou (ver :meth:`_conferir_total`).
        """
        consultas = self._dividir_busca(**kwargs)
        if len(consultas) > 1:
            self.logger.info(f"Busca dividida em {len(consultas)} consultas")
        dfs: list[pd.DataFrame] = []
        for consulta in consultas:
            df = self._sem_repetidas(super()._coletar(**consulta))
            if consulta.get('paginas') is None:
                self._conferir_total(len(df))
            dfs.append(df)
        if len(dfs) == 1:
            return dfs[0]
        return self._juntar_consultas(dfs)

    def _juntar_consultas(self, dfs: list[pd.DataFrame]) -> pd.DataFrame:
        """Junta as linhas das consultas de uma busca dividida, sem as que se repetem entre elas.

        Args:
            dfs: As linhas de cada consulta, já sem repetição dentro dela.

        Returns:
            pd.DataFrame: As linhas de todas as consultas.
        """
        # Como na busca por lista: consulta vazia só entra se todas vierem vazias.
        return self._sem_repetidas(pd.concat([df for df in dfs if not df.empty] or dfs[:1], ignore_index=True))

    def _sem_repetidas(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tira as linhas com o mesmo valor em ``coluna_id`` (em todas as colunas dela, se for composta).

        A linha com a chave toda nula fica: sem o id, não há como dizer que ela se repete.

        Args:
            df: Linhas coletadas.

        Returns:
            pd.DataFrame: A primeira linha de cada chave; sem ``coluna_id``, ``df`` como veio.
        """
        ids = self.colunas_id()
        if not ids or df.empty:
            return df
        ficam = ~df.duplicated(ids) | df[ids].isna().all(axis=1)
        unicas: pd.DataFrame = df.loc[ficam].reset_index(drop=True)
        return unicas

    def _conferir_total(self, recebidos: int, onde: str = "") -> None:
        """Confere quantos registros vieram contra o total que a fonte informou.

        Args:
            recebidos: Registros que vieram, sem os repetidos.
            onde: Complemento do aviso com o endereço da consulta (`` em https://...``).

        Warns:
            UserWarning: Se vieram mais ou menos: a base mudou durante a coleta, a paginação
                pulou ou repetiu registros, ou uma página não pôde ser lida.
        """
        if self._total_esperado in (None, recebidos):
            return
        warnings.warn(
            f"{self.nome_buscador}: a fonte informou {self._total_esperado} {self.unidade}{onde}, e vieram "
            f"{recebidos}. A base pode ter mudado durante a coleta, ou uma página não pôde ser lida, e o resultado "
            "pode estar incompleto ou repetido; rode a busca de novo para conferir.",
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )

    def _levantar_se_recusada(self, r0: requests.Response) -> None:
        """Levanta ``APIError`` se a fonte recusou a consulta, com o motivo de :meth:`_motivo_da_recusa`.

        Args:
            r0: Resposta de uma página.

        Raises:
            APIError: Se o status for de erro (400 ou mais).
        """
        if r0.status_code < 400:
            return
        raise APIError(
            f"{self._metodo}: a fonte recusou a consulta (HTTP {r0.status_code}): {self._motivo_da_recusa(r0)}",
            status_code=r0.status_code,
            response_text=r0.text,
        )

    def _motivo_da_recusa(self, r0: requests.Response) -> Any:
        """A explicação da fonte para o erro.

        Serve às APIs que respondem o erro em JSON com o campo ``detail``; sem ele, devolve o começo do corpo.
        A fonte com outro formato sobrescreve este método.

        Args:
            r0: Resposta de erro.

        Returns:
            Any: O motivo, para a mensagem da exceção.
        """
        try:
            return r0.json()['detail']
        except (ValueError, KeyError, TypeError):
            return r0.text[:TRECHO]

    def _download_data(self, **kwargs) -> str:
        """Pede a página 1, conta as páginas por ela e baixa as de ``paginas``.

        A página 1 é pedida uma vez só: a mesma resposta dá a contagem e, se
        ``paginas`` a inclui, é gravada como página 1.

        Args:
            **kwargs: Parâmetros já validados por :meth:`AbstractScraper.raspar`.

        Returns:
            str: Pasta com as páginas baixadas.

        Raises:
            ScraperError: Os erros de :meth:`_pedir_pagina_1` e de :meth:`_baixar_paginas`.
            requests.RequestException: Idem.
        """
        query_base, r0, n_pags = self._pedir_pagina_1(**kwargs)
        return self._baixar_paginas(query_base, r0, n_pags, kwargs.get("paginas"))

    def _pedir_pagina_1(self, **kwargs) -> tuple[dict[str, Any], requests.Response, int]:
        """Monta a consulta, pede a página 1 e conta as páginas por ela.

        Args:
            **kwargs: Parâmetros já validados por :meth:`AbstractScraper.raspar`.

        Returns:
            tuple: Os parâmetros de :meth:`_set_query_base`, a resposta da página 1 e o
            número de páginas de :meth:`_find_n_pags`.

        Raises:
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.
            APIError: Se o erro de servidor (5xx) persistir após todas as tentativas.
            requests.RequestException: Se a requisição falhar com erro de rede.
            ScraperError: Se a página 1 não traz a contagem nem o aviso de busca vazia
                (ver :meth:`HTMLScraper._confirmar_busca_vazia`).
        """
        self.logger.debug("Definindo consulta")
        query_base = self._set_query_base(**kwargs)
        self.logger.debug(query_base)

        self.logger.debug("Definindo n_pags")
        r0 = self._request_with_retry(self._set_query_atual(query_base, 1))
        self.logger.debug(f"Encontrando n_pags (status: {r0.status_code})")
        self._total_esperado = None
        n_pags = self._find_n_pags(r0)
        self.logger.debug(f"Encontradas {n_pags} páginas")
        return query_base, r0, n_pags

    def _baixar_paginas(
        self, query_base: dict[str, Any], r0: requests.Response, n_pags: int, paginas: range | None = None
    ) -> str:
        """Grava a página 1, já pedida, e baixa as demais páginas de ``paginas``.

        Args:
            query_base: Parâmetros de :meth:`_set_query_base`.
            r0: Resposta da página 1.
            n_pags: Número de páginas da busca, de :meth:`_find_n_pags`.
            paginas: Páginas a baixar; ``None`` baixa todas.

        Returns:
            str: Pasta com as páginas baixadas.

        Raises:
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.
            APIError: Se o erro de servidor (5xx) persistir após todas as tentativas, ou se a fonte
                recusar uma página com outro erro HTTP.
            requests.RequestException: Se uma página falhar com erro de rede.
        """
        self.logger.debug("Definindo paginas")
        paginas = self._set_paginas(paginas, n_pags)

        # Verificação de sanidade - certifique-se de que paginas é iterável
        if not hasattr(paginas, '__iter__'):
            self.logger.error(f"paginas não é iterável: {paginas}")
            paginas = range(0)  # range vazio como fallback

        download_dir = self._create_download_dir()

        # Força a conversão para lista para garantir que tqdm funcione corretamente
        total_pages = list(paginas)

        for pag in tqdm(total_pages, desc="Baixando documentos"):
            # Página que falha (429 ou 5xx depois das tentativas, outro 4xx, erro de rede)
            # interrompe a coleta: pular a página truncaria o resultado em silêncio. Com
            # Ctrl+C também, e sem debug a pasta sai.
            try:
                if pag == 1:
                    self.logger.debug("Página 1 já baixada com a contagem")
                    r = r0
                else:
                    self.logger.debug(f"Baixando página {pag}")

                    query_atual = self._set_query_atual(query_base, pag)
                    self.logger.debug(query_atual)

                    r = self._request_with_retry(query_atual)
                self.logger.debug(f"Response status: {r.status_code}")
                self._levantar_se_recusada(r)
                file_name = f"{download_dir}/{self.nome_buscador}_{pag:05d}.{self.type.lower()}"
                self._gravar_pagina(r, file_name)
                self.logger.debug(f"Arquivo salvo: {file_name}")
                # O laço segue pelo item posto na lista enquanto a percorre.
                if pag == total_pages[-1] and self._ha_mais_paginas(r):
                    total_pages.append(pag + 1)
            except BaseException:
                self.logger.error(
                    f"Coleta interrompida na página {pag}. {self._onde_ficam_os_arquivos(download_dir)}"
                )
                self._apagar_sem_debug(download_dir)
                raise

        return download_dir

    def _ha_mais_paginas(self, r: requests.Response) -> bool:  # pylint: disable=unused-argument
        """Diz se há página depois da última conhecida, para a fonte que não informa o total.

        Não vale com ``paginas``: a coleta seguiria além do intervalo pedido.

        Args:
            r: Resposta da última página baixada.

        Returns:
            bool: Se a coleta pede mais uma página; por padrão, não.
        """
        return False

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> Any:
        """Grava o corpo de uma página baixada; no raspador JSON, só depois de conferir que é JSON.

        Args:
            r: Resposta da página, já com status de sucesso.
            arquivo: Caminho do arquivo da página.

        Returns:
            Any: O corpo decodificado, no raspador JSON; ``None`` nos demais.

        Raises:
            APIError: Se o raspador é JSON e o corpo não é (ver :func:`~raspe.corpo_json.exigir_json`).
        """
        # Página de manutenção em HTML com status 200 para a coleta aqui, e não no parser.
        corpo = exigir_json(r, self.nome_buscador) if self.type == 'JSON' else None
        # Sem traduzir a quebra de linha (no Windows): o campo de CSV com quebra sai como veio.
        with open(arquivo, "w", encoding="utf-8", newline="") as f:
            f.write(r.text)
        return corpo

    def _set_paginas(self, paginas, n_pags):
        # TODO: repensar essa escolha
        if n_pags is None:
            self.logger.warning("n_pags é None, definindo como 0")
            n_pags = 0

        # Se não especificado, pega todas as páginas
        if paginas is None:
            paginas = range(1, n_pags + 1)
        else:
            start, stop, step = paginas.start, min(paginas.stop, n_pags + 1), paginas.step
            paginas = range(start, stop, step)
        return paginas

    def _set_query_atual(self, query_real: dict[str, Any], pag: int) -> dict[str, Any]:
        # Cópia rasa para não mutar o dicionário do caller (valores são str/int).
        query_atual = dict(query_real)

        query_atual[self.query_page_name] = pag * self.query_page_multiplier + self.query_page_increment

        if self.old_page_name is not None:
            query_atual[self.old_page_name] = query_atual[self.query_page_name] - 1

        return query_atual

    def _set_r(self, query_atual) -> requests.Response:
        if self.api_method == 'POST':
            r = self.session.post(
                self.api_base,
                timeout=self.timeout,
                **{'json' if self.envia_json else 'data': query_atual},
            )
        elif self.api_method == 'GET':
            r = self.session.get(
                self.api_base,
                params=query_atual,
                timeout=self.timeout
            )
        else:
            raise ValueError(f"Método de API inválido: {self.api_method}")

        return r

    def _request_with_retry(self, query: dict, max_retries: int | None = None) -> requests.Response:
        """Faz a requisição da busca com :meth:`_set_r` e o retry de :meth:`_com_retry`.

        Args:
            query: Parâmetros da requisição.
            max_retries: Número máximo de tentativas. Se None, usa self.max_retries.

        Returns:
            requests.Response: Resposta da requisição.

        Raises:
            ScraperError: Os erros de :meth:`_com_retry`.
            requests.RequestException: Idem.
        """
        return self._com_retry(lambda: self._set_r(query), max_retries)

    def _com_retry(self, enviar: Callable[[], requests.Response], max_retries: int | None = None) -> requests.Response:
        """Faz uma requisição com retry automático para rate limit e erros de servidor.

        Implementa exponential backoff para erros 429 (rate limit), 5xx (servidor),
        falhas de conexão e corpo cortado no meio (``ChunkedEncodingError``). Para 429, tenta usar o header Retry-After
        se disponível, limitado a ``self.max_retry_after`` segundos.

        Args:
            enviar: Função sem argumentos que faz a requisição.
            max_retries: Número máximo de tentativas. Se None, usa self.max_retries.

        Returns:
            requests.Response: Resposta da requisição.

        Raises:
            RateLimitError: Se o rate limit persistir após todas as tentativas.
            APIError: Se ocorrer erro de servidor após todas as tentativas.
            requests.ConnectionError: Se a conexão falhar em todas as tentativas.
            requests.exceptions.ChunkedEncodingError: Se o corpo vier cortado em todas as tentativas.
            requests.ReadTimeout: Se o servidor não responder dentro de ``self.timeout``.
        """
        retries = max_retries if max_retries is not None else self.max_retries

        for attempt in range(retries):
            try:
                # Só a primeira tentativa espera o intervalo; entre as demais vale o backoff.
                with self._intervalo.pedido(self.sleep_time if attempt == 0 else 0):
                    r = enviar()
            except self.FALHAS_DE_REDE as e:
                if attempt == retries - 1:
                    raise
                self.logger.warning(
                    f"Falha de rede ({type(e).__name__}). Aguardando {2 ** attempt}s "
                    f"(tentativa {attempt + 1}/{retries})"
                )
                time.sleep(2 ** attempt)
                continue

            # Sucesso ou erro de cliente (exceto 429)
            if r.status_code < 400 or (400 <= r.status_code < 500 and r.status_code != 429):
                return r

            # Rate limit (429)
            if r.status_code == 429:
                try:
                    retry_after = int(r.headers.get('Retry-After', ''))
                except ValueError:  # Ausente ou em data, que o HTTP também aceita.
                    retry_after = None
                wait_time = min(2 ** attempt if retry_after is None else retry_after, self.max_retry_after)

                if attempt < retries - 1:
                    self.logger.warning(
                        f"Rate limit (429). Aguardando {wait_time}s antes de tentar novamente "
                        f"(tentativa {attempt + 1}/{retries})"
                    )
                    time.sleep(wait_time)
                    continue
                raise RateLimitError(
                    f"Rate limit excedido após {retries} tentativas. "
                    f"Aguarde alguns minutos antes de tentar novamente.",
                    retry_after=retry_after
                )

            # Erro de servidor (5xx)
            if r.status_code >= 500:
                wait_time = 2 ** attempt
                if attempt < retries - 1:
                    self.logger.warning(
                        f"Erro de servidor ({r.status_code}). Aguardando {wait_time}s "
                        f"(tentativa {attempt + 1}/{retries})"
                    )
                    time.sleep(wait_time)
                    continue
                raise APIError(
                        f"Erro de servidor após {retries} tentativas",
                        status_code=r.status_code,
                        response_text=r.text
                    )

        return r

    @abstractmethod
    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Cria os parâmetros base para a requisição à API.

        Este método deve ser implementado pelas subclasses para definir como
        construir os parâmetros iniciais da consulta com base nos argumentos
        fornecidos.

        Args:
            **kwargs: Parâmetros de busca passados para o método scrape().

        Returns:
            dict: Parâmetros de consulta comuns a todas as páginas; o de página entra em
            :meth:`_set_query_atual`.
        """
        ...

    @abstractmethod
    def _find_n_pags(self, r0: requests.Response) -> int:
        """Determina o número total de páginas a serem raspadas.

        Este método deve ser implementado pelas subclasses para analisar a resposta
        inicial e determinar quantas páginas de dados estão disponíveis.

        Args:
            r0: A resposta da página 1, da API ou do site.

        Returns:
            int: Número total de páginas a serem raspadas.
        """
        ...
