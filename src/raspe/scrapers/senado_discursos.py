"""Discursos e apartes no Senado pela API oficial de Dados Abertos.

Cinco tabelas, que se cruzam pelo código do pronunciamento (``codigo_pronunciamento``):

- ``raspe.senado_discursos()``: os pronunciamentos das sessões de um período, de
  senadores e de autores externos, uma linha por pronunciamento, com a sessão;
- ``raspe.senado_senadores_discursos()``: os pronunciamentos de senadores;
- ``raspe.senado_senadores_apartes()``: os apartes que senadores fizeram, com o orador aparteado;
- ``raspe.senado_discursos_texto()``: o texto integral de pronunciamentos;
- ``raspe.senado_discursos_arquivo()``: o mesmo texto no arquivo formatado (DOCX ou RTF).

Regras da API, vistas ao vivo em 2026-12-24 (5672 é Alan Rick, 825 é Paulo Paim):

- ``/plenario/lista/discursos/{dataInicio}/{dataFim}`` aceita no máximo um mês
  (31/01 a 29/02 passa; até 01/03 é 400 "Período máximo de 1 mês"): o período maior
  sai em janelas de um mês. As datas vão no caminho, em AAAAMMDD (com hífen, 404).
  Vêm as sessões do Senado e do Congresso (``siglaCasa`` SF ou CN), só as que têm
  pronunciamento.
- ``/senador/{codigo}/discursos`` sem datas devolve nada (a documentação diz "os
  últimos 30 dias"), e com período maior que um ano devolve só o último ano, sem
  avisar: de 2023 a 2024 vêm os 138 discursos de 2024, e não os 168 de 2023 mais
  esses. A tabela exige ``data_inicio`` e divide o período em janelas de 12 meses; a
  janela de um ano exato (do dia X ao dia X do ano seguinte) vem inteira, também com
  29 de fevereiro no meio (01/03/2023 a 01/03/2024: 187, os 3 do primeiro dia incluídos).
- ``/senador/{codigo}/apartes`` não limita o período: sem datas vem a carreira inteira
  (1.198 apartes de Paulo Paim, de 2003 a 2026); só ``data_inicio`` vai até hoje e só
  ``data_fim`` vem desde o primeiro.
- Nas duas rotas do senador, ``casa`` com sigla fora da lista devolveu registros
  soltos (2, com ``XX``), por isso o schema só aceita as siglas documentadas.
  Senador inexistente devolve 200 sem registros.
- ``/discurso/texto-integral/{codigo}`` só responde a ``Accept: text/plain`` (JSON é
  406). Pronunciamento sem texto puro responde 404, como o código inexistente: de 11 a
  31/12/2024, 16 de 707 não tinham texto (nem no ``/discurso/texto-binario``), todos de
  duas sessões do Congresso, em 18 e 20/12; outros pronunciamentos do Congresso têm. A
  tabela devolve essas linhas com ``texto`` nulo.
- ``/discurso/texto-binario/{codigo}`` devolve o arquivo como ``application/msword`` e com nome
  ``.rtf``, também quando é DOCX (510287, de 2024); os de 1996 e de 2019 vistos são RTF. Sem o
  texto, ou com código inexistente, responde 404 com a mensagem do recurso em ``detail``
  (2026-12-26), e a tabela devolve a linha com ``conteudo`` nulo.

Exemplo:
    >>> import raspe
    >>> discursos = raspe.senado_discursos().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")
    >>> textos = raspe.senado_discursos_texto().raspar(codigo_pronunciamento=list(discursos["codigo_pronunciamento"]))
"""

from typing import Any, Literal

import pandas as pd
import requests

from ..api_scraper import AAAAMMDD, FILTROS_DE_DATA, Rota, SenadoAPIScraper
from ..corpo_json import TRECHO
from ..exceptions import APIError
from ..schemas.senado_discursos import (
    InputSenadoDiscursos,
    InputSenadoDiscursosTexto,
    InputSenadoSenadoresDiscursos,
    OutputSenadoDiscursos,
    OutputSenadoDiscursosArquivo,
    OutputSenadoDiscursosTexto,
    OutputSenadoSenadoresApartes,
    OutputSenadoSenadoresDiscursos,
)

