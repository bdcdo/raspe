"""Testes unitários para raspe.utils.

Cobre as funções públicas exportadas em ``raspe.utils``:

* ``expand`` — converte expressão de busca em lista de combinações
* ``ler_busca`` — separa e confere uma busca com ``AND``, ``OR``, aspas e parênteses
* ``montar_busca`` — escreve a busca com os ``AND`` e os parênteses subentendidos
* ``remove_duplicates`` — dedup por coluna ``link`` agregando ``termo_busca``
* ``start_session`` — cria ``requests.Session`` com headers padrão
* ``extract`` — coleta texto de cada URL em uma coluna do DataFrame
* ``check`` — conta ocorrências de cada termo em ``link_content``
* ``validar_data`` — normaliza string de data para ISO 8601
* ``validar_intervalo_datas`` — valida par (início, fim) com ordem
"""

import re

import pandas as pd
import pytest
import requests
import responses

from raspe.exceptions import ValidationError
from raspe.utils import (
    check,
    dividir_periodo,
    expand,
    extract,
    ler_busca,
    montar_busca,
    remove_duplicates,
    start_session,
    validar_data,
    validar_intervalo_datas,
)


class TestExpand:
    """Testes para a função expand() que converte expressões de busca complexas."""

    def test_simple_or_expression(self):
        """Testa expressão simples com operador OU."""
        expr = "termo1 OU termo2"
        result = expand(expr)
        assert result == ["termo1", "termo2"]

    def test_simple_and_expression(self):
        """Testa expressão simples com operador E."""
        expr = "termo1 E termo2"
        result = expand(expr)
        assert result == ["termo1 termo2"]

    def test_complex_expression(self):
        """Testa expressão complexa com operadores aninhados."""
        expr = "(doença OU doenças) E (rara OU raras)"
        result = expand(expr)
        assert sorted(result) == sorted([
            "doença rara",
            "doença raras",
            "doenças rara",
            "doenças raras"
        ])

    def test_nested_expression(self):
        """Testa expressão com múltiplos níveis de aninhamento."""
        expr = "((termo1 OU termo2) E termo3) OU (termo4 E termo5)"
        result = expand(expr)
        assert sorted(result) == sorted([
            "termo1 termo3",
            "termo2 termo3",
            "termo4 termo5"
        ])

    def test_example_from_docstring(self):
        """Testa o exemplo do docstring."""
        expr = "(((doença OU doenças) E (rara OU raras)) OU ((medicamento) E (órfão)))"
        result = expand(expr)
        expected = ['doença rara', 'doença raras', 'doenças rara', 'doenças raras', 'medicamento órfão']
        assert sorted(result) == sorted(expected)

    def test_complex_multiline_expression(self):
        """Testa expressão complexa com múltiplas linhas e termos."""
        expr = """
        (
        ((doença OU síndrome OU patologia) E (rara OU ultrarrara)) OU
        ((doenças OU síndromes OU patologias) E ((raras OU ultrarraras))) OU
        (medicamento E órfão) OU
        (medicamentos E órfãos) OU
        (terapia E órfã) OU
        (terapias E órfãs)
        )
        """
        result = expand(expr)

        expected = [
            'doença rara', 'doença ultrarrara',
            'síndrome rara', 'síndrome ultrarrara',
            'patologia rara', 'patologia ultrarrara',
            'doenças raras', 'doenças ultrarraras',
            'síndromes raras', 'síndromes ultrarraras',
            'patologias raras', 'patologias ultrarraras',
            'medicamento órfão',
            'medicamentos órfãos',
            'terapia órfã',
            'terapias órfãs'
        ]

        assert sorted(result) == sorted(expected)

    def test_unbalanced_parentheses(self):
        """Testa se a função detecta parênteses desequilibrados."""
        expr = "(termo1 E termo2"
        with pytest.raises(ValueError, match="Parênteses desequilibrados"):
            expand(expr)

    def test_empty_parentheses(self):
        """Testa se a função detecta parênteses vazios."""
        expr = "termo1 E () E termo2"
        with pytest.raises(ValueError, match="Parênteses vazios"):
            expand(expr)

    @pytest.mark.parametrize(
        ("expr", "esperado"),
        [
            ("inteligência artificial", ["inteligência artificial"]),
            ("inteligência artificial E saúde", ["inteligência artificial saúde"]),
            ("saúde E inteligência artificial", ["saúde inteligência artificial"]),
            ("(inteligência artificial OU IA) E saúde", ["IA saúde", "inteligência artificial saúde"]),
            (
                "aprendizado de máquina OU inteligência artificial E saúde pública",
                ["aprendizado de máquina", "inteligência artificial saúde pública"],
            ),
            (
                "(inteligência\n  artificial OU\nIA)\nE\n(saúde pública\nOU SUS)",
                [
                    "IA SUS", "IA saúde pública",
                    "inteligência artificial SUS", "inteligência artificial saúde pública",
                ],
            ),
            # Operador encostado no parêntese.
            ("(IA OU robô)E(saúde)", ["IA saúde", "robô saúde"]),
            # "e" minúsculo é parte do termo.
            ("educação e saúde OU SUS", ["SUS", "educação e saúde"]),
            # Dentro de aspas, operador e parêntese são texto.
            ('"pesquisa E desenvolvimento (P&D)" E saúde', ['"pesquisa E desenvolvimento (P&D)" saúde']),
            ("“pesquisa E desenvolvimento” E saúde", ["“pesquisa E desenvolvimento” saúde"]),
            ('"inteligência\n  artificial" E saúde', ['"inteligência artificial" saúde']),
            ('ementa:"a E b" OU c', ["c", 'ementa:"a E b"']),
            # Aspa de polegada não abre trecho.
            ('tela 5" OU tela 6" E x', ['tela 5"', 'tela 6" x']),
        ],
    )
    def test_termo_de_varias_palavras(self, expr, esperado):
        assert expand(expr) == esperado

    @pytest.mark.parametrize(
        ("expr", "erro"),
        [
            ("(IA OU robô) saúde", "falta um operador .* antes de 'saúde'"),
            ("saúde (IA OU robô)", r"falta um operador .* antes de '\( IA OU robô \)'"),
            ("((IA) saúde)", r"falta um operador .* antes de 'saúde \)'"),
            (")IA(", "falta um termo antes de"),
            ("IA E", "falta um termo no fim"),
            ("OU IA", "falta um termo antes de 'OU IA'"),
            ("IA E OU saúde", "falta um termo antes de 'OU saúde'"),
            ("( )", "Parênteses vazios"),
            ("  ", "falta um termo no fim"),
            ('"IA E saúde', "Aspas sem fechamento"),
            ("“IA E saúde", "Aspas sem fechamento"),
        ],
    )
    def test_expressao_que_nao_se_le_inteira_levanta(self, expr, erro):
        with pytest.raises(ValueError, match=erro):
            expand(expr)


