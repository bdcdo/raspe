"""Legislaturas, líderes e Mesa Diretora da Câmara dos Deputados pela API oficial de Dados Abertos.

Três tabelas:

- ``camara.legislaturas()``: as legislaturas, com início e fim (``/legislaturas``, ``/legislaturas/{id}``);
- ``camara.lideres()``: líderes, vice-líderes e representantes de cada legislatura;
- ``camara.mesa()``: os deputados da Mesa Diretora de cada legislatura.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/legislaturas`` traz as 57, da mais recente para a mais antiga; o raspador
  pede por ``id`` crescente. Com ``data``, só a legislatura em curso no dia.
- ``/legislaturas/{id}/lideres`` só tem dados da 52ª em diante (0 nas anteriores)
  e não aceita ordenação: a 57ª tem 3.157 linhas, uma por cargo e período. O
  cadastro repete linhas inteiras (15 na 57ª, 35 na 56ª), em geral na mesma
  página e na mesma ordem a cada coleta; o raspador as tira depois de conferir o
  total, que conta as linhas como vieram. Sem id nem ordenação, a conferência não
  pega uma troca de posição entre páginas, se a lista mudar durante a coleta.
- ``/legislaturas/{id}/mesa`` também só tem dados da 52ª em diante (visto da 47ª à 57ª
  em 2026-12-27; a 51ª sai do arquivo ``legislaturasMesas``) e responde
  400 a ``itens``. As datas da documentação filtram pelo início no cargo, e não
  pelo período no cargo (só ``dataFim`` dá vazio), e ficam de fora: a tabela
  traz a Mesa da legislatura inteira.
- Legislatura inexistente responde 404 nos detalhes e na Mesa, e lista vazia nos líderes.

Exemplo:
    >>> import raspe
    >>> camara = raspe.scraper("camara")
    >>> lideres = camara.lideres(id_legislatura=57)
    >>> mesa = camara.mesa(id_legislatura=[56, 57])
"""

import warnings
from typing import Any, ClassVar

import pandas as pd

from ..api_scraper import ORDEM_POR_ID, CamaraAPIScraper, Rota
from ..exceptions import ScraperError
from ..schemas.camara_legislaturas import (
    InputCamaraLegislaturas,
    InputCamaraPorLegislatura,
    OutputCamaraLegislaturas,
    OutputCamaraLideres,
    OutputCamaraMesa,
)
from ..utils import nivel_de_pilha_fora_do_pacote
from .camara_arquivos import ScraperCamaraArquivos


class ScraperCamaraLegislaturas(CamaraAPIScraper):
    """Legislaturas da Câmara (``/legislaturas``, ``/legislaturas/{id}``)."""

    nome = "CAMARA_LEGISLATURAS"
    coluna_id = 'id'
    schema_entrada = InputCamaraLegislaturas
    schema_saida = OutputCamaraLegislaturas
    rotas = {
        None: Rota("/legislaturas", paginada=True, fixos=ORDEM_POR_ID, filtros={'data': 'data'}),
        'id_legislatura': Rota("/legislaturas/{id}"),
    }


