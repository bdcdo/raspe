"""Raspador de revistas em Open Journal Systems (OJS), pelo protocolo OAI-PMH.

O OJS publica os metadados de todos os artigos da revista em ``<revista>/oai``, 100 por pedido. O raspador
baixa a revista inteira uma vez e busca nela localmente. Em 28/12/2026, nove revistas jurídicas em sites
diferentes, com OJS 3.3, 3.4 e 3.5 (RBCCRIM, UFRGS, FGV, UFPR, USP, RBDPP, UERJ, FURG e UNISC), responderam ao
mesmo pedido com os mesmos campos. Nenhum site com OJS 2 foi testado.

A busca do site ficou de fora: o ``robots.txt`` de boa parte das revistas a veda, e ela só dá o título e o
link, o que pediria mais uma página por artigo. O OAI-PMH não busca por termo, e os parâmetros ``from`` e
``until`` dele são da última alteração do registro, não da publicação; por isso o filtro é local.
"""

import re
import sys
import warnings
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from typing import Any, Literal
from urllib.parse import urlencode, urljoin, urlsplit

import pandas as pd
import requests
from tqdm import tqdm

from ..base_scraper import BaseScraper
from ..exceptions import APIError, ScraperError
from ..robots import RegrasRobots
from ..schemas.base import sem_caixa_nem_acento
from ..schemas.ojs import InputOJS, OutputOJS
from ..utils import avaliar_busca, nivel_de_pilha_fora_do_pacote

_OAI = "{http://www.openarchives.org/OAI/2.0/}"
_ID = f"{_OAI}header/{_OAI}identifier"
_ALTERADO_EM = f"{_OAI}header/{_OAI}datestamp"
_DC = "{http://purl.org/dc/elements/1.1/}"
_IDIOMA = "{http://www.w3.org/XML/1998/namespace}lang"
# Caracteres que o XML 1.0 proíbe e que resumos colados de PDF trazem, soltos ou como ``&#2;``.
_PROIBIDOS = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")
_REFERENCIA = re.compile(r"&#(?:x([0-9a-f]+)|([0-9]+));", re.IGNORECASE)
# Janela da data de alteração dos registros: primeiro e último instante.
_Janela = tuple[datetime, datetime]
_FORMATO = "%Y-%m-%dT%H:%M:%SZ"
_SEGUNDO = timedelta(seconds=1)
_PRIMEIRO_OJS = datetime(2001, 1, 1, tzinfo=UTC)
# Cercar um registro com defeito custa até 30 janelas com erro, uma por divisão até chegar a um segundo. O
# primeiro limite vale para cada defeito; o segundo encerra a coleta quando o problema é do servidor inteiro.
_MAX_FALHAS = 80
_MAX_DEFEITOS = 10
_ANO = r"(?:1[89]|20)\d\d"
# Onde a busca procura.
_COLUNAS_DA_BUSCA = ["titulo", "titulo_outros_idiomas", "resumo", "resumo_outros_idiomas", "palavras_chave"]


@dataclass(frozen=True)
class _Colheita:
    """O que veio de uma revista: os artigos, o texto de cada um para a busca e o que faltou na coleta."""

    artigos: pd.DataFrame
    textos: list[str]
    faltas: str


