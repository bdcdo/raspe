"""Votações da Câmara dos Deputados pela API oficial de Dados Abertos.

Quatro tabelas, que se cruzam pela coluna ``id_votacao`` (ou ``id`` em
``camara_votacoes()``):

- ``raspe.camara_votacoes()``: a lista de votações, por período, proposição,
  órgão ou evento;
- ``raspe.camara_votacoes_detalhes()``: os detalhes de cada votação;
- ``raspe.camara_votos()``: como cada deputado votou, nas votações nominais;
- ``raspe.camara_orientacoes()``: a orientação de cada partido ou bloco.

Exemplo:
    >>> import raspe
    >>> votacoes = raspe.camara_votacoes().raspar(id_proposicao=2239462)
    >>> votos = raspe.camara_votos().raspar(id_votacao=list(votacoes["id"]))
"""

from abc import abstractmethod
from collections.abc import Iterator
from datetime import date, timedelta

import pandas as pd
import requests

from ..api_scraper import FILTROS_DE_DATA, ORDEM_POR_ID, CamaraAPIScraper, Rota
from ..base_scraper import BaseScraper
from ..exceptions import RateLimitError, ScraperError
from ..schemas.camara_votacoes import (
    InputCamaraPorVotacao,
    InputCamaraVotacoes,
    OutputCamaraOrientacoes,
    OutputCamaraVotacoes,
    OutputCamaraVotacoesDetalhes,
    OutputCamaraVotos,
)
from .camara_arquivos import ScraperCamaraArquivos
from .camara_deputados import ScraperCamaraListaDeputados, legislaturas_do_ano


class ScraperCamaraVotacoes(CamaraAPIScraper):
    """Lista de votações da Câmara, por período, proposição, órgão ou evento.

    Regras da API, vistas ao vivo em 2026-12-23:

    - ``/votacoes`` sem data devolve só os últimos meses; só com ``dataInicio``,
      cerca de três meses a partir dela. Com as duas datas, a mensagem de erro
      diz "não pode ser maior que 3 meses", mas a API aceitou de 01/01 a 30/04/2024
      e recusou (400) de 01/01 a 01/05/2024. O raspador exige ``data_inicio`` (sem
      ``data_fim``, vai até hoje) e divide o período em janelas de três meses, que
      com o dia a mais do item abaixo ficam dentro do limite.
    - ``/votacoes?idProposicao=`` não acha as votações de uma proposição (0 para
      a PEC 45/2019, que tem 111); o sub-recurso ``/proposicoes/{id}/votacoes``
      acha. O mesmo vale para órgão e evento: os filtros por id usam os sub-recursos.
    - ``/orgaos/{id}/votacoes`` sem data devolve só o ano corrente, e as duas
      datas precisam cair no mesmo ano. O raspador exige ``data_inicio`` e faz uma
      consulta por ano.
    - Nas duas rotas com data, ``dataFim`` deixa de fora quase todas as votações
      do próprio dia (``dataInicio=dataFim=2024-03-13`` traz 1 das 90 do dia; as
      votações de 2024-01-01 a 2024-03-31 somam 962 numa consulta e 956 em três
      consultas mensais). O raspador pede até o dia seguinte e corta pela coluna
      ``data`` (ver ``Rota.coluna_data``).
    - ``/proposicoes/{id}/votacoes`` e ``/eventos/{id}/votacoes`` devolvem tudo
      numa resposta, sem paginação nem filtro de data.
    """

    nome = "CAMARA_VOTACOES"
    schema_entrada = InputCamaraVotacoes
    schema_saida = OutputCamaraVotacoes
    coluna_id = 'id'
    # ORDEM_POR_ID: o id é único, e a mesma consulta pagina sempre igual. Votação registrada durante a
    # coleta pode cair no meio (o id começa pelo da proposição) e deslocar as páginas; a base tira a repetida
    # e avisa quando os ids distintos não batem com o total (ver APIScraper._download_data).
    rotas = {
        None: Rota(
            "/votacoes", paginada=True, filtros=FILTROS_DE_DATA, fixos=ORDEM_POR_ID, meses_por_consulta=3,
            exige_periodo=True, coluna_data='data',
        ),
        'id_proposicao': Rota("/proposicoes/{id}/votacoes"),
        'id_orgao': Rota(
            "/orgaos/{id}/votacoes", paginada=True, filtros=FILTROS_DE_DATA, fixos=ORDEM_POR_ID, calendario='ano',
            exige_periodo=True, coluna_data='data',
        ),
        'id_evento': Rota("/eventos/{id}/votacoes"),
    }


