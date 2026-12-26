"""Contratos offline da folha de pagamento e das horas extras do Senado (API administrativa).

Samples reais, de ``tests/fixtures/capture/senado_remuneracoes.py``, com os nomes trocados. O mês sem
dados responde 404 sem corpo, simulado aqui.
"""

import json

import pytest
import responses
from pandas.testing import assert_frame_equal

from raspe.api_scraper import API_SENADO_ADM
from raspe.exceptions import ScraperError, ValidationError
from raspe.schemas import OutputSenadoHorasExtras, OutputSenadoRemuneracoes
from raspe.scrapers.senado_remuneracoes import ScraperSenadoHorasExtras, ScraperSenadoRemuneracoes
from tests._helpers import load_sample_bytes, registrar_404_senado_adm, registrar_api, registrar_csv_api

SERVIDORES = f"{API_SENADO_ADM}/v1/servidores"
CABECALHO_HORAS = (
    '"SEQUENCIAL";"NOME";"VALOR TOTAL";"MES/ANO PRESTACAO";"MES/ANO PAGAMENTO";"DIA";"QUANTIDADE";'
    '"SIGLA SETOR";"NOME SETOR"\n'
)


def _folha(caminho: str, amostra: str) -> None:
    registrar_api(f"{SERVIDORES}/{caminho}", f"senado_remuneracoes/{amostra}")


def _horas(mes: str, amostra: str) -> None:
    registrar_api(f"{SERVIDORES}/horas-extras/{mes}", f"senado_horas_extras/{amostra}")


