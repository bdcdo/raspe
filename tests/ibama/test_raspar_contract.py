"""Contratos offline de ``ibama.autos()``.

Os samples são respostas reais do PAMGIA, com os autuados trocados por fictícios, gravadas por
``python -m tests.fixtures.capture.ibama``.
"""

import json
from pathlib import Path

import pytest
import responses
from responses import matchers
from responses.registries import OrderedRegistry

import raspe
from raspe.cpf import sem_cpf
from raspe.exceptions import APIError, ValidationError
from raspe.schemas.ibama import OutputIbamaAutos
from raspe.scrapers.ibama import _CAMPOS, URL_AUTOS, ScraperIbamaAutos, _momento, _sem_pessoa
from tests._helpers import load_sample, load_sample_bytes

COLUNAS = OutputIbamaAutos.colunas()
SEM_RESULTADOS = {"features": []}
ONDE_CANAVIEIRAS = "municipio IN ('CANAVIEIRAS', 'Canavieiras') AND uf = 'BA'"
ONDE_2018 = (
    f"dat_hora_auto_infracao >= DATE '2018-01-01' AND dat_hora_auto_infracao < DATE '2019-01-01' AND {ONDE_CANAVIEIRAS}"
)


def _registrar(corpo: str | dict, **pedido: str) -> None:
    """Registra uma resposta (o nome do sample ou o próprio corpo), que só casa com o pedido completo."""
    responses.add(
        responses.POST, URL_AUTOS,
        body=json.dumps(corpo) if isinstance(corpo, dict) else load_sample_bytes("ibama", f"raspar/{corpo}.json"),
        content_type="application/json",
        match=[matchers.urlencoded_params_matcher({**pedido, "f": "json"})],
    )


def _registrar_pagina(corpo: str | dict, onde: str, posicao: int = 0) -> None:
    _registrar(
        corpo, where=onde, outFields=",".join(_CAMPOS.values()), returnGeometry="false", orderByFields="objectid",
        resultRecordCount="5", resultOffset=str(posicao),
    )


def _registrar_municipio(corpo: str | dict = "municipio", padrao: str = "____V___R_S") -> None:
    _registrar(
        corpo, where=f"UPPER(municipio) LIKE '{padrao}' AND uf = 'BA'", outFields="municipio",
        returnDistinctValues="true", returnGeometry="false",
    )


def _amostra(nome: str) -> dict:
    return json.loads(load_sample("ibama", f"raspar/{nome}.json"))


@pytest.fixture
def scraper(mocker):
    """O raspador com as páginas de 5 autos dos samples."""
    mocker.patch("time.sleep")
    mocker.patch.object(ScraperIbamaAutos, "ITENS_POR_PAGINA", 5)
    return ScraperIbamaAutos(debug=False)


class TestRasparContract:
    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_typical_paginacao(self, scraper):
        """As grafias do município, a página 1, a contagem (porque há mais autos) e a página 2."""
        _registrar_municipio()
        _registrar_pagina("page_01", ONDE_2018)
        _registrar({"count": 8}, where=ONDE_2018, returnCountOnly="true")
        _registrar_pagina("page_02", ONDE_2018, 5)

        df = scraper.raspar(municipio="canavieiras", uf="ba", data_inicio="01/01/2018", data_fim="2018-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 8
        assert df["id"].is_unique
        assert df["data_auto"].str.startswith("2018-").all()
        assert set(df["tipo_pessoa"]) == {"PF", "PJ"}
        assert (df["codigo_municipio"] == 2906303).all()
        assert not df["cancelado"].isna().any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_nao_pede_a_contagem(self, scraper):
        _registrar_municipio()
        onde = ONDE_2018.replace("2019", "2016").replace("2018", "2015")
        _registrar_pagina("single_page", onde)

        df = scraper.raspar(municipio="Canavieiras", uf="BA", data_inicio="2015-01-01", data_fim="2015-12-31")

        assert list(df.columns) == COLUNAS
        assert len(df) == 3
        assert len(responses.calls) == 2

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self, scraper):
        _registrar_pagina(
            "no_results", "(UPPER(des_auto_infracao) LIKE '%TERMOINEXISTENTEXYZ123%' ESCAPE '\\')"
        )

        df = scraper.raspar(pesquisa="termoinexistentexyz123")

        assert df.empty
        assert list(df.columns) == COLUNAS

    @responses.activate(assert_all_requests_are_fired=True)
    def test_paginas_limita_a_coleta(self, scraper):
        _registrar_pagina("page_01", "1=1")
        _registrar({"count": 715260}, where="1=1", returnCountOnly="true")

        assert len(scraper.raspar(base_inteira=True, paginas=range(1, 2))) == 5

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_termos(self, scraper):
        for termo in ("CARVAO", "LENHA"):
            _registrar_pagina("single_page", f"(UPPER(des_auto_infracao) LIKE '%{termo}%' ESCAPE '\\')")

        df = scraper.raspar(pesquisa=["carvao", "lenha"])

        assert df["termo_busca"].tolist() == ["carvao"] * 3 + ["lenha"] * 3


