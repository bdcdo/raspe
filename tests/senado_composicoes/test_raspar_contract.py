"""Contratos offline das listas de comissões por tipo e das composições do Senado.

Samples reais, de ``tests/fixtures/capture/senado_composicoes.py``.
"""

import pytest
import responses

from raspe.exceptions import ValidationError
from raspe.scrapers.senado_composicoes import (
    ScraperSenadoComissoesMistas,
    ScraperSenadoComissoesMistasComposicao,
    ScraperSenadoComissoesTipo,
    ScraperSenadoComposicoes,
    ScraperSenadoComposicoesCongresso,
    ScraperSenadoMesaCongresso,
    ScraperSenadoMesaSenado,
)
from tests._helpers import registrar_api

API = "https://legis.senado.leg.br/dadosabertos"


def _raspar(classe, *rotas: tuple[str, str], **parametros):
    """Registra cada rota com a amostra dela (na pasta da tabela), raspa e confere as colunas."""
    for caminho, amostra in rotas:
        registrar_api(f"{API}{caminho}", f"{classe.nome.lower()}/{amostra}")
    df = classe(debug=False).raspar(**parametros)
    assert list(df.columns) == classe.schema_saida.colunas()
    return df


def _embrulhos(valor, chaves: set[str]) -> list[str]:
    """As coleções que ainda vêm como objeto (``{"Membro": [...]}``) em qualquer nível de uma célula."""
    if isinstance(valor, list):
        return [achado for item in valor for achado in _embrulhos(item, chaves)]
    if isinstance(valor, dict):
        daqui = [chave for chave, dentro in valor.items() if chave in chaves and isinstance(dentro, dict)]
        return daqui + [achado for dentro in valor.values() for achado in _embrulhos(dentro, chaves)]
    return []


def _conferir_listas(df, classe) -> None:
    """Toda coleção de ``listas`` sai como lista, também as de dentro das outras."""
    chaves = {caminho.split(".")[-1] for caminho in classe.listas}
    for coluna in df.columns:
        # As colunas de lista são as declaradas assim no schema.
        if str(classe.schema_saida.model_fields[coluna].annotation).startswith("list"):
            assert df[coluna].map(lambda valor: isinstance(valor, list)).all(), coluna
            assert not [achado for valor in df[coluna] for achado in _embrulhos(valor, chaves)], coluna


class TestComissoesTipo:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_tres_tipos(self, mocker):
        mocker.patch("time.sleep")
        tipos = ["permanente", "cpi", "temporaria"]

        df = _raspar(ScraperSenadoComissoesTipo, *((f"/comissao/lista/{tipo}", tipo) for tipo in tipos), tipo=tipos)

        assert df["tipo"].value_counts().to_dict() == {"permanente": 16, "temporaria": 3, "cpi": 2}
        assert df["codigo_colegiado"].is_unique and str(df["codigo_colegiado"].dtype) == "Int64"
        assert (df["codigo_tipo_colegiado"] == df["tipocolegiado_codigo_tipo_colegiado"]).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self):
        df = _raspar(ScraperSenadoComissoesTipo, ("/comissao/lista/cpi", "cpi"), tipo="cpi")

        assert df["sigla_colegiado"].tolist()[0] == "CPIVD" and df["texto_finalidade"].notna().all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        assert _raspar(ScraperSenadoComissoesTipo, ("/comissao/lista/orgaos", "no_results"), tipo="orgaos").empty

    def test_tipo_fora_da_lista_e_recusado(self):
        with pytest.raises(ValidationError, match="tipo"):
            ScraperSenadoComissoesTipo(debug=False).raspar(tipo="mista")


