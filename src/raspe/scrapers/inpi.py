"""Pedidos de patente e de marca, dos microdados do INPI (BADEPI).

A Base de Dados de Propriedade Intelectual sai uma vez por ano, com um ZIP por tipo de ativo
(``www.gov.br/inpi/pt-br/inpi-data/dados-e-series-temporais/badepi``). Cada tabela do ZIP é um raspador, e
``no_pedido`` liga umas às outras.

Exemplo:
    >>> import raspe
    >>> pedidos = raspe.inpi_patentes().raspar(ano_inicio=2010, ano_fim=2013)
    >>> pedidos["ano"].value_counts()
    >>> clube = raspe.inpi_marcas_depositantes().raspar(nome="sociedade esportiva palmeiras")
    >>> marcas = raspe.inpi_marcas().raspar(no_pedido=clube["no_pedido"].tolist())
"""

import codecs
import csv
import io
import os
import re
import shutil
import tempfile
import warnings
import zipfile
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path
from typing import IO, Any, ClassVar

import pandas as pd
import requests
from bs4 import BeautifulSoup

from ..arquivo_scraper import ERROS_DE_ZIP, ArquivoDoAno, ArquivosEmCacheScraper, contem
from ..exceptions import ScraperError
from ..schemas.inpi import (
    InputINPI,
    InputINPIDepositos,
    InputINPIDespachos,
    InputINPIMarcasClasses,
    InputINPIPatentesIPC,
    InputINPIPessoas,
    OutputINPIDepositantes,
    OutputINPIInventores,
    OutputINPIMarcas,
    OutputINPIMarcasClasses,
    OutputINPIMarcasDespachos,
    OutputINPIPatentes,
    OutputINPIPatentesDespachos,
    OutputINPIPatentesIPC,
    OutputINPIPatentesPCT,
    OutputINPIPatentesPrioridades,
)
from ..utils import nivel_de_pilha_fora_do_pacote

_VERSAO = re.compile(r"BADEPI em sua versão (\d+)[.\d]*")
_DRIVE = re.compile(r"https://inpidrive\.inpi\.gov\.br/index\.php/s/\w+")
# O fim do ZIP que traz o índice dele, com folga: o de patentes, o maior, tem menos de 1 KB.
_FIM_DO_ZIP = 65_536
_CNPJ = re.compile(r"[0-9A-Z]{12}[0-9]{2}")
_PESOS_DO_CNPJ = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def _um_de(coluna: pd.Series, pedidos: object) -> pd.Series:
    """Diz que linhas trazem na coluna o valor pedido, ou um deles, se o schema recebeu uma lista."""
    valores: Collection[object] = pedidos if isinstance(pedidos, frozenset) else (pedidos,)
    achados: pd.Series = coluna.str.strip().isin({str(valor) for valor in valores})
    return achados


def _so(bloco: pd.DataFrame, ficam: pd.Series) -> pd.DataFrame:
    """As linhas de ``bloco`` marcadas em ``ficam``."""
    cortado: pd.DataFrame = bloco[ficam]
    return cortado


def _e_cnpj(documento: str) -> bool:
    """Diz se é um CNPJ, também o alfanumérico: o CPF completado com zeros não fecha os dígitos verificadores."""
    if not _CNPJ.fullmatch(documento) or not documento.strip("0"):
        return False
    for tamanho in (12, 13):
        soma = sum((ord(letra) - 48) * peso for letra, peso in zip(documento[:tamanho], _PESOS_DO_CNPJ[-tamanho:]))
        if soma * 10 % 11 % 10 != int(documento[tamanho]):
            return False
    return True


@dataclass
class _Trecho:
    """A faixa de bytes que falta baixar; sem ``inicio``, são os últimos ``fim`` bytes do arquivo."""

    inicio: int | None
    fim: int

    def __str__(self) -> str:
        return f"bytes={'' if self.inicio is None else self.inicio}-{self.fim}"


