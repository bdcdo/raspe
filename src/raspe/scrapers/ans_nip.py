"""Demandas de consumidores tratadas pela NIP, dos dados abertos da ANS.

A Notificação de Intermediação Preliminar (NIP) é o procedimento em que a ANS intermedeia a
reclamação do beneficiário contra a operadora do plano de saúde. A agência publica as demandas num
CSV por ano (``dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/``).

Exemplo:
    >>> import raspe
    >>> ans = raspe.scraper("ans")
    >>> df = ans.nip(data_inicio="2013-01-01", data_fim="2018-10-31")
    >>> df = ans.nip(data_inicio="2024-01-01", operadora="unimed", assunto="reembolso")
"""

import re

import pandas as pd
import requests
from bs4 import BeautifulSoup

from ..arquivo_scraper import ArquivoDoAno, ArquivosAnuaisScraper, contem
from ..exceptions import ScraperError
from ..schemas.ans_nip import InputANSNip, OutputANSNip
from ..schemas.base import sem_caixa_nem_acento

_ARQUIVO = re.compile(r"pda-013-demandas_dos_consumidores_nip-\d{4}\.csv")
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
    coluna_data = "dt_abertura_demanda"

    @property
    def api_base(self) -> str:
        return "https://dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/"

    @staticmethod
    def _nome_da_coluna(cabecalho: str) -> str:
        """Passa o cabeçalho para minúsculas, sem o acento de ``RAZÃO_SOCIAL_OPERADORA``."""
        return sem_caixa_nem_acento(cabecalho)

    def _publicados(self) -> dict[int, ArquivoDoAno]:
        """Os arquivos da pasta, pela listagem dela."""
        return self._ler_listagem(self._pedir_listagem().text)

    def _pedir_listagem(self) -> requests.Response:
        """Pede a listagem da pasta dos arquivos."""
        r = self._com_retry(lambda: self.session.get(self.api_base, timeout=self.timeout))
        self._levantar_se_recusada(r)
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
            publicados[int(arquivo[-8:-4])] = ArquivoDoAno(self.api_base + arquivo, versao)
        if not publicados:
            raise ScraperError(
                f"{self._metodo}: {self.api_base} não listou nenhum arquivo anual (manutenção ou layout novo)."
            )
        return publicados

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta pelo período, pela operadora e pelo assunto.

        Args:
            bloco: Linhas do arquivo.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        do_periodo = super()._filtrar(bloco, **kwargs)
        ficam = pd.Series(True, index=do_periodo.index)
        if operadora := kwargs.get('operadora'):
            if operadora.isdecimal():
                ficam &= self._aparar(do_periodo['registro_operadora']).str.lstrip("0") == operadora.lstrip("0")
            else:
                ficam &= contem(do_periodo['razao_social_operadora'], operadora)
        if assunto := kwargs.get('assunto'):
            ficam &= contem(do_periodo['assunto'], assunto)
        filtrado: pd.DataFrame = do_periodo[ficam]
        return filtrado