class ScraperCamaraVotacoesDetalhes(CamaraAPIScraper):
    """Detalhes de votações da Câmara (``/votacoes/{id}``), uma linha por votação."""

    nome = "CAMARA_VOTACOES_DETALHES"
    schema_entrada = InputCamaraPorVotacao
    schema_saida = OutputCamaraVotacoesDetalhes
    rotas = {'id_votacao': Rota("/votacoes/{id}")}


class _PorVotacaoComArquivo(CamaraAPIScraper):
    """Base das tabelas por votação que leem os arquivos anuais da Câmara quando a lista de ids é longa.

    A API pede uma consulta por votação, e quase todas são simbólicas, sem votos nem
    orientações: em 2024 são 10.372 votações, 448 com votos (visto em 2026-12-27). Com
    ``MINIMO_PARA_ARQUIVO`` ids ou mais, o raspador acha o ano de uma votação, lê os
    arquivos daquele ano (os de ``raspe.camara_arquivos()``) e só pede à API o que eles não
    resolvem: votação fora do arquivo, dos últimos dias ou de ano com poucos ids na lista. Se
    um arquivo falhar, a coleta segue pela API, com aviso no log. O resultado é o mesmo.
    """

    schema_entrada = InputCamaraPorVotacao

    # Abaixo disso, a consulta do ano e a lista de votações dele (6 MB em 2024) não compensam.
    MINIMO_PARA_ARQUIVO = 20
    # A Câmara refaz os arquivos uma vez por dia: as votações mais novas vão à API.
    DIAS_FORA_DO_ARQUIVO = 2
    # Tentativas de achar um ano que compense sem sucesso, antes de deixar o resto da lista para a API.
    MAXIMO_DE_ANOS_PERDIDOS = 3

    @abstractmethod
    def _ler_do_arquivo(self, votacoes: pd.DataFrame, ano: int) -> Iterator[dict[str, pd.DataFrame]]:
        """As linhas das votações que os arquivos do ano resolvem.

        Args:
            votacoes: As votações pedidas que estão no arquivo ``votacoes`` do ano.
            ano: Ano dos arquivos.

        Yields:
            dict: Votação -> linhas, iguais às que a API daria. O que já saiu vale mesmo que
            um arquivo seguinte falhe.
        """
        ...

    def _preparar_lista(self, valores: list[str] | tuple[str, ...]) -> dict[str, pd.DataFrame]:
        """Lê os arquivos de um ano por vez, enquanto a lista tiver ids bastantes para compensar.

        Args:
            valores: As votações pedidas, sem repetição.

        Returns:
            dict: Votação -> linhas, das votações que os arquivos resolvem.

        Raises:
            RateLimitError: Se a Câmara recusar por excesso de pedidos: insistir pela API agravaria o bloqueio.
        """
        prontas: dict[str, pd.DataFrame] = {}
        ids = list(valores)
        limite = (date.today() - timedelta(days=self.DIAS_FORA_DO_ARQUIVO)).isoformat()
        lidos: set[int] = set()
        perdidos = 0
        while len(ids) >= self.MINIMO_PARA_ARQUIVO and perdidos < self.MAXIMO_DE_ANOS_PERDIDOS:
            # A do meio: as votações de outro ano e as recentes costumam estar nas pontas.
            amostra = ids.pop(len(ids) // 2)
            perdidos += 1
            try:
                detalhe = self._pedir_a(ScraperCamaraVotacoesDetalhes(debug=self.debug), id_votacao=amostra)
                ano = int(detalhe['data'].iloc[0][:4])
                if ano in lidos:
                    continue
                lidos.add(ano)
                votacoes = self._arquivo('votacoes', ano)
                votacoes = votacoes[votacoes['id'].isin([amostra, *ids])]
                do_ano = set(votacoes['id'])
                ids = [id_votacao for id_votacao in ids if id_votacao not in do_ano]
                votacoes = votacoes[votacoes['data'].lt(limite)]
                if len(votacoes) < self.MINIMO_PARA_ARQUIVO:
                    continue
                for linhas in self._ler_do_arquivo(votacoes, ano):
                    prontas.update(linhas)
                perdidos -= 1
            except RateLimitError:
                raise
            except (ScraperError, requests.RequestException, LookupError, ValueError) as e:
                self.logger.warning(
                    f"Os arquivos anuais da Câmara não serviram ({type(e).__name__}: {e}); "
                    "o que faltar será pedido à API"
                )
        return prontas

    def _pedir_a(self, raspador: BaseScraper, **parametros: str | int) -> pd.DataFrame:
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


class ScraperCamaraVotos(_PorVotacaoComArquivo):
    """Votos de cada deputado nas votações nominais da Câmara (``/votacoes/{id}/votos``).

    Votação simbólica não tem votos registrados: a API devolve lista vazia.

    O arquivo ``votacoesVotos`` traz os mesmos campos da API, menos o e-mail, que ela dá só a
    quem está na legislatura atual, igual ao da lista de deputados (505 de 505 numa comparação
    com votações de 2021, em 2026-12-27). A API ordena os votos do mais novo para o mais antigo
    e, no empate, pelo id do deputado. Como nada disso é documentado, a maior votação lida do
    arquivo vai também à API, e o arquivo de votos só é usado se der as mesmas linhas.
    """

    # O arquivo de votos é grande (39 MB em 2024, 107 MB em 2021): com menos nominais, a API é mais rápida.
    MINIMO_DE_NOMINAIS = 50

    nome = "CAMARA_VOTOS"
    schema_saida = OutputCamaraVotos
    rotas = {'id_votacao': Rota("/votacoes/{id}/votos")}

    def _ler_do_arquivo(self, votacoes: pd.DataFrame, ano: int) -> Iterator[dict[str, pd.DataFrame]]:
        """As simbólicas, sem linhas, e as nominais, se forem bastantes para compensar o arquivo de votos.

        Args:
            votacoes: As votações pedidas que estão no arquivo ``votacoes`` do ano.
            ano: Ano dos arquivos.

        Yields:
            dict: Votação -> votos. Ficam de fora, para a API, a nominal cujos votos não somam a
            contagem (a secreta não tem votos no arquivo) e, se a votação conferida der diferente,
            as demais nominais.
        """
        contagem = votacoes.set_index('id')[['votos_sim', 'votos_nao', 'votos_outros']].astype(int).sum(axis=1)
        nominais = contagem[contagem > 0]
        # Contagem zero é votação sem votos: nenhuma tinha linhas em votacoesVotos em 2009 nem em 2024.
        yield dict.fromkeys(contagem.index.difference(nominais.index), self._resultado_da_lista_vazia())
        if len(nominais) < self.MINIMO_DE_NOMINAIS:
            return

        votos = self._arquivo('votacoesVotos', ano)
        votos = votos[votos['id_votacao'].isin(nominais.index)].rename(
            columns={'voto': 'tipo_voto', 'data_hora_voto': 'data_registro_voto'}
        )
        votos['deputado_id'] = votos['deputado_id'].astype(int)
        votos['deputado_email'] = votos['deputado_id'].map(self._emails())
        votos = self._tipar(votos[OutputCamaraVotos.colunas()]).sort_values(
            ['data_registro_voto', 'deputado_id'], ascending=[False, True]
        )
        do_arquivo = {
            str(id_votacao): linhas.reset_index(drop=True)
            for id_votacao, linhas in votos.groupby('id_votacao', sort=False)
            if len(linhas) == nominais[id_votacao]
        }
        if not do_arquivo:
            return
        conferida = max(do_arquivo, key=lambda id_votacao: len(do_arquivo[id_votacao]))
        da_api = self._coletar(id_votacao=conferida)[OutputCamaraVotos.colunas()]
        if da_api.equals(do_arquivo[conferida]):
            yield do_arquivo
            return
        self.logger.warning(f"O arquivo de votos de {ano} difere da API na votação {conferida}; seguindo pela API")
        yield {conferida: da_api}

    def _emails(self) -> pd.Series:
        """O e-mail dos deputados da legislatura atual, pelo id."""
        # A legislatura começa em 1º de fevereiro: em janeiro, 31 dias antes de hoje ainda é o ano anterior.
        legislatura = legislaturas_do_ano((date.today() - timedelta(days=31)).year).split(",")[-1]
        deputados = self._pedir_a(ScraperCamaraListaDeputados(debug=self.debug), id_legislatura=int(legislatura))
        emails: pd.Series = deputados.drop_duplicates('id', keep='last').set_index('id')['email']
        return emails


class ScraperCamaraOrientacoes(_PorVotacaoComArquivo):
    """Orientação de voto das lideranças nas votações da Câmara (``/votacoes/{id}/orientacoes``).

    O arquivo ``votacoesOrientacoes`` não traz o tipo nem o código da liderança: serve só para
    saber que votações têm orientação (442 em 2024), e a API é consultada só para elas.
    """

    nome = "CAMARA_ORIENTACOES"
    schema_saida = OutputCamaraOrientacoes
    rotas = {'id_votacao': Rota("/votacoes/{id}/orientacoes")}

    def _ler_do_arquivo(self, votacoes: pd.DataFrame, ano: int) -> Iterator[dict[str, pd.DataFrame]]:
        """As votações sem orientação, sem linhas; as demais ficam para a API.

        Args:
            votacoes: As votações pedidas que estão no arquivo ``votacoes`` do ano.
            ano: Ano dos arquivos.

        Yields:
            dict: Votação -> nenhuma linha.
        """
        orientadas = set(self._arquivo('votacoesOrientacoes', ano)['id_votacao'])
        yield dict.fromkeys(set(votacoes['id']) - orientadas, self._resultado_da_lista_vazia())
