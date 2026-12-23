"""Nenhum raspador anuncia uma compressão que o ambiente não sabe desfazer."""

import pytest
from urllib3.util.request import ACCEPT_ENCODING

from raspe.base_scraper import BaseScraper
from tests.schemas.test_schema_coverage import ESPERADOS

# Os raspadores com navegador não montam cabeçalhos: quem os manda é o próprio navegador.
_HTTP = [classe for classe in ESPERADOS if issubclass(classe, BaseScraper)]


@pytest.mark.parametrize("classe", _HTTP, ids=lambda classe: classe.__name__)
def test_accept_encoding_so_anuncia_o_que_se_descomprime(classe):
    """Com ``br`` no cabeçalho e sem ``brotli`` instalado, a página chegava ilegível."""
    sessao = ESPERADOS[classe].construir().session
    anunciados = {item.strip() for item in str(sessao.headers.get("Accept-Encoding", "")).split(",") if item.strip()}
    assert anunciados <= set(ACCEPT_ENCODING.split(","))