class TestRemoveDuplicates:
    """Testes para a função remove_duplicates() que deduplica por 'link'."""

    def test_sem_duplicatas_preserva_dataframe(self):
        """Sem duplicatas, todas as linhas permanecem (em qualquer ordem)."""
        df = pd.DataFrame({
            "link": ["http://a", "http://b", "http://c"],
            "titulo": ["A", "B", "C"],
            "termo_busca": ["x", "y", "z"],
        })
        result = remove_duplicates(df)
        assert len(result) == 3
        assert set(result["link"]) == {"http://a", "http://b", "http://c"}

    def test_duplicatas_simples_agregam_termo_busca(self):
        """Duas linhas com mesmo link → uma linha com termo_busca concatenado."""
        df = pd.DataFrame({
            "link": ["http://a", "http://a", "http://b"],
            "titulo": ["A", "A", "B"],
            "termo_busca": ["termo1", "termo2", "termo3"],
        })
        result = remove_duplicates(df)
        assert len(result) == 2
        row_a = result[result["link"] == "http://a"].iloc[0]
        assert "termo1" in row_a["termo_busca"]
        assert "termo2" in row_a["termo_busca"]

    def test_colunas_extras_usam_first(self):
        """Colunas além de link/termo_busca usam agregação 'first'."""
        df = pd.DataFrame({
            "link": ["http://a", "http://a"],
            "titulo": ["Primeiro", "Segundo"],
            "termo_busca": ["t1", "t2"],
            "data": ["2024-01-01", "2024-01-02"],
        })
        result = remove_duplicates(df)
        assert len(result) == 1
        row = result.iloc[0]
        assert row["titulo"] == "Primeiro"
        assert row["data"] == "2024-01-01"

    def test_dataframe_vazio(self):
        """DataFrame vazio retorna vazio sem levantar exceção."""
        df = pd.DataFrame({"link": [], "titulo": [], "termo_busca": []})
        result = remove_duplicates(df)
        assert len(result) == 0

    @pytest.mark.parametrize("sem_link", [None, float("nan"), ""])
    def test_linhas_sem_link_ficam_todas(self, sem_link):
        """Sem link não dá para dizer que são o mesmo resultado: nenhuma some nem é juntada."""
        df = pd.DataFrame({
            "link": [sem_link, "http://a", sem_link, "http://a"],
            "titulo": ["X", "A", "Y", "A"],
            "termo_busca": ["t1", "t1", "t2", "t2"],
        })
        result = remove_duplicates(df)
        assert result["titulo"].tolist() == ["X", "Y", "A"]
        assert result["termo_busca"].tolist() == ["t1", "t2", "t1, t2"]