class ScraperOJS(BaseScraper):
    """Artigos de uma revista em OJS, por termo e período.

    A primeira busca numa revista baixa os metadados dela inteiros; as seguintes, na mesma instância, usam o
    que já veio. Antes, o raspador lê o ``robots.txt`` do site e respeita o que ele veda e a pausa que pede.
    """

    schema_entrada = InputOJS
    schema_saida = OutputOJS
    coluna_id = "id_artigo"
    unidade = "artigos"

    def __init__(self, debug: bool = True):
        """Inicializa o raspador de revistas em OJS.

        Args:
            debug: Se True, ativa logs de depuração e mantém arquivos baixados.
        """
        super().__init__("OJS", debug)
        # Cada pedido monta 100 registros no servidor: levou de 1 a 8 s nas revistas testadas.
        self.timeout = (10, 90)
        self._api_base = ""
        self._revistas: dict[str, _Colheita] = {}
        self._defeitos: list[str] = []
        self._robots: dict[str, RegrasRobots] = {}

    @property
    def api_base(self) -> str:
        """Endereço do OAI-PMH da revista em coleta."""
        return self._api_base

    @property
    def type(self) -> Literal['XML']:
        """As páginas são XML."""
        return 'XML'

    @property
    def query_page_name(self) -> str:
        """A página seguinte é pedida pelo token que a anterior traz."""
        return 'resumptionToken'

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        """O OAI-PMH é consultado por GET."""
        return 'GET'

    def _preparar_lista(self, valores: list[Any] | tuple[Any, ...], **kwargs: Any) -> dict[Any, pd.DataFrame]:
        # A coleta fica fora do laço dos termos: se falhar, não se repete a cada um.
        if valores:
            self._colher(kwargs['revista'])
        return {}

    def _colher(self, revista: str) -> _Colheita:
        """Baixa a revista inteira na primeira vez e devolve o que veio dela.

        Args:
            revista: Endereço da revista, já validado.

        Returns:
            _Colheita: Os artigos, ainda sem ``termo_busca``, os textos e as faltas.
        """
        if revista not in self._revistas:
            self._api_base = f"{revista}/oai"
            # O raspador serve a várias revistas: o total, os defeitos e a pausa de uma não valem para a outra.
            self._total_esperado = None
            self._defeitos = []
            pausa_do_usuario = self.sleep_time
            try:
                artigos = super()._coletar(revista=revista)
            finally:
                self.sleep_time = pausa_do_usuario
            faltas = self._descrever_faltas(len(artigos))
            self._revistas[revista] = _Colheita(artigos, _textos_da_busca(artigos), faltas)
        return self._revistas[revista]

    def _conferir_total(self, recebidos: int, onde: str = "") -> None:
        """Não avisa aqui: o que faltou é avisado a cada busca, por :meth:`_avisar_sobre`."""

    def _descrever_faltas(self, recebidos: int) -> str:
        """Diz o que faltou na coleta da revista; vazio se ela veio completa."""
        faltas = ""
        if self._total_esperado not in (None, recebidos):
            faltas = f" A revista informou {self._total_esperado} artigos, e vieram {recebidos}."
        if self._defeitos:
            faltas += (
                f" O servidor dela responde com erro aos registros alterados em {', '.join(self._defeitos)}, que "
                "ficaram de fora."
            )
            if self._total_esperado is None:
                faltas += " Não dá para saber quantos são."
        return faltas

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa, a cada busca, que a coleta da revista ficou incompleta."""
        colheita = self._revistas.get(parametros['revista'])
        if colheita and colheita.faltas:
            warnings.warn(
                f"{self._metodo}: a coleta de {parametros['revista']} pode estar incompleta.{colheita.faltas} "
                "As buscas neste objeto usam o que veio; para baixar a revista de novo, crie outro.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Filtra, no que já foi baixado da revista, os artigos do termo e do período.

        Args:
            **kwargs: Parâmetros já validados por :meth:`AbstractScraper.raspar`.

        Returns:
            pd.DataFrame: Os artigos, na ordem em que a revista os lista.

        Warns:
            UserWarning: Se o ano da edição de algum artigo o poria do outro lado do período.
        """
        colheita = self._colher(kwargs['revista'])
        pesquisa = kwargs['pesquisa']
        atendem = [
            avaliar_busca(pesquisa, lambda termo, texto=texto: bool(_padrao(termo).search(texto)))
            for texto in colheita.textos
        ]
        artigos = colheita.artigos[pd.Series(atendem, dtype=bool)]

        # A data em branco vale como ausente.
        inicio = (kwargs['data_inicio'] or "").strip()
        fim = (kwargs['data_fim'] or "").strip()
        if inicio or fim:
            inicio, fim = inicio or "0000", fim or "9999"
            data = artigos['data'].fillna("")
            # A comparação com a edição é de anos: ela não traz o mês.
            pela_data = data.str[:4].between(inicio[:4], fim[:4])
            pela_edicao = artigos['ano_edicao'].between(int(inicio[:4]), int(fim[:4])).fillna(pela_data)
            no_periodo = data.between(inicio, fim)
            de_fora, incluidos = int((pela_edicao & ~pela_data).sum()), int((no_periodo & ~pela_edicao).sum())
            if de_fora or incluidos:
                self._avisar_edicao(pesquisa, de_fora, incluidos)
            artigos = artigos[no_periodo]
        escolhidos: pd.DataFrame = artigos.reset_index(drop=True)
        return escolhidos

    def _avisar_edicao(self, pesquisa: str, de_fora: int, incluidos: int) -> None:
        """Avisa que a data no site e o ano da edição discordam sobre o período."""
        warnings.warn(
            f"{self._metodo}: na busca {pesquisa!r}, {de_fora + incluidos} artigos têm o ano de publicação no site e "
            f"o da edição em lados diferentes do período. O filtro usa a data no site: por ela, {de_fora} ficaram de "
            f"fora e {incluidos} entraram. Para filtrar pela edição, "
            "busque sem período e use 'ano_edicao'.",
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        return {'verb': 'ListRecords', 'metadataPrefix': 'oai_dc'}

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        r = self.session.get(
            self.api_base, params=query_atual, timeout=self.timeout, hooks={'response': self._conferir_destino}
        )
        # O OAI-PMH é sempre UTF-8; sem o charset no cabeçalho, o requests leria text/xml como latin-1.
        r.encoding = 'utf-8'
        return r

    def _conferir_destino(self, r: requests.Response, *_: Any, **__: Any) -> None:
        """Lê o ``robots.txt`` do destino antes de o requests seguir um redirecionamento."""
        if r.is_redirect:
            self._conferir_robots(urljoin(r.url, r.headers['Location']))

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo total que o token da página 1 informa; sem token, há uma só."""
        raiz = self._ler_resposta(r0)
        registros = len(raiz.findall(f".//{_OAI}record"))
        self._total_esperado, _ = _ler_token(raiz)
        return self._paginas_para(self._total_esperado or registros, registros) if registros else 0

    def _download_data(self, **kwargs) -> str:
        """Baixa a revista inteira, uma página depois da outra.

        Um registro com defeito no servidor derruba a página dele (erro 500), e sem ela não há token para as
        seguintes. Nesse caso, a coleta divide a revista em janelas da data de alteração até cercar o segundo
        do defeito, e só o que foi alterado nele fica de fora. O registro que vem de novo sai com ``coluna_id``.

        Args:
            **kwargs: Parâmetros da coleta; aqui, só ``revista``.

        Returns:
            str: Pasta com as páginas baixadas. A página só com artigos excluídos não é gravada.

        Raises:
            ScraperError: Se o ``robots.txt`` vedar o OAI-PMH, ou se o endereço não responder em OAI-PMH.
            APIError: Se o servidor recusar um pedido, ou se os erros 5xx passarem dos limites.
            RateLimitError: Se o rate limit (429) persistir.
            requests.RequestException: Se um pedido falhar com erro de rede.
        """
        self._conferir_robots(f"{self.api_base}?{urlencode(self._set_query_base(**kwargs))}")
        pasta = self._create_download_dir()
        gravadas = falhas = 0
        alterados: dict[str, str] = {}
        excluidos: set[str] = set()
        janelas: list[_Janela | None] = [None]
        try:
            with tqdm(desc="Baixando documentos") as barra:
                while janelas:
                    janela = janelas.pop()
                    try:
                        for r, raiz, total in self._paginas(janela):
                            if janela is None and barra.total is None:
                                barra.total = self._find_n_pags(r)
                            barra.update()
                            registros = list(raiz.iter(f"{_OAI}record"))
                            alterados |= {reg.findtext(_ID, ""): reg.findtext(_ALTERADO_EM, "") for reg in registros}
                            sem_artigo = [reg.findtext(_ID, "") for reg in registros if _excluido(reg)]
                            excluidos.update(sem_artigo)
                            if len(sem_artigo) < len(registros):
                                gravadas += 1
                                self._gravar_pagina(r, f"{pasta}/{self.nome_buscador}_{gravadas:05d}.xml")
                            # Na coleta dividida, a janela repete o que já veio: com tudo dela na mão, chega.
                            if janela and total is not None and len(_na_janela(alterados, janela)) >= total:
                                break
                    except APIError as e:
                        falhas += 1
                        if (e.status_code or 0) < 500 or falhas > _MAX_FALHAS or len(self._defeitos) > _MAX_DEFEITOS:
                            raise
                        divididas = self._janelas_apos_falha(janela, alterados)
                        if not divididas:
                            falhas = 0
                        janelas += divididas
        except BaseException:
            self.logger.error(f"Coleta interrompida. {self._onde_ficam_os_arquivos(pasta)}")
            self._apagar_sem_debug(pasta)
            raise
        # O total do OJS conta os artigos excluídos, que vêm sem metadados.
        if self._total_esperado is not None:
            self._total_esperado -= len(excluidos)
        return pasta

    def _janelas_apos_falha(self, janela: _Janela | None, alterados: dict[str, str]) -> list[_Janela]:
        """Divide a janela que deu erro 5xx; a de um segundo não se divide, e entra em ``self._defeitos``.

        Args:
            janela: A janela que falhou; ``None`` é a revista inteira.
            alterados: Data de alteração dos registros que já vieram, por id.

        Returns:
            list: As janelas a pedir no lugar dela.

        Raises:
            APIError: Se o servidor inteiro estiver fora do ar.
        """
        if janela is None:
            self.logger.warning(f"O servidor falha numa página de {self.api_base}; dividindo a coleta.")
            # Se o servidor inteiro caiu, este pedido falha também e encerra a coleta.
            self._request_with_retry({'verb': 'Identify'})
            janela = (_PRIMEIRO_OJS, datetime.now(UTC).replace(microsecond=0))
        if janela[0] == janela[1]:
            self._defeitos.append(janela[0].strftime(_FORMATO))
            return []
        return _dividir_janela(janela, _na_janela(alterados, janela))

    def _paginas(self, janela: _Janela | None) -> Iterator[tuple[requests.Response, ET.Element, int | None]]:
        """Pede as páginas da revista, ou da janela, até a que não traz token.

        Args:
            janela: Primeiro e último instante de alteração dos registros; ``None`` pede todos.

        Yields:
            tuple: A resposta, a raiz do XML dela e o total de registros da consulta, se a página o informa.
        """
        query = self._set_query_base()
        insistir = True
        if janela:
            query |= {'from': janela[0].strftime(_FORMATO), 'until': janela[1].strftime(_FORMATO)}
            # A janela que dá erro é dividida e pedida de novo; insistir, só na que não se divide mais.
            insistir = janela[0] == janela[1]
        vistos: set[str] = set()
        while True:
            r = self._pedir(query, insistir)
            # Boa parte dos sites redireciona (domínio, idioma): os pedidos seguintes vão direto ao destino.
            self._api_base = r.url.split("?", 1)[0]
            raiz = self._ler_resposta(r)
            total, token = _ler_token(raiz)
            yield r, raiz, total
            if not token:
                return
            if token in vistos:
                raise ScraperError(f"{self._metodo}: {self.api_base} repetiu o token de paginação.")
            vistos.add(token)
            query = {'verb': 'ListRecords', 'resumptionToken': token}

    def _pedir(self, query: dict[str, Any], insistir: bool) -> requests.Response:
        """Faz o pedido com o retry da base; sem ``insistir``, o erro 5xx sobe na primeira tentativa."""

        def enviar() -> requests.Response:
            r = self._set_r(query)
            if r.status_code >= 500 and not insistir:
                raise APIError(f"{self._metodo}: {r.url} respondeu HTTP {r.status_code}.", r.status_code, r.text)
            return r

        return self._com_retry(enviar)

    def _conferir_robots(self, endereco: str) -> None:
        """Lê o ``robots.txt`` do site, uma vez, e recusa o endereço que ele veda.

        Args:
            endereco: Endereço que vai ser pedido, com a query.

        Raises:
            ScraperError: Se o ``robots.txt`` vedar o endereço a todos os robôs ou responder com erro 5xx.
        """
        partes = urlsplit(endereco)
        site = f"{partes.scheme}://{partes.netloc}"
        if site not in self._robots:
            try:
                r = self._com_retry(lambda: self.session.get(f"{site}/robots.txt", timeout=self.timeout))
            except APIError as e:
                # Sem saber o que o site veda, não se coleta (RFC 9309). O erro não é da lista de artigos.
                raise ScraperError(f"{self._metodo}: o robots.txt de {site} não pôde ser lido: {e}.") from e
            r.encoding = 'utf-8'
            # Sem robots.txt (404 e outros 4xx), não há veto (RFC 9309).
            self._robots[site] = RegrasRobots.ler(r.text if r.ok else "")
        regras = self._robots[site]
        if not regras.permite(f"{partes.path}?{partes.query}"):
            raise ScraperError(
                f"{self._metodo}: o robots.txt de {site} não permite a coleta de {partes.path}. "
                "Peça os dados à revista."
            )
        self.sleep_time = max(self.sleep_time, regras.pausa)

    def _ler_resposta(self, r: requests.Response) -> ET.Element:
        """Lê a resposta do OAI-PMH e levanta o erro que ela trouxer.

        Args:
            r: Resposta de um pedido.

        Returns:
            ET.Element: A raiz do XML. A revista sem artigos (``noRecordsMatch``) volta sem registros.

        Raises:
            APIError: Se o status for de erro ou o OAI-PMH recusar o pedido.
            ScraperError: Se a resposta não for OAI-PMH.
        """
        dica = "Confira se 'revista' é o endereço da página inicial dela; ela também pode ter desligado o OAI-PMH."
        if not r.ok:
            raise APIError(
                f"{self._metodo}: {r.url} respondeu HTTP {r.status_code}. {dica}", r.status_code, r.text
            )
        try:
            raiz = _ler_xml(r.text)
        except ET.ParseError as e:
            raise ScraperError(f"{self._metodo}: {r.url} não respondeu em OAI-PMH ({e}). {dica}") from e
        if raiz.tag != f"{_OAI}OAI-PMH":
            raise ScraperError(f"{self._metodo}: {r.url} não respondeu em OAI-PMH. {dica}")
        erro = raiz.find(f"{_OAI}error")
        if erro is not None and erro.get('code') != 'noRecordsMatch':
            raise APIError(
                f"{self._metodo}: o OAI-PMH recusou o pedido ({erro.get('code')}: {erro.text}).",
                r.status_code, r.text,
            )
        return raiz

    def _parse_page(self, path: str) -> pd.DataFrame:
        with open(path, encoding='utf-8') as f:
            raiz = _ler_xml(f.read())
        linhas = [_ler_artigo(registro) for registro in raiz.iter(f"{_OAI}record") if not _excluido(registro)]
        return pd.DataFrame(linhas, columns=self.colunas).astype({'ano_edicao': 'Int64'})


def _ler_token(raiz: ET.Element) -> tuple[int | None, str]:
    """O total de registros da consulta, se a página o informa, e o token da página seguinte, vazio na última."""
    no = raiz.find(f".//{_OAI}resumptionToken")
    if no is None:
        return None, ""
    total = no.get('completeListSize')
    return int(total) if total else None, (no.text or "").strip()


def _na_janela(alterados: dict[str, str], janela: _Janela) -> list[str]:
    """As datas de alteração que caem na janela, em ordem."""
    inicio, fim = (instante.strftime(_FORMATO) for instante in janela)
    return sorted(data for data in alterados.values() if inicio <= data <= fim)


def _dividir_janela(janela: _Janela, alterados: list[str]) -> list[_Janela]:
    """Divide a janela na mediana das alterações já vistas nela ou, sem nenhuma, no meio do tempo.

    Args:
        janela: Primeiro e último instante, diferentes.
        alterados: Datas de alteração, em ordem, dos registros da janela que já vieram.

    Returns:
        list: A segunda metade e a primeira, para a primeira sair antes da pilha.
    """
    inicio, fim = janela
    meio = inicio + (fim - inicio) // 2
    if alterados:
        meio = datetime.strptime(alterados[len(alterados) // 2], _FORMATO).replace(tzinfo=UTC)
    meio = min(max(meio.replace(microsecond=0), inicio), fim - _SEGUNDO)
    return [(meio + _SEGUNDO, fim), (inicio, meio)]


def _ler_xml(texto: str) -> ET.Element:
    def conferir(referencia: re.Match[str]) -> str:
        hexadecimal, decimal = referencia.groups()
        codigo = int(hexadecimal, 16) if hexadecimal else int(decimal)
        return "" if codigo > sys.maxunicode or _PROIBIDOS.match(chr(codigo)) else referencia[0]

    return ET.fromstring(_REFERENCIA.sub(conferir, _PROIBIDOS.sub("", texto)).strip())


def _excluido(registro: ET.Element) -> bool:
    """O artigo tirado do ar fica na lista só com o cabeçalho."""
    return registro.find(f"{_OAI}metadata") is None


def _ler_artigo(registro: ET.Element) -> dict[str, Any]:
    """Lê um ``record`` do OAI-PMH em Dublin Core.

    Args:
        registro: Elemento ``record`` com metadados.

    Returns:
        dict: Uma linha, com as colunas de ``OutputOJS`` que vêm da fonte.
    """

    def campo(nome: str) -> list[tuple[str, str]]:
        """Pares (idioma, texto) do campo, sem os vazios."""
        nos = ((no.get(_IDIOMA, ""), " ".join((no.text or "").split())) for no in registro.iter(_DC + nome))
        return [(idioma, texto) for idioma, texto in nos if texto]

    def juntar(nome: str) -> str | None:
        return "; ".join(dict.fromkeys(texto for _, texto in campo(nome))) or None

    titulo, outros_titulos = _separar_idiomas(campo('title'))
    resumo, outros_resumos = _separar_idiomas(campo('description'))
    # O ISSN e o DOI da edição vêm no mesmo campo, sem idioma.
    edicao, _ = _separar_idiomas([(idioma, texto) for idioma, texto in campo('source') if idioma])
    identificadores = [texto for _, texto in campo('identifier')]
    secoes = [no.text.split(":", 1)[1] for no in registro.iter(f"{_OAI}setSpec") if no.text and ":" in no.text]
    return {
        'id_artigo': registro.findtext(_ID),
        'titulo': titulo,
        'titulo_outros_idiomas': outros_titulos,
        'autores': juntar('creator'),
        'data': next((texto for _, texto in campo('date')), None),
        'edicao': edicao,
        'ano_edicao': _ano_da_edicao(edicao or ""),
        'secao': next(iter(secoes), None),
        'resumo': resumo,
        'resumo_outros_idiomas': outros_resumos,
        'palavras_chave': juntar('subject'),
        'idioma': juntar('language'),
        'doi': next((texto for texto in identificadores if texto.startswith("10.")), None),
        'link': next((texto for texto in identificadores if texto.startswith("http")), None),
        'pdf': _link_do_pdf([texto for _, texto in campo('format')], [texto for _, texto in campo('relation')]),
    }


def _separar_idiomas(versoes: list[tuple[str, str]]) -> tuple[str | None, str | None]:
    """Separa a versão em português (ou a primeira) das demais.

    Args:
        versoes: Pares (idioma, texto).

    Returns:
        tuple: A versão escolhida e as outras, uma por linha; ``None`` no que faltar.
    """
    em_ordem = sorted(versoes, key=lambda versao: not versao[0].lower().startswith("pt"))
    textos = list(dict.fromkeys(texto for _, texto in em_ordem))
    return (textos[0] if textos else None), ("\n".join(textos[1:]) or None)


def _ano_da_edicao(edicao: str) -> int | None:
    """Lê o ano em ``Revista; v. 11 (2005); 17-23`` ou em ``Revista; Nº 28 jul/dez 2007; 6-30``.

    O ano entre parênteses tem preferência. Fora deles, o nome da revista e as páginas não contam.
    """
    _, _, resto = edicao.partition(";")
    entre_parenteses = re.search(rf"\(({_ANO})\)", resto)
    if entre_parenteses:
        return int(entre_parenteses[1])
    sem_paginas = re.sub(r";[\s\d–-]*$", "", resto)
    anos = re.findall(rf"\b{_ANO}\b", sem_paginas)
    return int(anos[-1]) if anos else None


def _link_do_pdf(formatos: list[str], arquivos: list[str]) -> str | None:
    """O endereço de download do primeiro PDF.

    O OJS lista os formatos e os arquivos na mesma ordem. O arquivo de fora do site não tem formato, e com as
    listas de tamanhos diferentes não dá para saber qual é o PDF. O endereço que vem abre o leitor do site
    (``/article/view/88/50``); o do arquivo troca ``view`` por ``download``.
    """
    if len(formatos) != len(arquivos):
        return None
    pdfs = (arquivo for formato, arquivo in zip(formatos, arquivos) if formato == "application/pdf")
    pdf = next(pdfs, None)
    return pdf and pdf.replace("/article/view/", "/article/download/", 1)


def _textos_da_busca(artigos: pd.DataFrame) -> list[str]:
    """Junta, por artigo, os campos em que a busca procura.

    Entre um campo, idioma ou palavra-chave e outro vai um ``_``, que a frase entre aspas não atravessa.
    """
    campos = artigos[_COLUNAS_DA_BUSCA].fillna("")
    campos['palavras_chave'] = campos['palavras_chave'].str.replace(";", "\n")
    return [sem_caixa_nem_acento("\n".join(linha)).replace("\n", " _ ") for linha in campos.itertuples(index=False)]


@lru_cache(maxsize=256)
def _padrao(termo: str) -> re.Pattern[str]:
    """Regex de uma palavra ou frase inteira; o ``*`` completa a palavra (``trafic*``)."""
    palavras = re.findall(r"[\w*]+", sem_caixa_nem_acento(termo))
    return re.compile(r"\b" + r"\W+".join(re.escape(p).replace(r"\*", r"\w*") for p in palavras) + r"\b")
