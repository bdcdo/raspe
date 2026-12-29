"""Testes da base ``Orgao`` e de cada coleta dos módulos de ``raspe.orgaos``."""

import inspect
import logging

import pandas as pd
import pytest

import raspe
from raspe.exceptions import APIKeyError, ValidationError
from raspe.orgao import Orgao, coleta
from raspe.scraper_manager import classe_do_orgao, nomes_dos_orgaos
from raspe.scrapers import ScraperANS, ScraperCamaraVotos, ScraperNYT, ScraperPresidencia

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

    def test_download_path_e_timeout(self, tmp_path):
        raspador = raspe.scraper("presidencia", download_path=str(tmp_path), timeout=(10, 600))._raspador("legislacao")
        assert raspador.download_path == str(tmp_path)
        assert raspador.timeout == (10, 600)

    def test_sem_timeout_fica_o_do_raspador(self):
        raspador = raspe.scraper("presidencia")._raspador("legislacao")
        assert raspador.timeout == ScraperPresidencia().timeout

    def test_headless_chega_ao_navegador(self):
        raspador = raspe.scraper("ans", headless=False)._raspador("normas")
        assert isinstance(raspador, ScraperANS)
        assert raspador._headless is False
        assert raspe.scraper("ans")._raspador("normas")._headless is True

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
        with pytest.raises(APIKeyError):
            raspe.scraper("nyt")
        assert isinstance(raspe.scraper("nyt", api_key="x")._raspador("noticias"), ScraperNYT)