class TestStartSession:
    """Testes para start_session() que cria requests.Session padronizada."""

    def test_retorna_requests_session(self):
        """A função retorna uma instância de requests.Session."""
        session = start_session()
        assert isinstance(session, requests.Session)

    def test_headers_obrigatorios_configurados(self):
        """Headers padrão estão configurados."""
        session = start_session()
        headers = session.headers
        assert "User-Agent" in headers
        assert "Mozilla" in headers["User-Agent"]
        assert "Accept-Language" in headers
        assert "pt-BR" in headers["Accept-Language"]
        assert "Accept-Encoding" in headers
        assert headers["Connection"] == "keep-alive"

    def test_sessoes_independentes(self):
        """Cada chamada retorna uma session independente."""
        s1 = start_session()
        s2 = start_session()
        assert s1 is not s2


@pytest.mark.filterwarnings("ignore::bs4.MarkupResemblesLocatorWarning")
@pytest.mark.filterwarnings("ignore::bs4.GuessedAtParserWarning")
class TestExtract:
    """Testes para extract() que coleta conteúdo HTML de uma coluna de URLs.

    Markers ``filterwarnings`` silenciam dois warnings do BeautifulSoup que
    aparecem nesses cenários e seriam transformados em erro pelo
    ``filterwarnings = ["error"]`` global:

    * ``MarkupResemblesLocatorWarning`` — corpo curto em alguns testes.
    * ``GuessedAtParserWarning`` — ``raspe.utils.extract`` chama
      ``BeautifulSoup`` sem ``features=...`` explícito. Suprimimos só os dois
      warnings concretos, sem afrouxar a regra global.
    """

    @responses.activate
    def test_extract_baixa_e_extrai_texto(self, mocker):
        """extract() faz GET em cada link e adiciona coluna {col}_content."""
        mocker.patch("time.sleep")

        responses.add(
            responses.GET,
            "http://example.com/a",
            body="<html><body>Conteúdo A</body></html>",
            status=200,
            content_type="text/html; charset=utf-8",
        )
        responses.add(
            responses.GET,
            "http://example.com/b",
            body="<html><body>Conteúdo B</body></html>",
            status=200,
            content_type="text/html; charset=utf-8",
        )

        df = pd.DataFrame({"link": ["http://example.com/a", "http://example.com/b"]})
        result = extract(df, "link")

        assert "link_content" in result.columns
        assert "Conteúdo A" in result["link_content"].iloc[0]
        assert "Conteúdo B" in result["link_content"].iloc[1]

    def test_extract_sem_o_que_baixar_avisa(self, mocker):
        """Link file:// e linha sem link não geram requisição: texto vazio, com aviso."""
        sleep = mocker.patch("time.sleep")
        df = pd.DataFrame({"link": ["file:///tmp/local.html", None, ""]})
        with pytest.warns(UserWarning, match=r"3 de 3 links falharam.*arquivo local.*linha sem link"):
            result = extract(df, "link")
        assert result["link_content"].tolist() == ["", "", ""]
        assert sleep.call_count == 0

    @pytest.mark.parametrize(
        ("tipo", "le"),
        [
            ("text/html;charset=ISO-8859-1", True),
            ("application/xhtml+xml", True),
            ("application/json", True),
            ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", False),
            ("text/rtf", False),
            ("image/png", False),
        ],
    )
    @responses.activate
    def test_extract_so_le_resposta_de_texto(self, mocker, tipo, le):
        mocker.patch("time.sleep")
        responses.add(responses.GET, "http://example.com/a", body=b"corpo", content_type=tipo)
        df = pd.DataFrame({"link": ["http://example.com/a"]})
        if le:
            assert extract(df, "link")["link_content"].iloc[0] == "corpo"
        else:
            with pytest.warns(UserWarning, match="não é uma página de texto"):
                assert extract(df, "link")["link_content"].iloc[0] == ""

    @responses.activate
    def test_extract_falha_no_meio_avisa_e_segue(self, mocker):
        """O link que falha fica com texto vazio e entra no aviso; os demais são lidos."""
        sleep = mocker.patch("time.sleep")
        get = mocker.spy(requests.Session, "get")
        base = "http://example.com"
        responses.add(responses.GET, f"{base}/a", body="<p>Conteúdo A</p>", content_type="text/html; charset=utf-8")
        responses.add(responses.GET, f"{base}/rede", body=requests.ConnectionError("falha de rede"))
        responses.add(responses.GET, f"{base}/404", body="<p>Página não encontrada</p>", status=404)
        responses.add(responses.GET, f"{base}/pdf", body=b"%PDF-1.7 abc", content_type="application/pdf")
        responses.add(responses.GET, f"{base}/b", body="<p>Conteúdo B</p>", content_type="text/html; charset=utf-8")
        df = pd.DataFrame({"link": [f"{base}/{fim}" for fim in ("a", "rede", "404", "pdf", "b")]})

        with pytest.warns(UserWarning, match="3 de 5 links falharam") as avisos:
            result = extract(df, "link")

        assert result["link_content"].tolist() == ["Conteúdo A", "", "", "", "Conteúdo B"]
        aviso = next(a for a in avisos if "links falharam" in str(a.message))
        assert aviso.filename == __file__
        for trecho in ("/rede' (ConnectionError: falha de rede)", "/404' (HTTPError: 404", "application/pdf"):
            assert trecho in str(aviso.message)
        assert f"{base}/a'" not in str(aviso.message)
        assert all(chamada.kwargs["timeout"] for chamada in get.call_args_list)
        assert sleep.call_count == 5  # a pausa vale também depois da falha