class TestSemParametro:
    """Rotas sem parâmetro: não há como pedir uma página só nem uma resposta vazia."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_comissoes_mistas(self):
        df = _raspar(ScraperSenadoComissoesMistas, ("/comissao/lista/mistas", "typical"))

        assert len(df) == 5 and {449, 1664} <= set(df["codigo_colegiado"])
        assert df.set_index("sigla_colegiado")["sub_comissao"].map(len)["CMO"] == 5
        _conferir_listas(df, ScraperSenadoComissoesMistas)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_mesa_do_senado(self):
        df = _raspar(ScraperSenadoMesaSenado, ("/composicao/mesaSF", "typical"))

        assert df["codigo_colegiado"].tolist() == [2015]
        assert len(df["cargos"].iloc[0]) == 11 and df["cargos"].iloc[0][0]["Cargo"] == ["PRESIDENTE"]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_mesa_do_congresso(self):
        df = _raspar(ScraperSenadoMesaCongresso, ("/composicao/mesaCN", "typical"))

        assert df["codigo_colegiado"].tolist() == [1616]
        assert [len(df[coluna].iloc[0]) for coluna in ("cargos", "membros_bloco_sf", "membros_bloco_cd")] == [7, 4, 3]
        _conferir_listas(df, ScraperSenadoMesaCongresso)


class TestComissoesMistasComposicao:
    ROTA = "/composicao/comissao/atual/mista"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_duas_comissoes(self, mocker):
        mocker.patch("time.sleep")

        df = _raspar(
            ScraperSenadoComissoesMistasComposicao, (f"{self.ROTA}/449", "449"), (f"{self.ROTA}/1664", "1664"),
            id_colegiado=[449, 1664],
        )

        assert df["id_colegiado"].tolist() == df["codigo_comissao"].tolist() == [449, 1664]
        membros = [
            sum(len(dono["Membros"]) for dono in linha["membros_senadores"] + linha["membros_deputados"])
            for linha in df.to_dict("records")
        ]
        assert membros == [12, 84]
        _conferir_listas(df, ScraperSenadoComissoesMistasComposicao)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_com_as_observacoes_da_vaga(self):
        df = _raspar(ScraperSenadoComissoesMistasComposicao, (f"{self.ROTA}/449", "449"), id_colegiado=449)

        membro = df["membros_senadores"].iloc[0][0]["Membros"][0]
        assert membro["Vaga"]["ObservacoesVaga"][0]["DataInicioObservacao"] == "2025-02-19"

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_codigo_inexistente(self):
        rota = (f"{self.ROTA}/99999999", "no_results")

        assert _raspar(ScraperSenadoComissoesMistasComposicao, rota, id_colegiado=99999999).empty


class TestComposicoes:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_tres_tipos(self, mocker):
        mocker.patch("time.sleep")
        tipos = ["permanente", "cpi", "temporaria"]

        df = _raspar(ScraperSenadoComposicoes, *((f"/composicao/lista/{tipo}", tipo) for tipo in tipos), tipo=tipos)

        assert df["tipo"].value_counts().to_dict() == {"temporaria": 5, "permanente": 4, "cpi": 2}
        _conferir_listas(df, ScraperSenadoComposicoes)
        # A subcomissão única vem como objeto na API, e aqui em lista, como as várias.
        assert df.set_index("sigla_colegiado")["sub_colegiados"].map(len)[["CAE", "CCJ"]].tolist() == [1, 0]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_vagas_vazias(self):
        """A CPI ainda sem indicações traz as vagas, com o nome em branco e sem o código (``Http``)."""
        df = _raspar(ScraperSenadoComposicoes, ("/composicao/lista/cpi", "cpi"), tipo="cpi")

        vagas = [vaga for blocos in df["membros_bloco"] for bloco in blocos for vaga in bloco["Membros"]]
        assert len(vagas) == 18 and not any("Http" in vaga for vaga in vagas)

    @pytest.mark.parametrize("tipo", ["orgaos", "cpmi"])
    def test_tipo_do_formato_do_congresso_e_recusado(self, tipo):
        with pytest.raises(ValidationError, match="tipo"):
            ScraperSenadoComposicoes(debug=False).raspar(tipo=tipo)


class TestComposicoesCongresso:
    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_dois_tipos(self, mocker):
        mocker.patch("time.sleep")

        df = _raspar(
            ScraperSenadoComposicoesCongresso, ("/composicao/lista/cn/permanente", "permanente"),
            ("/composicao/lista/cn/mpv", "mpv"), tipo=["permanente", "mpv"],
        )

        assert df["tipo"].value_counts().to_dict() == {"permanente": 5, "mpv": 2} and df["tipo_geral"].isna().all()
        assert df.set_index("sigla_colegiado")["sub_comissao"].map(len)["CMO"] == 5
        _conferir_listas(df, ScraperSenadoComposicoesCongresso)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page_conselhos_da_rota_geral(self):
        df = _raspar(ScraperSenadoComposicoesCongresso, ("/composicao/lista/orgaos", "orgaos"), tipo_geral="orgaos")

        assert len(df) == 7 and (df["tipo_geral"] == "orgaos").all() and df["tipo"].isna().all()
        _conferir_listas(df, ScraperSenadoComposicoesCongresso)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results(self):
        rota = ("/composicao/lista/cn/cpmi", "no_results")

        assert _raspar(ScraperSenadoComposicoesCongresso, rota, tipo="cpmi").empty

    @pytest.mark.parametrize("parametros", [{}, {"tipo": "mesa", "tipo_geral": "orgaos"}])
    def test_pede_um_dos_dois_tipos(self, parametros):
        with pytest.raises(ValidationError, match="tipo_geral"):
            ScraperSenadoComposicoesCongresso(debug=False).raspar(**parametros)