_PUBLICACOES = {"Publicacoes": "Publicacao"}
_FILTROS_SESSAO = {'tipo_sessao': 'tipoSessao', 'numero_sessao': 'numeroSessao'}
_FILTROS_SENADOR = {**FILTROS_DE_DATA, **_FILTROS_SESSAO, 'casa': 'casa'}


class ScraperSenadoDiscursos(SenadoAPIScraper):
    """Pronunciamentos das sessões de um período (``/plenario/lista/discursos``), uma linha por pronunciamento.

    Os campos da sessão (``codigo_sessao``, ``data_sessao``...) se repetem nas linhas
    dos pronunciamentos dela. O ``id`` da resposta, igual ao ``CodigoPronunciamento``
    em todos os registros vistos, fica de fora.
    """

    nome = "SENADO_DISCURSOS"
    schema_entrada = InputSenadoDiscursos
    schema_saida = OutputSenadoDiscursos
    registros = ("*", "Sessoes", "Sessao")
    explodir = ("Pronunciamentos", "Pronunciamento")
    listas = {**_PUBLICACOES, "Apartes": "Aparteante"}
    rotas = {
        None: Rota(
            "/plenario/lista/discursos/{data_inicio}/{data_fim}",
            filtros={**_FILTROS_SESSAO, 'sigla_casa': 'siglaCasa'}, meses_por_consulta=1, exige_periodo=True,
            formato_data=AAAAMMDD,
        ),
    }


class ScraperSenadoSenadoresDiscursos(SenadoAPIScraper):
    """Pronunciamentos de senadores (``/senador/{codigo}/discursos``), em janelas de 12 meses."""

    nome = "SENADO_SENADORES_DISCURSOS"
    schema_entrada = InputSenadoSenadoresDiscursos
    schema_saida = OutputSenadoSenadoresDiscursos
    registros = ("*", "Parlamentar", "Pronunciamentos", "Pronunciamento")
    sem_prefixo = ("SessaoPlenaria",)
    listas = {**_PUBLICACOES, "Aparteantes": "Aparteante"}
    rotas = {
        'id_senador': Rota(
            "/senador/{id}/discursos", filtros=_FILTROS_SENADOR, meses_por_consulta=12, exige_periodo=True,
            formato_data=AAAAMMDD,
        ),
    }


class ScraperSenadoSenadoresApartes(SenadoAPIScraper):
    """Apartes feitos por senadores (``/senador/{codigo}/apartes``), com o orador aparteado em ``orador_*``."""

    nome = "SENADO_SENADORES_APARTES"
    schema_entrada = InputSenadoSenadoresDiscursos
    schema_saida = OutputSenadoSenadoresApartes
    registros = ("*", "Parlamentar", "Apartes", "Aparte")
    sem_prefixo = ("SessaoPlenaria",)
    listas = _PUBLICACOES
    rotas = {'id_senador': Rota("/senador/{id}/apartes", filtros=_FILTROS_SENADOR, formato_data=AAAAMMDD)}


