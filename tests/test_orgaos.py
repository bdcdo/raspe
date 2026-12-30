"""Testes da base ``Orgao`` e de cada coleta dos módulos de ``raspe.orgaos``."""

import inspect
import logging

import pandas as pd
import pytest

import raspe
from raspe.exceptions import APIKeyError, ScraperError, ValidationError
from raspe.orgao import Orgao, coleta
from raspe.scraper_manager import classe_do_orgao, nomes_dos_orgaos
from raspe.scrapers import ScraperANS, ScraperCamaraVotos, ScraperNYT, ScraperPresidencia
from tests._helpers import navegador_falso

COLETAS = [(orgao, nome) for orgao in nomes_dos_orgaos() for nome in classe_do_orgao(orgao).coletas()]

# Coletas anteriores à regra do nome do raspador (``<ORGAO>_<METODO>``), que dá nome ao logger e à
# pasta dos arquivos baixados. Coleta nova segue a regra, e a lista não cresce.
NOMES_ANTIGOS = {
    ("camara", "deputados_despesas"): "camara_despesas",
    ("receita", "normas_textos"): "receita_textos",
    ("receita", "normas_relacoes"): "receita_relacoes",
    ("receita", "decisoes_drj"): "drj",
}


def _orgao(nome, **opcoes):
    return raspe.scraper(nome, **({"api_key": "chave-de-teste"} if nome == "nyt" else {}), **opcoes)


@pytest.mark.parametrize(("orgao", "nome"), COLETAS, ids=".".join)
class TestCadaColeta:
    def test_usa_o_raspador_de_mesmo_nome(self, orgao, nome):
        """Acusa o método ligado à classe errada. A coleta principal pode levar só o nome do órgão."""
        raspador = _orgao(orgao)._raspador(nome)
        assert raspador.nome_buscador.lower() in {orgao, NOMES_ANTIGOS.get((orgao, nome), f"{orgao}_{nome}")}

    def test_assinatura_e_docstring_saem_do_schema(self, orgao, nome):
        metodo = getattr(_orgao(orgao), nome)
        campos = metodo.raspador.schema_entrada.model_fields
        parametros = inspect.signature(metodo).parameters
        assert list(parametros) == list(campos)
        for parametro, campo in campos.items():
            assert (parametros[parametro].default is inspect.Parameter.empty) == campo.is_required()
            assert f"\n    {parametro}: " in metodo.__doc__
        assert f'>>> {orgao} = raspe.scraper("{orgao}"' in metodo.__doc__
        assert f"{orgao}.{nome}(" in metodo.__doc__

    def test_debug_chega_ao_raspador(self, orgao, nome):
        raspador = _orgao(orgao, debug=False)._raspador(nome)
        assert raspador.debug is False
        assert raspador.logger.level == logging.INFO

    def test_erro_de_validacao_cita_o_metodo_publico(self, orgao, nome):
        with pytest.raises(ValidationError, match=rf"^{orgao}\.{nome}\(\) recebeu parâmetros inválidos"):
            getattr(_orgao(orgao), nome)(parametro_que_nao_existe=1)


@pytest.mark.parametrize("orgao", nomes_dos_orgaos())
def test_so_uma_coleta_leva_o_nome_do_orgao(orgao):
    objeto = _orgao(orgao)
    assert sum(objeto._raspador(nome).nome_buscador.lower() == orgao for nome in objeto.coletas()) <= 1