class _TabelaBADEPI(ArquivosEmCacheScraper):
    """Uma das tabelas dos ZIPs da BADEPI.

    Regras dos arquivos, vistas em 2026-12-28, na versão 12:

    - Só entram pedidos que chegaram ao INPI de 2000 a 2025. A contagem de depósitos por ano sai certa; a de
      concessões nos primeiros anos e o tempo até a concessão saem menores que os reais, porque faltam os
      pedidos anteriores.
    - O ZIP de patentes tem 129 MB, e o de marcas, 359 MB. O servidor aceita ``Range``: o raspador lê o índice, no
      fim do ZIP, e baixa só a tabela pedida (de 3 a 146 MB), em dois pedidos.
    - O endereço dos ZIPs sai da página da BADEPI, pedida no máximo uma vez por dia. O servidor não informa data nem
      ETag: a cópia do cache vale enquanto a página trouxer a mesma versão e o mesmo endereço.
    - CSV em cp1252, menos os despachos e as prioridades de patentes, em UTF-8. As datas trazem a hora, que sai.
    - O CPF vem mascarado, e às vezes na linha de pessoa jurídica. O raspador só deixa entrar no cache o CNPJ.
    """

    schema_entrada = InputINPI
    publicador = "o INPI"
    pasta_da_fonte = "inpi"
    CODIFICACAO = "cp1252"
    HORAS_SEM_CONFERIR = 24
    DICA_404 = "O INPI pode ter trocado o endereço: rode a busca de novo, que ela relê a página da BADEPI."

    # Nome do ZIP na página da BADEPI, e o fim do nome do CSV dentro dele.
    ativo: ClassVar[str]
    tabela: ClassVar[str]

    @property
    def api_base(self) -> str:
        return "https://www.gov.br/inpi/pt-br/inpi-data/dados-e-series-temporais/badepi"

    @property
    def _pagina(self) -> Path:
        """A cópia local da página da BADEPI, que serve a todas as tabelas."""
        return self.pasta_cache / self.pasta_da_fonte / "badepi.html"

    @staticmethod
    def _nome_da_coluna(cabecalho: str) -> str:
        """Passa o cabeçalho para minúsculas."""
        return cabecalho.lower()

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """O da base; a lista vazia não traz nenhuma linha, sem pedido.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        if frozenset() in kwargs.values():
            return self._resultado_da_lista_vazia()
        return super()._coletar(**kwargs)

    def _pedir_pagina(self) -> requests.Response:
        """Pede a página da BADEPI."""
        r = self._com_retry(lambda: self.session.get(self.api_base, timeout=self.timeout))
        r.raise_for_status()
        return r

    def _arquivos_da_busca(self, **kwargs) -> dict[int, ArquivoDoAno]:
        """O ZIP do ativo, pela página da BADEPI."""
        if self._pagina.is_file() and self._conferido_ha_pouco(self._pagina):
            try:
                return self._ler_pagina(self._pagina.read_bytes())
            except ScraperError:
                self.logger.warning(f"{self._pagina} não traz o arquivo de {self.ativo}; pedindo a página de novo")
        corpo = self._pedir_pagina().content
        # Lida antes de gravar: a página de manutenção não fica no cache.
        arquivos = self._ler_pagina(corpo)
        self._pagina.parent.mkdir(parents=True, exist_ok=True)
        # Gravada ao lado e trocada de uma vez: outro processo não lê a página pela metade.
        with tempfile.TemporaryDirectory(suffix=".parcial", dir=self._pagina.parent) as pasta:
            nova = Path(pasta) / self._pagina.name
            nova.write_bytes(corpo)
            nova.replace(self._pagina)
        return arquivos

    def _ler_pagina(self, html: bytes) -> dict[int, ArquivoDoAno]:
        """Lê da página o endereço do ZIP e a versão da base.

        Args:
            html: A página da BADEPI.

        Returns:
            dict[int, ArquivoDoAno]: Número da versão -> ZIP.

        Raises:
            ScraperError: Se a página não traz a versão ou o ZIP do ativo.
        """
        soup = BeautifulSoup(html, "html.parser")
        versao = _VERSAO.search(" ".join(soup.get_text(" ").split()))
        enderecos = [str(a["href"]) for a in soup.find_all("a", href=_DRIVE) if a.get_text(strip=True) == self.ativo]
        if versao is None or not enderecos:
            raise ScraperError(
                f"{self.nome_buscador}: {self.api_base} não trouxe a versão da base ou o arquivo de {self.ativo} "
                "(manutenção ou layout novo)."
            )
        url = f"{enderecos[0]}/download"
        return {int(versao[1]): ArquivoDoAno(url, f"{versao[0]} {url}", f"{self.tabela}.zip")}

    def _baixar(self, url: str, destino: str, dica_404: str, etag_local: str = "") -> requests.Response:
        """Baixa do ZIP só o índice e a tabela, cada um no seu lugar num arquivo do tamanho do ZIP.

        O resto do arquivo fica em branco, e o ``zipfile`` o abre como se fosse o ZIP inteiro.

        Args:
            url: Endereço do ZIP.
            destino: Onde gravar.
            dica_404: O que dizer a quem pediu, se o INPI não publica o arquivo.
            etag_local: Sem uso: o servidor não manda ETag.

        Returns:
            requests.Response: A última resposta, já fechada.

        Raises:
            ScraperError: Se o INPI não publica o arquivo, não manda o trecho pedido, ou se ele não é um ZIP com a
                tabela.
            requests.RequestException: Se o pedido falhar com outro erro HTTP ou de rede.
        """
        self._baixar_trecho(url, destino, _Trecho(None, _FIM_DO_ZIP), dica_404)
        try:
            with zipfile.ZipFile(destino) as z:
                inicio = self._membro(z).header_offset
                fim = min((i.header_offset for i in z.infolist() if i.header_offset > inicio), default=z.start_dir)
        except (*ERROS_DE_ZIP, ValueError) as erro:
            raise ScraperError(
                f"{self.nome_buscador}: {url} não é um zip com a tabela {self.tabela} ({erro})."
            ) from erro
        return self._baixar_trecho(url, destino, _Trecho(inicio, fim - 1), dica_404)

    def _membro(self, z: zipfile.ZipFile) -> zipfile.ZipInfo:
        """O CSV da tabela no ZIP, cujo nome começa pela versão (``badepiv12_ptn_deposito.csv``).

        Raises:
            ValueError: Se o ZIP não o traz.
        """
        achados = [item for item in z.infolist() if item.filename.endswith(f"_{self.tabela}.csv")]
        if len(achados) != 1:
            raise ValueError(f"o zip traz {len(achados)} arquivos {self.tabela}, e não um")
        return achados[0]

    def _baixar_trecho(self, url: str, destino: str, trecho: _Trecho, dica_404: str) -> requests.Response:
        """Grava um trecho de ``url`` na mesma posição em ``destino``.

        Como no ``_baixar`` da base, a tentativa seguinte continua do último byte gravado, e começa outra rodada
        enquanto a anterior avançar ao menos ``MINIMO_POR_RODADA`` bytes. Sem ETag, quem acusa o arquivo trocado no
        meio é a soma de conferência do ZIP.

        Args:
            url: Endereço do arquivo.
            destino: Onde gravar; é criado, com o tamanho do arquivo inteiro, se não existe.
            trecho: A faixa de bytes; o começo dela anda com o que foi gravado.
            dica_404: Ver :meth:`_baixar`.

        Returns:
            requests.Response: A última resposta, já fechada.

        Raises:
            ScraperError: Se o INPI não publica o arquivo ou não manda o trecho.
            requests.RequestException: Se o pedido falhar com outro erro HTTP ou de rede.
        """
        while True:
            antes = trecho.inicio
            try:
                r = self._com_retry(lambda: self._pedir_trecho(url, destino, trecho))
                break
            except self.FALHAS_DE_REDE:
                if antes is None or trecho.inicio is None or trecho.inicio - antes < self.MINIMO_POR_RODADA:
                    raise
                self.logger.warning(f"A conexão caiu no byte {trecho.inicio} de {url}; continuando dali")
        if r.status_code == 404:
            # O endereço pode ter mudado depois que a página foi guardada.
            self._pagina.unlink(missing_ok=True)
            raise ScraperError(f"{self.nome_buscador}: {self.publicador} não publica {url} (HTTP 404). {dica_404}")
        r.raise_for_status()
        return r

    def _pedir_trecho(self, url: str, destino: str, trecho: _Trecho) -> requests.Response:
        """Faz o pedido de :meth:`_baixar_trecho` e grava o corpo.

        Raises:
            ScraperError: Se a resposta é de sucesso, mas não é o trecho pedido.
            requests.exceptions.ChunkedEncodingError: Se vieram menos bytes que o anunciado, o que o urllib3 1.x não
                confere.
        """
        cabecalhos = {"Range": str(trecho), "Accept-Encoding": "identity"}
        with self.session.get(url, headers=cabecalhos, timeout=self.timeout, stream=True) as r:
            if r.status_code >= 400:
                return r
            faixa = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", ""))
            if r.status_code != 206 or faixa is None or trecho.inicio not in (None, int(faixa[1])):
                raise ScraperError(
                    f"{self.nome_buscador}: {self.publicador} não devolveu o trecho pedido de {url} "
                    f"(HTTP {r.status_code}; manutenção ou bloqueio). Tente mais tarde."
                )
            posicao, ultimo, tamanho = map(int, faixa.groups())
            with open(destino, "r+b" if os.path.exists(destino) else "w+b") as f:
                f.truncate(tamanho)
                f.seek(posicao)
                for bloco in r.iter_content(chunk_size=self.BLOCO):
                    f.write(bloco)
                    posicao += len(bloco)
                    if trecho.inicio is not None:
                        trecho.inicio = posicao
            if posicao != ultimo + 1:
                raise requests.exceptions.ChunkedEncodingError(f"faltaram {ultimo + 1 - posicao} bytes de {url}")
            return r

    def _antes_de_guardar(self, path: str) -> None:
        """Troca o ZIP em branco por um só com a tabela, sem os documentos de pessoas físicas.

        Args:
            path: O arquivo de :meth:`_baixar`.

        Raises:
            ScraperError: Se a tabela está estragada, ou se o cabeçalho ou a codificação mudou.
        """
        limpo = f"{path}.limpo"
        try:
            # Nível 1: o padrão (6) leva várias vezes mais tempo para um arquivo pouco menor.
            with (
                zipfile.ZipFile(path) as z,
                zipfile.ZipFile(limpo, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as novo,
            ):
                membro = self._membro(z)
                if self.CODIFICACAO != "utf-8":
                    with z.open(membro) as de:
                        self._conferir_codificacao(de)
                with z.open(membro) as de, novo.open(membro.filename, "w", force_zip64=True) as para:
                    self._copiar(de, para)
        except (*ERROS_DE_ZIP, ValueError, csv.Error) as erro:
            raise ScraperError(
                f"{self.nome_buscador}: a tabela {self.tabela} não pôde ser lida ({type(erro).__name__}: {erro})."
            ) from erro
        os.replace(limpo, path)

    def _conferir_codificacao(self, csv_do_inpi: IO[bytes]) -> None:
        """Confere que o CSV não passou de cp1252 para UTF-8: os acentos sairiam trocados, sem erro.

        Args:
            csv_do_inpi: O CSV da tabela.

        Raises:
            ValueError: Se ele está em UTF-8.
        """
        decodificador = codecs.getincrementaldecoder("utf-8")()
        acentos = False
        try:
            while bloco := csv_do_inpi.read(1 << 20):
                acentos |= not decodificador.decode(bloco).isascii()
        except UnicodeDecodeError:
            return
        if acentos:
            raise ValueError(f"a codificação mudou de {self.CODIFICACAO} para UTF-8")

    def _copiar(self, de: IO[bytes], para: IO[bytes]) -> None:
        """Copia o CSV para o cache; aqui, como veio.

        Args:
            de: O CSV do INPI.
            para: O CSV do cache.
        """
        shutil.copyfileobj(de, para, 1 << 20)

    def _abrir(self, path: str) -> IO[bytes]:
        """Abre o CSV da tabela no ZIP.

        Args:
            path: O ZIP do cache.

        Returns:
            IO[bytes]: O CSV.

        Raises:
            zipfile.BadZipFile: Se o arquivo não é um ZIP.
            ValueError: Se ele não traz a tabela.
        """
        with zipfile.ZipFile(path) as z:
            return z.open(self._membro(z))

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta pelo número do pedido.

        Args:
            bloco: Linhas da tabela.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        if pedidos := kwargs.get('no_pedido'):
            return _so(bloco, _um_de(bloco['no_pedido'], pedidos))
        return bloco

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """O da base, com as datas (``2000-09-01 17:00:00.000``) sem a hora."""
        return super()._tipar(df.assign(**{nome: df[nome].str[:10] for nome in df.columns if nome.startswith("dt_")}))


class _Depositos(_TabelaBADEPI):
    """A tabela de pedidos de um ativo."""

    schema_entrada = InputINPIDepositos
    coluna_titulo: ClassVar[str]

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta também pelo ano de entrada no INPI e pelo título."""
        bloco = super()._filtrar(bloco, **kwargs)
        if ano_inicio := kwargs.get('ano_inicio'):
            bloco = _so(bloco, bloco['ano'] >= str(ano_inicio))
        if ano_fim := kwargs.get('ano_fim'):
            bloco = _so(bloco, bloco['ano'] <= str(ano_fim))
        if titulo := kwargs.get('titulo'):
            bloco = _so(bloco, contem(bloco[self.coluna_titulo], titulo))
        return bloco


