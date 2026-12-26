"""Wiring dos schemas em ``raspar()``: mensagens de erro, aliases e conferência de saída.

Os contratos por raspador cobrem o caminho feliz de cada um. Aqui ficam os
casos que valem para todos e que nenhum contrato exercita: cada tipo de erro
de validação vira uma linha legível, o alias avisa de dentro de ``scrape()`` e
dos raspadores com navegador, e a saída divergente do schema avisa sem jogar
fora os dados.
"""

from datetime import date
from typing import Literal
from unittest.mock import AsyncMock

import pandas as pd
import pytest
import responses
from pydantic import Field

from raspe.exceptions import ScraperError, ValidationError
from raspe.schemas import InputCFM, InputPresidencia, OutputPresidencia, conferir_saida, descrever_tipo, validar_entrada
from raspe.schemas.base import OutputRaiz
from raspe.scrapers.ans import ScraperANS
from raspe.scrapers.anvisa import ScraperANVISA
from raspe.scrapers.camara import ScraperCamaraDeputados
from raspe.scrapers.cfm import ScraperCFM
from raspe.scrapers.folha import ScraperFolha
from raspe.scrapers.presidencia import ScraperPresidencia
from raspe.scrapers.saudelegis import ScraperSaudeLegis
from raspe.scrapers.senado import ScraperSenadoFederal
from tests._helpers import load_sample_bytes

URL_PRESIDENCIA = "https://legislacao.presidencia.gov.br/pesquisa/ajax/resultado_pesquisa_legislacao.php"


class TestMensagensDeErro:
    """Toda recusa sai antes de qualquer requisição; ``responses`` ativo sem rota prova isso."""

    @responses.activate
    def test_erro_de_validacao_herda_de_scraper_error(self):
        with pytest.raises(ScraperError):
            ScraperPresidencia().raspar(pesquisa="x", desconhecido=1)

    @responses.activate
    def test_pesquisa_ausente(self):
        with pytest.raises(ValidationError, match="'pesquisa': parâmetro obrigatório ausente"):
            ScraperPresidencia().raspar()

    @responses.activate
    def test_tipo_errado_descreve_o_tipo_esperado(self):
        with pytest.raises(ValidationError, match="valor None inválido; esperado texto ou lista de textos"):
            ScraperPresidencia().raspar(pesquisa=None)

    @pytest.mark.parametrize("pesquisa", ["", "   ", [], ["natjus", " "]])
    def test_pesquisa_obrigatoria_vazia(self, pesquisa):
        with pytest.raises(ValidationError, match="'pesquisa' é obrigatória e não pode ser vazia"):
            ScraperPresidencia().raspar(pesquisa=pesquisa)

    def test_numero_em_campo_de_texto_vira_texto(self):
        """Antes dos schemas, ``raspar(numero=2350)`` ia ao portal como texto."""
        assert validar_entrada(InputCFM, {"numero": 2350}, metodo="m()")["numero"] == "2350"

    def test_ano_vazio_e_sem_filtro(self):
        """``ano=""`` era o default antigo de CFM e NYT."""
        assert validar_entrada(InputCFM, {"ano": ""}, metodo="m()")["ano"] is None

    @pytest.mark.parametrize("ano", [24, 0, -2024, 20240])
    def test_ano_sem_quatro_digitos_levanta(self, ano):
        mensagem = rf"'ano': 'ano' precisa ter quatro dígitos \(ex\.: 2024\); veio {ano}\."
        with pytest.raises(ValidationError, match=mensagem):
            validar_entrada(InputCFM, {"ano": ano}, metodo="m()")

    @responses.activate
    @pytest.mark.parametrize("classe", [ScraperCamaraDeputados, ScraperSenadoFederal], ids=lambda c: c.__name__)
    @pytest.mark.parametrize(
        ("kwargs", "mensagem"),
        [
            # Antes do schema, o ``if ano:`` dos dois descartava o 0 e a busca rodava sem o filtro.
            ({"ano": 0}, "'ano' precisa ter quatro dígitos"),
            ({"anno": 2023}, "'anno': parâmetro desconhecido"),
        ],
        ids=["ano_zero", "kwarg_desconhecido"],
    )
    def test_camara_e_senado_recusam_antes_de_buscar(self, classe, kwargs, mensagem, mocker):
        # O construtor da Câmara visita o portal; o do Senado não faz requisição.
        mocker.patch.object(ScraperCamaraDeputados, "_prep_scrape", return_value={})
        with pytest.raises(ValidationError, match=mensagem):
            classe().raspar(pesquisa="saúde", **kwargs)

    @responses.activate
    def test_valor_fora_da_lista_mostra_os_permitidos(self):
        with pytest.raises(ValidationError, match="esperado um de 'todos', 'online', 'jornal'"):
            ScraperFolha().raspar(pesquisa="x", site="impresso")

    @responses.activate
    def test_paginas_em_lista_pede_range(self):
        with pytest.raises(ValidationError, match=r"'paginas': valor \[1, 2\] inválido; esperado range ou nulo"):
            ScraperPresidencia().raspar(pesquisa="x", paginas=[1, 2])

    @pytest.mark.parametrize(
        ("paginas", "mensagem"),
        [
            (range(3, 0, -1), "não aceita range decrescente"),
            (range(3, 1), "não pode ser uma seleção vazia"),
            (range(0, 2), "começa em 1"),
        ],
    )
    @responses.activate
    def test_paginas_invalidas(self, paginas, mensagem):
        with pytest.raises(ValidationError, match=f"'paginas': 'paginas' {mensagem}"):
            ScraperPresidencia().raspar(pesquisa="x", paginas=paginas)

    def test_paginas_none_explicito_baixa_todas(self):
        parametros = validar_entrada(InputPresidencia, {"pesquisa": "x", "paginas": None}, metodo="m()")
        assert parametros == {"pesquisa": "x", "paginas": None}

    @responses.activate
    def test_varios_erros_saem_um_por_linha_com_os_aceitos(self):
        with pytest.raises(ValidationError) as erro:
            ScraperPresidencia().raspar(pesquisa=None, pagina=range(1, 2))
        assert str(erro.value).splitlines() == [
            "ScraperPresidencia.raspar() recebeu parâmetros inválidos:",
            "  - 'pesquisa': valor None inválido; esperado texto ou lista de textos",
            "  - 'pagina': parâmetro desconhecido (você quis dizer 'paginas'?)",
            "Parâmetros aceitos: pesquisa, paginas.",
        ]


