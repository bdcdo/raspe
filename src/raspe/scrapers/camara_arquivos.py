"""Arquivos anuais da Câmara dos Deputados (``dadosabertos.camara.leg.br/arquivos``).

A Câmara publica em arquivos, por ano ou de uma vez, o que a API entrega item a item:
todas as votações e votos de um ano, todas as proposições apresentadas num ano, as
despesas da cota parlamentar (CEAP) de todos os deputados. Um arquivo é um pedido só,
o que torna estas tabelas o caminho mais rápido para séries longas.

Exemplo:
    >>> import raspe
    >>> votos = raspe.camara_arquivos().raspar(arquivo="votacoesVotos", ano=2024)
    >>> despesas = raspe.camara_arquivos().raspar(arquivo="cotas", ano=2024)
"""

import glob
import os
import re
import zipfile
from typing import Any, Literal

import pandas as pd
import requests

from ..api_scraper import nome_de_coluna
from ..base_scraper import BaseScraper
from ..exceptions import ScraperError, ValidationError
from ..schemas.camara_arquivos import ARQUIVOS, InputCamaraArquivos
from ..utils import ARQUIVOS_CAMARA, COTAS_CAMARA


def _nome(coluna: str) -> str:
    """Passa o cabeçalho do CSV para snake_case, como nas tabelas da API.

    O CSV achata objetos com ``_`` (``deputado_siglaPartido``), com ``.``
    (``localCamara.nome``) ou com os dois (``deputado_.id``); todos viram ``_``.

    Examples:
        >>> _nome("deputado_.siglaUf")
        'deputado_sigla_uf'
        >>> _nome("localCamara.nome")
        'local_camara_nome'
    """
    return nome_de_coluna(re.sub(r"_?\.", "_", coluna))