class _Pessoas(_TabelaBADEPI):
    """A tabela de depositantes ou de inventores."""

    schema_entrada = InputINPIPessoas

    def _ajustar_colunas(self, bloco: pd.DataFrame) -> pd.DataFrame:
        """Chama a coluna do documento de ``no_cnpj`` ou, nos inventores, em que ela vem vazia, a tira."""
        ajustado = bloco.rename(columns={"no_cnpj_cpf": "no_cnpj"})
        return ajustado if "no_cnpj" in self.colunas else ajustado.drop(columns="no_cnpj", errors="ignore")

    def _copiar(self, de: IO[bytes], para: IO[bytes]) -> None:
        """Copia o CSV sem os documentos que não são CNPJ de pessoa jurídica.

        Args:
            de: O CSV do INPI.
            para: O CSV do cache.

        Raises:
            ValueError: Se há coluna desconhecida, que pode ser o documento com outro nome.
        """
        with (
            io.TextIOWrapper(de, self.CODIFICACAO, newline="") as origem,
            io.TextIOWrapper(para, self.CODIFICACAO, newline="") as saida,
        ):
            linhas = csv.reader(origem, delimiter=";")
            cabecalho = next(linhas, [])
            nomes = [self._nome_da_coluna(coluna) for coluna in cabecalho]
            if sorted(nomes) != sorted({*self.colunas, "no_cnpj_cpf"} - {"no_cnpj"}):
                raise ValueError(f"o cabeçalho mudou: {nomes}")
            documento = nomes.index("no_cnpj_cpf")
            tipo = nomes.index("cd_tipo_pfpj") if "cd_tipo_pfpj" in nomes else None
            escritor = csv.writer(saida, delimiter=";")
            escritor.writerow(cabecalho)
            for linha in filter(None, linhas):
                if len(linha) != len(nomes):
                    raise ValueError(f"a linha {linhas.line_num} tem {len(linha)} campos, e não {len(nomes)}")
                if tipo is None or linha[tipo] == "F" or not _e_cnpj(linha[documento].strip()):
                    linha[documento] = ""
                escritor.writerow(linha)

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta também pelo nome e pela UF."""
        bloco = super()._filtrar(bloco, **kwargs)
        if uf := kwargs.get('uf'):
            bloco = _so(bloco, _um_de(bloco['cd_uf_pfpj'], uf))
        if nome := kwargs.get('nome'):
            bloco = _so(bloco, contem(bloco['nm_complet_pfpj'], nome))
        return bloco


class _Despachos(_TabelaBADEPI):
    """A tabela de despachos publicados na RPI sobre os pedidos de um ativo."""

    schema_entrada = InputINPIDespachos

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta também pela data da revista e pelo código do despacho."""
        bloco = super()._filtrar(bloco, **kwargs)
        if data_inicio := str(kwargs.get('data_inicio') or '').strip():
            bloco = _so(bloco, bloco['dt_publicacao'].str[:10] >= data_inicio)
        if data_fim := str(kwargs.get('data_fim') or '').strip():
            bloco = _so(bloco, bloco['dt_publicacao'].str[:10] <= data_fim)
        if codigo := kwargs.get('codigo_despacho'):
            bloco = _so(bloco, _um_de(bloco['cd_despach_rpi'], codigo))
        return bloco


