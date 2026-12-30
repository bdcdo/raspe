"""Contratos offline do que cada contratação do Senado traz por id (API administrativa do Senado).

Samples reais, de ``tests/fixtures/capture/senado_contratacoes_detalhes.py``, com os nomes e os CPFs
de terceirizados e de aprendizes trocados. O id sem registros responde 404 sem corpo, simulado aqui;
a lista vazia, que a API também usa, está nos samples ``no_results``.
"""

from pathlib import Path

import pandas as pd
import pytest
import responses

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import ValidationError
from raspe.scrapers.senado_contratacoes_detalhes import (
    ScraperSenadoAtasAcionamentos,
    ScraperSenadoContratacoesGarantias,
    ScraperSenadoContratacoesItens,
    ScraperSenadoContratacoesPagamentos,
    ScraperSenadoContratacoesPagamentosDocumentos,
    ScraperSenadoContratacoesPagamentosEmpenhos,
    ScraperSenadoContratosAditivos,
    ScraperSenadoLicitacoesDetalhamentos,
    ScraperSenadoMenoresAprendizes,
    ScraperSenadoTerceirizados,
)
from tests._helpers import amostra_api, registrar_404_senado_adm, registrar_api, registrar_csv_api

CONTRATACOES = f"{API_SENADO_ADM}/v1/contratacoes"


def _registrar(classe, caminho: str, amostra: str, **params: str) -> None:
    registrar_api(f"{CONTRATACOES}/{caminho}", f"{classe.nome.lower()}/{amostra}", **params)


def _registrar_csv(classe, caminho: str, amostra: str, **params: str) -> None:
    registrar_csv_api(f"{CONTRATACOES}/{caminho}/csv", f"{classe.nome.lower()}/{amostra}", **params)


def _colunas(classe) -> list[str]:
    return classe.schema_saida.colunas()


def _nome(valor) -> str | None:
    """Identifica o caso do parametrize pelo nome da tabela."""
    return getattr(valor, "nome", None)


_DA_LICITACAO = {
    "licitacao_id", "licitacao_objeto", "licitacao_abertura", "licitacao_situacao", "licitacao_edital",
    "licitacao_modalidade", "licitacao_registro_preco", "licitacao_orgao_origem",
}
# (raspador, parâmetros, caminho, sample, linhas, colunas que só o JSON traz ou None sem o .csv da consulta):
# uma linha por cenário com registros.
COM_REGISTROS = [
    (ScraperSenadoContratacoesItens, {"id_contratacao": "contratos/9373"}, "contratos/9373/itens", "typical", 4, None),
    (ScraperSenadoContratacoesItens, {"id_contratacao": "atas_registro_preco/423"}, "atas_registro_preco/423/itens",
     "ata", 4, None),
    (ScraperSenadoContratacoesItens, {"id_contratacao": "notas_empenho/7593"}, "notas_empenho/7593/itens",
     "nota_empenho", 2, {"data_atualizacao"}),
    (ScraperSenadoContratacoesItens, {"id_contratacao": "contratos/2412"}, "contratos/2412/itens",
     "single_page", 1, None),
    (ScraperSenadoContratacoesGarantias, {"id_contratacao": "contratos/7232"}, "contratos/7232/garantias",
     "typical", 3, set()),
    (ScraperSenadoContratacoesGarantias, {"id_contratacao": "contratos/9373"}, "contratos/9373/garantias",
     "single_page", 1, None),
    (ScraperSenadoContratacoesPagamentos, {"id_contratacao": "contratos/2412"}, "contratos/2412/pagamentos",
     "typical", 3, None),
    (ScraperSenadoContratacoesPagamentos, {"id_contratacao": "contratos/3931"}, "contratos/3931/pagamentos",
     "single_page", 1, None),
    (ScraperSenadoContratacoesPagamentosDocumentos, {"id_pagamento": "contratos/3842/3173"},
     "contratos/3842/pagamentos/3173/documentos_fiscais", "typical", 10, None),
    (ScraperSenadoContratacoesPagamentosDocumentos, {"id_pagamento": "contratos/3931/3862"},
     "contratos/3931/pagamentos/3862/documentos_fiscais", "single_page", 1, set()),
    (ScraperSenadoContratacoesPagamentosEmpenhos, {"id_pagamento": "contratos/3931/3862"},
     "contratos/3931/pagamentos/3862/empenhos", "typical", 2, set()),
    (ScraperSenadoContratacoesPagamentosEmpenhos, {"id_pagamento": "contratos/3729/10081"},
     "contratos/3729/pagamentos/10081/empenhos", "single_page", 1, None),
    (ScraperSenadoContratosAditivos, {"id_contrato": 6103}, "contratos/6103/aditivos", "typical", 3, set()),
    (ScraperSenadoContratosAditivos, {"id_contrato": 9077}, "contratos/9077/aditivos", "single_page", 1, None),
    (ScraperSenadoAtasAcionamentos, {"id_ata": 423}, "atas_registro_preco/423/acionamentos", "typical", 3, set()),
    (ScraperSenadoAtasAcionamentos, {"id_ata": 1016}, "atas_registro_preco/1016/acionamentos", "single_page", 1, None),
    (ScraperSenadoLicitacoesDetalhamentos, {"id_licitacao": 202}, "licitacoes/202/detalhamentos",
     "typical", 3, _DA_LICITACAO),
    (ScraperSenadoLicitacoesDetalhamentos, {"id_licitacao": 203}, "licitacoes/203/detalhamentos",
     "single_page", 1, None),
    (ScraperSenadoLicitacoesDetalhamentos, {"id_detalhamento": "202/322"}, "licitacoes/202/detalhamentos/322",
     "detalhamento", 1, None),
    (ScraperSenadoTerceirizados, {}, "terceirizados", "typical", 4, set()),
    (ScraperSenadoTerceirizados, {"id_contrato": 6176}, "contratos/terceirizados/6176", "contrato", 2, set()),
    (ScraperSenadoMenoresAprendizes, {}, "menores_aprendizes", "typical", 4, set()),
]


