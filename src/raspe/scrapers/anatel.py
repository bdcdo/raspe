"""Resoluções da Anatel: situação (vigente ou revogada), ementa e texto.

A lista sai do índice que a agência publica nos dados abertos, e o texto, da página de cada resolução
(``informacoes.anatel.gov.br/legislacao/resolucoes``).

Exemplo:
    >>> anatel = raspe.scraper("anatel")
    >>> vigentes = anatel.normas(situacao="Vigente")
    >>> textos = anatel.normas_textos(url=vigentes["url"].tolist())
    >>> alteradas = textos[textos["alterada_por"].str.len() > 0]
"""

import copy
import functools
import re
import warnings
import zipfile
from typing import IO

import pandas as pd
import requests
from bs4 import BeautifulSoup, Tag

from ..api_scraper import DocumentoPorId, Rota
from ..arquivo_scraper import ArquivoDoAno, ArquivosEmCacheScraper, contem
from ..exceptions import ScraperError
from ..html_scraper import HTMLScraper
from ..schemas.anatel import InputAnatel, InputAnatelNormasTextos, OutputAnatel, OutputAnatelNormasTextos
from ..utils import avaliar_busca, ler_dia, nivel_de_pilha_fora_do_pacote, texto_exibido

URL_RESOLUCOES = "https://informacoes.anatel.gov.br/legislacao/resolucoes"

_MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
          "novembro", "dezembro")
# Aceita as datas sem um dos "de", como em "16 dezembro de 1998" e "19 de setembro 2002".
_DATA_POR_EXTENSO = re.compile(
    rf"(\d{{1,2}})[º°o]?\s+(?:de\s+)?({'|'.join(_MESES)})\s+(?:de\s+)?(\d{{4}})", re.IGNORECASE
)

# "(Redação dada pela Resolução nº 718, ...)", "(Incluído pela ...)", "(Parágrafo único renumerado pela ...)". O verbo
# vem logo antes do "pela", para não casar com "(... aprovado pela Resolução nº 73 ...)"; entre os dois só cabem
# "parcialmente" e um aposto, como em "(Revogado, a partir de 2/9/2023, pela ...)".
_NOTA = re.compile(
    r"\([^()]{0,40}?\b(?:dada|alterad|inclu[ií]d|acrescid|acrescentad|inserid|revogad|renumerad|substitu[ií]d|"
    r"suprimid|exclu[ií]d|suspens|prorrogad|retificad)[oa]?s?(?:\s+parcialmente)?(?:,[^()]{0,60},)?\s+pel[oa]s?\s+"
    r"(?:[^()]{0,40}\sda\s+)?(Resoluç(?:[^()]|\([^()]*\))*)\)",
    re.IGNORECASE,
)
# O "nº" só pode faltar logo depois de "Resolução" e na forma "3/2004", para não ler o dia de uma data como número.
_NUMERO_E_ANO = re.compile(
    r"(?:(Conjunta|Interna)\s+)?(?:Anatel\s+)?(?:n\.?[º°o]\s*|(?<=Resolução\s)|(?<=\s)(?=\d+/\d{4}\b))"
    r"(\d+)(?:/|,?\s*de\s[^()]*?)(\d{4})",
    re.IGNORECASE,
)
# Daí em diante a nota fala de outra norma, como em "(Alterada pela Resolução nº 5/2005, que alterou a ... nº 3/2001)".
_OUTRA_NORMA = re.compile(r"\bque\b|\baprovad", re.IGNORECASE)
# Fim do cabeçalho da página, em que "(Revogada pela Resolução nº ...)" fala da norma inteira.
_FIM_DO_CABECALHO = re.compile(r"não substitui o publicado|\bRESOLVE\b", re.IGNORECASE)


def _data_por_extenso(texto: str) -> str | None:
    """A primeira data por extenso de um texto, em YYYY-MM-DD.

    Examples:
        >>> _data_por_extenso("Resolução Anatel nº 780, de 1º de agosto de 2025")
        '2025-08-01'
    """
    achada = _DATA_POR_EXTENSO.search(texto)
    if achada is None:
        return None
    dia, mes, ano = achada.groups()
    return f"{ano}-{_MESES.index(mes.lower()) + 1:02d}-{int(dia):02d}"


