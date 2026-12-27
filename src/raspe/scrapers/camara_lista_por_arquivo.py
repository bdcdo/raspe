"""Base das tabelas da Câmara que leem os arquivos anuais quando a lista de ids é longa.

Serve a ``raspe.camara_votos()``, ``camara_orientacoes()``, ``camara_proposicoes_autores()`` e
``camara_proposicoes_temas()``. A API pede uma consulta por votação ou proposição; o arquivo
traz o ano inteiro num pedido (ver :mod:`raspe.scrapers.camara_arquivos`).
"""

from abc import abstractmethod
from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any, ClassVar

import pandas as pd
import requests

from ..api_scraper import CamaraAPIScraper
from ..base_scraper import BaseScraper
from ..exceptions import RateLimitError, ScraperError
from .camara_arquivos import ScraperCamaraArquivos


class _ListaPorArquivo(CamaraAPIScraper):
    """Lê os arquivos anuais da Câmara para uma lista longa de ids, com o mesmo resultado da API.

    Com ``MINIMO_PARA_ARQUIVO`` ids ou mais, o raspador acha o ano de um deles, lê os arquivos
    daquele ano e só pede à API o que eles não resolvem: id fora do arquivo, dos últimos dias
    ou de ano com poucos ids na lista. Se um arquivo falhar, a coleta segue pela API, com aviso
    no log.
    """

    # Abaixo disso, os pedidos do ano e dos arquivos não compensam.
    MINIMO_PARA_ARQUIVO = 20
    # Os ids que um ano precisa ter para o arquivo já lido por :meth:`_no_ano` ser usado; ``None`` é o mínimo da lista.
    MINIMO_NO_ANO: ClassVar[int | None] = None
    # A Câmara refaz os arquivos uma vez por dia: o que é mais novo vai à API.
    DIAS_FORA_DO_ARQUIVO = 2
    # Tentativas de achar um ano que compense sem sucesso, antes de deixar o resto da lista para a API.
    MAXIMO_DE_ANOS_PERDIDOS = 3

    # O parâmetro da lista, que é também a coluna do id nas tabelas, e o raspador que dá o ano de um id.
    parametro: ClassVar[str]
    raspador_de_detalhes: ClassVar[type[CamaraAPIScraper]]

    @abstractmethod
    def _ano_do_arquivo(self, detalhe: pd.Series) -> int:
        """O ano do arquivo que traz o item, pela linha de detalhes dele."""
        ...

    @abstractmethod
    def _no_ano(self, ids: list[Any], ano: int) -> pd.DataFrame:
        """As linhas dos ids pedidos no arquivo que diz o que é do ano.

        Args:
            ids: Os ids que ainda faltam.
            ano: Ano do arquivo.

        Returns:
            pd.DataFrame: Ao menos uma linha por id que está no arquivo, com o id na coluna ``parametro``.
        """
        ...

    @abstractmethod
    def _sem_recentes(self, linhas: pd.DataFrame, limite: str) -> pd.DataFrame:
        """Tira de :meth:`_no_ano` os ids registrados a partir de ``limite`` (YYYY-MM-DD)."""
        ...

    @abstractmethod
    def _ler_do_arquivo(self, linhas: pd.DataFrame, ano: int) -> Iterator[dict[Any, pd.DataFrame]]:
        """O resultado dos ids que os arquivos do ano resolvem.

        Args:
            linhas: As de :meth:`_no_ano`, sem as recentes.
            ano: Ano dos arquivos.

        Yields:
            dict: Id -> linhas, iguais às que a API daria. O que já saiu vale mesmo que um
            arquivo seguinte falhe.
        """
        ...

    def _preparar_lista(self, valores: list[Any] | tuple[Any, ...]) -> dict[Any, pd.DataFrame]:
        """Lê os arquivos de um ano por vez, enquanto a lista tiver ids bastantes para compensar.

        Args:
            valores: Os ids pedidos, sem repetição.

        Returns:
            dict: Id -> linhas, dos ids que os arquivos resolvem.

        Raises:
            RateLimitError: Se a Câmara recusar por excesso de pedidos: insistir pela API agravaria o bloqueio.
        """
        prontas: dict[Any, pd.DataFrame] = {}
        ids = list(valores)
        limite = (date.today() - timedelta(days=self.DIAS_FORA_DO_ARQUIVO)).isoformat()
        minimo_no_ano = self.MINIMO_NO_ANO or self.MINIMO_PARA_ARQUIVO
        lidos: set[int] = set()
        perdidos = 0
        while len(ids) >= self.MINIMO_PARA_ARQUIVO and perdidos < self.MAXIMO_DE_ANOS_PERDIDOS:
            # O do meio: os de outro ano e os recentes costumam estar nas pontas.
            amostra = ids.pop(len(ids) // 2)
            perdidos += 1
            try:
                detalhes = self._pedir_a(self.raspador_de_detalhes(debug=self.debug), **{self.parametro: amostra})
                ano = self._ano_do_arquivo(detalhes.iloc[0])
                if ano in lidos:
                    continue
                lidos.add(ano)
                linhas = self._no_ano([amostra, *ids], ano)
                do_ano = set(linhas[self.parametro])
                ids = [valor for valor in ids if valor not in do_ano]
                if len(do_ano) < minimo_no_ano:
                    continue
                linhas = self._sem_recentes(linhas, limite)
                if linhas[self.parametro].nunique() < minimo_no_ano:
                    continue
                antes = len(prontas)
                for resolvidas in self._ler_do_arquivo(linhas, ano):
                    prontas.update(resolvidas)
                if len(prontas) - antes >= self.MINIMO_PARA_ARQUIVO:
                    perdidos -= 1
            except RateLimitError:
                raise
            except (ScraperError, requests.RequestException, LookupError, ValueError) as e:
                self.logger.warning(
                    f"Os arquivos anuais da Câmara não serviram ({type(e).__name__}: {e}); "
                    "o que faltar será pedido à API"
                )
        return prontas

    def _por_id(self, linhas: pd.DataFrame) -> dict[Any, pd.DataFrame]:
        """Separa as linhas por id, na ordem em que estão."""
        return {
            valor: do_id.reset_index(drop=True) for valor, do_id in linhas.groupby(self.parametro, sort=False)
        }

    def _conferido(self, do_arquivo: dict[Any, pd.DataFrame], ano: int) -> dict[Any, pd.DataFrame]:
        """Pede à API o id com mais linhas e só aceita o que veio do arquivo se ele der o mesmo.

        O conteúdo e a ordem do arquivo não são documentados: a conferência acusa a mudança.

        Args:
            do_arquivo: Id -> linhas montadas do arquivo.
            ano: Ano do arquivo, para o aviso.

        Returns:
            dict: ``do_arquivo``, ou só o id conferido, com as linhas da API, se elas diferem.
        """
        if not do_arquivo:
            return {}
        conferido = max(do_arquivo, key=lambda valor: len(do_arquivo[valor]))
        da_api = self._coletar(**{self.parametro: conferido})[do_arquivo[conferido].columns]
        if da_api.equals(do_arquivo[conferido]):
            return do_arquivo
        self.logger.warning(
            f"O arquivo de {ano} difere da API em {self.parametro}={conferido}; seguindo pela API"
        )
        return {conferido: da_api}

    def _pedir_a(self, raspador: BaseScraper, **parametros: Any) -> pd.DataFrame:
        """Coleta com outro raspador da Câmara, com a sessão, o ritmo e a pasta de downloads deste."""
        for atributo in (
            'session', 'timeout', 'max_retries', 'max_retry_after', 'sleep_time', '_intervalo',
            '_download_path', '_raiz_temporaria',
        ):
            setattr(raspador, atributo, getattr(self, atributo))
        return raspador.raspar(**parametros)

    def _arquivo(self, arquivo: str, ano: int) -> pd.DataFrame:
        """Um arquivo anual da Câmara, com as colunas como texto."""
        return self._pedir_a(ScraperCamaraArquivos(debug=self.debug), arquivo=arquivo, ano=ano)