@pytest.mark.parametrize(
    ("classe", "parametros", "caminho", "amostra", "linhas", "_so_no_json"), COM_REGISTROS, ids=_nome
)
@responses.activate(assert_all_requests_are_fired=True)
def test_com_registros(classe, parametros, caminho, amostra, linhas, _so_no_json):
    """Cada cenário lê o sample inteiro, com as colunas do schema e o id pedido em todas as linhas."""
    _registrar(classe, caminho, amostra)

    df = classe(debug=False).raspar(**parametros)

    assert list(df.columns) == _colunas(classe) and len(df) == linhas
    for nome in classe.parametros_de_id():
        if nome in parametros:
            assert (df[nome] == parametros[nome]).all()
        else:
            assert df[nome].isna().all()


# (raspador, parâmetros, caminho): a consulta sem registros, também o id inexistente.
SEM_REGISTROS = [
    (ScraperSenadoContratacoesItens, {"id_contratacao": "contratos/541"}, "contratos/541/itens"),
    (ScraperSenadoContratacoesGarantias, {"id_contratacao": "atas_registro_preco/423"},
     "atas_registro_preco/423/garantias"),
    (ScraperSenadoContratacoesPagamentos, {"id_contratacao": "contratos/541"}, "contratos/541/pagamentos"),
    (ScraperSenadoContratacoesPagamentosDocumentos, {"id_pagamento": "contratos/2412/1"},
     "contratos/2412/pagamentos/1/documentos_fiscais"),
    (ScraperSenadoContratacoesPagamentosEmpenhos, {"id_pagamento": "contratos/2412/1"},
     "contratos/2412/pagamentos/1/empenhos"),
    (ScraperSenadoContratosAditivos, {"id_contrato": 541}, "contratos/541/aditivos"),
    (ScraperSenadoAtasAcionamentos, {"id_ata": 1}, "atas_registro_preco/1/acionamentos"),
    (ScraperSenadoLicitacoesDetalhamentos, {"id_licitacao": 341}, "licitacoes/341/detalhamentos"),
    (ScraperSenadoLicitacoesDetalhamentos, {"id_detalhamento": "203/322"}, "licitacoes/203/detalhamentos/322"),
    (ScraperSenadoTerceirizados, {"id_contrato": 541}, "contratos/terceirizados/541"),
    (ScraperSenadoMenoresAprendizes, {}, "menores_aprendizes"),
]


@pytest.mark.parametrize(("classe", "parametros", "caminho"), SEM_REGISTROS, ids=_nome)
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_404_sem_corpo(classe, parametros, caminho):
    registrar_404_senado_adm(f"{CONTRATACOES}/{caminho}")

    df = classe(debug=False).raspar(**parametros)

    assert df.empty and list(df.columns) == _colunas(classe)


