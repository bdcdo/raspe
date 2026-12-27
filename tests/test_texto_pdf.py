"""Testes de :mod:`raspe.texto_pdf`, sobre atas reais do Cade e PDFs montados aqui."""

import struct
import sys

import pytest

from raspe.exceptions import ScraperError
from raspe.texto_pdf import SEM_TEXTO, _desenhos_da_fonte, texto_do_pdf
from tests._helpers import _resolve


def test_ligaduras_da_calibri_sao_recuperadas():
    texto = texto_do_pdf(_resolve("cade_atas", "raspar/ata_144.pdf"))
    assert SEM_TEXTO not in texto
    for palavra in ("Administrativo", "Ofícios", "Metalúrgica"):
        assert palavra in texto


def test_pdf_ilegivel_levanta(tmp_path):
    (tmp_path / "a.pdf").write_bytes(b"%PDF-1.4 quebrado")
    with pytest.raises(ScraperError, match="não pôde ser lido"):
        texto_do_pdf(tmp_path / "a.pdf")


def test_sem_pypdf_diz_como_instalar(mocker, tmp_path):
    mocker.patch.dict(sys.modules, {"pypdf": None})
    with pytest.raises(ScraperError, match=r'pip install "raspe\[pdf\]"'):
        texto_do_pdf(tmp_path / "a.pdf")


def _fonte(formato: int) -> bytes:
    cmap = struct.pack(">HHHHI", 0, 1, 1, 0, 12) + struct.pack(">7H", formato, 14, 0, 33, 2, 415, 7)
    return struct.pack(">IHHHH", 0x10000, 1, 0, 0, 0) + struct.pack(">4sIII", b"cmap", 0, 28, len(cmap)) + cmap


@pytest.mark.parametrize("fonte, esperado", [
    (_fonte(6), {33: 415, 34: 7}),
    (_fonte(4), {}),
    (b"", {}),
    (struct.pack(">IHHHH", 0x10000, 0, 0, 0, 0), {}),
])
def test_desenhos_da_fonte(fonte, esperado):
    assert _desenhos_da_fonte(fonte) == esperado
