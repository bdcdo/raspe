"""Decisões do Tribunal do Cade, lidas das atas das sessões de julgamento.

O Cade publica as sessões por ano, com o PDF de cada ata. O raspador guarda as listas e os PDFs
num cache local e separa cada ata nos processos que ela traz.

Exemplo:
    >>> import raspe
    >>> df = raspe.cade_atas().raspar(data_inicio="2019-01-01", data_fim="2019-12-31")
    >>> decididos = df[df["decisao"].notna()]
"""

import os
import re
import time
import warnings
from datetime import date, datetime
from pathlib import Path
from typing import Any, Literal
from urllib.parse import unquote, urljoin, urlsplit

import pandas as pd
import requests
from bs4 import Tag
from tqdm import tqdm

from ..base_scraper import BaseScraper
from ..exceptions import APIError, ScraperError
from ..html_scraper import HTMLScraper
from ..schemas.cade_atas import InputCadeAtas, OutputCadeAtas
from ..texto_pdf import SEM_TEXTO, texto_do_pdf
from ..utils import nivel_de_pilha_fora_do_pacote

URL_SESSOES = "https://www.gov.br/cade/pt-br/assuntos/sessoes/sessoes%20de%20julgamento"
URL_ARQUIVOS = "https://cdn.cade.gov.br/"
# Por quanto tempo, em segundos, valem no cache a lista do ano corrente e as dos anos encerrados.
VALIDADE_DO_ANO_CORRENTE = 24 * 60 * 60
VALIDADE_DOS_ANOS_ENCERRADOS = 30 * VALIDADE_DO_ANO_CORRENTE
# Falhas seguidas de PDF que encerram o download: insistir num site com defeito só gera pedidos.
FALHAS_SEGUIDAS = 3
_NUMERO = r"\d{5}\.\d{6}/\d{4}-\d{2}"
# O que o navegador e o SEI imprimem no alto e no pé de cada página.
_MARGEM = re.compile(
    r"^(?:.*SEI/CADE - \d+ - .*|https://sei\.cade\.gov\.br/\S*.*|\d+ (?:of|de) \d+ \d.*"
    r"|Boletim de Serviço Eletrônico em(?:\s+[\d/]+)?|\d+/\d+)$\n?",
    re.MULTILINE,
)
# Rótulos das partes e dos advogados no cabeçalho de um processo ("Representados:").
_PAPEL = re.compile(
    r"^((?:Represent|Requer|Recorr|Embarg|Consulent|Interessad|Terceir|Advogad|Procurador|Compromiss|Impugn|Agrav|"
    r"Denunci|Investigad|Autuad)[^:\n]{0,45}?)\s*:",
    re.MULTILINE,
)
# "Relatora: Conselheira Fulana"; uma ata esqueceu os dois-pontos.
_RELATOR = re.compile(r"^Relatora?(?:\s*:\s*|\s+(?=Conselheir[oa]\b|Presidente\b))(.+)$", re.MULTILINE)
# Processo numerado na pauta, ou sem número e com um tipo conhecido no começo da linha.
_TITULO = re.compile(
    r"^(?:(?P<item>\d{1,2})\s*[.)]\s*(?=[A-ZÀ-Ú])|(?=(?:Acordo|Agravo|Ato de Concentra|Auto de Infra|Averigua|Consulta"
    r"|Embargos|Inquérito|Medida|Pedido|Procedimento|Processo|Proposta|Recurso|Requerimento|Revisão)))"
    rf"(?P<classe>[^:.;]{{4,250}}?)\s*\bn\s*[.º°]*\s*(?P<processo>{_NUMERO})",
    re.MULTILINE,
)
# A que distância do título, em caracteres, vem o primeiro rótulo.
_ATE_O_ROTULO = 400
# Depois dos processos, a ata lista os despachos referendados e se encerra.
_FIM_DOS_PROCESSOS = re.compile(
    r"^(?:REFERENDOS?|APROVAÇÃO DA ATA|O Plenário, por unanimidade, aprovou a ata\b.*)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
# O processo suspenso que volta mais tarde na mesma sessão, no meio do texto de outro.
_RETOMADA = re.compile(
    rf"^[A-ZÀ-Ú][^.]{{0,250}}?\bjulgamento\s+d[^.]{{0,150}}?\bn\s*[º°]\s*({_NUMERO})\s+foi\s+retomado", re.MULTILINE
)
# O resultado, com o rótulo ou, sem ele, logo depois do cabeçalho do processo.
_DECISAO = re.compile(
    r"^Decisão\s*:\s*|^(?:Relator|Voto-|Impedi)[^\n]*\n(?=O Plenário,)", re.MULTILINE
)
# Onde o cabeçalho acaba, se o processo não tem relator.
_NARRATIVA = re.compile(r"^(?:Decisão|Impedi|Voto-|Após|Manifest|Retirad|O |A |Os |As |N[ao] |Às )", re.MULTILINE)
# Colunas que vêm da lista de sessões, e não do PDF da ata.
_DA_SESSAO = ("data_sessao", "sessao", "url_ata", "arquivo_ata")


def _na_validade(arquivo: Path, validade: float) -> bool:
    return arquivo.is_file() and time.time() - arquivo.stat().st_mtime < validade


def _gravar(destino: Path, corpo: bytes) -> None:
    """Grava ``corpo`` num arquivo ao lado e o renomeia, para o cache nunca ter arquivo pela metade."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(f"{destino.name}.{os.getpid()}.parcial")
    try:
        parcial.write_bytes(corpo)
        parcial.replace(destino)
    finally:
        parcial.unlink(missing_ok=True)


def _corrido(texto: str) -> str:
    r"""Junta as linhas impressas num texto corrido; o hífen no fim da linha faz parte da palavra.

    Examples:
        >>> _corrido("manifestou-\nse no processo\nnº 1")
        'manifestou-se no processo nº 1'
    """
    return " ".join(re.sub(r"(?<=\w)-\s*\n\s*", "-", texto).split())


def _data(texto: str) -> str:
    """Passa a data da lista, com o ano em dois ou quatro dígitos, para YYYY-MM-DD.

    Raises:
        ValueError: Se o texto não é uma data.

    Examples:
        >>> _data("18/03/26")
        '2026-03-18'
    """
    return datetime.strptime(texto, "%d/%m/%Y" if len(texto) == 10 else "%d/%m/%y").strftime("%Y-%m-%d")


class _SemPDF(ScraperError):
    """Uma ata que o site não entregou como PDF; as demais seguem."""


class ScraperCadeAtas(HTMLScraper, BaseScraper):
    """Processos das sessões de julgamento do Cade, um por linha e por sessão.

    O que se viu no site em 2026-12-27:

    - Há listas de sessões desde 1997, mas as atas começam em 2018: antes, o site traz só pautas e
      áudios. O raspador avisa quantas sessões do período não têm ata.
    - As listas não têm filtro nem paginação: uma página para 1997 a 2022 e uma por ano depois.
      A do ano corrente vale por um dia no cache, e as demais, por 30 (``atualizar=True`` as pede antes).
    - O PDF que já está no cache não é pedido de novo. Se o Cade trocar um PDF sem mudar o endereço,
      apague-o do cache.
    - Parte dos links dos PDFs usa ``http``, que o servidor derruba; o raspador pede todos por ``https``.
    - A ata é um resumo: traz votos, multas por representado e resultado, mas não o inteiro teor dos votos,
      que fica no SEI. Os despachos apresentados no fim da sessão não entram.

    Args:
        debug: Se True, ativa logs de depuração.
        cache_path: Pasta do cache. ``None`` usa ``$XDG_CACHE_HOME/raspe/cade`` ou, sem a
            variável, ``~/.cache/raspe/cade``.
    """

    schema_entrada = InputCadeAtas
    schema_saida = OutputCadeAtas
    # O que sai do PDF; as da sessão vêm da lista (ver _coletar).
    colunas = [coluna for coluna in OutputCadeAtas.colunas() if coluna not in _DA_SESSAO]

    def __init__(self, debug: bool = True, cache_path: str | Path | None = None):
        super().__init__("CADE_ATAS", debug)
        if cache_path is None:
            cache_path = Path(os.environ.get("XDG_CACHE_HOME") or "~/.cache") / "raspe" / "cade"
        self.cache_path = Path(cache_path).expanduser()
        self.sleep_time = 2

    @property
    def api_base(self) -> str:
        return URL_SESSOES

    @property
    def type(self) -> Literal['JSON', 'HTML', 'CSV', 'ICS']:
        return 'HTML'

    @property
    def query_page_name(self) -> str:
        return ''

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """As listas não têm query: o período é aplicado aqui, depois da leitura."""
        return {}

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Cada lista é uma página só."""
        return 1

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Lê as listas de sessões do período, baixa as atas que faltam no cache e lê os processos.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: Os processos, da sessão mais antiga para a mais recente.

        Raises:
            ScraperError: Se uma lista não trouxe as sessões, se :data:`FALHAS_SEGUIDAS` atas falharam em seguida
                ou se nenhuma ata pôde ser lida.

        Warns:
            UserWarning: Se há sessões sem ata no período ou atas que não puderam ser baixadas ou lidas.
        """
        sessoes = self._sessoes(**kwargs)
        sem_ata = [f"{s['sessao']} ({s['data_sessao']})" for s in sessoes if s['url_ata'] is None]
        if sem_ata:
            self._avisar(
                f"o site não tem a ata de {len(sem_ata)} das {len(sessoes)} sessões do período, que ficam fora do "
                f"resultado: {'; '.join(sem_ata[:5])}{'...' if len(sem_ata) > 5 else ''}. As atas começam em 2018."
            )
        com_ata = [s for s in sessoes if s['url_ata'] is not None]
        arquivos = self._baixar_atas([s['url_ata'] for s in com_ata])

        dfs, falhas = [], []
        for sessao in tqdm([s for s in com_ata if s['url_ata'] in arquivos], desc="Lendo atas"):
            arquivo = str(arquivos[sessao['url_ata']])
            try:
                dfs.append(self._parse_page(arquivo).assign(**sessao, arquivo_ata=arquivo))
            except ScraperError as erro:
                falhas.append(f"{sessao['url_ata']} ({erro})")
        if falhas and not dfs:
            raise ScraperError(f"{self.nome_buscador}: nenhuma ata pôde ser lida: {'; '.join(falhas[:5])}")
        if falhas:
            self._avisar(f"{len(falhas)} atas não puderam ser lidas e ficaram fora: {'; '.join(falhas)}.")
        if not dfs:
            return pd.DataFrame(columns=OutputCadeAtas.colunas())
        df: pd.DataFrame = pd.concat(dfs, ignore_index=True)[OutputCadeAtas.colunas()]
        return df

    def _avisar(self, mensagem: str) -> None:
        warnings.warn(f"{self.nome_buscador}: {mensagem}", stacklevel=nivel_de_pilha_fora_do_pacote())

    def _download_data(self, **kwargs) -> str:
        """Põe no cache as listas de sessões do período que faltam, venceram ou que ``atualizar`` pede.

        A página inicial diz que anos cada lista cobre; só as que cruzam o período são pedidas.

        Args:
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            str: A pasta do cache.

        Raises:
            ScraperError: Se uma página não é a esperada; a do cache fica como estava.
            requests.RequestException: Se o pedido falhar com erro HTTP ou de rede.
        """
        for destino, url, validade in self._listas(**kwargs):
            self._por_no_cache(destino, url, validade, b"<table", kwargs['atualizar'])
        return str(self.cache_path)

    def _por_no_cache(self, destino: Path, url: str, validade: float, marca: bytes, atualizar: bool) -> None:
        """Baixa uma página para o cache, se a que está lá não vale mais.

        Raises:
            ScraperError: Se a resposta não traz ``marca``.
        """
        if not atualizar and _na_validade(destino, validade):
            self.logger.debug(f"Lista do cache: {destino}")
            return
        r = self._pedir(url)
        r.raise_for_status()
        if marca not in r.content:
            raise ScraperError(
                f"{self.nome_buscador}: {url} não trouxe a lista de sessões. O site pode estar em manutenção ou ter "
                "mudado de layout."
            )
        _gravar(destino, r.content)

    def _listas(self, **kwargs) -> list[tuple[Path, str, float]]:
        """As listas que cruzam o período: o arquivo no cache, o endereço e a validade de cada uma.

        Raises:
            ScraperError: Se a página inicial não tem os links dos anos.
        """
        inicial = self.cache_path / "sessoes.html"
        self._por_no_cache(
            inicial, URL_SESSOES, VALIDADE_DO_ANO_CORRENTE, b"sessoes%20de%20julgamento/", kwargs['atualizar']
        )
        ano_inicio = int(str(kwargs['data_inicio'] or "").strip()[:4] or 0)
        ano_fim = int(str(kwargs['data_fim'] or "").strip()[:4] or 9999)
        listas = {}
        for a in self.soup_it(inicial.read_text(encoding="utf-8")).select("#content a[href]"):
            # "2026", ou "2022- 1997" na página que junta os anos antigos.
            if re.fullmatch(r"\d{4}(\s*-\s*\d{4})?", rotulo := _corrido(a.get_text(" "))):
                anos = sorted({int(ano) for ano in re.findall(r"\d{4}", rotulo)})
                listas[anos[0], anos[-1]] = urljoin(URL_SESSOES, str(a["href"]))
        if not listas:
            raise ScraperError(
                f"{self.nome_buscador}: {URL_SESSOES} não trouxe os links dos anos. O site pode ter mudado de layout."
            )
        return [
            (
                self.cache_path / f"sessoes_{primeiro}_{ultimo}.html", url,
                VALIDADE_DOS_ANOS_ENCERRADOS if ultimo < date.today().year else VALIDADE_DO_ANO_CORRENTE,
            )
            for (primeiro, ultimo), url in sorted(listas.items())
            if primeiro <= ano_fim and ultimo >= ano_inicio
        ]

    def _sessoes(self, **kwargs) -> list[dict[str, Any]]:
        """As sessões do período, em ordem de data, com ``url_ata`` nula nas que não têm ata.

        A mesma sessão aparece em mais de uma tabela em 2022: fica uma vez, com a ata, se alguma a traz.

        Raises:
            ScraperError: Se uma lista não tem nenhuma sessão.
        """
        self._download_data(**kwargs)
        sessoes: dict[tuple[str, str], dict[str, Any]] = {}
        for lista, _, _ in self._listas(**{**kwargs, 'atualizar': False}):
            for sessao in self._ler_lista(lista):
                chave = (sessao['data_sessao'], sessao['sessao'])
                if chave not in sessoes or sessoes[chave]['url_ata'] is None:
                    sessoes[chave] = sessao
        inicio, fim = (str(kwargs[campo] or "").strip() for campo in ('data_inicio', 'data_fim'))
        return [
            sessao for (dia, _), sessao in sorted(sessoes.items(), key=lambda item: item[0][0])
            if (not inicio or dia >= inicio) and (not fim or dia <= fim)
        ]

    def _ler_lista(self, lista: Path) -> list[dict[str, Any]]:
        """Lê as tabelas de uma lista de sessões, pelo nome das colunas, que mudam de ordem com os anos.

        Raises:
            ScraperError: Se a página não tem nenhuma sessão.

        Warns:
            UserWarning: Se uma sessão com ata tem data ilegível e fica fora do resultado.
        """
        sessoes = []
        for tabela in self.soup_it(lista.read_text(encoding="utf-8")).select("#content table"):
            nomes: list[str] = []
            for linha in tabela.find_all("tr"):
                if not nomes:
                    nomes = [_corrido(c.get_text(" ")).lower() for c in linha.find_all(["td", "th"])]
                    continue
                celulas = dict(zip(nomes, linha.find_all(["td", "th"])))
                if not {"data", "sessão", "ata"} <= celulas.keys():
                    continue
                dia, nome = (_corrido(celulas[coluna].get_text(" ")) for coluna in ("data", "sessão"))
                url = _url_da_ata(celulas["ata"])
                try:
                    sessoes.append({'data_sessao': _data(dia), 'sessao': nome, 'url_ata': url})
                except ValueError:
                    if url:
                        self._avisar(f"a sessão {nome!r}, de data ilegível ({dia!r}), ficou fora do resultado: {url}")
        if not sessoes:
            raise ScraperError(f"{self.nome_buscador}: nenhuma sessão em {lista}. O site pode ter mudado de layout.")
        return sessoes

    def _baixar_atas(self, urls: list[str]) -> dict[str, Path]:
        """Põe no cache as atas que faltam.

        Args:
            urls: Endereços das atas.

        Returns:
            dict[str, Path]: O arquivo de cada ata que está no cache.

        Raises:
            ScraperError: Se :data:`FALHAS_SEGUIDAS` atas falharam em seguida; as já baixadas ficam no cache.
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.

        Warns:
            UserWarning: Se alguma ata não pôde ser baixada.
        """
        arquivos: dict[str, Path] = {}
        falhas: list[str] = []
        seguidas = 0
        for url in tqdm(dict.fromkeys(urls), desc="Baixando atas"):
            try:
                arquivos[url] = self._pdf(url)
                seguidas = 0
            except (_SemPDF, APIError, requests.RequestException) as erro:
                falhas.append(f"{url} ({erro})")
                seguidas += 1
            if seguidas == FALHAS_SEGUIDAS:
                raise ScraperError(
                    f"{self.nome_buscador}: o download parou após {seguidas} falhas seguidas: {'; '.join(falhas)}. "
                    f"O que já foi baixado está em {self.cache_path} e não será pedido de novo."
                )
        if falhas:
            self._avisar(
                f"{len(falhas)} atas não foram baixadas e ficaram fora do resultado: {'; '.join(falhas)}. Repita a "
                "chamada para tentar só essas."
            )
        return arquivos

    def _pdf(self, url: str) -> Path:
        """Caminho da ata no cache, baixada agora se ainda não está lá. O cache repete as pastas do site.

        Raises:
            _SemPDF: Se o endereço sai da pasta do cache ou não devolveu um PDF.
        """
        caminho = unquote(urlsplit(url).path).lstrip("/")
        destino = self.cache_path / caminho
        if ".." in Path(caminho).parts:
            raise _SemPDF("endereço fora do acervo do Cade")
        if destino.is_file():
            return destino
        r = self._pedir(url)
        if r.status_code != 200:
            raise _SemPDF(f"HTTP {r.status_code}")
        if b"%PDF-" not in r.content[:1024]:
            raise _SemPDF("a resposta não é um PDF")
        _gravar(destino, r.content)
        return destino

    def _pedir(self, url: str) -> requests.Response:
        """Faz o GET, com a pausa e as novas tentativas da base."""
        return self._com_retry(lambda: self._get_inteiro(url))

    def _get_inteiro(self, url: str) -> requests.Response:
        """Faz o GET e confere o tamanho do corpo, que o urllib3 1.x não confere.

        Raises:
            requests.exceptions.ChunkedEncodingError: Se o corpo veio cortado.
        """
        r = self.session.get(url, timeout=self.timeout)
        anunciado = r.headers.get("Content-Length")
        if anunciado and not r.headers.get("Content-Encoding") and len(r.content) != int(anunciado):
            raise requests.exceptions.ChunkedEncodingError(f"vieram {len(r.content)} de {anunciado} bytes")
        return r

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Separa uma ata nos processos que ela traz.

        Args:
            path: O PDF da ata.

        Returns:
            pd.DataFrame: Um processo por linha, na ordem da ata, sem as colunas que vêm da lista de sessões.

        Raises:
            ScraperError: Se o PDF não pôde ser lido ou se nenhum processo foi achado nele.

        Warns:
            UserWarning: Se há letras que o PDF não identifica ou se a numeração da pauta pula um número.
        """
        texto = texto_do_pdf(path)
        if ilegiveis := texto.count(SEM_TEXTO):
            self._avisar(f"{path} tem {ilegiveis} letras que o PDF não identifica, marcadas com {SEM_TEXTO!r}.")
        processos = [_processo(titulo, bloco) for titulo, bloco in _blocos(_linhas(texto))]
        if not processos:
            raise ScraperError("nenhum processo achado; o PDF pode ser digitalizado ou ter outro layout")
        numeros = {processo['item'] for processo in processos} - {None}
        if pulados := set(range(1, max(numeros, default=0) + 1)) - numeros:
            self._avisar(
                f"em {path}, a numeração da pauta pula {sorted(pulados)}: confira se falta processo no resultado."
            )
        return pd.DataFrame(processos, columns=self.colunas).astype({'item': 'Int64'})


def _url_da_ata(celula: Tag) -> str | None:
    """O primeiro link de PDF da célula, por https: o servidor derruba a conexão do http."""
    for a in celula.select("a[href]"):
        url = re.sub(r"^http://", "https://", str(a["href"]).strip())
        if url.startswith(URL_ARQUIVOS):
            return url
    return None


def _linhas(texto: str) -> str:
    """Tira o cabeçalho e o rodapé que o navegador imprime e os espaços repetidos de cada linha."""
    limpo = "\n".join(" ".join(linha.split()) for linha in texto.splitlines())
    return re.sub(r"\n{2,}", "\n", _MARGEM.sub("", limpo))


def _blocos(texto: str) -> list[tuple[re.Match[str], str]]:
    """Os processos de uma ata: o título de cada um e o texto dele, até o próximo ou até o fim dos julgamentos.

    Só é título o que tem as partes ("Representado:") logo depois, antes do título seguinte: o texto
    dos processos e a lista de despachos citam outros processos, sem as partes.
    """
    candidatos = list(_TITULO.finditer(texto))
    limites = [*(t.start() for t in candidatos[1:]), len(texto)]
    titulos = [
        t for t, limite in zip(candidatos, limites)
        if _PAPEL.search(texto, t.end(), min(limite, t.end() + _ATE_O_ROTULO))
    ]
    blocos: list[str] = []
    for titulo, proximo in zip(titulos, [*(t.start() for t in titulos[1:]), len(texto)]):
        fim = _FIM_DOS_PROCESSOS.search(texto, titulo.end(), proximo)
        bloco = texto[titulo.start():fim.start() if fim else proximo]
        if retomada := _RETOMADA.search(bloco):
            anteriores = [t["processo"] for t in titulos[:len(blocos)]]
            if retomada[1] in anteriores:
                blocos[anteriores.index(retomada[1])] += bloco[retomada.start():]
                bloco = bloco[:retomada.start()]
        blocos.append(bloco)
    return list(zip(titulos, blocos))


def _processo(titulo: re.Match[str], bloco: str) -> dict[str, Any]:
    """Lê os campos de um processo da ata.

    Args:
        titulo: O título, achado por :data:`_TITULO`.
        bloco: O texto do processo, a partir do título.
    """
    inicio = titulo.end() - titulo.start()
    relator = _RELATOR.search(bloco, inicio)
    fim = relator or _NARRATIVA.search(bloco, inicio)
    cabecalho = bloco[inicio:fim.start() if fim else len(bloco)]
    papeis = list(_PAPEL.finditer(cabecalho))
    decisao = _DECISAO.search(bloco)
    return {
        'item': int(titulo["item"]) if titulo["item"] else None,
        'classe': _corrido(titulo["classe"]),
        'processo': titulo["processo"],
        'partes': [
            {'papel': papel[1], 'nomes': _corrido(cabecalho[papel.end():proximo])}
            for papel, proximo in zip(papeis, [*(p.start() for p in papeis[1:]), len(cabecalho)])
        ],
        'relator': _corrido(relator[1]).rstrip(".") if relator else None,
        'decisao': _corrido(bloco[decisao.end():]) if decisao else None,
        'texto': _corrido(bloco),
    }
