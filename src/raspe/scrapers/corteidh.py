"""Casos da Corte Interamericana de Direitos Humanos com supervisão de cumprimento de sentença.

A Corte publica duas páginas: a dos casos em supervisão e a dos arquivados por cumprimento.
O raspador guarda as duas, e os PDFs que baixa, num cache local.

Exemplo:
    >>> import raspe
    >>> corteidh = raspe.scraper("corteidh")
    >>> casos = corteidh.casos(pais="Ecuador", data_inicio="2010-01-01")
    >>> com_pdfs = corteidh.casos(caso="Yakye Axa", baixar_pdfs=True)
"""

import os
import re
import time
import warnings
from datetime import date
from pathlib import Path
from typing import Any, Literal
from urllib.parse import quote, unquote, urljoin, urlsplit, urlunsplit

import pandas as pd
import requests
from bs4 import Tag
from tqdm import tqdm

from ..base_scraper import BaseScraper
from ..exceptions import APIError, CaptchaError, ScraperError, ValidationError
from ..html_scraper import HTMLScraper
from ..schemas.base import grafias_do_portal, sem_caixa_nem_acento, sugestao_parecida
from ..schemas.corteidh import InputCorteIDH, OutputCorteIDH
from ..utils import nivel_de_pilha_fora_do_pacote, texto_exibido

URL_CORTE = "https://www.corteidh.or.cr"
# Nome da lista no cache -> página.
LISTAS = {
    "supervisao": f"{URL_CORTE}/casos_en_supervision_por_pais.cfm",
    "arquivados": f"{URL_CORTE}/casos_en_supervision_por_pais_archivados.cfm",
}
# Por quanto tempo, em segundos, as listas do cache valem sem novo pedido.
VALIDADE_DAS_LISTAS = 24 * 60 * 60
# Falhas seguidas de PDF que encerram o download: insistir num site com defeito só gera pedidos. O link morto não conta.
FALHAS_SEGUIDAS = 3

# Trecho do título de cada tabela -> situação dos casos dela.
_SITUACOES = {
    "archivados por cumplimiento": "arquivado",
    "excluyendo aquellos": "supervisao",
    "en los cuales se ha aplicado el articulo 65": "supervisao_artigo_65",
}
_MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


def ler_data_por_extenso(texto: str) -> str:
    """Passa a data por extenso em espanhol para YYYY-MM-DD.

    Raises:
        ValueError: Se o texto não é uma data por extenso ou se o dia não existe.

    Examples:
        >>> ler_data_por_extenso("27 de agosto de 1998")
        '1998-08-27'
    """
    partes = re.fullmatch(r"(\d{1,2})\D{0,2} del? (\w+) del? (\d{4})", texto.lower())
    mes = partes[2].replace("setiembre", "septiembre") if partes else ""
    if partes is None or mes not in _MESES:
        raise ValueError(f"data em formato inesperado: {texto!r}")
    return date(int(partes[3]), _MESES.index(mes) + 1, int(partes[1])).isoformat()


def _endereco(href: str) -> str:
    """Completa o link e o põe na forma única do site.

    As listas misturam ``http`` e ``https``, com e sem ``www``, e espaços soltos no mesmo
    documento; sem isso, ele seria baixado mais de uma vez, ou com redirecionamento.

    Examples:
        >>> _endereco("http://corteidh.or.cr/docs/medidas/castro_se_05.pdf ")
        'https://www.corteidh.or.cr/docs/medidas/castro_se_05.pdf'
    """
    partes = urlsplit(urljoin(f"{URL_CORTE}/", href.strip()))
    if (partes.hostname or "").removeprefix("www.") != "corteidh.or.cr":
        return partes.geturl()
    return urlunsplit(("https", "www.corteidh.or.cr", quote(partes.path, safe="/%"), partes.query, ""))


def _link(no: Tag) -> str | None:
    """Endereço do primeiro link de ``no``, ou ``None``."""
    ancora = no.select_one("a[href]")
    return _endereco(str(ancora["href"])) if ancora is not None else None


def _filtro(valor: str | list[str]) -> frozenset[str] | None:
    """Os valores de um filtro, sem caixa nem acentos e sem os vazios; ``None`` é sem filtro.

    A lista sem valores não é falta de filtro: não casa com nenhum caso, como nas demais fontes.
    """
    if isinstance(valor, str):
        return frozenset({sem_caixa_nem_acento(valor)}) if valor else None
    return frozenset(sem_caixa_nem_acento(v) for v in valor if v)


