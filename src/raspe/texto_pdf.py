"""Texto de PDFs, com as ligaduras da Calibri recuperadas.

O PDF guarda o desenho de cada letra e, à parte, um mapa do desenho para o caractere (o
``ToUnicode``). A Calibri junta ``ti``, ``tt`` e outros pares num desenho só, e os PDFs impressos
pelo navegador deixam esses desenhos fora do mapa: ``Administrativo`` sai ``Administra vo``. O
número do desenho na fonte é fixo, e este módulo completa o mapa com ele antes de extrair o texto.

O ``pypdf`` é dependência opcional: ``pip install "raspe[pdf]"``.
"""

import re
import struct
from pathlib import Path
from typing import Any

from raspe.exceptions import ScraperError

# Número do desenho na Calibri, igual na regular e na negrito -> letras. Conferidos no contexto em atas do Cade
# de 2018 a 2024: Ofício, artigo, Combustíveis, Matta, Boanarotti.
LIGATURAS_CALIBRI = {304: "fí", 415: "ti", 417: "tí", 425: "tt", 427: "tti"}
# O que fica no lugar do desenho sem caractere conhecido.
SEM_TEXTO = "\ufffd"

_LIGATURAS_UNICODE = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "\xa0": " "})
_CONTROLE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def _importar_pypdf() -> Any:
    """Importa o ``pypdf``, que só as fontes em PDF usam.

    Raises:
        ScraperError: Se ele não está instalado.
    """
    try:
        import pypdf  # pylint: disable=import-outside-toplevel
    except ImportError as erro:
        raise ScraperError('A leitura de PDF usa o pypdf. Instale com: pip install "raspe[pdf]"') from erro
    return pypdf


def _desenhos_da_fonte(fonte: bytes) -> dict[int, int]:
    """Lê, de uma fonte TrueType embutida, o número do desenho de cada código.

    Só o formato 6 da tabela ``cmap``, o que o Ghostscript grava; outra fonte dá um dicionário vazio.

    Args:
        fonte: O arquivo da fonte.

    Returns:
        dict[int, int]: Código do caractere no PDF -> número do desenho.
    """
    try:
        (n_tabelas,) = struct.unpack_from(">H", fonte, 4)
        tabelas = {tag: inicio for tag, _, inicio, _ in struct.iter_unpack(">4sIII", fonte[12:12 + 16 * n_tabelas])}
        cmap = tabelas[b"cmap"]
        (n_subtabelas,) = struct.unpack_from(">H", fonte, cmap + 2)
        for i in range(n_subtabelas):
            inicio = cmap + struct.unpack_from(">HHI", fonte, cmap + 4 + 8 * i)[2]
            formato, _, _, primeiro, total = struct.unpack_from(">5H", fonte, inicio)
            if formato == 6:
                return dict(enumerate(struct.unpack_from(f">{total}H", fonte, inicio + 10), primeiro))
    except (struct.error, KeyError):
        pass
    return {}


def _completar_mapa(fonte: Any, pypdf: Any) -> None:
    """Acrescenta ao ``ToUnicode`` de uma fonte Calibri os códigos das ligaduras.

    Args:
        fonte: O dicionário da fonte no PDF, mudado no lugar.
        pypdf: O módulo.
    """
    if "Calibri" not in str(fonte.get("/BaseFont")) or "/ToUnicode" not in fonte:
        return
    if fonte.get("/Encoding") == "/Identity-H":
        # O código já é o número do desenho.
        codigos, casas = LIGATURAS_CALIBRI, 4
    else:
        embutida = fonte.get("/FontDescriptor", {}).get_object().get("/FontFile2")
        if embutida is None:
            return
        desenhos = _desenhos_da_fonte(embutida.get_object().get_data())
        codigos = {c: LIGATURAS_CALIBRI[d] for c, d in desenhos.items() if d in LIGATURAS_CALIBRI}
        casas = 2
    if not codigos:
        return
    linhas = "".join(f"<{c:0{casas}x}> <{letras.encode('utf-16-be').hex()}>\n" for c, letras in codigos.items())
    bloco = f"{len(codigos)} beginbfchar\n{linhas}endbfchar\nendcmap"
    mapa = fonte["/ToUnicode"].get_object().get_data().decode("latin-1")
    novo = pypdf.generic.DecodedStreamObject()
    # O último valor de um código vale, e o bloco vai no fim.
    novo.set_data(mapa.replace("endcmap", bloco, 1).encode("latin-1"))
    fonte[pypdf.generic.NameObject("/ToUnicode")] = novo


def texto_do_pdf(caminho: str | Path) -> str:
    """Extrai o texto de um PDF digital, com uma quebra de linha por linha impressa.

    Não faz OCR: a página escaneada sai vazia.

    Args:
        caminho: O arquivo PDF.

    Returns:
        str: O texto das páginas; :data:`SEM_TEXTO` marca o desenho sem caractere conhecido.

    Raises:
        ScraperError: Se o ``pypdf`` não está instalado ou se o arquivo não pôde ser lido.
    """
    pypdf = _importar_pypdf()
    try:
        leitor = pypdf.PdfReader(caminho)
        prontas: set[int] = set()
        paginas = []
        for pagina in leitor.pages:
            for fonte in pagina["/Resources"].get_object().get("/Font", {}).get_object().values():
                fonte = fonte.get_object()
                if id(fonte) not in prontas:
                    prontas.add(id(fonte))
                    _completar_mapa(fonte, pypdf)
            paginas.append(pagina.extract_text())
    except pypdf.errors.PyPdfError as erro:
        raise ScraperError(f"o PDF {caminho} não pôde ser lido ({type(erro).__name__}: {erro})") from erro
    return _CONTROLE.sub(SEM_TEXTO, "\n".join(paginas).translate(_LIGATURAS_UNICODE))