class TestOrgao:
    def test_coleta_devolve_o_resultado_do_raspar(self, mocker):
        resultado = pd.DataFrame({"a": [1]})
        raspar = mocker.patch.object(ScraperCamaraVotos, "raspar", return_value=resultado)
        assert raspe.scraper("camara").votos(id_votacao="1713431-120") is resultado
        raspar.assert_called_once_with(id_votacao="1713431-120")

    def test_coleta_so_aceita_parametros_por_nome(self):
        with pytest.raises(TypeError):
            raspe.scraper("camara").votos("1713431-120")

    def test_raspador_e_o_mesmo_entre_chamadas_do_objeto(self):
        """Uma instância por chamada perderia a sessão e o intervalo entre pedidos."""
        camara = raspe.scraper("camara")
        assert camara._raspador("votos") is camara._raspador("votos")
        assert camara._raspador("votos") is not raspe.scraper("camara")._raspador("votos")

    def test_criar_o_objeto_nao_cria_os_raspadores(self):
        assert not raspe.scraper("senado")._raspadores

    @pytest.mark.parametrize(("orgao", "nome"), [("ipea", "publicacoes"), ("carf", "acordaos")])
    def test_opcoes_que_sao_atributos_do_raspador(self, tmp_path, orgao, nome):
        """O construtor do IPEA tem um ``download_path`` descontinuado, que não pode receber a opção."""
        opcoes = {"download_path": str(tmp_path), "timeout": (10, 600), "sleep_time": 9, "max_retries": 5}
        raspador = raspe.scraper(orgao, **opcoes)._raspador(nome)
        assert {opcao: getattr(raspador, opcao) for opcao in opcoes} == opcoes

    @pytest.mark.parametrize("opcoes", [{}, {"timeout": None, "sleep_time": None, "download_path": None}])
    def test_opcao_ausente_ou_none_fica_a_do_raspador(self, opcoes):
        raspador = raspe.scraper("presidencia", **opcoes)._raspador("legislacao")
        padrao = ScraperPresidencia()
        assert (raspador.timeout, raspador.sleep_time) == (padrao.timeout, padrao.sleep_time)
        assert raspador.download_path

    def test_erro_do_portal_cita_o_metodo_publico(self):
        raspador = raspe.scraper("cfm")._raspador("normas")
        with pytest.raises(ScraperError, match=r"^cfm\.normas\(\): a resposta não traz a contagem"):
            raspador._confirmar_busca_vazia(raspador.soup_it(b"<title>Manuten\xc3\xa7\xc3\xa3o</title>"))

    def test_headless_chega_ao_navegador(self):
        raspador = raspe.scraper("ans", headless=False)._raspador("normas")
        assert isinstance(raspador, ScraperANS)
        assert raspador._headless is False
        assert raspe.scraper("ans")._raspador("normas")._headless is True

    @pytest.mark.parametrize(("orgao", "padrao"), [("ans", 100), ("anvisa", 100), ("saudelegis", 50)])
    def test_max_paginas_limita_a_coleta_e_avisa(self, mocker, orgao, padrao):
        """A opção vale nas três fontes com navegador, para menos e para mais que o padrão de cada uma."""
        for opcoes, limite in (({}, padrao), ({"max_paginas": 3}, 3), ({"max_paginas": 120}, 120)):
            objeto = raspe.scraper(orgao, debug=False, **opcoes)
            raspador = navegador_falso(mocker, objeto._raspador("normas"))
            raspador.pagina_falsa.content.return_value = "<html></html>"
            mocker.patch.object(raspador, "_executar_busca", mocker.AsyncMock())
            mocker.patch.object(raspador, "_encontrar_total_paginas", mocker.AsyncMock(return_value=1234))
            navegar = mocker.patch.object(raspador, "_navegar_proxima_pagina", mocker.AsyncMock(return_value=True))
            linha = pd.DataFrame([dict.fromkeys(raspador.colunas, "x")])
            mocker.patch.object(raspador, "_parse_page", return_value=linha)
            aviso = rf"^{orgao}\.normas\(\): a busca deu 1,234 páginas de resultados, mas o limite é {limite}, "
            with pytest.warns(UserWarning, match=aviso):
                df = objeto.normas(pesquisa="saúde")
            assert len(df) == limite
            assert navegar.await_count == limite - 1

    @pytest.mark.parametrize("orgao", ["ans", "anvisa", "saudelegis"])
    def test_max_paginas_invalido_falha_antes_do_navegador(self, mocker, orgao):
        importar = mocker.patch("raspe.playwright_scraper._import_playwright")
        with pytest.raises(ValidationError, match="'max_paginas' deve ser um inteiro maior ou igual a 1; veio 0"):
            raspe.scraper(orgao, max_paginas=0).normas(pesquisa="saúde")
        importar.assert_not_called()

    def test_opcao_que_nenhuma_coleta_aceita_levanta_type_error_com_as_validas(self):
        with pytest.raises(TypeError, match=r"^ANS não aceita sem_janela\. Opções: debug, .*headless"):
            raspe.scraper("ans", sem_janela=True)

    def test_opcao_so_vai_ao_raspador_que_a_aceita(self):
        class Misto(Orgao):
            """Órgão com uma coleta por navegador e outra por HTTP."""

            @coleta(ScraperANS)
            def normas(self):
                """Com ``headless``."""

            @coleta(ScraperPresidencia)
            def legislacao(self):
                """Sem ``headless``."""

        misto = Misto(headless=False)
        assert misto._raspador("normas")._headless is False
        assert isinstance(misto._raspador("legislacao"), ScraperPresidencia)

    def test_nyt_pede_a_chave_na_criacao(self, monkeypatch):
        monkeypatch.delenv("NYT_API_KEY", raising=False)
        with pytest.raises(APIKeyError, match=r"raspe\.scraper\('nyt', api_key="):
            raspe.scraper("nyt")
        assert isinstance(raspe.scraper("nyt", api_key="x")._raspador("noticias"), ScraperNYT)
