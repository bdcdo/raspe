"""Docentes da pós-graduação stricto sensu, dos dados abertos da CAPES.

A CAPES publica um CSV por ano (``dadosabertos.capes.gov.br``), com uma linha por vínculo entre docente e
programa. É outro sistema que o de ``raspe.capes()``, que busca artigos no Portal de Periódicos.

Exemplo:
    >>> import raspe
    >>> df = raspe.capes_docentes().raspar(ano_inicio=2016, ano_fim=2016, area_avaliacao="direito")
    >>> df[df["ds_categoria_docente"] == "PERMANENTE"]["id_pessoa"].nunique()
"""

import csv
import os
import re
from collections.abc import Callable

import pandas as pd
import requests

from ..arquivo_scraper import ArquivoDoAno, ArquivosAnuaisScraper, contem
from ..corpo_json import exigir_json
from ..exceptions import ScraperError
from ..schemas.base import sem_caixa_nem_acento
from ..schemas.capes_docentes import InputCapesDocentes, OutputCapesDocentes

_ARQUIVO = re.compile(r".*/br-capes-colsucup-docente-(\d{4})-\d{4}-\d\d-\d\d\.csv")
# O CPF mascarado e, nos estrangeiros, o número inteiro do passaporte: ficam fora do cache e da tabela.
_DOCUMENTO = ["tp_documento_docente", "nr_documento_docente"]
# Coluna que só os arquivos de 2013 a 2016 trazem.
_SO_ATE_2016 = "ds_clientela_quadrienal_2017"


