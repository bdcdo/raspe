"""
raspe - Raspadores para Pesquisas Acadêmicas

Biblioteca Python para coleta automatizada de dados de fontes brasileiras.
Fornece acesso simplificado a dados legislativos, jurídicos e acadêmicos.

Cada órgão ou fonte é um objeto, e cada coleta é um método dele, que devolve um DataFrame:

    import raspe

    presidencia = raspe.scraper("presidencia")
    dados = presidencia.legislacao(pesquisa="meio ambiente")

    camara = raspe.scraper("camara")
    projetos = camara.proposicoes(pesquisa="educação", ano=2024)

Os objetos ficam em ``raspe/orgaos/``, um módulo por órgão (ver :mod:`raspe.orgaos`).
"""

from importlib.metadata import version

from . import scrapers
from .exceptions import SeleniumError  # Alias para compatibilidade
from .exceptions import (
    APIError,
    APIKeyError,
    BrowserError,
    CaptchaError,
    DriverNotInstalledError,
    RateLimitError,
    ScraperError,
    ValidationError,
)
from .scraper_manager import scraper
from .utils import check, expand, extract, remove_duplicates, validar_data, validar_intervalo_datas

__version__ = version("raspe")

__all__ = [
    "scraper",
    "scrapers",
    # Utilitários
    "expand",
    "remove_duplicates",
    "extract",
    "check",
    "validar_data",
    "validar_intervalo_datas",
    # Exceções
    "ScraperError",
    "APIKeyError",
    "RateLimitError",
    "CaptchaError",
    "APIError",
    "ValidationError",
    "BrowserError",
    "SeleniumError",  # Alias para compatibilidade
    "DriverNotInstalledError",
]
