"""Demandas de consumidores tratadas pela NIP, dos dados abertos da ANS.

A Notificação de Intermediação Preliminar (NIP) é o procedimento em que a ANS intermedeia a
reclamação do beneficiário contra a operadora do plano de saúde. A agência publica as demandas num
CSV por ano (``dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/``).

Exemplo:
    >>> import raspe
    >>> df = raspe.ans_nip().raspar(data_inicio="2013-01-01", data_fim="2018-10-31")
    >>> df = raspe.ans_nip().raspar(data_inicio="2024-01-01", operadora="unimed", assunto="reembolso")
"""

import re
import warnings
from collections.abc import Iterator
from datetime import date

import pandas as pd
import requests
from bs4 import BeautifulSoup

from ..arquivo_scraper import ArquivoDoAno, ArquivosAnuaisScraper, contem
from ..exceptions import ScraperError
from ..schemas.ans_nip import InputANSNip, OutputANSNip
from ..schemas.base import sem_caixa_nem_acento
from ..utils import nivel_de_pilha_fora_do_pacote

_ARQUIVO = re.compile(r"pda-013-demandas_dos_consumidores_nip-(\d{4})\.csv")
# A data de gravação e o tamanho na listagem, como em ``2026-12-07 08:25 11M``.
_VERSAO = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d \S+")


class ScraperANSNip(ArquivosAnuaisScraper):
    """Demandas NIP da ANS, lidas dos arquivos anuais.

    Regras dos arquivos, vistas em 2026-12-28:

    - Um CSV por ano, de 2011 a 2026, de 11 MB (2011) a 193 MB (2024), em UTF-8 e com as mesmas 27
      colunas nos anos lidos (2011 a 2018).
    - Os 16 arquivos, também os de anos fechados, têm a mesma data (7/12/2026): a ANS refaz todos
      juntos, e a contagem de um ano antigo pode mudar. De janeiro de 2013 a outubro de 2018 há
      533.957 demandas.
    - A listagem da pasta diz a data de cada arquivo. A busca faz um pedido a ela e só baixa o que
      falta no cache ou mudou.
    - Parte dos assuntos e dos municípios vem com espaço no fim, que dividiria a mesma categoria em
      duas; o raspador o tira. A idade vem como a ANS a publica, com valores impossíveis (de -184 a
      1886 entre 2013 e 2018).
    - Não há nome nem CPF, mas a combinação de município, idade, sexo e data pode identificar uma
      pessoa em município pequeno.
    """

    nome = "ANS_NIP"
    schema_entrada = InputANSNip
    schema_saida = OutputANSNip
    publicador = "a ANS"

    @property
    def api_base(self) -> str:
        return "https://dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/"

    def _arquivos_da_busca(self, **kwargs) -> list[ArquivoDoAno]:
        """Os arquivos dos anos do período, pela listagem da pasta.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            list[ArquivoDoAno]: Ao menos um.

        Raises:
            ScraperError: Se a pasta não lista os arquivos, ou se nenhum ano do período tem arquivo.

        Warns:
            UserWarning: Se só parte dos anos do período tem arquivo.
        """
        hoje = date.today().isoformat()
        fim = min(kwargs.get('data_fim') or hoje, hoje)
        anos = range(int(kwargs['data_inicio'][:4]), int(fim[:4]) + 1)
        publicados = self._ler_listagem(self._pedir_listagem().text)
        faltam = [ano for ano in anos if ano not in publicados]
        if len(faltam) == len(anos):
            raise ScraperError(
                f"{self.nome_buscador}: a ANS só publica arquivos de {min(publicados)} a {max(publicados)}, fora do "
                "período pedido."
            )
        if faltam:
            warnings.warn(
                f"{self.nome_buscador}: a ANS não publica arquivo de {', '.join(map(str, faltam))}; o resultado não "
                "traz demandas desses anos.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return [publicados[ano] for ano in anos if ano in publicados]

    def _pedir_listagem(self) -> requests.Response:
        """Pede a listagem da pasta dos arquivos."""
        r = self._com_retry(lambda: self.session.get(self.api_base, timeout=self.timeout))
        r.raise_for_status()
        return r

    def _ler_listagem(self, html: str) -> dict[int, ArquivoDoAno]:
        """Lê a listagem da pasta: ano -> arquivo, com a data em que a ANS o gravou.

        Args:
            html: A página da pasta.

        Returns:
            dict[int, ArquivoDoAno]: Ao menos um.

        Raises:
            ScraperError: Se a página não lista nenhum arquivo anual.
        """
        publicados: dict[int, ArquivoDoAno] = {}
        for linha in BeautifulSoup(html, "html.parser").find_all("tr"):
            link = linha.find("a", href=_ARQUIVO)
            # A data e o tamanho dizem se o arquivo mudou; sem a data, o cache nunca se renovaria.
            versao = " ".join(linha.get_text(" ", strip=True).split()[-3:])
            if link is None or not _VERSAO.fullmatch(versao):
                continue
            arquivo = str(link["href"])
            ano = int(arquivo[-8:-4])
            publicados[ano] = ArquivoDoAno(ano, self.api_base + arquivo, versao)
        if not publicados:
            raise ScraperError(
                f"{self.nome_buscador}: {self.api_base} não listou nenhum arquivo anual (manutenção ou layout novo)."
            )
        return publicados

    def _blocos(self, path: str) -> Iterator[pd.DataFrame]:
        """Lê o CSV, em UTF-8 e separado por ponto e vírgula, com os nomes das colunas do schema.

        Args:
            path: O arquivo baixado.

        Yields:
            pd.DataFrame: Um bloco de linhas, em texto.

        Raises:
            ValueError: Se o cabeçalho não é o esperado.
        """
        with pd.read_csv(
            path, sep=";", dtype=str, keep_default_na=False, na_values=[""], encoding="utf-8-sig",
            chunksize=self.LINHAS_POR_BLOCO,
        ) as leitor:
            for bloco in leitor:
                # O cabeçalho traz RAZÃO_SOCIAL_OPERADORA, com acento.
                bloco.columns = bloco.columns.map(sem_caixa_nem_acento)
                if list(bloco.columns) != self.colunas:
                    raise ValueError(f"o cabeçalho mudou: {list(bloco.columns)}")
                yield bloco

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta pelo período, pela operadora e pelo assunto.

        Args:
            bloco: Linhas do arquivo.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        dia = bloco['dt_abertura_demanda']
        ficam = dia >= kwargs['data_inicio']
        if fim := kwargs.get('data_fim'):
            ficam &= dia <= fim
        if operadora := kwargs.get('operadora'):
            if operadora.isdecimal():
                ficam &= bloco['registro_operadora'].str.lstrip("0") == operadora.lstrip("0")
            else:
                ficam &= contem(bloco['razao_social_operadora'], operadora)
        if assunto := kwargs.get('assunto'):
            ficam &= contem(bloco['assunto'], assunto)
        filtrado: pd.DataFrame = bloco[ficam]
        return filtrado
