"""Pedidos de acesso à informação e recursos do Fala.BR, dos dados abertos da CGU.

A CGU publica um ZIP por ano (``buscalai.cgu.gov.br/DownloadDados/DownloadDados``) em três conjuntos: os
pedidos, os recursos e reclamações e a Busca LAI, que traz só parte deles, com os textos.

Exemplo:
    >>> import raspe
    >>> cgu = raspe.scraper("cgu")
    >>> pedidos = cgu.pedidos(data_inicio="2012-01-01", data_fim="2016-12-31")
    >>> negados = pedidos[pedidos["decisao"] == "Acesso Negado"]["especificacao_decisao"].value_counts()
"""

import csv
import os
import re
import shutil
import zipfile
from collections.abc import Iterator
from datetime import date
from typing import IO, ClassVar

import pandas as pd
import requests

from ..api_scraper import nome_de_coluna
from ..arquivo_scraper import ERROS_DE_ZIP, ArquivoDoAno, ArquivosAnuaisScraper, contem
from ..exceptions import RateLimitError, ScraperError
from ..schemas.cgu import InputCGU, OutputCGUPedidos, OutputCGUPedidosTextos, OutputCGURecursos, OutputCGURecursosTextos

# As tabelas lidas, dentro dos ZIPs. Lista do que fica, e não do que sai: se a CGU mudar o nome do CSV de
# solicitantes, ele continua fora do cache.
_TABELAS = re.compile(r"\d+_(Pedidos|Recursos|Recursos_Reclamacoes)_csv_\d+\.csv")


def _em_iso(coluna: pd.Series) -> pd.Series:
    """Passa de DD/MM/YYYY para YYYY-MM-DD; o que não é data fica como está."""
    em_iso: pd.Series = coluna.str.replace(r"^(\d\d)/(\d\d)/(\d{4})$", r"\3-\2-\1", regex=True)
    return em_iso