class TestDadosPessoais:
    @responses.activate
    def test_pessoa_fisica_sai_sem_nome_nem_cpf_no_resultado_e_no_disco(self, mocker, tmp_path):
        mocker.patch("time.sleep")
        scraper = ScraperIbamaAutos(debug=True)
        scraper.download_path = str(tmp_path)
        _registrar_municipio()
        assert "FULANO" in load_sample("ibama", "raspar/single_page.json")
        responses.add(
            responses.POST, URL_AUTOS, body=load_sample_bytes("ibama", "raspar/single_page.json"),
            content_type="application/json",
        )

        df = scraper.raspar(uf="BA", municipio="Canavieiras")

        fisicas, empresas = (df[df["tipo_pessoa"] == tipo] for tipo in ("PF", "PJ"))
        assert fisicas[["nome_infrator", "cnpj_infrator"]].isna().all(axis=None)
        assert (fisicas["descricao"] == (
            "Descrição fictícia da infração, por [nome omitido], CPF [CPF omitido] ou [CPF omitido]."
        )).all()
        assert (empresas["nome_infrator"] == "EMPRESA FICTICIA LTDA").all()
        assert (empresas["cnpj_infrator"] == "00.000.000/0000-00").all()
        (gravado,) = Path(tmp_path).rglob("*.json")
        texto = gravado.read_text(encoding="utf-8")
        assert "FULANO" not in texto and "000.000.000-00" not in texto

    @pytest.mark.parametrize("tipo, documento, nome, sai", [
        ("PJ", "00.000.000/0000-00", "MARIA FICTICIA 12345678909", "MARIA FICTICIA [CPF omitido]"),
        ("PJ", None, "EMPRESA SEM CNPJ", "EMPRESA SEM CNPJ"),
        ("PJ", "123.456.789-09", "MARIA FICTICIA", None),
        (None, None, "MARIA FICTICIA", None),
    ])
    @responses.activate
    def test_quem_e_empresa(self, scraper, tipo, documento, nome, sai):
        """Só o autuado que a base diz ser pessoa jurídica, e sem documento de CPF, mantém o nome."""
        corpo = _amostra("single_page")
        corpo["features"] = corpo["features"][:1]
        corpo["features"][0]["attributes"].update(
            tp_pessoa_infrator=tipo, cpf_cnpj_infrator=documento, nome_infrator=nome, des_auto_infracao=None
        )
        _registrar_pagina(corpo, "uf = 'BA'")

        df = scraper.raspar(uf="BA")

        assert df["nome_infrator"].astype(object).where(df["nome_infrator"].notna(), None)[0] == sai

    @pytest.mark.parametrize("texto, esperado", [
        ("CPF 123.456.789-00", "CPF [CPF omitido]"),
        ("CPF 12345678909 e 123456789-09", "CPF [CPF omitido] e [CPF omitido]"),
        ("telefone 73999990000", "telefone 73999990000"),  # 11 dígitos que não fecham o verificador
        ("processo 02006000123201800", "processo 02006000123201800"),
        ("CPF 123.456.789.09, 123 456 789 09 e 123.456.789/09", "CPF [CPF omitido], [CPF omitido] e [CPF omitido]"),
        ("CNPJ 12.345.678/0001-95", "CNPJ 12.345.678/0001-95"),
        ("CPF 11122233399", "CPF [CPF omitido]"),  # o do autuado, com verificador errado
        (None, None),
    ])
    def test_sem_cpf(self, texto, esperado):
        assert sem_cpf(texto, "11122233399") == esperado

    @pytest.mark.parametrize("nome, na_descricao", [
        ("JOSE DA CONCEICAO", "José da  Conceição"),
        ("JOSÉ DA CONCEIÇÃO", "jose da conceicao"),
        ("José da Conceição", "JOSE\u0301 DA CONCEIC\u0327A\u0303O"),
    ])
    def test_nome_sai_da_descricao_com_outra_grafia(self, nome, na_descricao):
        auto = {
            "tp_pessoa_infrator": "PF", "cpf_cnpj_infrator": None, "nome_infrator": nome,
            "des_auto_infracao": f"O autuado {na_descricao} cortou.",
        }
        assert _sem_pessoa(auto)["des_auto_infracao"] == "O autuado [nome omitido] cortou."
        assert auto["nome_infrator"] == nome  # o corpo da resposta, em cache, não muda