class ScraperAnatel(ArquivosEmCacheScraper):
    """Resoluções da Anatel, com a situação de cada uma.

    Regras do arquivo, vistas em 2026-12-28:

    - Um ZIP de 1 MB, com a lista inteira em ``Resolucoes.csv``: 774 resoluções de 1997 a 2026, 85 vigentes e
      689 revogadas. A Anatel a refaz todo dia útil; os outros CSVs do ZIP estão parados desde 2024 ou 2025.
    - A situação só tem dois valores. A resolução alterada consta como ``Vigente``, e as alterações estão no texto
      (ver :class:`ScraperAnatelNormasTextos`).
    - Faltam 24 números entre 1 e 794 (o primeiro é o 194), que o arquivo não explica.
    - O endereço do arquivo traz ``AAAA`` no lugar do ano e, assim, responde 404. O raspador põe o ano da
      resolução ou, nas conjuntas, a pasta delas.
    - Só resoluções. Súmulas, portarias, atos e resoluções internas têm páginas próprias, sem arquivo.
    """

    nome = "ANATEL"
    schema_entrada = InputAnatel
    schema_saida = OutputAnatel
    publicador = "a Anatel"
    # O portal declara o arquivo válido por quatro horas (``Cache-Control: max-age=14400``).
    HORAS_SEM_CONFERIR = 4

    @property
    def api_base(self) -> str:
        return "https://www.anatel.gov.br/dadosabertos/paineis_de_dados/regulamentacao/resolucoes.zip"

    @staticmethod
    def _nome_da_coluna(cabecalho: str) -> str:
        """O cabeçalho como veio: :meth:`_ajustar_colunas` monta as colunas do schema."""
        return cabecalho

    def _arquivos_da_busca(self, **kwargs) -> dict[int, ArquivoDoAno]:
        """O arquivo, que é um só."""
        return {0: ArquivoDoAno(self.api_base)}

    def _abrir(self, path: str) -> IO[bytes]:
        """Abre a lista de resoluções dentro do ZIP.

        Args:
            path: O ZIP do cache.

        Returns:
            IO[bytes]: O CSV.

        Raises:
            zipfile.BadZipFile: Se o arquivo não é um ZIP.
            ValueError: Se ele não traz a lista.
        """
        with zipfile.ZipFile(path) as z:
            membro = next((nome for nome in z.namelist() if nome.endswith("/Resolucoes.csv")), None)
            if membro is None:
                raise ValueError(f"o zip não traz Resolucoes.csv: {z.namelist()}")
            return z.open(membro)

    def _ajustar_colunas(self, bloco: pd.DataFrame) -> pd.DataFrame:
        """Monta as colunas do schema a partir das do arquivo.

        Args:
            bloco: Linhas do arquivo, com o cabeçalho dele.

        Returns:
            pd.DataFrame: As linhas, com as colunas do schema de saída, em texto.

        Raises:
            ValueError: Se falta uma coluna.

        Warns:
            UserWarning: Se não saiu a data do título de alguma resolução.
        """
        usadas = ['id', 'title', 'pub_up', 'ResRevog', 'metadesc', 'Link', 'Numero', 'TipoTAG_sit', 'TipoTAG_tema',
                  'TipoRES', 'data_rev', 'metakey']
        if faltam := [coluna for coluna in usadas if coluna not in bloco.columns]:
            raise ValueError(f"o cabeçalho mudou: faltam {faltam}")
        bloco = bloco[usadas].apply(self._aparar)
        conjunta = bloco['TipoRES'] == "Resolução Conjunta"
        data = bloco['title'].map(_data_por_extenso, na_action='ignore').astype(object)
        # Aqui, e não no resultado: a busca por ano deixa de fora justamente as que estão sem data.
        if sem_data := bloco.loc[data.isna(), 'title'].tolist():
            warnings.warn(
                f"{self._metodo}: não foi possível ler a data no título de {len(sem_data)} resoluções do índice. Elas "
                f"ficam sem data, ano e endereço, e a busca por ano não as acha: {sem_data[:5]}",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        ano = data.str[:4]
        pasta = ano.mask(conjunta, "resolucoes-conjuntas")
        return pd.DataFrame({
            'id': bloco['id'],
            'tipo': conjunta.map({True: "Resolução Conjunta", False: "Resolução"}),
            # As conjuntas vêm como "1,1", "2,1"...
            'numero': bloco['Numero'].str.split(",").str[0],
            'ano': ano,
            'data': data,
            'titulo': bloco['title'],
            # Há ementas com as quebras de linha do PDF de onde foram copiadas.
            'descricao': bloco['metadesc'].str.split().str.join(" "),
            'situacao': bloco['TipoTAG_sit'],
            'revogada_por': bloco['ResRevog'].str.split(",").str[0],
            'data_revogacao': bloco['data_rev'].map(ler_dia, na_action='ignore'),
            'tema': bloco['TipoTAG_tema'],
            'palavras_chave': bloco['metakey'],
            'data_publicacao': bloco['pub_up'].map(ler_dia, na_action='ignore'),
            'url': URL_RESOLUCOES + "/" + pasta + "/" + bloco['Link'].str.split("/").str[-1],
        })

    def _filtrar(self, bloco: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Corta pelo texto, pelo número, pelo ano, pela situação e pelo tema.

        Args:
            bloco: Linhas do arquivo.
            **kwargs: Parâmetros já validados por ``raspar()``.

        Returns:
            pd.DataFrame: As linhas que passam nos filtros.
        """
        ficam = pd.Series(True, index=bloco.index)
        for coluna, pedido in (('numero', kwargs['numero']), ('ano', kwargs['ano']), ('situacao', kwargs['situacao'])):
            if pedido:
                ficam &= bloco[coluna] == str(pedido)
        if tema := kwargs['tema']:
            ficam &= contem(bloco['tema'], tema)
        onde = bloco['titulo'].str.cat(bloco[['descricao', 'tema', 'palavras_chave']], sep="\0", na_rep="")

        @functools.cache
        def achados(termo: str) -> pd.Series:
            return contem(onde, termo.replace('"', ""))

        ficam &= pd.Series(
            [avaliar_busca(kwargs['pesquisa'], lambda termo, i=i: bool(achados(termo)[i])) for i in onde.index],
            index=onde.index, dtype=bool,
        )
        filtrado: pd.DataFrame = bloco[ficam]
        return filtrado


def _linhas(corpo: Tag) -> str:
    """O texto de uma página, uma linha por parágrafo e por linha de tabela, com as células separadas por ``|``.

    Args:
        corpo: O elemento com o texto; não é alterado.

    Returns:
        str: As linhas, sem as vazias.
    """
    corpo = copy.copy(corpo)
    # De dentro para fora, para a tabela dentro de uma célula virar texto antes da de fora.
    for linha in reversed(corpo.find_all("tr")):
        celulas = [texto_exibido(celula) for celula in linha.find_all(["td", "th"], recursive=False)]
        cheias = [celula for celula in celulas if celula]
        # A célula vazia fica, para as outras não mudarem de coluna, menos na linha de uma célula só, que é a da ementa
        # nas páginas. Os espaços separam as linhas de uma tabela interna.
        linha.string = f" {' | '.join(celulas if len(cheias) > 1 else cheias)} "
    for bloco in corpo.find_all(["p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6"]):
        # Dentro do bloco: ao lado dele, o bs4 procura a posição entre os irmãos a cada vez, e a página longa demora.
        bloco.insert(0, "\0")
        bloco.append("\0")
    # A quebra de linha do HTML é só espaço; a de verdade é a dos blocos.
    linhas = (" ".join(linha.split()) for linha in corpo.get_text().split("\0"))
    return "\n".join(linha for linha in linhas if linha)


def _alterada_por(texto: str) -> list[str]:
    """As resoluções das notas de alteração de um texto, como ``número/ano``, na ordem em que aparecem.

    As conjuntas e as internas, de numeração própria, saem como ``Conjunta número/ano`` e ``Interna número/ano``.

    Examples:
        >>> _alterada_por("Art. 1º ... (Redação dada pela Resolução nº 718, de 07 de fevereiro de 2020)")
        ['718/2020']
    """
    fim = _FIM_DO_CABECALHO.search(texto)
    notas = _NOTA.findall(texto, fim.end() if fim else 0)
    return list(dict.fromkeys(
        f"{serie.capitalize()} {numero}/{ano}".lstrip()
        for nota in notas for serie, numero, ano in _NUMERO_E_ANO.findall(_OUTRA_NORMA.split(nota, maxsplit=1)[0])
    ))


class ScraperAnatelNormasTextos(HTMLScraper, DocumentoPorId):
    """Texto das resoluções da Anatel, uma linha por endereço pedido.

    Regras do portal, vistas em 2026-12-28:

    - A página traz o texto atualizado. O dispositivo revogado e a redação anterior ficam riscados
      (``text-decoration: line-through``), seguidos de uma nota com a resolução que os mudou.
    - A resolução revogada fica inteira riscada, menos a ementa e as notas.
    - Cada resolução é um pedido, de 0,2 a 0,6 s. O endereço que não existe responde 404, e a linha sai com as
      demais colunas nulas e um aviso.
    """

    nome = "ANATEL_NORMAS_TEXTOS"
    api_raiz = URL_RESOLUCOES
    schema_entrada = InputAnatelNormasTextos
    schema_saida = OutputAnatelNormasTextos
    rotas = {
        'url': Rota(
            "/{pasta}/{pagina}",
            padrao_id=rf"{re.escape(URL_RESOLUCOES)}/(?P<pasta>[\w-]+)/(?P<pagina>\d+-[^/?#]+)",
        ),
    }

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self.session.headers.update({"Accept": "text/html"})
        self.sleep_time = 1

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Uma página, ou nenhuma se o portal não a tiver (404).

        Args:
            r0: Resposta do portal.

        Returns:
            int: 1 ou 0.

        Raises:
            APIError: Se o portal recusar o pedido.
            ScraperError: Se a página não for a de uma resolução (manutenção, verificação anti-robô).
        """
        if r0.status_code == 404:
            return 0
        self._levantar_se_recusada(r0)
        self._corpo(self.soup_it(r0.content))
        return 1

    def _corpo(self, soup: BeautifulSoup) -> Tag:
        """O elemento com a resolução.

        Args:
            soup: A página.

        Returns:
            Tag: O elemento, com título, datas e texto.

        Raises:
            ScraperError: Se a página não o traz.
        """
        corpo = soup.select_one("div.item-page")
        if corpo is None or corpo.h1 is None:
            raise ScraperError(
                f"{self._metodo}: {self._url} não trouxe o texto de uma resolução (título da página: "
                f"'{soup.title.get_text(strip=True) if soup.title else ''}'). O site pode estar em manutenção, "
                "exigindo verificação anti-robô ou com layout novo."
            )
        return corpo

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict) -> None:
        """Avisa das páginas que o portal não tem.

        Args:
            resultado: O resultado, já conferido.
            parametros: Os parâmetros validados.

        Warns:
            UserWarning: Se algum endereço respondeu 404.
        """
        faltando = resultado.loc[resultado['titulo'].isna(), 'url'].tolist()
        if faltando:
            warnings.warn(
                f"{self._metodo}: o portal não tem {len(faltando)} de {len(resultado)} páginas, que saem com as "
                f"demais colunas nulas: {faltando[:5]}{'...' if len(faltando) > 5 else ''}",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê a página de uma resolução.

        Args:
            path: Caminho da página salva.

        Returns:
            pd.DataFrame: Uma linha, com as colunas de ``self.colunas``.

        Raises:
            ScraperError: Se a página não é a de uma resolução.
        """
        with open(path, encoding="utf-8") as arquivo:
            corpo = self._corpo(self.soup_it(arquivo.read()))
        assert corpo.h1 is not None
        titulo = texto_exibido(corpo.h1.extract())
        atualizacao = corpo.select_one(".documentModified")
        data = _data_por_extenso(texto_exibido(atualizacao)) if atualizacao else None
        # As datas e o contador de acessos da página não fazem parte da norma.
        for menu in corpo.select("ul.actions, .documentByLine"):
            menu.decompose()
        texto = _linhas(corpo)
        for riscado in corpo.select('s, strike, del, [style*="line-through"]'):
            riscado.decompose()
        return pd.DataFrame([{
            'titulo': titulo,
            'data_atualizacao': data,
            'alterada_por': _alterada_por(texto),
            'texto': texto,
            'texto_sem_riscados': _linhas(corpo),
        }], columns=self.colunas)