class TestDescreverTipo:
    @pytest.mark.parametrize(
        ("anotacao", "descricao"),
        [
            (str, "texto"),
            (int | None, "inteiro ou nulo"),
            (float, "número"),
            (bool, "booleano"),
            (bytes | None, "bytes ou nulo"),
            (str | date | None, "texto ou data ou nulo"),
            (list[str], "lista de textos"),
            (Literal["a", "b"], "um de 'a', 'b'"),
        ],
    )
    def test_tipos_conhecidos(self, anotacao, descricao):
        assert descrever_tipo(anotacao) == descricao

    def test_tipo_desconhecido_cai_na_representacao_do_python(self):
        assert descrever_tipo(complex) == str(complex)


class TestAliasDeprecado:
    def test_scrape_atribui_o_aviso_a_quem_chamou(self, mocker):
        """``scrape()`` acrescenta um frame do pacote; o aviso continua apontando para cá."""
        baixar = mocker.patch.object(ScraperCFM, "_download_data", return_value="inexistente")
        mocker.patch.object(ScraperCFM, "_parse_data", return_value=pd.DataFrame())
        with pytest.warns(DeprecationWarning, match="'texto'") as avisos:
            ScraperCFM().scrape(texto="x")
        assert avisos[0].filename == __file__
        assert baixar.call_args.kwargs["pesquisa"] == "x"


class TestNavegador:
    """Raspadores Playwright validam antes de abrir o navegador."""

    def test_alias_avisa_e_chega_canonico_ao_navegador(self, mocker, tmp_path):
        navegador = mocker.patch.object(ScraperSaudeLegis, "_baixar_async", new=AsyncMock(return_value=str(tmp_path)))
        with pytest.warns(DeprecationWarning, match="'assunto'.*'pesquisa'") as avisos:
            df = ScraperSaudeLegis().raspar(assunto="doença rara")
        assert avisos[0].filename == __file__
        navegador.assert_awaited_once_with(pesquisa="doença rara")
        assert df.empty
        assert list(df.columns) == ScraperSaudeLegis.schema_saida.colunas()  # type: ignore[union-attr]

    @pytest.mark.parametrize(
        ("kwargs", "mensagem"),
        [
            ({"pesquisa": "x", "paginas": range(1, 3)}, "'paginas': parâmetro desconhecido"),
            ({"pesquisa": ["a", "b"]}, r"'pesquisa': valor \['a', 'b'\] inválido; esperado texto"),
        ],
    )
    def test_parametro_que_o_navegador_ignorava_agora_levanta(self, mocker, kwargs, mensagem):
        navegador = mocker.patch.object(ScraperANS, "_baixar_async", new=AsyncMock())
        with pytest.raises(ValidationError, match=mensagem):
            ScraperANS().raspar(**kwargs)
        navegador.assert_not_awaited()


    @pytest.mark.parametrize("classe", [ScraperSaudeLegis, ScraperANS, ScraperANVISA], ids=lambda c: c.__name__)
    @pytest.mark.parametrize(
        ("kwargs", "mensagem"),
        [
            pytest.param({}, "'pesquisa': parâmetro obrigatório ausente", id="ausente"),
            pytest.param({"pesquisa": ""}, "'pesquisa' é obrigatória e não pode ser vazia", id="vazia"),
            pytest.param({"pesquisa": "   "}, "'pesquisa' é obrigatória e não pode ser vazia", id="espacos"),
        ],
    )
    def test_pesquisa_vazia_levanta_antes_de_abrir_o_navegador(self, mocker, classe, kwargs, mensagem):
        navegador = mocker.patch.object(classe, "_baixar_async", new=AsyncMock())
        with pytest.raises(ValidationError, match=mensagem):
            classe().raspar(**kwargs)
        navegador.assert_not_awaited()


