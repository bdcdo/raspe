"""Testes do que ``import raspe`` expõe."""

import subprocess
import sys

import raspe
from raspe.scraper_manager import nomes_dos_orgaos, scraper


class TestExports:
    def test_version_disponivel(self):
        assert isinstance(raspe.__version__, str)

    def test_scraper_e_a_porta_de_entrada(self):
        assert raspe.scraper is scraper

    def test_classes_de_raspador_vem_com_o_import(self):
        """``raspe.scrapers`` funciona sem importar o submódulo à parte."""
        codigo = "import raspe; raspe.scrapers.ScraperCFM"
        subprocess.run([sys.executable, "-c", codigo], check=True)

    def test_nao_ha_funcao_por_fonte(self):
        """As fontes saem de ``raspe.scraper()``; a função por fonte (``raspe.camara()``) foi removida."""
        assert not set(nomes_dos_orgaos()) & set(vars(raspe))

    def test_funcoes_uteis_reexportadas(self):
        """Funções utilitárias estão acessíveis a partir do pacote."""
        assert callable(raspe.expand)
        assert callable(raspe.remove_duplicates)
        assert callable(raspe.extract)
        assert callable(raspe.check)
        assert callable(raspe.validar_data)
        assert callable(raspe.validar_intervalo_datas)

    def test_excecoes_reexportadas(self):
        """As exceções customizadas são acessíveis pelo pacote raiz."""
        assert raspe.ScraperError is not None
        assert raspe.RateLimitError is not None
        assert raspe.CaptchaError is not None
        assert raspe.APIError is not None
        assert raspe.ValidationError is not None
        assert raspe.BrowserError is not None
        assert raspe.SeleniumError is raspe.BrowserError
        assert raspe.DriverNotInstalledError is not None
        assert raspe.APIKeyError is not None