class _TabelaCGU(ArquivosAnuaisScraper):
    """Um dos CSVs dos ZIPs anuais da CGU.

    Regras dos arquivos, vistas em 2026-12-28:

    - CSV em UTF-16, separado por ``;`` e sem aspas: a que aparece é do texto. O campo vazio traz um
      espaço ou o caractere nulo. As datas vêm em DD/MM/YYYY e saem em YYYY-MM-DD.
    - As colunas são as mesmas em todos os anos (2012 a 2026) nos pedidos e nos recursos.
    - A CGU refaz os arquivos uma vez por dia, também os de anos fechados, perto das 22h50 de Brasília. A
      cópia do cache vale por 12 horas sem novo pedido; depois, um pedido com o ETag diz se ela mudou.
    - O portal pede captcha (HTTP 405, ``x-amzn-waf-action``) depois de 22 a 41 pedidos em poucos minutos,
      e volta a responder uns 6 minutos depois. Os anos já baixados ficam no cache.
    - Cada ZIP traz também um CSV de solicitantes (nascimento, gênero, escolaridade, profissão e
      município). O raspador não o lê nem o guarda: só as tabelas lidas ficam no cache.
    """

    schema_entrada = InputCGU
    publicador = "a CGU"
    pasta_da_fonte = "cgu"
    coluna_data = "data_registro"
    CODIFICACAO = "utf-16"
    ASPAS = csv.QUOTE_NONE
    HORAS_SEM_CONFERIR = 12
    DICA_404 = (
        "O arquivo do ano corrente pode ainda não ter saído: termine o período no ano anterior, com data_fim."
    )

    # Pasta e começo do nome do ZIP, o começo do nome do CSV dentro dele e o primeiro ano publicado.
    zip_do_ano: ClassVar[str]
    membro: ClassVar[str]
    primeiro_ano: ClassVar[int] = 2012
    # O órgão que recebeu o pedido, que o filtro ``orgao`` procura.
    coluna_orgao: ClassVar[str]

    @property
    def api_base(self) -> str:
        return "https://dadosabertos-download.cgu.gov.br/FalaBR/"

    def _publicados(self) -> dict[int, ArquivoDoAno]:
        """Um arquivo por ano até o corrente: a CGU não publica uma lista que o raspador possa ler."""
        return {
            ano: ArquivoDoAno(f"{self.api_base}{self.zip_do_ano}_{ano}.zip")
            for ano in range(self.primeiro_ano, date.today().year + 1)
        }

    @staticmethod
    def _nome_da_coluna(cabecalho: str) -> str:
        """Passa para snake_case (``IdPedido`` vira ``id_pedido``)."""
        return nome_de_coluna(cabecalho)

    def _conferir_resposta(self, r: requests.Response) -> None:
        """Levanta ``RateLimitError`` se a resposta é o captcha do firewall.

        Args:
            r: A resposta, ainda sem o corpo.

        Raises:
            RateLimitError: Se o portal pediu captcha. Diferente de outros portais, aqui ele passa com espera.
        """
        if "x-amzn-waf-action" in r.headers:
            raise RateLimitError(
                f"{self._metodo}: a CGU pediu captcha em {r.url}, o que faz depois de muitos pedidos seguidos. "
                "Espere uns 10 minutos e rode a busca de novo: os anos já baixados estão no cache."
            )

    def _antes_de_guardar(self, path: str) -> None:
        """Refaz o ZIP só com as tabelas que os raspadores leem, sem os dados dos solicitantes.

        Args:
            path: O ZIP baixado.

        Raises:
            ScraperError: Se o arquivo não é um ZIP, ou se está estragado.
        """
        limpo = f"{path}.limpo"
        try:
            # Nível 1: o padrão (6) leva sete vezes mais tempo para um ZIP só um quarto menor.
            with (
                zipfile.ZipFile(path) as origem,
                zipfile.ZipFile(limpo, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as saida,
            ):
                for item in origem.infolist():
                    if _TABELAS.fullmatch(item.filename):
                        with origem.open(item) as de, saida.open(item.filename, "w", force_zip64=True) as para:
                            shutil.copyfileobj(de, para, 1 << 20)
        except ERROS_DE_ZIP as erro:
            raise ScraperError(
                f"{self._metodo}: a CGU devolveu um arquivo que não é zip ou está estragado."
            ) from erro
        os.replace(limpo, path)

    def _abrir(self, path: str) -> IO[bytes]:
        """Abre no ZIP o CSV da tabela, cujo nome começa pela data de geração (``20261227_Pedidos_csv_2012.csv``).

        Args:
            path: O ZIP do cache.

        Returns:
            IO[bytes]: O CSV.

        Raises:
            zipfile.BadZipFile: Se o arquivo não é um ZIP.
            ValueError: Se ele não traz a tabela.
        """
        with zipfile.ZipFile(path) as arquivo:
            nomes = [nome for nome in arquivo.namelist() if (m := _TABELAS.fullmatch(nome)) and m[1] == self.membro]
            if len(nomes) != 1:
                raise ValueError(f"o zip traz {len(nomes)} arquivos {self.membro}, e não um")
            return arquivo.open(nomes[0])

    def _blocos(self, path: str) -> Iterator[pd.DataFrame]:
        """Os blocos da base, com a data que o filtro lê em YYYY-MM-DD.

        Args:
            path: O ZIP do cache.

        Yields:
            pd.DataFrame: Um bloco de linhas, em texto.

        Raises:
            ValueError: Se uma data de registro não é DD/MM/YYYY: o filtro a tiraria do resultado sem aviso.
        """
        for bloco in super()._blocos(path):
            dia = _em_iso(bloco[self.coluna_data])
            if not dia.str.fullmatch(r"\d{4}-\d\d-\d\d").eq(True).all():
                raise ValueError(f"há {self.coluna_data} fora do formato DD/MM/YYYY")
            bloco[self.coluna_data] = dia
            yield bloco

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """O da base, com as outras datas em YYYY-MM-DD, convertidas só nas linhas que passaram no filtro."""
        return super()._tipar(df.assign(**{nome: _em_iso(df[nome]) for nome in ("prazo_atendimento", "data_resposta")}))

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta pelo período e pelo órgão.

        Args:
            bloco: Linhas do arquivo.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        filtrado = super()._filtrar(bloco, **kwargs)
        if orgao := kwargs.get('orgao'):
            do_orgao: pd.DataFrame = filtrado[contem(filtrado[self.coluna_orgao], orgao)]
            return do_orgao
        return filtrado


class ScraperCGUPedidos(_TabelaCGU):
    """Todos os pedidos de acesso à informação, sem os textos.

    O motivo da negativa está em ``especificacao_decisao`` em todos os anos. ``motivo_negativa_acesso`` vem vazia até
    2024 e, desde abril de 2025, traz texto livre em parte dos negados. Desde 2020 o arquivo inclui pedidos a órgãos
    estaduais e municipais: para a série federal, filtre ``esfera``.
    """

    nome = "CGU_PEDIDOS"
    schema_saida = OutputCGUPedidos
    zip_do_ano = "Arquivos_FalaBR/Pedidos_csv"
    membro = "Pedidos"
    coluna_orgao = "orgao_destinatario"


class ScraperCGURecursos(_TabelaCGU):
    """Todos os recursos e reclamações, sem os textos. O filtro ``orgao`` procura o órgão do pedido."""

    nome = "CGU_RECURSOS"
    schema_saida = OutputCGURecursos
    zip_do_ano = "Arquivos_FalaBR/Recursos_Reclamacoes_csv"
    membro = "Recursos_Reclamacoes"
    coluna_orgao = "orgao_pedido"


class ScraperCGUPedidosTextos(_TabelaCGU):
    """Os pedidos da Busca LAI, com o texto do pedido e da resposta, desde 2015.

    É parte do total (71.116 dos 102.423 pedidos de 2015), e o ZIP do ano, que serve também aos recursos, tem 48 MB em
    2015 e 92 MB em 2025. Os textos podem trazer dados pessoais que a CGU não tirou.
    """

    nome = "CGU_PEDIDOS_TEXTOS"
    schema_saida = OutputCGUPedidosTextos
    zip_do_ano = "Arquivos_FalaBR_Filtrado/Arquivos_csv"
    membro = "Pedidos"
    primeiro_ano = 2015
    coluna_orgao = "orgao_destinatario"


class ScraperCGURecursosTextos(_TabelaCGU):
    """Os recursos da Busca LAI, com o texto do recurso e da resposta, desde 2015.

    Lê o mesmo ZIP de :class:`ScraperCGUPedidosTextos`: quem já baixou um não baixa de novo para o outro.
    """

    nome = "CGU_RECURSOS_TEXTOS"
    schema_saida = OutputCGURecursosTextos
    zip_do_ano = "Arquivos_FalaBR_Filtrado/Arquivos_csv"
    membro = "Recursos"
    primeiro_ano = 2015
    coluna_orgao = "orgao_pedido"
