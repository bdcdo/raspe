"""Testes unitários para a função `scraper()` do scraper_manager.

A função resolve o nome da fonte ("PRESIDENCIA", "IPEA", ...) pela factory
pública de `raspe`. Os construtores não fazem rede.
"""

import pytest

from raspe.schemas.documentacao import fabricas_por_raspador
from raspe.scraper_manager import _FABRICAS, scraper
from raspe.scrapers.camara import ScraperCamaraDeputados
from raspe.scrapers.ipea import IpeaScraper
from raspe.scrapers.nyt import ScraperNYT
from raspe.scrapers.presidencia import ScraperPresidencia
from raspe.scrapers.senado import ScraperSenadoFederal


class TestScraperFactory:
    def test_presidencia(self):
        instance = scraper("presidencia")
        assert isinstance(instance, ScraperPresidencia)

    def test_ipea(self):
        instance = scraper("ipea")
        assert isinstance(instance, IpeaScraper)

    def test_senado(self):
        instance = scraper("senado")
        assert isinstance(instance, ScraperSenadoFederal)

    def test_camara(self):
        instance = scraper("camara")
        assert isinstance(instance, ScraperCamaraDeputados)

    def test_nyt(self):
        """O NYT exige API key — repassada via **kwargs ao construtor."""
        instance = scraper("nyt", api_key="chave-de-teste")
        assert isinstance(instance, ScraperNYT)

    def test_kwargs_repassados_ao_construtor(self):
        instance = scraper("ans", headless=False)
        assert instance._headless is False

    def test_nome_case_insensitive(self):
        """A função normaliza o nome com .upper(), aceitando minúsculas/misturas."""
        assert isinstance(scraper("Presidencia"), ScraperPresidencia)
        assert isinstance(scraper("IPEA"), IpeaScraper)

    def test_nome_invalido_levanta_value_error(self):
        with pytest.raises(ValueError, match="Buscador 'desconhecido' ainda não é suportado"):
            scraper("desconhecido")

    def test_erro_lista_todas_as_fontes_suportadas(self):
        """A mensagem enumera todas as fontes, em ordem alfabética.

        Conferir só uma fonte deixaria passar uma lista cortada; o conjunto de
        fontes é travado em `test_fontes_sao_as_factories_publicas`.
        """
        with pytest.raises(ValueError) as exc:
            scraper("desconhecido")
        listadas = str(exc.value).split("Disponíveis: ", 1)[1].removesuffix(".").split(", ")
        assert listadas == sorted(_FABRICAS)

    def test_fontes_sao_as_factories_publicas(self):
        """Só as funções que devolvem raspador são fontes: utilitário e exceção de `raspe.__all__` ficam fora."""
        esperado = {fabrica.upper() for fabricas in fabricas_por_raspador().values() for fabrica in fabricas}
        assert set(_FABRICAS) == esperado

    @pytest.mark.parametrize("fonte", sorted(_FABRICAS))
    def test_fonte_devolve_o_raspador_de_mesmo_nome(self, fonte):
        """O nome que a classe dá ao logger confere com o da fonte, e acusa factory que devolve a classe errada."""
        kwargs = {"api_key": "chave-de-teste"} if fonte == "NYT" else {}
        assert scraper(fonte, **kwargs).logger.name.upper() == f"RASPE.{fonte}"