class ScraperCamaraLideres(CamaraAPIScraper):
    """Líderes, vice-líderes e representantes de uma legislatura (``/legislaturas/{id}/lideres``)."""

    nome = "CAMARA_LIDERES"
    schema_entrada = InputCamaraPorLegislatura
    schema_saida = OutputCamaraLideres
    rotas = {'id_legislatura': Rota("/legislaturas/{id}/lideres", paginada=True)}

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a legislatura e tira as linhas que o cadastro repete inteiras.

        Args:
            **kwargs: Parâmetros já validados, com um valor só em cada id.

        Returns:
            pd.DataFrame: Uma linha por líder, cargo e período.
        """
        return super()._coletar(**kwargs).drop_duplicates(ignore_index=True)


# Coluna da tabela -> coluna do arquivo ``legislaturasMesas``, que não traz as demais.
_COLUNAS_DO_ARQUIVO = {
    'id': 'id_deputado',
    'uri': 'uri_deputado',
    'nome': 'nome_deputado',
    'sigla_partido': 'sigla_partido',
    'sigla_uf': 'sigla_uf',
    'data_inicio': 'data_inicio',
    'data_fim': 'data_fim',
    'titulo': 'cargo',
}
# Os códigos que a API dá aos cargos, os mesmos em todas as legislaturas; o arquivo só traz o nome.
_CODIGO_DO_CARGO = {
    "Presidente": 1,
    "1º Vice-Presidente": 2,
    "2º Vice-Presidente": 3,
    "1º Secretário": 5,
    "2º Secretário": 6,
    "3º Secretário": 7,
    "4º Secretário": 8,
    "1º Suplente de Secretário": 9,
    "2º Suplente de Secretário": 10,
    "3º Suplente de Secretário": 11,
    "4º Suplente de Secretário": 12,
}


class ScraperCamaraMesa(CamaraAPIScraper):
    """Mesa Diretora de uma legislatura (``/legislaturas/{id}/mesa``).

    A 51ª (1999 a 2003), que a API devolve vazia, sai direto do arquivo ``legislaturasMesas`` (ver
    :class:`~raspe.scrapers.camara_arquivos.ScraperCamaraArquivos`). Em 2026-12-27, ele ia da 51ª à 57ª. Nas
    demais, só a API serve: o arquivo troca o dia e o mês de datas da 52ª e da 53ª, e põe a Mesa eleita em
    2007 na 52ª. As anteriores à 51ª, que nenhuma das fontes tem, não são pedidas: só saem num aviso.
    """

    nome = "CAMARA_MESA"
    schema_entrada = InputCamaraPorLegislatura
    schema_saida = OutputCamaraMesa
    rotas = {'id_legislatura': Rota("/legislaturas/{id}/mesa")}

    # A legislatura que só o arquivo tem, a primeira dos dados abertos.
    SO_NO_ARQUIVO: ClassVar[int] = 51

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a Mesa da única fonte que a tem: a API ou, na 51ª, o arquivo.

        Args:
            **kwargs: Parâmetros já validados, com uma legislatura só.

        Returns:
            pd.DataFrame: Uma linha por deputado, cargo e período; vazio, sem pedido, na anterior à 51ª.

        Raises:
            ScraperError: Se a API ou o arquivo falhar.
            requests.RequestException: Idem.
        """
        if kwargs['id_legislatura'] < self.SO_NO_ARQUIVO:
            return self._com_ids(pd.DataFrame(columns=self.colunas), kwargs)
        if kwargs['id_legislatura'] == self.SO_NO_ARQUIVO:
            return self._do_arquivo(**kwargs)
        return super()._coletar(**kwargs)

    def _do_arquivo(self, **kwargs) -> pd.DataFrame:
        """A Mesa da legislatura no arquivo ``legislaturasMesas``, nulas as colunas que ele não traz.

        Args:
            **kwargs: Parâmetros já validados, com uma legislatura só.

        Returns:
            pd.DataFrame: Uma linha por deputado, cargo e período.

        Raises:
            ScraperError: Se o arquivo falhar, ou se vier sem a legislatura, sem uma das colunas ou com um cargo
                desconhecido.
        """
        mesas = self._pedir_a(ScraperCamaraArquivos(debug=self.debug), arquivo='legislaturasMesas')
        faltam = sorted({'id_legislatura', *_COLUNAS_DO_ARQUIVO.values()} - set(mesas.columns))
        if faltam:
            raise ScraperError(f"{self._metodo}: o arquivo legislaturasMesas da Câmara veio sem {faltam}.")
        legislatura = kwargs['id_legislatura']
        linhas = mesas[mesas['id_legislatura'] == str(legislatura)].reset_index(drop=True)
        if linhas.empty:
            raise ScraperError(f"{self._metodo}: o arquivo legislaturasMesas da Câmara veio sem a {legislatura}ª.")
        estranhos = sorted(set(linhas['cargo'].dropna()) - set(_CODIGO_DO_CARGO))
        if estranhos:
            raise ScraperError(f"{self._metodo}: cargos desconhecidos no arquivo legislaturasMesas: {estranhos}.")
        df = pd.DataFrame({coluna: linhas[origem] for coluna, origem in _COLUNAS_DO_ARQUIVO.items()}, dtype=object)
        df['cod_titulo'] = df['titulo'].map(_CODIGO_DO_CARGO)
        # O arquivo põe a hora ("1999-02-02T00:00:00"); a API, só o dia.
        for coluna in ('data_inicio', 'data_fim'):
            df[coluna] = self._dias(df[coluna]).astype(object)
        return self._com_ids(df.reindex(columns=self.colunas), kwargs)

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa das legislaturas pedidas anteriores à primeira dos dados abertos.

        Args:
            resultado: O resultado, já conferido.
            parametros: Os parâmetros validados.

        Warns:
            UserWarning: Se alguma é anterior.
        """
        pedidas = parametros['id_legislatura']
        pedidas = pedidas if isinstance(pedidas, list) else [pedidas]
        sem_mesa = [legislatura for legislatura in pedidas if legislatura < self.SO_NO_ARQUIVO]
        if sem_mesa:
            warnings.warn(
                f"{self._metodo}: os dados abertos da Câmara não têm a Mesa das legislaturas {sem_mesa}, "
                f"que ficaram fora do resultado. Eles começam na {self.SO_NO_ARQUIVO}ª (1999).",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