@pytest.mark.parametrize(("classe", "parametros", "caminho", "params"), [
    (ScraperSenadoContratacoesPagamentos, {"id_contratacao": "contratos/9373"}, "contratos/9373/pagamentos", {}),
    (ScraperSenadoContratacoesPagamentosDocumentos, {"id_pagamento": "contratos/2412/835"},
     "contratos/2412/pagamentos/835/documentos_fiscais", {}),
    (ScraperSenadoTerceirizados, {"id_contrato": 9373, "situacao": "SUBSTITUTO"}, "contratos/terceirizados/9373",
     {"situacaoTerceirizadoParam": "SUBSTITUTO"}),
], ids=_nome)
@responses.activate(assert_all_requests_are_fired=True)
def test_no_results_lista_vazia(classe, parametros, caminho, params):
    _registrar(classe, caminho, "no_results", **params)

    df = classe(debug=False).raspar(**parametros)

    assert df.empty and list(df.columns) == _colunas(classe)


CSV = [
    (classe, parametros, caminho, amostra, so_no_json)
    for classe, parametros, caminho, amostra, _, so_no_json in COM_REGISTROS if so_no_json is not None
]


def test_todo_csv_capturado_tem_contrato():
    pasta = Path(__file__).parent / "samples"
    capturados = {f"{csv.parent.name}/{csv.stem}" for csv in pasta.glob("*/*.csv")}
    assert capturados - {"senado_contratacoes_pagamentos/no_results"} == {
        f"{classe.nome.lower()}/{amostra}" for classe, _, _, amostra, _ in CSV
    }


@pytest.mark.parametrize(("classe", "parametros", "caminho", "amostra", "so_no_json"), CSV, ids=_nome)
@responses.activate(assert_all_requests_are_fired=True)
def test_csv_traz_as_mesmas_linhas_do_json(classe, parametros, caminho, amostra, so_no_json, mocker):
    mocker.patch("time.sleep")
    _registrar(classe, caminho, amostra)
    _registrar_csv(classe, caminho, amostra)
    scraper = classe(debug=False)

    do_json = scraper.raspar(**parametros)
    do_csv = scraper.raspar(formato="csv", **parametros)

    comuns = [coluna for coluna in _colunas(classe) if coluna not in so_no_json]
    assert list(do_csv.columns) == _colunas(classe) and len(do_csv) > 0
    # A coluna de texto toda nula sai com NaN do CSV e com None do JSON.
    lidos = [df[comuns].astype(object).where(df[comuns].notna(), None) for df in (do_csv, do_json)]
    pd.testing.assert_frame_equal(*lidos)
    assert do_csv[sorted(so_no_json)].isna().all(axis=None)


class TestValores:
    """O que a API escreve de um jeito próprio: valor em reais como texto, quantidade fracionada, documentos."""

    @pytest.mark.parametrize(("classe", "parametros", "caminho", "esperado"), [
        (ScraperSenadoContratacoesGarantias, {"id_contratacao": "contratos/9373"}, "contratos/9373/garantias",
         {"valor": 795722.11}),
        (ScraperSenadoContratacoesPagamentos, {"id_contratacao": "contratos/3931"}, "contratos/3931/pagamentos",
         {"valor_cobrado": 81889.47, "multa": 0.0, "glosa": 0.0}),
        (ScraperSenadoContratacoesPagamentosEmpenhos, {"id_pagamento": "contratos/3729/10081"},
         "contratos/3729/pagamentos/10081/empenhos",
         {"valor_empenhado": 3079.33, "valor_liquidado": 3079.33, "saldo": 0.0}),
    ], ids=_nome)
    @responses.activate(assert_all_requests_are_fired=True)
    def test_valor_em_reais_sai_como_float64(self, classe, parametros, caminho, esperado):
        """O JSON traz o valor como texto (``"81.889,47"``)."""
        _registrar(classe, caminho, "single_page")

        df = classe(debug=False).raspar(**parametros)

        assert {str(df[coluna].dtype) for coluna in esperado} == {"float64"}
        assert df.loc[0, list(esperado)].to_dict() == esperado

    @responses.activate(assert_all_requests_are_fired=True)
    def test_aditivo_negativo_e_sem_valor(self):
        _registrar(ScraperSenadoContratosAditivos, "contratos/6103/aditivos", "typical")

        df = ScraperSenadoContratosAditivos(debug=False).raspar(id_contrato=6103)

        assert str(df["valor"].dtype) == "float64"
        assert df["valor"].tolist()[:2] == [-12333.74, 4267.08] and pd.isna(df.loc[2, "valor"])

    @responses.activate(assert_all_requests_are_fired=True)
    def test_quantidade_fracionada(self):
        _registrar(ScraperSenadoContratacoesItens, "notas_empenho/7593/itens", "nota_empenho")

        df = ScraperSenadoContratacoesItens(debug=False).raspar(id_contratacao="notas_empenho/7593")

        assert df["quantidade"].tolist() == [11.39, 5.45]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_pagamento_traz_os_documentos_da_contratacao_inteira(self):
        _registrar(ScraperSenadoContratacoesPagamentos, "contratos/2412/pagamentos", "typical")

        df = ScraperSenadoContratacoesPagamentos(debug=False).raspar(id_contratacao="contratos/2412")

        assert df.loc[0, "valor_cobrado"] == 19187.39 and df["observacao"].notna().sum() == 1
        assert all(documentos == df.loc[0, "documentos_fiscais"] for documentos in df["documentos_fiscais"])
        assert df.loc[0, "documentos_fiscais"][0]["numero"] == "0001196936"