class TestListaDePesquisa:
    @responses.activate
    def test_cada_item_da_lista_vira_termo_busca(self, mocker, tmp_path):
        mocker.patch("time.sleep")
        responses.add(
            responses.POST, URL_PRESIDENCIA,
            body=load_sample_bytes("presidencia", "raspar/single_page.html"),
            status=200,
            content_type="text/html; charset=utf-8",
        )
        raspador = ScraperPresidencia()
        raspador.download_path = str(tmp_path)
        df = raspador.raspar(pesquisa=["meio ambiente", "saúde"])
        assert list(df.columns) == OutputPresidencia.colunas()
        assert set(df["termo_busca"]) == {"meio ambiente", "saúde"}


class TestConferirSaida:
    def _df(self, colunas):
        return pd.DataFrame({coluna: ["valor"] for coluna in colunas})

    def test_reordena_para_a_ordem_do_schema(self):
        colunas = OutputPresidencia.colunas()
        df = self._df(reversed(colunas))
        assert list(conferir_saida(df, OutputPresidencia, metodo="m()").columns) == colunas

    def test_sem_linhas_devolve_as_colunas_do_schema(self):
        df = conferir_saida(pd.DataFrame(), OutputPresidencia, metodo="m()")
        assert df.empty
        assert list(df.columns) == OutputPresidencia.colunas()

    def test_sem_linhas_tem_os_dtypes_do_resultado_com_linhas(self):
        """Antes, o vazio era refeito do zero, e o ``Int64`` das tabelas das APIs e o texto viravam ``object``."""

        class _Saida(OutputRaiz):
            contagem: int | None = Field(description="Inteiro.", examples=[1])
            valor: float = Field(description="Número.", examples=[1.5])
            nome: str = Field(description="Texto.", examples=["a"])
            apelido: str | None = Field(description="Texto ou nulo.", examples=["b"])
            itens: list[str] = Field(description="Lista.", examples=[["c"]])

        df = pd.DataFrame({"valor": pd.Series(dtype="float64"), "contagem": pd.Series(dtype="Int64"),
                           "nome": pd.Series(dtype=object)}, index=pd.Index([], dtype="int64"))
        texto = pd.Series(["a"]).dtype

        devolvido = conferir_saida(df, _Saida, metodo="m()")

        assert list(devolvido.columns) == _Saida.colunas()
        assert devolvido.dtypes.to_dict() == {
            "contagem": "Int64", "valor": "float64", "nome": texto, "apelido": texto, "itens": object,
        }
        assert isinstance(devolvido.index, pd.RangeIndex)

    def test_com_linhas_coluna_de_texto_tem_o_dtype_de_texto(self):
        """O pandas só infere o dtype de texto de valores: a coluna toda nula, ou a juntada a uma, ficava sem ele."""
        colunas = OutputPresidencia.colunas()
        df = pd.DataFrame({coluna: ["valor", "valor"] for coluna in colunas})
        df[colunas[0]], df[colunas[1]] = None, float("nan")
        df[colunas[2]] = pd.Series(["valor", None], dtype=object)
        df[colunas[3]] = pd.Series(["valor", 1], dtype=object)
        texto = pd.Series(["valor"]).dtype

        devolvido = conferir_saida(df[list(reversed(colunas))], OutputPresidencia, metodo="m()")

        assert devolvido[colunas[0]].isna().all() and devolvido[colunas[2]].tolist()[0] == "valor"
        # O valor que não é texto é defeito da coleta: a coluna fica como veio.
        assert devolvido[colunas[3]].dtype == object
        assert (devolvido.drop(columns=colunas[3]).dtypes == texto).all()

    @pytest.mark.parametrize("linhas", [[], [["v", "w", "x"]]], ids=["sem_linhas", "com_linhas"])
    def test_coluna_repetida_nao_quebra_a_conferencia(self, linhas):
        """Com as colunas do schema e uma repetida, o reindex levantaria e perderia a coleta."""
        colunas = OutputPresidencia.colunas()
        df = pd.DataFrame([[*linha, *["v"] * (len(colunas) - 2)] for linha in linhas],
                          columns=[colunas[0], colunas[1], colunas[1], *colunas[2:]])

        if linhas:
            with pytest.warns(UserWarning, match="colunas fora do schema"):
                assert conferir_saida(df, OutputPresidencia, metodo="m()") is df
        else:
            assert list(conferir_saida(df, OutputPresidencia, metodo="m()").columns) == colunas

    def test_colunas_divergentes_avisam_e_mantem_os_dados(self):
        colunas = [coluna for coluna in OutputPresidencia.colunas() if coluna != "link"] + ["extra"]
        df = self._df(colunas)
        with pytest.warns(UserWarning, match=r"faltando: \['link'\]; sobrando: \['extra'\]") as avisos:
            devolvido = conferir_saida(df, OutputPresidencia, metodo="ScraperPresidencia.raspar()")
        assert devolvido is df
        assert avisos[0].filename == __file__