class TestRemuneracoes:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoRemuneracoes(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        _folha("remuneracoes/2026/11", "typical")

        df = scraper.raspar(ano=2026, mes=11)

        assert list(df.columns) == OutputSenadoRemuneracoes.colunas()
        assert len(df) == 5 and (df["grupo"] == "servidores").all()
        assert df.loc[0, ["sequencial", "mes", "ano", "tipo_folha"]].tolist() == [2240769, 11, 2026, "Suplementar"]
        # O texto com vírgula decimal ("11.018,24") sai como número, e o desconto, negativo.
        assert df.loc[0, ["remuneracao_basica", "previdencia", "remuneracao_liquida"]].tolist() == [
            11018.24, -407.83, 16817.33
        ]
        valores = df.columns[df.columns.get_loc("remuneracao_basica"):]
        assert len(valores) == 15 and (df[valores].dtypes == "float64").all()
        assert (df.loc[df["tipo_folha"] == "Normal", "reversao_teto_constitucional"] < 0).any()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _folha("remuneracoes/2026/12", "single_page")

        df = scraper.raspar(ano=2026, mes=12)

        assert list(df.columns) == OutputSenadoRemuneracoes.colunas()
        assert len(df) == 4 and (df["mes"] == 12).all()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_lista_de_meses_faz_uma_consulta_por_mes(self, scraper, mocker):
        mocker.patch("time.sleep")
        _folha("remuneracoes/2026/11", "typical")
        _folha("remuneracoes/2026/12", "single_page")

        df = scraper.raspar(ano=2026, mes=[11, 12])

        assert df["mes"].value_counts().to_dict() == {11: 5, 12: 4}

    @responses.activate(assert_all_requests_are_fired=True)
    def test_no_results_mes_sem_dados(self, scraper):
        registrar_404_senado_adm(f"{SERVIDORES}/remuneracoes/2012/12")

        df = scraper.raspar(ano=2012, mes=12)

        assert df.empty and list(df.columns) == OutputSenadoRemuneracoes.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_rota_de_pensionistas_devolve_o_que_a_api_manda(self, scraper):
        """Em 2026-12-24, a API repetia nela a folha dos servidores: a tabela não corrige, só avisa."""
        _folha("remuneracoes/2026/11", "typical")
        _folha("pensionistas/remuneracoes/2026/11", "pensionistas")

        with pytest.warns(UserWarning, match="não use o resultado como remuneração de pensionistas"):
            df = scraper.raspar(ano=2026, mes=11, grupo="servidores/pensionistas")

        assert (df["grupo"] == "servidores/pensionistas").all()
        servidores = scraper.raspar(ano=2026, mes=11)
        assert_frame_equal(df.drop(columns="grupo"), servidores.drop(columns="grupo"))

    @responses.activate(assert_all_requests_are_fired=True)
    def test_rota_de_pensionistas_no_formato_do_swagger_nao_avisa(self, scraper):
        """O Swagger não prevê seis campos dos servidores: quando a API o seguir, eles saem nulos, sem aviso."""
        linha = json.loads(load_sample_bytes("senado_remuneracoes", "senado_remuneracoes/pensionistas.json"))[0]
        fora = ("horas_extras", "outras_eventuais", "abono_permanencia", "faltas", "diarias", "auxilios")
        responses.add(responses.GET, f"{SERVIDORES}/pensionistas/remuneracoes/2026/11",
                      json=[{campo: valor for campo, valor in linha.items() if campo not in fora}])

        df = scraper.raspar(ano=2026, mes=11, grupo="servidores/pensionistas")

        assert list(df.columns) == OutputSenadoRemuneracoes.colunas()
        assert df[list(fora)].isna().all(axis=None) and df.loc[0, "remuneracao_liquida"] == 16817.33

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv_da_as_linhas_do_json(self, scraper):
        _folha("remuneracoes/2026/11", "typical")
        registrar_csv_api(f"{SERVIDORES}/remuneracoes/2026/11/csv", "senado_remuneracoes/typical")

        df = scraper.raspar(ano=2026, mes=11, formato="csv")

        assert list(df.columns) == OutputSenadoRemuneracoes.colunas()
        assert_frame_equal(df, scraper.raspar(ano=2026, mes=11))

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_pela_rota_de_pensionistas_tambem_avisa(self, scraper):
        registrar_csv_api(f"{SERVIDORES}/pensionistas/remuneracoes/2026/11/csv", "senado_remuneracoes/typical")

        with pytest.warns(UserWarning, match="rota de pensionistas"):
            df = scraper.raspar(ano=2026, mes=11, grupo="servidores/pensionistas", formato="csv")

        assert len(df) == 5


class TestHorasExtras:
    @pytest.fixture
    def scraper(self):
        return ScraperSenadoHorasExtras(debug=False)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical(self, scraper):
        _horas("2026/11", "typical")

        df = scraper.raspar(ano=2026, mes=11)

        assert list(df.columns) == OutputSenadoHorasExtras.colunas()
        assert df.loc[0, ["sequencial", "valor_total", "mes_ano_prestacao"]].tolist() == [3633225, 1331.12, "10/2026"]
        assert (df["mes_ano_pagamento"] == "11/2026").all() and (df["valor_total"] < 0).any()
        assert df["valor_total"].dtype == "float64"
        assert df.loc[0, "horas_extras"][0] == {
            "dia": "15/10/2026", "quantidade": "02h00",
            "setor_prestacao": {"sigla": "GSVENEZI", "nome": "Gabinete do Senador Veneziano Vital do Rêgo"},
        }

    @responses.activate(assert_all_requests_are_fired=True)
    def test_single_page(self, scraper):
        _horas("2026/12", "single_page")

        df = scraper.raspar(ano=2026, mes=12)

        assert list(df.columns) == OutputSenadoHorasExtras.colunas()
        assert (df["mes_ano_pagamento"] == "12/2026").all() and df["horas_extras"].map(len).min() >= 1

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(("formato", "sufixo"), [("json", ""), ("csv", "/csv")])
    def test_no_results_mes_sem_dados(self, scraper, formato, sufixo):
        registrar_404_senado_adm(f"{SERVIDORES}/horas-extras/2027/1{sufixo}")

        df = scraper.raspar(ano=2027, mes=1, formato=formato)

        assert df.empty and list(df.columns) == OutputSenadoHorasExtras.colunas()

    @responses.activate(assert_all_requests_are_fired=True)
    def test_typical_csv_junta_os_dias_de_cada_pagamento(self, scraper):
        """O CSV tem uma linha por dia, e só a primeira de cada pagamento traz o servidor: sai igual ao JSON."""
        _horas("2026/11", "typical")
        registrar_csv_api(f"{SERVIDORES}/horas-extras/2026/11/csv", "senado_horas_extras/typical")

        df = scraper.raspar(ano=2026, mes=11, formato="csv")

        assert_frame_equal(df, scraper.raspar(ano=2026, mes=11))
        setores = [hora["setor_prestacao"] for horas in df["horas_extras"] for hora in horas]
        assert any(setor["sigla"] is None for setor in setores)

    @responses.activate(assert_all_requests_are_fired=True)
    def test_csv_pagamento_sem_dias_sai_com_lista_vazia(self, scraper):
        """Como o ``horasExtras: []`` do JSON: a linha sem nenhum campo do dia não vira um dia em branco."""
        texto = (
            CABECALHO_HORAS + '"1";"A";"1,00";"10/2026";"11/2026";"";"";"";""\n'
        )
        responses.add(responses.GET, f"{SERVIDORES}/horas-extras/2026/11/csv", body=texto.encode(),
                      content_type="text/csv;charset=UTF-8")

        df = scraper.raspar(ano=2026, mes=11, formato="csv")

        assert df["horas_extras"].tolist() == [[]] and df["valor_total"].tolist() == [1.0]

    @responses.activate(assert_all_requests_are_fired=True)
    @pytest.mark.parametrize(
        ("texto", "erro"),
        [
            (
                '"SEQUENCIAL";"NOME";"VALOR TOTAL";"MES/ANO PRESTACAO";"MES/ANO PAGAMENTO";"DIA"\n'
                '"1";"A";"1,00";"10/2026";"11/2026";"15/10/2026"\n',
                r"não traz as colunas \['QUANTIDADE', 'SIGLA SETOR', 'NOME SETOR'\]",
            ),
            (
                CABECALHO_HORAS + ';;;;;"15/10/2026";"02h00";"X";"Y"\n',
                "não continua um pagamento",
            ),
            (
                CABECALHO_HORAS + '"1";"A";"1,00";"10/2026";"11/2026";"15/10/2026";"02h00";"X";"Y"\n'
                ';"B";"5,00";"10/2026";"11/2026";"16/10/2026";"02h00";"X";"Y"\n',
                "não continua um pagamento",
            ),
        ],
    )
    def test_csv_fora_do_formato_levanta(self, scraper, texto, erro):
        responses.add(responses.GET, f"{SERVIDORES}/horas-extras/2026/11/csv", body=texto.encode(),
                      content_type="text/csv;charset=UTF-8")

        with pytest.raises(ScraperError, match=erro):
            scraper.raspar(ano=2026, mes=11, formato="csv")


@pytest.mark.parametrize("classe", [ScraperSenadoRemuneracoes, ScraperSenadoHorasExtras])
@pytest.mark.parametrize(
    "parametros", [{"mes": 11}, {"ano": 2026}, {"ano": 2026, "mes": 13}, {"ano": 2026, "mes": [0]}]
)
def test_mes_incompleto_ou_invalido_levanta_antes_da_coleta(classe, parametros):
    with pytest.raises(ValidationError, match="ano|mes"):
        classe(debug=False).raspar(**parametros)
