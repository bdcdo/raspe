"""Bases dos raspadores que leem arquivos publicados, e não uma busca.

:class:`ArquivoScraper` baixa um arquivo grande para o disco e continua o download que a conexão
cortou. :class:`ArquivosEmCacheScraper` guarda cada arquivo num cache local e só baixa de novo o que mudou no
portal. :class:`ArquivosAnuaisScraper` serve às fontes com um arquivo por ano.
"""

import contextlib
import csv
import os
import re
import shutil
import tempfile
import time
import warnings
import zipfile
import zlib
from abc import abstractmethod
from collections.abc import Callable, Iterator
from datetime import date
from pathlib import Path
from typing import IO, Any, ClassVar, Literal, NamedTuple

import pandas as pd
import requests

from .base_scraper import BaseScraper
from .exceptions import ScraperError
from .schemas.base import _dtype, sem_caixa_nem_acento
from .utils import nivel_de_pilha_fora_do_pacote

# O que não conta como texto nas pontas de uma célula: os espaços do Unicode, como no ``str.strip()``, e o
# caractere nulo.
_BRANCOS = "".join(letra for letra in map(chr, range(0x3001)) if letra.isspace()) + "\x00"
_TRACOS = str.maketrans("–—", "--")

#: O que um ZIP estragado levanta: no índice, na soma de conferência e no conteúdo comprimido.
ERROS_DE_ZIP = (zipfile.BadZipFile, zlib.error, EOFError)


class _NaoEATabela(ValueError):
    """O conteúdo não tem nenhuma coluna da tabela: é outra coisa, como uma página de bloqueio."""


# O que diz que a cópia do cache não presta, e não que a fonte mudou o formato do arquivo.
_ESTRAGADO = (_NaoEATabela, UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError, *ERROS_DE_ZIP)


class NaoPublicadoError(ScraperError):
    """A fonte respondeu 404: o arquivo não existe nela."""


def _e_html(r: requests.Response) -> bool:
    """Diz se a resposta é página HTML (o 404, manutenção), e não o arquivo."""
    return r.headers.get("Content-Type", "").startswith("text/html")


def _tamanho(caminho: str) -> int:
    """Os bytes de um arquivo; 0 se ele não existe."""
    return os.path.getsize(caminho) if os.path.exists(caminho) else 0