class TestCheck:
    """Testes para check() que conta termos de busca em link_content."""

    def test_count_simples(self):
        """check() adiciona uma coluna por palavra única em termo_busca."""
        df = pd.DataFrame({
            "termo_busca": ["medicamento órfão"],
            "link_content": ["O medicamento órfão é raro. O medicamento custa caro."],
        })
        result = check(df)
        assert "medicamento" in result.columns
        assert "órfão" in result.columns
        assert result["medicamento"].iloc[0] == 2
        assert result["órfão"].iloc[0] == 1

    def test_count_palavra_completa(self):
        """check() conta apenas ocorrências como palavra completa."""
        df = pd.DataFrame({
            "termo_busca": ["rara"],
            "link_content": ["doença rara, raras, ultrararas, rara."],
        })
        result = check(df)
        # 'rara' aparece 2x como palavra isolada; 'raras' e 'ultrararas' não contam
        assert result["rara"].iloc[0] == 2

    def test_conta_sem_distinguir_maiusculas(self):
        df = pd.DataFrame({"termo_busca": ["SUS"], "link_content": ["O SUS e o sus."]})
        assert check(df)["SUS"].iloc[0] == 2

    def test_pontuacao_em_volta_da_palavra_nao_entra(self):
        """A vírgula vem de remove_duplicates; aspas e parênteses, da expressão buscada."""
        df = pd.DataFrame({
            "termo_busca": ['medicamento órfão, "doença rara", (E-NATJUS) (município(s)).'],
            "link_content": ["Medicamento órfão para doença rara no e-NatJus do município(s)."],
        })
        result = check(df)
        palavras = ["medicamento", "órfão", "doença", "rara", "E-NATJUS", "município(s)"]
        assert set(result.columns) == {"termo_busca", "link_content", *palavras}
        assert result[palavras].iloc[0].tolist() == [1, 1, 1, 1, 1, 1]

    def test_palavra_com_nome_de_coluna_avisa(self):
        df = pd.DataFrame({"data": ["2024-01-01"], "termo_busca": ["data"], "link_content": ["data e data"]})
        with pytest.warns(UserWarning, match=r"as palavras \['data'\] têm o nome de colunas"):
            result = check(df)
        assert result["data"].iloc[0] == 2
        assert df["data"].iloc[0] == "2024-01-01"


