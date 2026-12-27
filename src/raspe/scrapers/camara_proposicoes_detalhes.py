"""Tabelas por proposição da Câmara dos Deputados pela API oficial de Dados Abertos.

Cinco tabelas, que se cruzam com ``raspe.camara_proposicoes()`` pela coluna
``id_proposicao`` (o ``id`` da lista):

- ``raspe.camara_proposicoes_detalhes()``: os detalhes e o status atual;
- ``raspe.camara_proposicoes_autores()``: os autores;
- ``raspe.camara_proposicoes_relacionadas()``: as proposições relacionadas
  (pareceres, requerimentos, apensadas...);
- ``raspe.camara_proposicoes_temas()``: as áreas temáticas;
- ``raspe.camara_proposicoes_tramitacoes()``: o histórico de tramitação.

As votações de uma proposição estão em ``raspe.camara_votacoes().raspar(id_proposicao=...)``.

Regras da API, vistas ao vivo em 2026-12-23:

- As cinco rotas devolvem tudo numa resposta e respondem 400 a ``itens``.
  Proposição inexistente responde 404.
- ``/tramitacoes`` sem data traz o histórico inteiro: as 368 tramitações da
  PEC 45/2019 somam as 254 de 2019 e as 114 de 2020 em diante. As datas contam
  dias inteiros: 66 em 06/07/2023 e 17 em 07/07/2023 dão as 83 dos dois dias.
  ``sequencia`` repete e pula números (363 sequências distintas nas 368).
- ``/relacionadas`` manda ``codTipo``, ``numero`` e ``ano`` como texto.

Exemplo:
    >>> import raspe
    >>> proposicoes = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", ano=2020)
    >>> autores = raspe.camara_proposicoes_autores().raspar(id_proposicao=list(proposicoes["id"]))
"""

import unicodedata
from collections.abc import Iterator
from typing import Any

import pandas as pd

from ..api_scraper import FILTROS_DE_DATA, CamaraAPIScraper, Rota
from ..schemas.camara_proposicoes_detalhes import (
    InputCamaraPorProposicao,
    InputCamaraTramitacoes,
    OutputCamaraProposicoesAutores,
    OutputCamaraProposicoesDetalhes,
    OutputCamaraProposicoesRelacionadas,
    OutputCamaraProposicoesTemas,
    OutputCamaraProposicoesTramitacoes,
)
from .camara_lista_por_arquivo import _ListaPorArquivo
from .camara_proposicoes import ScraperCamaraProposicoes


class ScraperCamaraProposicoesDetalhes(CamaraAPIScraper):
    """Detalhes de proposições da Câmara (``/proposicoes/{id}``), uma linha por proposição."""

    nome = "CAMARA_PROPOSICOES_DETALHES"
    schema_entrada = InputCamaraPorProposicao
    schema_saida = OutputCamaraProposicoesDetalhes
    rotas = {'id_proposicao': Rota("/proposicoes/{id}")}


class _PorProposicaoComArquivo(_ListaPorArquivo):
    """Base das tabelas por proposição que leem os arquivos anuais (ver :class:`_ListaPorArquivo`)."""

    schema_entrada = InputCamaraPorProposicao
    parametro = 'id_proposicao'
    raspador_de_detalhes = ScraperCamaraProposicoesDetalhes

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        # Dia -> menor id apresentado desde ele: a lista de vários anos o pede uma vez só.
        self._primeira_recente: dict[str, float] = {}

    def _ano_do_arquivo(self, detalhe: pd.Series) -> int:
        """O ano da proposição ou, na que não tem (parecer, emenda de Plenário), o da apresentação.

        O projeto do Senado de 2020 que chegou à Câmara em 2026 está nos arquivos de 2020.
        """
        return int(detalhe['ano']) or int(detalhe['data_apresentacao'][:4])

    def _sem_recentes(self, linhas: pd.DataFrame, limite: str) -> pd.DataFrame:
        """Tira as proposições apresentadas de ``limite`` em diante.

        Os arquivos de autores e de temas não trazem a data. O id cresce com a apresentação, e a
        lista da API, que sai por id, dá na primeira linha o menor deles.
        """
        if limite not in self._primeira_recente:
            recentes = self._pedir_a(
                ScraperCamaraProposicoes(debug=self.debug), data_inicio=limite, paginas=range(1, 2)
            )
            self._primeira_recente[limite] = float("inf") if recentes.empty else int(recentes['id'].min())
        antigas: pd.DataFrame = linhas[linhas['id_proposicao'] < self._primeira_recente[limite]]
        return antigas

    def _autores(self, ids: list[int], ano: int) -> pd.DataFrame:
        """As linhas de ``proposicoesAutores`` das proposições pedidas.

        Toda proposição do ano está nele: as 8.735 com tema em 2020 e as de 2023 também estão.
        """
        autores = self._arquivo('proposicoesAutores', ano)
        autores['id_proposicao'] = autores['id_proposicao'].astype(int)
        pedidos: pd.DataFrame = autores[autores['id_proposicao'].isin(ids)]
        return pedidos


def _ordem_alfabetica(nomes: pd.Series) -> pd.Series:
    """A chave com que a API ordena os autores: sem acento nem diferença de caixa.

    Examples:
        >>> _ordem_alfabetica(pd.Series(["Átila Lira"])).tolist()
        ['atila lira']
    """
    return nomes.map(
        lambda nome: "".join(c for c in unicodedata.normalize("NFKD", nome) if not unicodedata.combining(c)).casefold(),
        na_action='ignore',
    )


