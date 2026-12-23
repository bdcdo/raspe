"""Contratos offline de ``raspe.camara_despesas()`` (``/deputados/{id}/despesas``).

Samples reais, de ``tests/fixtures/capture/camara_deputados.py``. A API filtra o
ano só dentro da legislatura (sem ``idLegislatura``, a atual): o raspador pede as
legislaturas que têm dias no ano.
"""

from datetime import date, timedelta

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.schemas import InputCamaraDespesas, OutputCamaraDespesas
from raspe.scrapers.camara_deputados import ScraperCamaraDespesas, legislaturas_do_ano
from tests._helpers import registrar_pagina_api

API = "https://dadosabertos.camara.leg.br/api/v2/deputados"
COLUNAS = OutputCamaraDespesas.colunas()
TAM = "02012862000160"


def _registrar(deputado: int, amostra: str, total: int, pagina: int = 1, **params: str) -> None:
    registrar_pagina_api(
        f"{API}/{deputado}/despesas", "camara_deputados", f"camara_despesas/{amostra}", total, pagina, **params
    )


@pytest.fixture
def scraper():
    return ScraperCamaraDespesas(debug=False)


class TestRasparContract:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_paginacao_com_a_legislatura_do_ano(self, scraper, mocker):
        """74041 em 2025, fornecedor TAM: 142 despesas em duas páginas; 2025 é da 57ª legislatura."""
        dormir = mocker.patch("time.sleep")
        filtros = {"ano": "2025", "idLegislatura": "57", "cnpjCpfFornecedor": TAM}
        _registrar(74041, "page_01", 142, 1, **filtros)
        _registrar(74041, "page_02", 142, 2, **filtros)

        df = scraper.raspar(id_deputado=74041, ano=2025, cnpj_cpf_fornecedor=TAM)

        assert list(df.columns) == COLUNAS
        assert len(df) == 142
        assert (df["id_deputado"] == 74041).all() and (df["ano"] == 2025).all()
        assert (df["cnpj_cpf_fornecedor"] == TAM).all()
        assert str(df["valor_liquido"].dtype) == "float64"
        dormir.assert_called_once_with(0.5)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_legislatura_explicita(self, scraper):
        """Com ``id_legislatura``, o raspador manda a que veio: janeiro de 2023 é da 56ª."""
        _registrar(204379, "single_page", 9, ano="2023", idLegislatura="56")

        df = scraper.raspar(id_deputado=204379, ano=2023, id_legislatura=56)

        assert list(df.columns) == COLUNAS
        assert len(df) == 9
        assert (df["legislatura"] == 56).all() and (df["mes"] == 1).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar(74041, "no_results", 0, ano="2020", idLegislatura="56")

        df = scraper.raspar(id_deputado=74041, ano=2020)

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_deputados_uma_consulta_por_item(self, scraper, mocker):
        mocker.patch("time.sleep")
        _registrar(204379, "single_page", 9, ano="2023", idLegislatura="56", mes="1")
        _registrar(74041, "no_results", 0, ano="2023", idLegislatura="56", mes="1")

        df = scraper.raspar(id_deputado=[204379, 74041], ano=2023, id_legislatura=56, mes=1)

        assert df["id_deputado"].tolist() == [204379] * 9


def test_cnpj_com_pontuacao_vai_so_com_os_digitos():
    entrada = InputCamaraDespesas(id_deputado=74041, ano=2025, cnpj_cpf_fornecedor="02.012.862/0001-60")
    assert entrada.cnpj_cpf_fornecedor == TAM


class TestAnoELegislatura:
    """Prova de que o ano não sai cortado: o raspador pede toda legislatura com dias no ano."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_ano_em_que_comeca_a_legislatura_pede_as_duas(self, scraper):
        """Em 2023, janeiro é da 56ª; só ``ano=2023`` deixaria de fora as despesas de janeiro."""
        _registrar(204379, "single_page", 9, ano="2023", idLegislatura="56,57")

        assert len(scraper.raspar(id_deputado=204379, ano=2023)) == 9

    @responses.activate(assert_all_requests_are_fired=True)
    def test_so_legislatura_vai_sem_ano(self, scraper):
        _registrar(204379, "single_page", 9, idLegislatura="56")

        assert len(scraper.raspar(id_deputado=204379, id_legislatura=56)) == 9

    @pytest.mark.parametrize("ano", range(1951, 2040))
    def test_legislaturas_do_ano_cobrem_todos_os_dias(self, ano):
        """Cada dia do ano cai numa das legislaturas pedidas (a 57ª vai de 01/02/2023 a 31/01/2027)."""
        pedidas = {int(numero) for numero in legislaturas_do_ano(ano).split(",")}
        dia = date(ano, 1, 1)
        while dia.year == ano:
            inicio_da_atual = dia.year if dia.month >= 2 else dia.year - 1
            assert 57 + (inicio_da_atual - 2023) // 4 in pedidas
            dia += timedelta(days=1)
        assert len(pedidas) == (2 if (ano - 2023) % 4 == 0 else 1)


class TestRecusas:
    @responses.activate
    @pytest.mark.parametrize(
        ("parametros", "mensagem"),
        [
            ({"id_deputado": 74041}, "precisa de 'ano' ou 'id_legislatura'"),
            ({"id_deputado": 74041, "mes": 3}, "precisa de 'ano' ou 'id_legislatura'"),
            ({"ano": 2024}, "'id_deputado': parâmetro obrigatório ausente"),
            ({"id_deputado": 74041, "ano": 2024, "mes": 13}, "mes"),
            ({"id_deputado": 74041, "ano": 24}, "quatro dígitos"),
            ({"id_deputado": 74041, "ano": 1950}, "1951"),
            ({"id_deputado": 74041, "ano": 2025, "cnpj_cpf_fornecedor": 2012862000160}, "11 \\(CPF\\) ou 14"),
            ({"id_deputado": 74041, "ano": 2025, "cnpj_cpf_fornecedor": "123"}, "11 \\(CPF\\) ou 14"),
        ],
    )
    def test_recusa_antes_de_pedir(self, scraper, parametros, mensagem):
        with pytest.raises(ValidationError, match=mensagem):
            scraper.raspar(**parametros)