def _gravar(destino: Path, corpo: bytes) -> None:
    """Grava ``corpo`` num arquivo ao lado e o renomeia, para o cache nunca ter arquivo pela metade."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(f"{destino.name}.{os.getpid()}.parcial")
    try:
        parcial.write_bytes(corpo)
        parcial.replace(destino)
    finally:
        parcial.unlink(missing_ok=True)


class _SemPDF(ScraperError):
    """Um documento que o site não tem ou não entregou como PDF; os demais seguem.

    Args:
        motivo: Por que não veio.
        definitivo: Se a culpa é do link, e não do site; não conta em :data:`FALHAS_SEGUIDAS`.
    """

    def __init__(self, motivo: str, definitivo: bool = False):
        super().__init__(motivo)
        self.definitivo = definitivo


class ScraperCorteIDH(HTMLScraper, BaseScraper):
    """Casos em supervisão de cumprimento e casos arquivados, um por linha.

    **Casos sem supervisão não entram**: as listas só têm sentença com reparações cujo
    cumprimento a Corte acompanha ou já deu por encerrado. Ficam fora, por exemplo, as sentenças que não
    acharam violação, as opiniões consultivas e as medidas provisórias sem caso. O raspador não
    substitui a busca de jurisprudência da Corte, que exige verificação antirrobô.

    O que se viu no site em 2026-12-27:

    - As duas páginas vêm inteiras num GET, sem paginação: 340 casos em supervisão (24 deles com o artigo 65)
      e 62 arquivados. Cada país termina com o total de casos, que o raspador confere.
    - Elas não informam ``ETag`` nem ``Last-Modified``: para saber o que mudou, é preciso baixá-las
      de novo. As do cache valem por um dia (``atualizar=True`` as pede antes disso).
    - O PDF que já está no cache não é pedido de novo. A lista nova traz as resoluções novas, e só
      elas são baixadas. Se a Corte trocar um PDF sem mudar o endereço, apague-o do cache.

    Args:
        debug: Se True, ativa logs de depuração.
        cache_path: Pasta do cache. ``None`` usa ``$XDG_CACHE_HOME/raspe/corteidh`` ou, sem a
            variável, ``~/.cache/raspe/corteidh``.
    """

    schema_entrada = InputCorteIDH
    schema_saida = OutputCorteIDH

    _ESPERE = "Espere algumas horas antes de repetir a chamada."

    def __init__(self, debug: bool = True, cache_path: str | Path | None = None):
        super().__init__("CORTEIDH", debug)
        if cache_path is None:
            cache_path = Path(os.environ.get("XDG_CACHE_HOME") or "~/.cache") / "raspe" / "corteidh"
        self.cache_path = Path(cache_path).expanduser()
        # O site tem proteção antirrobô: um pedido a cada 2 segundos, no máximo.
        self.sleep_time = 2

    @property
    def api_base(self) -> str:
        return URL_CORTE

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS']:
        return 'HTML'

    @property
    def query_page_name(self) -> str:
        return ''

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """As listas não têm query: os filtros são aplicados aqui, depois da leitura."""
        return {}

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Cada lista é uma página só."""
        return 1

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Lê as listas, filtra os casos e, se pedido, baixa os PDFs deles.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: Os casos que passam por todos os filtros.
        """
        pasta = Path(self._download_data(**kwargs))
        df = pd.concat([self._parse_page(str(pasta / f"{nome}.html")) for nome in LISTAS], ignore_index=True)
        df = self._filtrar(df, **kwargs)
        return self._com_pdfs(df) if kwargs['baixar_pdfs'] else df

    def _download_data(self, **kwargs) -> str:
        """Põe no cache as duas listas, se uma falta ou passou da validade ou se ``atualizar`` pede.

        As duas são trocadas juntas, e só depois de lidas: com uma lista mais velha que a outra, o caso
        arquivado nesse intervalo sairia duas vezes, ou nenhuma.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            str: A pasta do cache, com as duas listas.

        Raises:
            ScraperError: Se uma resposta não é a lista de casos; as do cache ficam como estavam.
            requests.RequestException: Se um pedido falhar com erro HTTP ou de rede.
        """
        destinos = {nome: self.cache_path / f"{nome}.html" for nome in LISTAS}
        if not kwargs['atualizar'] and all(map(self._na_validade, destinos.values())):
            self.logger.debug(f"Listas do cache: {self.cache_path}")
            return str(self.cache_path)
        paginas = {destinos[nome]: self._pedir_lista(url) for nome, url in LISTAS.items()}
        # Sem as antigas, a gravação interrompida no meio não deixa no cache uma lista nova e uma velha.
        for destino in paginas:
            destino.unlink(missing_ok=True)
        for destino, pagina in paginas.items():
            _gravar(destino, pagina)
        return str(self.cache_path)

    def _pedir_lista(self, url: str) -> bytes:
        """Pede uma lista e confere que ela pode ser lida.

        Raises:
            ScraperError: Se a resposta não é a lista de casos.
        """
        r = self._pedir(url)
        if r.status_code == 403:
            raise ScraperError(f"{self._metodo}: o site da Corte recusou {url} (HTTP 403). {self._ESPERE}")
        r.raise_for_status()
        pagina: bytes = r.content
        try:
            # Os avisos da leitura saem depois, quando a lista do cache é lida.
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self._ler_lista(pagina, url)
        except (ScraperError, UnicodeDecodeError) as erro:
            raise ScraperError(
                f"{self._metodo}: {url} não trouxe a lista de casos ({erro}). O site pode estar em "
                "manutenção ou ter mudado de layout."
            ) from erro
        return pagina

    @staticmethod
    def _na_validade(lista: Path) -> bool:
        return lista.is_file() and time.time() - lista.stat().st_mtime < VALIDADE_DAS_LISTAS

    def _pedir(self, url: str) -> requests.Response:
        """Faz o GET e para na verificação antirrobô, sem insistir.

        Raises:
            CaptchaError: Se o site pediu a verificação antirrobô.
        """
        r = self._com_retry(lambda: self._get_inteiro(url))
        if b"shield-challenge" in r.content:
            raise CaptchaError(
                f"{self._metodo}: o site da Corte pediu verificação antirrobô em {url} (HTTP {r.status_code}). "
                f"{self._ESPERE} O que já foi baixado está em {self.cache_path} e não será pedido de novo."
            )
        return r

    def _get_inteiro(self, url: str) -> requests.Response:
        """Faz o GET e confere o tamanho do corpo, que o urllib3 1.x não confere.

        Raises:
            requests.exceptions.ChunkedEncodingError: Se o corpo veio cortado.
        """
        r = self.session.get(url, timeout=self.timeout)
        anunciado = r.headers.get("Content-Length")
        if anunciado and not r.headers.get("Content-Encoding") and len(r.content) != int(anunciado):
            raise requests.exceptions.ChunkedEncodingError(f"vieram {len(r.content)} de {anunciado} bytes")
        return r

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma das duas listas.

        Args:
            path: A página gravada.

        Returns:
            pd.DataFrame: Um caso por linha.

        Raises:
            ScraperError: Se a página não tem casos, tem uma tabela desconhecida ou está cortada (falta o total
                de um país).

        Warns:
            UserWarning: Se um caso ou a data de uma resolução não pôde ser lido ou se o total de um
                país não bate.
        """
        return self._ler_lista(Path(path).read_bytes(), path)

    def _ler_lista(self, pagina: bytes, origem: str) -> pd.DataFrame:
        """Lê os bytes de uma lista; ``origem`` só identifica a página nas mensagens (ver :meth:`_parse_page`)."""
        # Decodificada aqui: a página é UTF-8, mas a <meta> dela diz iso-8859-1.
        soup = self.soup_it(pagina.decode("utf-8"))
        linhas: list[dict[str, Any]] = []
        erros: list[Exception] = []
        divergentes: list[str] = []
        for tabela in soup.find_all("table"):
            if tabela.select_one("a.ver_detalle_estado_lnk") is None:
                continue
            situacao = self._situacao(texto_exibido(tabela.find_all("tr")[0]))
            pais, vistos, falta_total = "", 0, False
            for tr in tabela.find_all("tr"):
                if not str(tr.get("id", "")).startswith("tr_pais_"):
                    if estado := tr.select_one("a.ver_detalle_estado_lnk"):
                        if falta_total:
                            break
                        pais, vistos, falta_total = texto_exibido(estado), 0, True
                    continue
                if total := re.search(r"Total de casos de .*: (\d+)$", texto_exibido(tr)):
                    if int(total[1]) != vistos:
                        divergentes.append(f"{pais} ({vistos} de {total[1]})")
                    falta_total = False
                    continue
                vistos += 1
                try:
                    linhas.append({**self._parse_caso(tr), 'pais': pais, 'situacao': situacao})
                except Exception as e:
                    self.logger.error(f"Erro ao ler um caso de {pais}: {e!r}")
                    erros.append(e)
            if falta_total:
                raise ScraperError(f"{self._metodo}: em {origem}, a lista de {pais} termina sem o total de casos.")
        self._conferir_itens(origem, erros, len(linhas))
        if not linhas:
            raise ScraperError(f"{self._metodo}: nenhum caso em {origem}. O site pode ter mudado de layout.")
        if divergentes:
            self._avisar(
                f"em {os.path.basename(origem)}, o número de casos lidos difere do total que a Corte informa: "
                f"{'; '.join(divergentes)}. O resultado pode estar incompleto."
            )
        if sem_data := [linha['caso'] for linha in linhas if any(r['data'] is None for r in linha['resolucoes'])]:
            self._avisar(f"resoluções com data ilegível, que sai nula, nos casos: {'; '.join(sem_data)}.")
        return pd.DataFrame(linhas, columns=self.colunas).astype({'serie_c': 'Int64'})

    def _avisar(self, mensagem: str) -> None:
        warnings.warn(f"{self._metodo}: {mensagem}", stacklevel=nivel_de_pilha_fora_do_pacote())

    def _data_da_resolucao(self, texto: str) -> str | None:
        """A data da resolução, ou ``None`` se ilegível: um rótulo com defeito não tira o caso do resultado."""
        try:
            return ler_data_por_extenso(texto)
        except ValueError as erro:
            self.logger.error(f"Resolução com data ilegível: {erro}")
            return None

    def _situacao(self, titulo: str) -> str:
        """Situação dos casos da tabela com este título."""
        simples = sem_caixa_nem_acento(titulo)
        for trecho, situacao in _SITUACOES.items():
            if trecho in simples:
                return situacao
        raise ScraperError(f"{self._metodo}: tabela desconhecida na lista de casos: {titulo!r}")

    def _parse_caso(self, tr: Tag) -> dict[str, Any]:
        """Lê a linha de um caso, menos o país e a situação, que vêm dos títulos acima dela."""
        _, nome, sentenca, resolucoes, medidas, *escritos = tr.find_all("td", recursive=False)
        url_sentenca = _link(sentenca)
        if url_sentenca is None:
            raise ValueError(f"o caso {texto_exibido(nome)!r} não tem link da sentença")
        serie_c = re.search(r"/seriec_(\d+)_", url_sentenca, re.IGNORECASE)
        urls_medidas = {texto_exibido(linha): _link(linha) for linha in medidas.find_all("tr")}
        return {
            'id_expediente': int(str(tr["id"]).rsplit("_", 1)[1]),
            'caso': texto_exibido(nome),
            'data_sentenca': ler_data_por_extenso(texto_exibido(sentenca)),
            'serie_c': int(serie_c[1]) if serie_c else None,
            'url_sentenca': url_sentenca,
            'arquivo_sentenca': None,
            'resolucoes': [
                {'data': self._data_da_resolucao(texto_exibido(a)), 'url': _endereco(str(a["href"])), 'arquivo': None}
                for a in resolucoes.select("a[href]")
            ],
            'url_medidas_cumpridas': urls_medidas.get("Declaradas cumplidas"),
            'url_medidas_pendentes': urls_medidas.get("Pendientes de cumplimiento"),
            'url_ficha': _link(nome),
            'url_escritos': _link(escritos[0]) if escritos else None,
        }

    def _filtrar(self, df: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Aplica os filtros de ``raspar()``.

        Raises:
            ValidationError: Se um país de ``pais`` não está nas listas.
        """
        fica = pd.Series(True, index=df.index)
        if (paises := _filtro(kwargs['pais'])) is not None:
            conhecidos = grafias_do_portal(df['pais'].unique())
            if fora := sorted(paises - conhecidos.keys()):
                raise ValidationError(
                    f"{self._metodo}: o país {fora[0]!r} não está nas listas da Corte"
                    f"{sugestao_parecida(fora[0], conhecidos)}. Os que estão: {', '.join(sorted(conhecidos.values()))}."
                )
            fica &= df['pais'].map(sem_caixa_nem_acento).isin(paises)
        if (casos := _filtro(kwargs['caso'])) is not None:
            fica &= df['caso'].map(sem_caixa_nem_acento).map(lambda nome: any(caso in nome for caso in casos))
        if inicio := str(kwargs['data_inicio'] or "").strip():
            fica &= df['data_sentenca'] >= inicio
        if fim := str(kwargs['data_fim'] or "").strip():
            fica &= df['data_sentenca'] <= fim
        filtrados: pd.DataFrame = df.loc[fica]
        return filtrados.reset_index(drop=True)

    def _com_pdfs(self, df: pd.DataFrame) -> pd.DataFrame:
        """Baixa os PDFs da sentença e das resoluções e põe no resultado o caminho de cada um.

        Args:
            df: Os casos, já filtrados.

        Returns:
            pd.DataFrame: Os casos com ``arquivo_sentenca`` e o ``arquivo`` de cada resolução.

        Raises:
            CaptchaError: Se o site pediu a verificação antirrobô; os já baixados ficam no cache, e a próxima
                chamada continua dali.
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.

        Warns:
            UserWarning: Se algum PDF não pôde ser baixado; o caminho dele sai nulo. Depois de
                :data:`FALHAS_SEGUIDAS` falhas seguidas do site, os que faltam não são pedidos.
        """
        arquivos: dict[str, str | None] = dict.fromkeys(
            url for caso in df.to_dict("records")
            for url in (caso['url_sentenca'], *(r['url'] for r in caso['resolucoes']))
        )
        falhas: list[str] = []
        seguidas = 0
        for feitos, url in enumerate(tqdm(arquivos, desc="Baixando PDFs"), start=1):
            try:
                caminho = self._caminho(url)
                if not caminho.is_file():
                    self._baixar_pdf(url, caminho)
                    seguidas = 0
                arquivos[url] = str(caminho)
            except (_SemPDF, APIError, requests.RequestException) as erro:
                falhas.append(f"{url} ({erro})")
                if not (isinstance(erro, _SemPDF) and erro.definitivo):
                    seguidas += 1
            if seguidas == FALHAS_SEGUIDAS:
                faltam = len(arquivos) - feitos
                falhas.append(f"o download parou depois de {seguidas} falhas seguidas, sem pedir {faltam}")
                break
        if falhas:
            self._avisar(
                f"{sum(a is None for a in arquivos.values())} de {len(arquivos)} PDFs não foram baixados: "
                f"{'; '.join(falhas)}. Repita a chamada para tentar só esses."
            )
        return df.assign(
            arquivo_sentenca=df['url_sentenca'].map(arquivos),
            resolucoes=[[{**r, 'arquivo': arquivos[r['url']]} for r in lista] for lista in df['resolucoes']],
        )

    def _caminho(self, url: str) -> Path:
        """Caminho do PDF no cache, que repete as pastas do site (``docs/supervisiones/...``).

        Raises:
            _SemPDF: Se o endereço não é do acervo da Corte.
        """
        caminho = unquote(urlsplit(url).path)
        if not url.startswith(f"{URL_CORTE}/docs/") or ".." in caminho or "\\" in caminho:
            raise _SemPDF("endereço fora do acervo da Corte", definitivo=True)
        return self.cache_path / caminho.lstrip("/")

    def _baixar_pdf(self, url: str, destino: Path) -> None:
        """Baixa o PDF para ``destino``.

        Raises:
            _SemPDF: Se o endereço não devolveu um PDF.
            CaptchaError: Se o site pediu a verificação antirrobô.
        """
        r = self._pedir(url)
        if r.status_code != 200:
            raise _SemPDF(f"HTTP {r.status_code}", definitivo=r.status_code in (404, 410))
        if b"%PDF-" not in r.content[:1024]:
            # Página HTML no lugar do PDF pode ser aviso de manutenção; outro formato (Word) é do link.
            pagina = "html" in r.headers.get("Content-Type", "").lower()
            raise _SemPDF("a resposta não é um PDF", definitivo=not pagina)
        _gravar(destino, r.content)