class TestValidarData:
    """Testes para validar_data() que normaliza strings de data."""

    def test_formato_iso(self):
        assert validar_data("2024-01-15") == "2024-01-15"

    def test_formato_brasileiro(self):
        assert validar_data("15/01/2024") == "2024-01-15"

    def test_formato_compacto(self):
        assert validar_data("20240115") == "2024-01-15"

    def test_none_retorna_none(self):
        assert validar_data(None) is None

    def test_string_vazia_retorna_none(self):
        assert validar_data("") is None

    def test_string_com_espacos_retorna_none(self):
        assert validar_data("   ") is None

    def test_formato_invalido_levanta_validation_error(self):
        with pytest.raises(ValidationError, match="formato inválido"):
            validar_data("15-01-2024")

    def test_data_impossivel_levanta_validation_error(self):
        """29/02/2023 não existe (2023 não é bissexto)."""
        with pytest.raises(ValidationError, match="data impossível"):
            validar_data("29/02/2023")

    def test_mes_invalido_levanta_validation_error(self):
        with pytest.raises(ValidationError, match="data impossível"):
            validar_data("15/13/2024")

    def test_nome_param_aparece_na_mensagem(self):
        with pytest.raises(ValidationError, match="data_inicio"):
            validar_data("abc", nome_param="data_inicio")


class TestValidarIntervaloDatas:
    """Testes para validar_intervalo_datas() que valida par (início, fim)."""

    def test_ambos_none(self):
        assert validar_intervalo_datas(None, None) == (None, None)

    def test_apenas_inicio(self):
        result = validar_intervalo_datas("2024-01-01", None)
        assert result == ("2024-01-01", None)

    def test_apenas_fim(self):
        result = validar_intervalo_datas(None, "2024-12-31")
        assert result == (None, "2024-12-31")

    def test_ordem_correta_normaliza_cross_formato(self):
        result = validar_intervalo_datas("01/01/2024", "20241231")
        assert result == ("2024-01-01", "2024-12-31")

    def test_ordem_invertida_levanta_validation_error(self):
        with pytest.raises(ValidationError, match="não pode ser posterior"):
            validar_intervalo_datas("2024-12-31", "2024-01-01")

    def test_nomes_personalizados_aparecem_na_mensagem(self):
        with pytest.raises(ValidationError, match="inicio_custom"):
            validar_intervalo_datas(
                "2024-12-31", "2024-01-01",
                nome_inicio="inicio_custom",
                nome_fim="fim_custom",
            )

    def test_propaga_validation_error_de_validar_data(self):
        with pytest.raises(ValidationError, match="formato inválido"):
            validar_intervalo_datas("invalida", "2024-12-31")