class ScraperCapesDocentes(ArquivosAnuaisScraper):
    """Docentes da pós-graduação, lidos dos arquivos anuais da CAPES.

    Regras dos arquivos, vistas em 2026-12-28:

    - Um CSV por ano, de 2013 a 2024, de 37 a 52 MB, em cp1252 (o travessão de 2024 não existe em latin-1). As 41
      colunas são as mesmas em todos os anos; até 2016 há uma a mais, ``DS_CLIENTELA_QUADRIENAL_2017``.
    - De 2004 a 2012 há um arquivo só, com 33 colunas, e 21 delas não existem nos demais. O raspador não o lê.
    - O nome do arquivo leva a data da versão. O endereço sai do catálogo do portal, num pedido por busca, com a
      data em que o arquivo mudou: a cópia do cache vale enquanto ela for a mesma.
    - O portal às vezes não responde, e o pedido seguinte volta em menos de um segundo. Por isso a espera
      esgotada conta como falha de rede e é repetida.
    """

    nome = "CAPES_DOCENTES"
    schema_entrada = InputCapesDocentes
    schema_saida = OutputCapesDocentes
    publicador = "a CAPES"
    CODIFICACAO = "cp1252"

    @property
    def api_base(self) -> str:
        return "https://dadosabertos.capes.gov.br/api/3/action/package_search"

    @staticmethod
    def _nome_da_coluna(cabecalho: str) -> str:
        """Passa o cabeçalho para minúsculas, sem o espaço que o de 2015 traz antes de ``CD_ENTIDADE_EMEC``."""
        return cabecalho.strip().lower()

    def _com_retry(
        self, enviar: Callable[[], requests.Response], max_retries: int | None = None
    ) -> requests.Response:
        """O da base, que repete também o pedido que o portal deixou sem resposta."""
        def enviar_ou_cair() -> requests.Response:
            try:
                return enviar()
            except requests.ReadTimeout as erro:
                raise requests.ConnectionError(f"o portal não respondeu: {erro}") from erro
        return super()._com_retry(enviar_ou_cair, max_retries)

    def _pedir_catalogo(self) -> requests.Response:
        """Pede ao catálogo os conjuntos de docentes, com os arquivos de cada um."""
        r = self._com_retry(lambda: self.session.get(
            self.api_base, params={"q": "title:docentes", "rows": 100}, timeout=self.timeout,
        ))
        r.raise_for_status()
        return r

    def _publicados(self) -> dict[int, ArquivoDoAno]:
        """Os CSVs anuais, pelo catálogo do portal."""
        return self._ler_catalogo(self._pedir_catalogo())

    def _ler_catalogo(self, r: requests.Response) -> dict[int, ArquivoDoAno]:
        """Lê do catálogo os CSVs anuais, com a data em que cada um mudou.

        Args:
            r: A resposta do catálogo.

        Returns:
            dict[int, ArquivoDoAno]: Ano -> arquivo, ao menos um.

        Raises:
            ScraperError: Se o catálogo não traz nenhum arquivo anual.
        """
        publicados: dict[int, ArquivoDoAno] = {}
        for conjunto in exigir_json(r, self.nome_buscador)["result"]["results"]:
            # Do mais antigo ao mais novo: se um ano tiver dois arquivos, vale o último.
            for recurso in sorted(conjunto["resources"], key=lambda recurso: recurso["last_modified"] or ""):
                if nome := _ARQUIVO.fullmatch(recurso["url"]):
                    ano = int(nome[1])
                    publicados[ano] = ArquivoDoAno(recurso["url"], recurso["last_modified"], f"docentes_{ano}.csv")
        if not publicados:
            raise ScraperError(f"{self.nome_buscador}: o catálogo não trouxe nenhum arquivo anual de docentes.")
        return publicados

    def _anos_da_busca(self, publicados: dict[int, ArquivoDoAno], **kwargs) -> range:
        """Os anos pedidos; sem ``ano_fim``, até o último publicado."""
        return range(kwargs['ano_inicio'], (kwargs.get('ano_fim') or max(publicados)) + 1)

    def _antes_de_guardar(self, path: str) -> None:
        """Refaz o CSV sem os documentos dos docentes, que assim não ficam no cache.

        Args:
            path: O CSV baixado.

        Raises:
            ScraperError: Se o arquivo não é um CSV na codificação esperada.
        """
        limpo = f"{path}.limpo"
        try:
            with (
                open(path, encoding=self.CODIFICACAO, newline="") as origem,
                open(limpo, "w", encoding=self.CODIFICACAO, newline="") as saida,
            ):
                linhas = csv.reader(origem, delimiter=";")
                cabecalho = next(linhas, [])
                ficam = [i for i, coluna in enumerate(cabecalho) if self._nome_da_coluna(coluna) not in _DOCUMENTO]
                escritor = csv.writer(saida, delimiter=";")
                escritor.writerow([cabecalho[i] for i in ficam])
                escritor.writerows([linha[i] for i in ficam] for linha in linhas if linha)
        except (UnicodeDecodeError, IndexError, csv.Error) as erro:
            raise ScraperError(
                f"{self.nome_buscador}: a CAPES devolveu um arquivo que não pôde ser lido como CSV "
                f"({type(erro).__name__}: {erro})."
            ) from erro
        os.replace(limpo, path)

    def _ajustar_colunas(self, bloco: pd.DataFrame) -> pd.DataFrame:
        """Cria, vazia, a coluna que só os arquivos até 2016 trazem, e tira os documentos do arquivo original."""
        ajustado = bloco.drop(columns=_DOCUMENTO, errors="ignore")
        return ajustado if _SO_ATE_2016 in ajustado else ajustado.assign(**{_SO_ATE_2016: None})

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta pela área, pela instituição, pela UF e pela categoria; o ano já é o do arquivo.

        Args:
            bloco: Linhas do arquivo.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        ficam = pd.Series(True, index=bloco.index)
        if area := kwargs.get('area_avaliacao'):
            ficam &= contem(bloco['nm_area_avaliacao'], area)
        if instituicao := kwargs.get('instituicao'):
            siglas = bloco['sg_entidade_ensino'].fillna("").map(sem_caixa_nem_acento)
            ficam &= (siglas == sem_caixa_nem_acento(instituicao)) | contem(
                bloco['nm_entidade_ensino'], instituicao, palavras_inteiras=True
            )
        if uf := kwargs.get('uf'):
            ficam &= bloco['sg_uf_programa'] == uf
        if categoria := kwargs.get('categoria'):
            ficam &= bloco['ds_categoria_docente'] == categoria.upper()
        filtrado: pd.DataFrame = bloco[ficam]
        return filtrado