class _PorPronunciamento(SenadoAPIScraper):
    """Base das tabelas de um documento por pronunciamento, que guardam a linha do que a API não tem.

    A resposta não é JSON, e a página vai gravada como ``.html`` (o tipo que a base conhece além de JSON).
    """

    aceita: str  # O Accept do pedido.
    tipo_esperado: str  # Começo do Content-Type do documento.
    documento: str  # Como o erro chama o documento.
    detalhe_404: str | None = None  # Ver ``detalhe`` em :meth:`SenadoAPIScraper._404_do_registro`.

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self.session.headers.update({"Accept": self.aceita})

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return 'HTML'

    def _e_o_documento(self, r0: requests.Response) -> bool:
        """Diz se a resposta traz o documento, pelo Content-Type."""
        return r0.headers.get('Content-Type', '').startswith(self.tipo_esperado)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Um documento, ou nenhum se a API responder que não o tem.

        Raises:
            APIError: Se a API recusar a consulta com outro erro (inclusive o 404 de rota
                inexistente), ou se a resposta 200 não for o documento (página de
                manutenção, por exemplo).
        """
        if r0.status_code == 404 and self._404_do_registro(r0, self.detalhe_404):
            return 0
        self._levantar_se_recusada(r0)
        if not self._e_o_documento(r0):
            corpo = r0.text
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} não é {self.documento} (Content-Type: "
                f"{r0.headers.get('Content-Type', '')!r}, {len(r0.content)} bytes), e a coleta parou. "
                f"Começo do corpo: {corpo[:TRECHO]}",
                status_code=r0.status_code,
                response_text=corpo,
            )
        return 1

    def _coletar(self, **kwargs: Any) -> pd.DataFrame:
        """Coleta o documento de um pronunciamento; o 404 dá a linha com as demais colunas nulas.

        Args:
            **kwargs: Parâmetros já validados, com um código só.

        Returns:
            pd.DataFrame: Uma linha.
        """
        df = super()._coletar(**kwargs)
        if not df.empty:
            return df
        return self._com_ids(pd.DataFrame([dict.fromkeys(self.colunas)]), kwargs)


class ScraperSenadoDiscursosTexto(_PorPronunciamento):
    """Texto integral de pronunciamentos (``/discurso/texto-integral/{codigo}``), uma linha por pronunciamento.

    A página é lida inteira na coluna ``texto``, com as quebras de linha como LF. ``texto`` é
    nulo quando a API responde o 404 dela sem explicação (pronunciamento sem texto puro ou
    inexistente); o 404 com explicação (``detail``) é o de rota que não existe, e levanta erro.
    """

    nome = "SENADO_DISCURSOS_TEXTO"
    schema_entrada = InputSenadoDiscursosTexto
    schema_saida = OutputSenadoDiscursosTexto
    rotas = {'codigo_pronunciamento': Rota("/discurso/texto-integral/{id}")}
    aceita = "text/plain"  # Com Accept JSON, a rota responde 406.
    tipo_esperado = "text/plain"
    documento = "texto puro"

    def _parse_page(self, path: str) -> pd.DataFrame:
        """O texto da página inteiro, com as quebras de linha como LF (a página foi gravada no formato do sistema)."""
        with open(path, encoding="utf-8") as arquivo:
            return pd.DataFrame({'texto': [arquivo.read()]}, columns=self.colunas)


# Começo do arquivo -> formato. O DOCX é um ZIP.
_FORMATOS = {b"PK\x03\x04": "docx", b"{\\rtf": "rtf"}


class ScraperSenadoDiscursosArquivo(_PorPronunciamento):
    """Arquivo do texto de pronunciamentos (``/discurso/texto-binario/{codigo}``), uma linha por pronunciamento.

    A página vai gravada com os bytes da resposta e lida inteira na coluna ``conteudo``.
    ``formato`` sai do começo do arquivo, porque a API chama de ``.rtf`` também o DOCX.
    """

    nome = "SENADO_DISCURSOS_ARQUIVO"
    schema_entrada = InputSenadoDiscursosTexto
    schema_saida = OutputSenadoDiscursosArquivo
    rotas = {'codigo_pronunciamento': Rota("/discurso/texto-binario/{id}")}
    aceita = "application/msword, */*"
    tipo_esperado = "application/msword"
    documento = "um arquivo de texto"
    detalhe_404 = "O recurso"

    def _e_o_documento(self, r0: requests.Response) -> bool:
        """Além do tipo, exige corpo: arquivo vazio não é DOCX nem RTF."""
        return super()._e_o_documento(r0) and bool(r0.content)

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava os bytes da resposta, sem decodificar."""
        with open(arquivo, "wb") as pagina:
            pagina.write(r.content)

    def _parse_page(self, path: str) -> pd.DataFrame:
        """O arquivo inteiro numa linha, com o formato visto nos primeiros bytes."""
        with open(path, "rb") as arquivo:
            conteudo = arquivo.read()
        formato = next((nome for comeco, nome in _FORMATOS.items() if conteudo.startswith(comeco)), None)
        return pd.DataFrame({'formato': [formato], 'conteudo': [conteudo]}, columns=self.colunas)