class TestConsulta:
    @pytest.mark.parametrize("filtros, onde", [
        ({"processo": "02006.000123/2018-00"}, "num_processo = '02006000123201800'"),
        ({"auto": "abc12345"}, "UPPER(num_auto_infracao) = 'ABC12345'"),
        ({"auto": "1' OR '1'='1"}, "UPPER(num_auto_infracao) = '1'' OR ''1''=''1'"),
        ({"uf": "BA", "tipo_infracao": "flora", "tipo_pessoa": "pj", "cancelado": False},
         "uf = 'BA' AND tipo_infracao = 'Flora' AND tp_pessoa_infrator = 'PJ' AND sit_cancelado = 'N'"),
        ({"base_inteira": True, "cancelado": True}, "sit_cancelado = 'S'"),
        ({"pesquisa": "carvão"},
         "(UPPER(des_auto_infracao) LIKE '%CARVÃO%' ESCAPE '\\' OR "
         "UPPER(des_auto_infracao) LIKE '%CARVAO%' ESCAPE '\\')"),
        ({"pesquisa": "carva\u0303o"},
         "(UPPER(des_auto_infracao) LIKE '%CARVÃO%' ESCAPE '\\' OR "
         "UPPER(des_auto_infracao) LIKE '%CARVAO%' ESCAPE '\\')"),
        ({"uf": "BA", "data_fim": "9999-12-31"}, "uf = 'BA'"),
        ({"pesquisa": "50%"}, "(UPPER(des_auto_infracao) LIKE '%50\\%%' ESCAPE '\\')"),
        ({"data_fim": "1999-12-31"}, "dat_hora_auto_infracao < DATE '2000-01-01'"),
    ])
    @responses.activate(assert_all_requests_are_fired=True)
    def test_filtros(self, scraper, filtros, onde):
        _registrar_pagina(SEM_RESULTADOS, onde)

        assert scraper.raspar(**filtros).empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_municipio_fica_so_com_as_grafias_do_nome(self, scraper):
        """O padrão da consulta casa também nomes parecidos, que não entram; a segunda busca não o pede de novo."""
        nomes = ["DIAS D'AVILA", "Dias d'Ávila", "DIOS D'AVILA"]
        _registrar_municipio(
            {"features": [{"attributes": {"municipio": nome}} for nome in nomes]}, "D__S D''_V_L_"
        )
        _registrar_pagina(SEM_RESULTADOS, "municipio IN ('DIAS D''AVILA', 'Dias d''Ávila') AND uf = 'BA'")

        for _ in range(2):
            assert scraper.raspar(municipio="Dias d'Ávila", uf="BA").empty

        assert len(responses.calls) == 3

    @responses.activate
    def test_municipio_que_a_base_nao_tem(self):
        _registrar_municipio(SEM_RESULTADOS)

        with pytest.raises(ValidationError, match=r"ibama\.autos\(\): a base do IBAMA não tem auto .*'Canavieiras'"):
            raspe.scraper("ibama", debug=False).autos(municipio="Canavieiras", uf="BA")

    @pytest.mark.parametrize("filtros", [
        {}, {"tipo_pessoa": "PJ"}, {"cancelado": False}, {"paginas": range(1, 2)}, {"pesquisa": ["carvão", " "]},
    ])
    def test_busca_sem_filtro_e_recusada(self, scraper, filtros):
        with pytest.raises(ValidationError, match="base_inteira=True"):
            scraper.raspar(**filtros)

    @pytest.mark.parametrize("processo", ["abc", "02006/x", "-"])
    def test_processo_sem_numero_e_recusado(self, scraper, processo):
        with pytest.raises(ValidationError, match="só leva números"):
            scraper.raspar(processo=processo)

    def test_datas_da_api(self):
        assert _momento(1768497743000, True) == "2026-01-15 14:22:23"
        assert _momento(1768446000000, False) == "2026-01-15"
        assert _momento(-86400000 + 3 * 3600000, False) == "1969-12-31"
        assert _momento(None, True) is None
        assert _momento(-62135596800000, False) is None