class TestPagamentosEmCsv:
    """A API só devolve o cabeçalho do CSV dos pagamentos, mesmo nos contratos que os têm."""

    CAMINHO = "contratos/3931/pagamentos"

    def _raspar(self) -> pd.DataFrame:
        return ScraperSenadoContratacoesPagamentos(debug=False).raspar(id_contratacao="contratos/3931", formato="csv")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_so_com_o_cabecalho_sai_vazio_com_aviso(self):
        _registrar_csv(ScraperSenadoContratacoesPagamentos, self.CAMINHO, "no_results")

        with pytest.warns(UserWarning, match="o CSV dos pagamentos veio sem linhas.*formato='json'") as avisos:
            df = self._raspar()

        assert df.empty and list(df.columns) == _colunas(ScraperSenadoContratacoesPagamentos)
        assert [aviso.filename for aviso in avisos] == [__file__]

    @responses.activate(assert_all_requests_are_fired=True)
    def test_busca_por_lista_avisa_uma_vez_so(self, mocker):
        mocker.patch("time.sleep")
        for contrato in ("contratos/3931", "contratos/2412"):
            _registrar_csv(ScraperSenadoContratacoesPagamentos, f"{contrato}/pagamentos", "no_results")

        with pytest.warns(UserWarning, match="o CSV dos pagamentos veio sem linhas") as avisos:
            ScraperSenadoContratacoesPagamentos(debug=False).raspar(
                id_contratacao=["contratos/3931", "contratos/2412"], formato="csv"
            )

        assert len(avisos) == 1

    def test_lista_vazia_nao_avisa(self):
        assert ScraperSenadoContratacoesPagamentos(debug=False).raspar(id_contratacao=[], formato="csv").empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_404_sem_corpo_tambem_avisa(self):
        registrar_404_senado_adm(f"{CONTRATACOES}/{self.CAMINHO}/csv")

        with pytest.warns(UserWarning, match="o CSV dos pagamentos veio sem linhas"):
            assert self._raspar().empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_se_a_api_passar_a_trazer_linhas_elas_saem_sem_aviso(self):
        """Linha inventada, com o cabeçalho real: nenhuma resposta da API traz linhas."""
        cabecalho = amostra_api("senado_contratacoes_pagamentos/no_results.csv").decode().strip()
        responses.add(
            responses.GET, f"{CONTRATACOES}/{self.CAMINHO}/csv",
            body=f'{cabecalho}\n"3862";"Serviços";"";"1.915,00";"0,00";"12,50"\n', content_type="text/csv",
        )

        df = self._raspar()

        assert df[["id", "descricao_despesa", "valor_cobrado", "multa", "glosa"]].values.tolist() == [
            [3862, "Serviços", 1915.0, 0.0, 12.5]
        ]
        assert df[["observacao", "documentos_fiscais"]].isna().all(axis=None)