class ScraperCamaraArquivos(BaseScraper):
    """Um arquivo de dados abertos da Câmara, lido como DataFrame.

    Exceção à regra das tabelas da #29: não declara ``schema_saida``. Cada arquivo tem
    colunas próprias, e a Câmara as muda sem aviso; as colunas saem como o cabeçalho do
    CSV, em snake_case, precedidas de ``ano_arquivo`` ou ``legislatura_arquivo`` (o
    parâmetro pedido) nos arquivos separados por eles. Todas as colunas chegam como texto,
    como estão no arquivo: o raspador não adivinha tipos, para não perder zeros à esquerda
    nem transformar ``NA`` (a UF das lideranças na cota) em nulo. Célula vazia vira nulo.

    Regras dos arquivos, vistas em 2026-12-24:

    - CSV separado por ``;``, em UTF-8 com BOM, com quebras de linha dentro das aspas.
      A Câmara atualiza os arquivos todo dia.
    - Ano sem arquivo responde 404 (``votacoesVotos`` de 2000, ``votacoes`` de 2027); o
      raspador levanta ``ScraperError``, sem confundir isso com busca vazia. Cada arquivo
      começa num ano: ``votacoes`` e ``proposicoes`` têm 1990, ``votacoesVotos`` não.
    - A cota parlamentar fica em outro endereço (``camara.leg.br/cotas/Ano-{ano}.csv.zip``),
      compactada. A coluna ``cpf`` dela veio vazia em 2024; ``txt_cnpjcpf`` traz o CPF do
      fornecedor pessoa física, como a Câmara o publica.
    - Os arquivos grandes passam de 50 MB (``proposicoes`` de 2024, a cota descompactada).
      O download vai direto para o disco; com ``debug=True`` (o padrão), o arquivo fica na
      pasta de downloads.
    """

    nome = "CAMARA_ARQUIVOS"
    schema_entrada = InputCamaraArquivos

    def __init__(self, debug: bool = True):
        super().__init__(self.nome, debug)
        self.sleep_time = 0.5

    @property
    def api_base(self) -> str:
        return ARQUIVOS_CAMARA

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV']:
        return 'CSV'

    @property
    def query_page_name(self) -> str:
        return ''

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    @classmethod
    def _com_termo_busca(cls) -> bool:
        """Sem ``termo_busca``: quem diz de onde veio a linha é ``ano_arquivo`` ou ``legislatura_arquivo``."""
        return False

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros e exige o que separa o arquivo (ano ou legislatura), recusando o outro.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados.

        Raises:
            ValidationError: Se algum parâmetro for inválido, se faltar o ano ou a legislatura que o
                arquivo pede, ou se vier um que ele não pede.
        """
        kwargs = super()._validar_parametros(**kwargs)
        arquivo = kwargs['arquivo']
        pede = ARQUIVOS[arquivo]
        for parametro, valor in (('ano', kwargs.get('ano')), ('legislatura', kwargs.get('legislatura'))):
            if parametro == pede and valor is None:
                problema = f"é separado por {parametro}: informe {parametro}"
            elif parametro != pede and valor is not None:
                problema = "não é separado" if pede is None else f"é separado por {pede}, não"
                problema += f" por {parametro}"
            else:
                continue
            raise ValidationError(f"{type(self).__name__}.raspar(): o arquivo {arquivo!r} {problema}.")
        return kwargs

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """O arquivo não tem query: o endereço todo sai de :meth:`url`."""
        return {}

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Um arquivo é uma página só."""
        return 1

    @staticmethod
    def url(arquivo: str, ano: int | None = None, legislatura: int | None = None) -> str:
        """Endereço do CSV de um arquivo.

        Args:
            arquivo: Nome do arquivo, uma chave de :data:`raspe.schemas.camara_arquivos.ARQUIVOS`.
            ano: Ano, nos arquivos anuais.
            legislatura: Legislatura, em ``orgaosDeputados``.

        Returns:
            str: O endereço.
        """
        if arquivo == 'cotas':
            return f"{COTAS_CAMARA}/Ano-{ano}.csv.zip"
        sufixo = {'ano': f"-{ano}", 'legislatura': f"-L{legislatura}", None: ""}[ARQUIVOS[arquivo]]
        return f"{ARQUIVOS_CAMARA}/{arquivo}/csv/{arquivo}{sufixo}.csv"

    def _download_data(self, **kwargs) -> str:
        """Baixa o arquivo para uma pasta nova e, se vier compactado, extrai o CSV.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            str: A pasta, com um CSV.

        Raises:
            ScraperError: Se a Câmara não publica o arquivo (404) ou se o zip não traz CSV.
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.
            APIError: Se o erro de servidor (5xx) persistir após todas as tentativas.
            requests.RequestException: Se o pedido falhar com outro erro HTTP ou de rede.
        """
        url = self.url(kwargs['arquivo'], kwargs.get('ano'), kwargs.get('legislatura'))
        pasta = self._create_download_dir()
        destino = os.path.join(pasta, url.rsplit("/", 1)[1])
        try:
            self._baixar(url, destino)
            if destino.endswith(".zip"):
                self._extrair_csv(destino, pasta)
        except BaseException:
            self._apagar_sem_debug(pasta)
            raise
        return pasta

    def _baixar(self, url: str, destino: str) -> None:
        """Grava o corpo de ``url`` em ``destino``, aos pedaços, e recomeça se a conexão cair no meio.

        O :meth:`_com_retry` cobre o pedido, mas não o corpo: num arquivo de dezenas de MB, a
        Câmara às vezes fecha a conexão antes do fim (``ChunkedEncodingError``, visto ao vivo
        em ``votacoesVotos`` de 2024). O download recomeça do zero, até ``max_retries`` vezes.

        Raises:
            ScraperError: Se a Câmara não publica o arquivo (404).
            requests.RequestException: Se o pedido falhar com outro erro HTTP, ou se a conexão
                cair em todas as tentativas.
        """
        for tentativa in range(1, self.max_retries + 1):
            r = self._com_retry(lambda: self.session.get(url, timeout=self.timeout, stream=True))
            if r.status_code == 404:
                raise ScraperError(
                    f"{self.nome_buscador}: a Câmara não publica {url} (HTTP 404). Os arquivos anuais só existem "
                    "para os anos com registros, a partir do primeiro ano de cada arquivo."
                )
            r.raise_for_status()
            try:
                with open(destino, "wb") as f:
                    for bloco in r.iter_content(chunk_size=1 << 20):
                        f.write(bloco)
                return
            except (requests.exceptions.ChunkedEncodingError, requests.ConnectionError) as erro:
                if tentativa == self.max_retries:
                    raise
                self.logger.warning(
                    f"A conexão caiu no meio do arquivo ({type(erro).__name__}); recomeçando "
                    f"(tentativa {tentativa + 1}/{self.max_retries})"
                )

    def _extrair_csv(self, zip_: str, pasta: str) -> None:
        """Extrai o CSV do zip para ``pasta`` e apaga o zip.

        Raises:
            ScraperError: Se o arquivo não é zip ou não traz um CSV só.
        """
        try:
            with zipfile.ZipFile(zip_) as z:
                csvs = [nome for nome in z.namelist() if nome.endswith(".csv")]
                if len(csvs) != 1:
                    raise ScraperError(f"{self.nome_buscador}: o zip da Câmara traz {len(csvs)} CSVs, e não um.")
                with z.open(csvs[0]) as origem, open(os.path.join(pasta, os.path.basename(csvs[0])), "wb") as f:
                    while bloco := origem.read(1 << 20):
                        f.write(bloco)
        except zipfile.BadZipFile as erro:
            raise ScraperError(f"{self.nome_buscador}: a Câmara devolveu um arquivo que não é zip.") from erro
        os.remove(zip_)

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Baixa e lê o arquivo e põe na frente a coluna do ano ou da legislatura pedida.

        Lê o CSV direto, e não por ``_parse_data``: arquivo só com cabeçalho é busca vazia,
        e não página que deixou de render linhas.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas do arquivo.

        Raises:
            ScraperError: Os de :meth:`_download_data`, e se o arquivo baixado não for CSV.
        """
        pasta = self._download_data(**kwargs)
        try:
            (caminho,) = glob.glob(os.path.join(pasta, "*.csv"))
            df = self._parse_page(caminho)
        except ValueError as erro:
            # UnicodeDecodeError e o ParserError do pandas são ValueError.
            raise ScraperError(
                f"{self.nome_buscador}: o arquivo baixado não pôde ser lido como CSV "
                f"({type(erro).__name__}: {erro}). {self._onde_ficam_os_arquivos(pasta)}"
            ) from erro
        finally:
            self._apagar_sem_debug(pasta)
        valores = {'ano': kwargs.get('ano'), 'legislatura': kwargs.get('legislatura')}
        parametro = ARQUIVOS[kwargs['arquivo']]
        if parametro is not None:
            df.insert(0, f"{parametro}_arquivo", valores[parametro])
        return df

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê o CSV, com todas as colunas como texto e os nomes em snake_case.

        Args:
            path: O CSV baixado.

        Returns:
            pd.DataFrame: As linhas do arquivo; sem linhas, só as colunas.

        Raises:
            ValueError: Se o arquivo não é um CSV da Câmara (página HTML, bytes que não são UTF-8).
        """
        with open(path, encoding="utf-8-sig") as f:
            inicio = f.read(1)
        if inicio == "<":
            raise ValueError("o servidor devolveu HTML, e não o CSV")
        df = pd.read_csv(path, sep=";", dtype=str, keep_default_na=False, na_values=[""], encoding="utf-8-sig")
        return df.rename(columns=_nome)