class TestFalhas:
    @responses.activate
    def test_erro_com_http_200(self, scraper):
        _registrar_pagina({"error": {"code": 400, "message": "Unable to complete operation."}}, "uf = 'BA'")

        with pytest.raises(APIError, match="recusou a consulta.*Unable to complete"):
            scraper.raspar(uf="BA")

    @responses.activate
    def test_erro_no_meio_da_coleta_interrompe(self, scraper):
        _registrar_pagina("page_01", "uf = 'BA'")
        _registrar({"count": 8}, where="uf = 'BA'", returnCountOnly="true")
        _registrar_pagina({"error": {"code": 400, "message": "Error"}}, "uf = 'BA'", 5)

        with pytest.raises(APIError, match="recusou a consulta"):
            scraper.raspar(uf="BA")

    @responses.activate(registry=OrderedRegistry, assert_all_requests_are_fired=True)
    def test_erro_de_servidor_com_http_200_e_tentado_de_novo(self, scraper):
        for corpo in ({"error": {"code": 500, "message": "Error"}}, "single_page"):
            _registrar_pagina(corpo, "uf = 'BA'")

        assert len(scraper.raspar(uf="BA")) == 3

    @pytest.mark.parametrize("corpo", [{"inesperado": 1}, {"features": [], "exceededTransferLimit": True}])
    @responses.activate
    def test_resposta_sem_os_autos_ou_sem_a_contagem(self, scraper, corpo):
        _registrar_pagina(corpo, "uf = 'BA'")
        _registrar({}, where="uf = 'BA'", returnCountOnly="true")

        with pytest.raises(APIError, match="sem os autos ou sem a contagem"):
            scraper.raspar(uf="BA")

    @responses.activate
    def test_base_atualizada_durante_a_coleta_avisa(self, scraper):
        segunda = _amostra("page_02")
        for item in segunda["features"]:
            item["attributes"]["ultima_atualizacao_relatorio"] += 86400000
        _registrar_pagina("page_01", "uf = 'BA'")
        _registrar({"count": 8}, where="uf = 'BA'", returnCountOnly="true")
        _registrar_pagina(segunda, "uf = 'BA'", 5)

        with pytest.warns(UserWarning, match="atualizou a base durante a coleta"):
            assert len(scraper.raspar(uf="BA")) == 8