class ScraperCamaraProposicoesAutores(_PorProposicaoComArquivo):
    """Autores de proposições da Câmara (``/proposicoes/{id}/autores``).

    A lista longa sai do arquivo ``proposicoesAutores``, com os mesmos campos. Comparadas 20
    proposições de 2020 e 2023 com a API, em 2026-12-27, a diferença foi o endereço de quem
    assina como ``Senador(a)``: nulo no arquivo, preenchido ou vazio na API. Essas proposições
    (5% das de 2020) vão à API.
    """

    nome = "CAMARA_PROPOSICOES_AUTORES"
    schema_saida = OutputCamaraProposicoesAutores
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/autores")}

    def _no_ano(self, ids: list[int], ano: int) -> pd.DataFrame:
        """Os autores das proposições pedidas, um por linha."""
        return self._autores(ids, ano)

    def _ler_do_arquivo(self, linhas: pd.DataFrame, ano: int) -> Iterator[dict[int, pd.DataFrame]]:
        """Os autores de cada proposição, na ordem alfabética da API.

        Args:
            linhas: Os autores das proposições pedidas.
            ano: Ano do arquivo.

        Yields:
            dict: Proposição -> autores. Ficam de fora, para a API, a proposição com autor sem
            endereço ou sem nome e a que tem dois autores de mesmo nome, cuja ordem o arquivo não diz.
        """
        autores = linhas.rename(columns={
            'uri_autor': 'uri', 'nome_autor': 'nome', 'cod_tipo_autor': 'cod_tipo', 'tipo_autor': 'tipo',
        }).assign(chave=lambda df: _ordem_alfabetica(df['nome']))
        incertas = autores[['uri', 'nome']].isna().any(axis=1) | autores.duplicated(['id_proposicao', 'chave'])
        autores = autores[~autores['id_proposicao'].isin(autores.loc[incertas, 'id_proposicao'])]
        autores = self._tipar(autores.sort_values('chave')[OutputCamaraProposicoesAutores.colunas()])
        yield self._conferido(_por_proposicao(autores), ano)


class ScraperCamaraProposicoesRelacionadas(CamaraAPIScraper):
    """Proposições relacionadas a proposições da Câmara (``/proposicoes/{id}/relacionadas``)."""

    nome = "CAMARA_PROPOSICOES_RELACIONADAS"
    schema_entrada = InputCamaraPorProposicao
    schema_saida = OutputCamaraProposicoesRelacionadas
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/relacionadas")}


class ScraperCamaraProposicoesTemas(_PorProposicaoComArquivo):
    """Áreas temáticas de proposições da Câmara (``/proposicoes/{id}/temas``).

    A lista longa sai do arquivo ``proposicoesTemas``, igual à API, inclusive na ordem, em 20
    proposições de 2020 e 2023 (visto em 2026-12-27). Ele só traz a proposição com tema (8.735
    das 29.780 de 2020): a que falta é tida como sem tema só se estiver em
    ``proposicoesAutores`` do mesmo ano.
    """

    nome = "CAMARA_PROPOSICOES_TEMAS"
    schema_saida = OutputCamaraProposicoesTemas
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/temas")}

    def _no_ano(self, ids: list[int], ano: int) -> pd.DataFrame:
        """Os temas das proposições pedidas e, se faltarem muitas, uma linha sem tema por proposição que não os tem."""
        temas = self._arquivo('proposicoesTemas', ano)
        temas['id_proposicao'] = temas['uri_proposicao'].str.rsplit("/", n=1).str[-1].astype(int)
        pedidos: pd.DataFrame = temas[temas['id_proposicao'].isin(ids)]
        faltam = list(set(ids) - set(pedidos['id_proposicao']))
        if len(faltam) < self.MINIMO_PARA_ARQUIVO:
            return pedidos
        sem_tema = self._autores(faltam, ano)[['id_proposicao']].drop_duplicates()
        juntas: pd.DataFrame = pd.concat([pedidos, sem_tema])
        return juntas

    def _ler_do_arquivo(self, linhas: pd.DataFrame, ano: int) -> Iterator[dict[int, pd.DataFrame]]:
        """Os temas de cada proposição, na ordem do arquivo, que é a da API.

        Args:
            linhas: As de :meth:`_no_ano`, sem as recentes.
            ano: Ano do arquivo.

        Yields:
            dict: Proposição -> temas, sem linhas na que não os tem.
        """
        sem_tema = linhas['cod_tema'].isna()
        temas = _por_proposicao(self._tipar(linhas.loc[~sem_tema, OutputCamaraProposicoesTemas.colunas()]))
        vazias = dict.fromkeys(linhas.loc[sem_tema, 'id_proposicao'].tolist(), self._resultado_da_lista_vazia())
        yield self._conferido({**temas, **vazias}, ano)


def _por_proposicao(linhas: pd.DataFrame) -> dict[Any, pd.DataFrame]:
    """Separa as linhas por proposição, na ordem em que estão."""
    return {
        id_proposicao: dela.reset_index(drop=True)
        for id_proposicao, dela in linhas.groupby('id_proposicao', sort=False)
    }


class ScraperCamaraProposicoesTramitacoes(CamaraAPIScraper):
    """Tramitações de proposições da Câmara (``/proposicoes/{id}/tramitacoes``), com filtro de período opcional."""

    nome = "CAMARA_PROPOSICOES_TRAMITACOES"
    schema_entrada = InputCamaraTramitacoes
    schema_saida = OutputCamaraProposicoesTramitacoes
    rotas = {'id_proposicao': Rota("/proposicoes/{id}/tramitacoes", filtros=FILTROS_DE_DATA)}