class TestAditivosRepetidos:
    """A API repete aditivos em sete contratos, e o registro que ela mostra muda de um dia para o outro."""

    @responses.activate(assert_all_requests_are_fired=True)
    def test_avisa_uma_vez_e_deixa_as_linhas_como_vieram(self, mocker):
        mocker.patch("time.sleep")
        _registrar(ScraperSenadoContratosAditivos, "contratos/6245/aditivos", "repetido")
        _registrar(ScraperSenadoContratosAditivos, "contratos/6103/aditivos", "typical")
        _registrar(ScraperSenadoContratosAditivos, "contratos/6244/aditivos", "repetido")

        with pytest.warns(UserWarning, match=r"mesmo aditivo nos contratos \[6244, 6245\]") as avisos:
            df = ScraperSenadoContratosAditivos(debug=False).raspar(id_contrato=[6245, 6103, 6244])

        assert [aviso.filename for aviso in avisos] == [__file__]
        assert df["id_contrato"].value_counts().to_dict() == {6245: 8, 6244: 8, 6103: 3}
        assert df["numero"].tolist()[:8] == [1, 1, 2, 2, 3, 3, 4, 5]


class TestParametros:
    @pytest.mark.parametrize(("classe", "parametros"), [
        (ScraperSenadoContratacoesItens, {"id_contratacao": "contratos/10000423"}),
        (ScraperSenadoContratacoesPagamentos, {"id_contratacao": ["contratos/3931", "contratos/10000423"]}),
        (ScraperSenadoContratacoesPagamentosEmpenhos, {"id_pagamento": "contratos/10000423/1"}),
        (ScraperSenadoContratosAditivos, {"id_contrato": 10000423}),
        (ScraperSenadoTerceirizados, {"id_contrato": [9373, 10000423]}),
    ], ids=_nome)
    def test_id_de_ata_na_lista_de_contratos_levanta_antes_da_coleta(self, classe, parametros):
        with pytest.raises(ValidationError, match=r"senado\.atas_registro_preco\(\), ela é a 423\."):
            classe(debug=False).raspar(**parametros)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_id_alto_de_nota_ou_ata_nao_e_recusado(self):
        """O deslocamento é só da lista de contratos."""
        registrar_404_senado_adm(f"{CONTRATACOES}/notas_empenho/10000423/itens")

        assert ScraperSenadoContratacoesItens(debug=False).raspar(id_contratacao="notas_empenho/10000423").empty

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_contratacoes_de_tipos_diferentes(self, mocker):
        mocker.patch("time.sleep")
        _registrar(ScraperSenadoContratacoesItens, "contratos/2412/itens", "single_page")
        _registrar(ScraperSenadoContratacoesItens, "notas_empenho/7593/itens", "nota_empenho")

        df = ScraperSenadoContratacoesItens(debug=False).raspar(
            id_contratacao=["contratos/2412", "notas_empenho/7593"]
        )

        assert df["id_contratacao"].tolist() == ["contratos/2412", "notas_empenho/7593", "notas_empenho/7593"]

    @pytest.mark.parametrize("valor", ["9373", "contrato/9373", "contratos/", "contratos/9373/1", "contratos/../1",
                                       "contratos/09373"])
    def test_contratacao_fora_do_formato_levanta_antes_da_coleta(self, valor):
        with pytest.raises(ValidationError, match=r"'id_contratacao' fora do formato esperado \(como 'contratos/9373'"):
            ScraperSenadoContratacoesItens(debug=False).raspar(id_contratacao=valor)

    def test_pagamento_sem_a_contratacao_levanta_antes_da_coleta(self):
        with pytest.raises(ValidationError, match="'id_pagamento' fora do formato esperado"):
            ScraperSenadoContratacoesPagamentosEmpenhos(debug=False).raspar(id_pagamento="3862")

    def test_detalhamento_avulso_so_sai_em_json(self):
        with pytest.raises(ValidationError, match="não tem o formato 'csv' com 'id_detalhamento'"):
            ScraperSenadoLicitacoesDetalhamentos(debug=False).raspar(id_detalhamento="202/322", formato="csv")

    def test_situacao_so_vale_com_o_contrato(self):
        with pytest.raises(ValidationError, match=r"não aceita \['situacao'\] sem id"):
            ScraperSenadoTerceirizados(debug=False).raspar(situacao="ATIVO")

    @responses.activate(assert_all_requests_are_fired=True)
    def test_situacao_tambem_vai_ao_csv(self):
        _registrar_csv(ScraperSenadoTerceirizados, "contratos/terceirizados/6176", "contrato",
                       situacaoTerceirizadoParam="ATIVO")

        df = ScraperSenadoTerceirizados(debug=False).raspar(id_contrato=6176, situacao="ATIVO", formato="csv")

        assert len(df) == 2