class ArquivoScraper(BaseScraper):
    """Base dos raspadores cujo endereço é um arquivo inteiro, sem busca nem paginação."""

    # Quem publica os arquivos, com o artigo, para as mensagens de erro.
    publicador: ClassVar[str]

    # O que uma rodada de ``max_retries`` pedidos precisa trazer para o download cortado seguir em outra. Limita
    # os pedidos a um servidor que corta sempre no começo: o maior arquivo visto tem 107 MB.
    MINIMO_POR_RODADA = 5_000_000
    # Bytes gravados por vez. Pequeno: o bloco incompleto quando a conexão cai se perde.
    BLOCO = 1 << 16

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS']:
        return 'CSV'

    @property
    def query_page_name(self) -> str:
        return ''

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """O arquivo não tem query: o endereço todo já diz o que pedir."""
        return {}

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Um arquivo é uma página só."""
        return 1

    def _baixar(self, url: str, destino: str, dica_404: str, etag_local: str = "") -> requests.Response:
        """Grava o corpo de ``url`` em ``destino``, aos pedaços.

        A Câmara, por exemplo, corta o download que passa de uns 20 segundos (``ChunkedEncodingError``). O
        pedido e a gravação vão juntos ao :meth:`_com_retry`, e cada tentativa continua o que a
        anterior gravou. Esgotadas as tentativas, começa outra rodada enquanto o arquivo
        avançar ao menos ``MINIMO_POR_RODADA`` bytes.

        Args:
            url: Endereço do arquivo.
            destino: Onde gravar.
            dica_404: O que dizer a quem pediu, se a fonte não publica o arquivo.
            etag_local: ETag da cópia que quem chama já tem. Se ainda é a do servidor, nada vem (304).

        Returns:
            requests.Response: A última resposta, já fechada: 200 ou 206, ou 304 se a cópia local vale.

        Raises:
            ScraperError: Se a fonte não publica o arquivo (404) ou devolve uma página HTML.
            requests.RequestException: Se o pedido falhar com outro erro HTTP, ou se a conexão
                cair em todas as tentativas de uma rodada que quase não avançou.
        """
        retomada: dict[str, str] = {}
        r = self._em_rodadas(
            url, lambda: self._pedir_e_gravar(url, destino, retomada, etag_local),
            lambda: _tamanho(destino) if retomada else 0, dica_404,
        )
        if _e_html(r):
            raise ScraperError(
                f"{self._metodo}: {self.publicador} devolveu uma página HTML em vez de {url} "
                "(manutenção ou bloqueio). Tente mais tarde."
            )
        return r

    def _em_rodadas(
        self, url: str, pedir: Callable[[], requests.Response], posicao: Callable[[], int], dica_404: str
    ) -> requests.Response:
        """Repete um download que continua de onde parou, uma rodada de tentativas por vez, enquanto ele avança.

        Args:
            url: Endereço do arquivo, para as mensagens.
            pedir: Pede o que falta e o grava.
            posicao: Até que byte o arquivo está gravado; sem como continuar dali, 0.
            dica_404: Ver :meth:`_baixar`.

        Returns:
            requests.Response: A última resposta, já fechada.

        Raises:
            ScraperError: Se a fonte não publica o arquivo (404).
            requests.RequestException: Se o pedido falhar com outro erro HTTP, ou se a conexão
                cair em todas as tentativas de uma rodada que quase não avançou.
        """
        while True:
            antes = posicao()
            try:
                r = self._com_retry(pedir)
                break
            except (requests.ConnectionError, requests.exceptions.ChunkedEncodingError):
                if posicao() - antes < self.MINIMO_POR_RODADA:
                    raise
                self.logger.warning(f"A conexão caiu no byte {posicao()} de {url}; continuando dali")
        if r.status_code == 404:
            raise NaoPublicadoError(
                f"{self._metodo}: {self.publicador} não publica {url} (HTTP 404). {dica_404}"
            )
        r.raise_for_status()
        return r

    def _conferir_resposta(self, r: requests.Response) -> None:
        """Levanta erro se a resposta é um bloqueio que a fonte reconhece pelos cabeçalhos; aqui, nada.

        Args:
            r: A resposta, ainda sem o corpo.
        """

    def _pedir_e_gravar(
        self, url: str, destino: str, retomada: dict[str, str], etag_local: str = ""
    ) -> requests.Response:
        """Pede o arquivo, ou o que falta dele, e grava o corpo em ``destino``; a resposta sai fechada.

        Args:
            url: Endereço do arquivo.
            destino: Onde gravar.
            retomada: O ``If-Range`` com o ETag do que já está em ``destino``, preenchido aqui para
                o pedido seguinte. Vazio, o arquivo vem do começo. Se o arquivo mudou no servidor,
                o ``If-Range`` faz vir o novo inteiro (200), e não o fim dele (206).
            etag_local: Ver :meth:`_baixar`.

        Raises:
            requests.exceptions.ChunkedEncodingError: Se o corpo veio de tamanho diferente do
                ``Content-Length``, conferido aqui para o urllib3 1.x, que não o confere, ou se
                veio um trecho que não é a continuação do gravado.
        """
        inicio = _tamanho(destino) if retomada else 0
        cabecalhos: dict[str, str] = {}
        if inicio:
            cabecalhos = {**retomada, "Range": f"bytes={inicio}-"}
        elif etag_local:
            cabecalhos = {"If-None-Match": etag_local}
        with self.session.get(url, headers=cabecalhos, timeout=self.timeout, stream=True) as r:
            self._conferir_resposta(r)
            continua = r.status_code == 206 and r.headers.get("Content-Range", "").startswith(f"bytes {inicio}-")
            if r.status_code == 416 or (r.status_code == 206 and not continua):
                retomada.clear()
                raise requests.exceptions.ChunkedEncodingError(
                    f"o servidor não continuou o arquivo do byte {inicio} (HTTP {r.status_code})"
                )
            if r.status_code not in (200, 206) or _e_html(r):
                return r
            # Com Content-Encoding, o Content-Length e o Range contam o corpo comprimido, e o iter_content entrega
            # o descomprimido. O ETag fraco (W/) não garante os mesmos bytes.
            comprimido = r.headers.get("Content-Encoding")
            etag = r.headers.get("ETag", "")
            if not continua:
                retomada.clear()
                if etag.startswith('"') and not comprimido:
                    retomada["If-Range"] = etag
            gravados = 0
            with open(destino, "ab" if continua else "wb") as f:
                for bloco in r.iter_content(chunk_size=self.BLOCO):
                    f.write(bloco)
                    gravados += len(bloco)
            anunciado = r.headers.get("Content-Length")
            if anunciado and not comprimido and gravados != int(anunciado):
                raise requests.exceptions.ChunkedEncodingError(f"vieram {gravados} de {anunciado} bytes")
            return r


class ArquivoDoAno(NamedTuple):
    """Um arquivo no portal: o de um ano, ou o da fonte que publica um só.

    Atributos:
        url: Endereço do arquivo.
        versao: O que muda quando o portal refaz o arquivo (a data dele na listagem). Sem ela, vale o
            ETag da resposta, conferido num pedido por arquivo.
        nome_local: Nome no cache, para a fonte que muda o do arquivo a cada versão; sem ele, o do endereço.
    """

    url: str
    versao: str | None = None
    nome_local: str | None = None


class ArquivosEmCacheScraper(ArquivoScraper):
    """Base das fontes que publicam CSVs inteiros, com cache local entre chamadas.

    Cada arquivo fica em ``{pasta_cache}/{nome}/``, ao lado de um ``.versao`` com a versão baixada.
    Se o portal ainda tem essa versão, a leitura sai do cache. O ``debug`` não muda o cache.

    Args:
        debug: Se True, ativa logs de depuração.
        pasta_cache: Pasta do cache; por padrão, ``~/.cache/raspe``. Pode ser apagada a qualquer momento.
    """

    nome: ClassVar[str]
    # Pasta do cache, quando várias tabelas leem os mesmos arquivos; vazia, é o nome da tabela.
    pasta_da_fonte: ClassVar[str] = ""
    CODIFICACAO: ClassVar[str] = "utf-8-sig"
    # Como o CSV usa as aspas (constante do módulo ``csv``).
    ASPAS: ClassVar[Literal[0, 3]] = csv.QUOTE_MINIMAL
    # Por quantas horas a cópia conferida pelo ETag vale sem novo pedido, na fonte que refaz os arquivos em hora certa.
    HORAS_SEM_CONFERIR: ClassVar[int] = 0
    DICA_404: ClassVar[str] = "O arquivo pode ter saído do portal."
    # Linhas lidas por vez: o filtro corta cada bloco antes de juntá-los, e o ano inteiro não fica na memória.
    LINHAS_POR_BLOCO = 50_000

    def __init__(self, debug: bool = True, pasta_cache: str | os.PathLike[str] | None = None):
        super().__init__(self.nome, debug)
        self.pasta_cache = Path(pasta_cache or Path.home() / ".cache" / "raspe").expanduser()

    @abstractmethod
    def _arquivos_da_busca(self, **kwargs) -> dict[int, ArquivoDoAno]:
        """Os arquivos que a busca lê, em ordem.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            dict[int, ArquivoDoAno]: Ano (na fonte de um arquivo só, número da versão) -> arquivo; ao menos um.
        """
        ...

    @abstractmethod
    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """As linhas de um bloco que a busca pede.

        Args:
            bloco: Linhas do arquivo, com as colunas do schema de saída, em texto.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        ...

    @staticmethod
    @abstractmethod
    def _nome_da_coluna(cabecalho: str) -> str:
        """O nome, no schema de saída, de uma coluna do cabeçalho do arquivo."""
        ...

    def _abrir(self, path: str) -> IO[bytes]:
        """Abre o CSV; a fonte que o publica num zip devolve o arquivo de dentro.

        Args:
            path: O arquivo do cache.

        Returns:
            IO[bytes]: O CSV.
        """
        return open(path, "rb")

    def _antes_de_guardar(self, path: str) -> None:
        """Muda o arquivo baixado antes de ele entrar no cache; aqui, nada.

        Args:
            path: O arquivo, ainda fora do lugar definitivo.
        """

    def _ajustar_colunas(self, bloco: pd.DataFrame) -> pd.DataFrame:
        """Tira ou completa colunas antes de o cabeçalho ser conferido; aqui, nada.

        Args:
            bloco: Linhas do arquivo, já com os nomes de :meth:`_nome_da_coluna`.

        Returns:
            pd.DataFrame: As linhas, com as colunas do schema de saída.
        """
        return bloco

    def _blocos(self, path: str) -> Iterator[pd.DataFrame]:
        """Lê o CSV, ``LINHAS_POR_BLOCO`` linhas por vez, com as colunas do schema de saída.

        Args:
            path: O arquivo baixado.

        Yields:
            pd.DataFrame: Um bloco de linhas, em texto; ao menos um, vazio se o arquivo só traz o cabeçalho.

        Raises:
            ValueError: Se o cabeçalho não é o esperado (``_NaoEATabela``, se não tem nenhuma das colunas).
        """
        with self._abrir(path) as arquivo, pd.read_csv(
            arquivo, sep=";", dtype=str, keep_default_na=False, na_values=[""], encoding=self.CODIFICACAO,
            quoting=self.ASPAS, chunksize=self.LINHAS_POR_BLOCO,
        ) as leitor:
            for bloco in leitor:
                bloco.columns = bloco.columns.map(self._nome_da_coluna)
                if not set(bloco.columns) & set(self.colunas):
                    raise _NaoEATabela(f"nenhuma coluna da tabela em {list(bloco.columns)}")
                bloco = self._ajustar_colunas(bloco)
                if sorted(bloco.columns) != sorted(self.colunas):
                    raise ValueError(f"o cabeçalho mudou: {list(bloco.columns)}")
                yield bloco

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Dá às colunas numéricas o tipo do schema de saída e tira o espaço das pontas dos textos."""
        assert self.schema_saida is not None
        tipadas: dict[str, pd.Series] = {}
        for nome, campo in self.schema_saida.model_fields.items():
            dtype = _dtype(campo.annotation)
            aparada = self._aparar(df[nome])
            tipadas[nome] = aparada if dtype is None else pd.to_numeric(aparada).astype(dtype)
        return pd.DataFrame(tipadas)

    @staticmethod
    def _aparar(coluna: pd.Series) -> pd.Series:
        """Tira das pontas o espaço e o caractere nulo, que a CGU põe na célula vazia; o texto vazio vira nulo."""
        aparada: pd.Series = coluna.astype(object).str.strip(_BRANCOS)
        com_nulo: pd.Series = aparada.where(aparada != "", None)
        return com_nulo

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Atualiza o cache dos anos pedidos e lê as linhas que passam nos filtros.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas, na ordem dos arquivos.

        Raises:
            ScraperError: Se a fonte não publica o arquivo, ou se ele não pôde ser lido como CSV.

        Warns:
            UserWarning: Se o arquivo que falta é o do ano corrente e há outros no resultado.
        """
        blocos: list[pd.DataFrame] = []
        for ano, arquivo in self._arquivos_da_busca(**kwargs).items():
            try:
                caminho = self._em_cache(arquivo)
            except NaoPublicadoError as erro:
                # Na virada do ano, o arquivo novo demora a sair, e a falta dele não derruba os anos já lidos.
                if not blocos or ano != date.today().year:
                    raise
                warnings.warn(f"{erro} O resultado não traz registros desse ano.",
                              stacklevel=nivel_de_pilha_fora_do_pacote())
                continue
            try:
                blocos += [self._tipar(self._filtrar(bloco, **kwargs)) for bloco in self._blocos(str(caminho))]
            except (ValueError, TypeError, *ERROS_DE_ZIP) as erro:
                # UnicodeDecodeError e o ParserError do pandas são ValueError; o TypeError é o do número quebrado
                # numa coluna inteira.
                if isinstance(erro, _ESTRAGADO):
                    # Sem o registro, a próxima busca baixa o arquivo de novo.
                    self._registro(caminho).unlink(missing_ok=True)
                    dica = "A próxima busca o baixa de novo."
                else:
                    # Baixá-lo de novo a cada busca daria no mesmo erro.
                    dica = "A fonte pode ter mudado o formato: atualize o raspe. Para baixar de novo, apague o arquivo."
                raise ScraperError(
                    f"{self._metodo}: {caminho} não pôde ser lido como CSV ({type(erro).__name__}: {erro}). {dica}"
                ) from erro
        # Como na busca por lista: bloco vazio só entra se todos vierem vazios.
        return pd.concat([bloco for bloco in blocos if not bloco.empty] or blocos[:1], ignore_index=True)

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê um arquivo inteiro, sem filtro.

        Args:
            path: O arquivo baixado.

        Returns:
            pd.DataFrame: As linhas, com as colunas e os tipos do schema de saída.
        """
        return self._tipar(pd.concat(self._blocos(path), ignore_index=True))

    def _em_cache(self, arquivo: ArquivoDoAno) -> Path:
        """O caminho local do arquivo, baixado agora se o cache não tem a versão do portal.

        O arquivo novo é baixado ao lado e só entra no lugar do antigo quando está inteiro.

        Args:
            arquivo: O arquivo no portal.

        Returns:
            Path: O arquivo no cache.
        """
        pasta = self.pasta_cache / (self.pasta_da_fonte or self.nome.lower())
        local = pasta / (arquivo.nome_local or arquivo.url.rsplit("/", 1)[1])
        registro = self._registro(local)
        no_cache = registro.read_text(encoding="utf-8") if local.is_file() and registro.is_file() else None
        # O registro vazio é o da cópia que veio sem ETag: vale pelas mesmas horas, e depois é baixada de novo.
        if no_cache is not None and (
            no_cache == arquivo.versao if arquivo.versao else self._conferido_ha_pouco(registro)
        ):
            self.logger.debug(f"{local.name} não mudou no portal; lendo do cache")
            return local
        pasta.mkdir(parents=True, exist_ok=True)
        self._limpar_sobras(pasta)
        # Uma pasta por download: dois processos não escrevem no mesmo arquivo, e ele nasce com a permissão
        # normal do usuário (o do mkstemp só abriria para o dono, e o cache pode ser compartilhado).
        temporaria = tempfile.mkdtemp(prefix=f"{local.name}.", suffix=".parcial", dir=pasta)
        parcial = os.path.join(temporaria, local.name)
        try:
            self.logger.info(f"Baixando {arquivo.url}")
            etag_local = "" if arquivo.versao else no_cache or ""
            r = self._baixar(arquivo.url, parcial, self.DICA_404, etag_local)
            if r.status_code == 304:
                registro.touch()
                return local
            self._antes_de_guardar(parcial)
            # Sem o registro, o arquivo não vale como cache: uma queda entre os dois passos só o baixa de novo.
            registro.unlink(missing_ok=True)
            os.replace(parcial, local)
            registro.write_text(arquivo.versao or r.headers.get("ETag", ""), encoding="utf-8")
        finally:
            shutil.rmtree(temporaria, ignore_errors=True)
        return local

    @staticmethod
    def _limpar_sobras(pasta: Path) -> None:
        """Apaga as pastas ``.parcial`` de downloads interrompidos à força há mais de um dia.

        Elas guardam o arquivo como veio do portal, antes do :meth:`_antes_de_guardar`. A mais nova pode ser de
        outro processo que ainda baixa.
        """
        for sobra in pasta.glob("*.parcial"):
            with contextlib.suppress(FileNotFoundError):  # outro processo pode apagar a mesma sobra
                if time.time() - sobra.stat().st_mtime > 24 * 3600:
                    shutil.rmtree(sobra, ignore_errors=True)

    def _conferido_ha_pouco(self, registro: Path) -> bool:
        """Diz se a cópia foi baixada ou conferida há menos de ``HORAS_SEM_CONFERIR`` horas."""
        return time.time() - registro.stat().st_mtime < self.HORAS_SEM_CONFERIR * 3600

    @staticmethod
    def _registro(local: Path) -> Path:
        """O ``.versao`` com a versão de um arquivo do cache."""
        return local.with_name(f"{local.name}.versao")


class ArquivosAnuaisScraper(ArquivosEmCacheScraper):
    """Base das fontes que publicam um CSV por ano.

    O schema de entrada traz ``data_inicio``, obrigatória, e ``data_fim``. A fonte que se busca por outro período
    sobrescreve :meth:`_anos_da_busca` e :meth:`_filtrar`, os únicos que leem as datas e a ``coluna_data``.
    """

    # Coluna do dia em que o registro entrou, em YYYY-MM-DD: o ano dela diz em que arquivo ele está.
    coluna_data: ClassVar[str]

    @abstractmethod
    def _publicados(self) -> dict[int, ArquivoDoAno]:
        """Os arquivos que a fonte publica: ano -> arquivo.

        Returns:
            dict[int, ArquivoDoAno]: Ao menos um.
        """
        ...

    def _anos_da_busca(self, publicados: dict[int, ArquivoDoAno], **kwargs) -> range:
        """Os anos pedidos; aqui, os de ``data_inicio`` a ``data_fim``, no máximo até o corrente.

        Args:
            publicados: Os arquivos da fonte, para a que vai só até o último deles.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            range: Os anos, em ordem.
        """
        hoje = date.today().isoformat()
        fim = min(kwargs.get('data_fim') or hoje, hoje)
        return range(int(kwargs['data_inicio'][:4]), int(fim[:4]) + 1)

    def _arquivos_da_busca(self, **kwargs) -> dict[int, ArquivoDoAno]:
        """Os arquivos dos anos do período, em ordem.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            dict[int, ArquivoDoAno]: Ano -> arquivo, ao menos um.

        Raises:
            ScraperError: Se nenhum ano do período tem arquivo.

        Warns:
            UserWarning: Se só parte dos anos do período tem arquivo.
        """
        publicados = self._publicados()
        anos = self._anos_da_busca(publicados, **kwargs)
        faltam = [ano for ano in anos if ano not in publicados]
        if len(faltam) == len(anos):
            raise ScraperError(
                f"{self._metodo}: {self.publicador} só publica arquivos de {min(publicados)} a "
                f"{max(publicados)}, fora do período pedido."
            )
        if faltam:
            warnings.warn(
                f"{self._metodo}: {self.publicador} não publica arquivo de {', '.join(map(str, faltam))}; o "
                "resultado não traz registros desses anos.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return {ano: publicados[ano] for ano in anos if ano in publicados}

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """As linhas de um bloco que a busca pede; aqui, as do período.

        Args:
            bloco: Linhas do arquivo, com as colunas do schema de saída, em texto.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.

        Raises:
            ValueError: Se há data fora de YYYY-MM-DD, que a comparação tiraria do resultado sem aviso.
        """
        dia = bloco[self.coluna_data]
        if not dia.str.fullmatch(r"\d{4}-\d\d-\d\d").eq(True).all():
            raise ValueError(f"há {self.coluna_data} fora do formato de data esperado")
        do_periodo: pd.DataFrame = bloco[
            (dia >= kwargs['data_inicio']) & (dia <= (kwargs.get('data_fim') or "9999-12-31"))
        ]
        return do_periodo


def contem(coluna: pd.Series, termo: str, palavras_inteiras: bool = False) -> pd.Series:
    """Diz que linhas trazem ``termo`` na coluna, sem contar caixa, acentos, espaços repetidos e tipo de traço.

    Compara cada valor distinto uma vez só: as colunas de categoria têm poucos valores em muitas linhas.

    Args:
        coluna: Coluna de texto; o nulo não casa.
        termo: O trecho procurado.
        palavras_inteiras: Se True, o trecho não casa no meio de uma palavra ("ita" em "Itajubá").

    Returns:
        pd.Series: Booleanos, no índice da coluna.
    """
    def comparavel(texto: str) -> str:
        return " ".join(sem_caixa_nem_acento(texto).translate(_TRACOS).split())

    padrao = re.escape(comparavel(termo))
    procurado = re.compile(rf"(?<!\w){padrao}(?!\w)" if palavras_inteiras else padrao)
    return coluna.isin([valor for valor in coluna.dropna().unique() if procurado.search(comparavel(valor))])