class TestDividirPeriodo:
    @pytest.mark.parametrize(
        ("inicio", "fim", "meses", "esperado"),
        [
            pytest.param("2020-03-01", "2020-03-31", 3, [("2020-03-01", "2020-03-31")], id="cabe_numa_janela"),
            pytest.param(
                "2020-01-01", "2020-07-15", 3,
                [("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-06-30"), ("2020-07-01", "2020-07-15")],
                id="tres_janelas",
            ),
            # Três meses exatos passam da janela por um dia.
            pytest.param(
                "2020-01-01", "2020-04-01", 3, [("2020-01-01", "2020-03-31"), ("2020-04-01", "2020-04-01")],
                id="tres_meses_exatos",
            ),
            # A partir de um dia 31, o início encolhe em fevereiro e nenhuma janela passa de 3 meses.
            pytest.param(
                "2018-05-31", "2019-06-15", 3,
                [("2018-05-31", "2018-08-30"), ("2018-08-31", "2018-11-29"), ("2018-11-30", "2019-02-27"),
                 ("2019-02-28", "2019-05-27"), ("2019-05-28", "2019-06-15")],
                id="fim_de_mes",
            ),
            pytest.param(
                "2023-01-01", "2024-12-31", 12, [("2023-01-01", "2023-12-31"), ("2024-01-01", "2024-12-31")],
                id="anos",
            ),
            pytest.param("2020-01-01", "2020-01-01", 3, [("2020-01-01", "2020-01-01")], id="um_dia"),
            pytest.param("2020-02-01", "2020-01-01", 3, [], id="invertido"),
        ],
    )
    def test_janelas(self, inicio, fim, meses, esperado):
        assert dividir_periodo(inicio, fim, meses) == esperado

    def test_janela_sem_tamanho_levanta_em_vez_de_nao_terminar(self):
        with pytest.raises(ValueError, match="'meses' precisa ser pelo menos 1"):
            dividir_periodo("2020-01-01", "2020-07-15", 0)


class TestLerBusca:
    @pytest.mark.parametrize(
        ("texto", "pedacos"),
        [
            ("", []),
            ("stock options", ["stock", "options"]),
            ('"a (b" -c*', ['"a (b"', "-c*"]),
            ("“a b” OR (c AND NOT d)", ['"a b"', "OR", "(", "c", "AND", "NOT", "d", ")"]),
            ('"a b"~5', ['"a b"~5']),
        ],
    )
    def test_separa_os_pedacos(self, texto, pedacos):
        assert ler_busca(texto) == pedacos

    @pytest.mark.parametrize("texto", ['"a b', '"a" "b', "“a b"])
    def test_aspas_abertas(self, texto):
        with pytest.raises(ValueError, match="aspas .* não fecham"):
            ler_busca(texto)

    @pytest.mark.parametrize("texto", ["(a", "a)", ")a(", "((a) OR b"])
    def test_parenteses_abertos(self, texto):
        with pytest.raises(ValueError, match="parênteses .* não fecham"):
            ler_busca(texto)

    @pytest.mark.parametrize("texto", ["a AND", "OR a", "a AND || b", "()", "a (OR b)", "a NOT"])
    def test_operador_sem_termo(self, texto):
        with pytest.raises(ValueError, match="falta um termo entre"):
            ler_busca(texto)


@pytest.mark.parametrize(
    ("texto", "por_extenso"),
    [
        (" ", ""),
        ('"a b"', '"a b"'),
        ("a - b", "a AND b"),
        ("a -b NOT c d", "a AND -b AND NOT c AND d"),
        ("a NOT (b c)", "a AND NOT (b AND c)"),
        ("a OR -b", "a OR (-b)"),
        ("a||b c", "a OR (b AND c)"),
        ("a AND b OR c", "(a AND b) OR c"),
        ("a OR b", "a OR b"),
        ("a && b || c", "(a AND b) OR c"),
        ("(a b OR c) d", "((a AND b) OR c) AND d"),
        ("a -(b c)", "a AND -(b AND c)"),
    ],
)
def test_montar_busca(texto, por_extenso):
    assert montar_busca(texto) == por_extenso


def test_montar_busca_recusa_a_negacao_sozinha():
    assert montar_busca("-a", so_negacao=True) == "-a"
    assert montar_busca("a -b", so_negacao=False) == "a AND -b"
    for texto in ("-a", "a OR NOT b", "a (-b)", "-(a b)"):
        with pytest.raises(ValueError, match="só com negação"):
            montar_busca(texto, so_negacao=False)