class ScraperINPIPatentes(_Depositos):
    """Pedidos de patente que chegaram ao INPI desde 2000 (702.128 na versão 12)."""

    nome = "INPI_PATENTES"
    schema_saida = OutputINPIPatentes
    ativo = "Patentes"
    tabela = "ptn_deposito"
    coluna_titulo = "nm_titulo_patente"


class ScraperINPIPatentesDepositantes(_Pessoas):
    """Depositantes dos pedidos de patente (861.190 linhas na versão 12)."""

    nome = "INPI_PATENTES_DEPOSITANTES"
    schema_saida = OutputINPIDepositantes
    ativo = "Patentes"
    tabela = "ptn_depositante"


class ScraperINPIPatentesInventores(_Pessoas):
    """Inventores dos pedidos de patente (2.013.924 linhas na versão 12): são pessoas físicas, com o nome."""

    nome = "INPI_PATENTES_INVENTORES"
    schema_saida = OutputINPIInventores
    ativo = "Patentes"
    tabela = "ptn_inventor"


class ScraperINPIPatentesDespachos(_Despachos):
    """Despachos dos pedidos de patente (3.875.859 linhas na versão 12), como a concessão, de código 16.1."""

    nome = "INPI_PATENTES_DESPACHOS"
    schema_saida = OutputINPIPatentesDespachos
    ativo = "Patentes"
    tabela = "ptn_despacho"
    CODIFICACAO = "utf-8"
    CONCESSAO = "16.1"

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """O da base, com um aviso a quem pede as concessões.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.

        Warns:
            UserWarning: Se a busca pede o código da concessão.
        """
        codigos: Any = kwargs.get('codigo_despacho') or ()
        if codigos == self.CONCESSAO or (isinstance(codigos, frozenset) and self.CONCESSAO in codigos):
            warnings.warn(
                f"{self.nome_buscador}: a base só tem pedidos que chegaram ao INPI desde 2000. O número de concessões "
                "por ano e o tempo até a concessão saem menores que os reais, sobretudo nos primeiros anos.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return super()._coletar(**kwargs)


class ScraperINPIPatentesIPC(_TabelaBADEPI):
    """Classificações internacionais (IPC) dos pedidos de patente (1.842.931 linhas na versão 12)."""

    nome = "INPI_PATENTES_IPC"
    schema_entrada = InputINPIPatentesIPC
    schema_saida = OutputINPIPatentesIPC
    ativo = "Patentes"
    tabela = "ptn_ipc_campo_tec"

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta também pelo começo do código da IPC."""
        bloco = super()._filtrar(bloco, **kwargs)
        if ipc := kwargs.get('ipc'):
            bloco = _so(bloco, bloco['cd_classif'].str.startswith(ipc, na=False))
        return bloco


class ScraperINPIPatentesPCT(_TabelaBADEPI):
    """Pedidos de patente do PCT (281.840 linhas na versão 12), só os da numeração de 2012 em diante."""

    nome = "INPI_PATENTES_PCT"
    schema_saida = OutputINPIPatentesPCT
    ativo = "Patentes"
    tabela = "ptn_pct"


class ScraperINPIPatentesPrioridades(_TabelaBADEPI):
    """Prioridades dos pedidos de patente (387.410 linhas na versão 12), só os da numeração de 2012 em diante.

    A coluna ``DT_PEDIDO_ORIGEM``, que seria a data da prioridade, repete o número do pedido de origem em todas as
    linhas. O raspador a deixa fora.
    """

    nome = "INPI_PATENTES_PRIORIDADES"
    schema_saida = OutputINPIPatentesPrioridades
    ativo = "Patentes"
    tabela = "ptn_prioridade"
    CODIFICACAO = "utf-8"

    def _ajustar_colunas(self, bloco: pd.DataFrame) -> pd.DataFrame:
        """Tira a coluna da data, que não traz data."""
        return bloco.drop(columns="dt_pedido_origem", errors="ignore")


class ScraperINPIMarcas(_Depositos):
    """Pedidos de registro de marca que chegaram ao INPI desde 2000 (5.150.897 na versão 12)."""

    nome = "INPI_MARCAS"
    schema_saida = OutputINPIMarcas
    ativo = "Marcas"
    tabela = "mrc_deposito"
    coluna_titulo = "nm_titulo_marca"


class ScraperINPIMarcasDepositantes(_Pessoas):
    """Depositantes dos pedidos de marca (5.207.702 linhas na versão 12)."""

    nome = "INPI_MARCAS_DEPOSITANTES"
    schema_saida = OutputINPIDepositantes
    ativo = "Marcas"
    tabela = "mrc_depositante"


class ScraperINPIMarcasDespachos(_Despachos):
    """Despachos dos pedidos de marca: 1 GB de texto, lido em partes."""

    nome = "INPI_MARCAS_DESPACHOS"
    schema_saida = OutputINPIMarcasDespachos
    ativo = "Marcas"
    tabela = "mrc_despacho"


class ScraperINPIMarcasClasses(_TabelaBADEPI):
    """Classes de Nice dos pedidos de marca (5.281.356 linhas na versão 12)."""

    nome = "INPI_MARCAS_CLASSES"
    schema_entrada = InputINPIMarcasClasses
    schema_saida = OutputINPIMarcasClasses
    ativo = "Marcas"
    tabela = "mrc_classes"

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta também pela classe de Nice."""
        bloco = super()._filtrar(bloco, **kwargs)
        if classes := kwargs.get('classe_nice'):
            bloco = _so(bloco, _um_de(bloco['cd_classe_nice'], classes))
        return bloco
