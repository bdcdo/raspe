"""Contratos offline do cadastro das instituições financeiras do Banco Central, com respostas reais do Olinda."""

import pytest
import responses

import raspe
from raspe import schemas
from raspe.exceptions import APIError, ValidationError
from raspe.utils import API_OLINDA
from tests._helpers import registrar_olinda

SEDES = "Instituicoes_em_funcionamento/versao/v1/odata"
AGENCIAS = "Informes_Agencias/versao/v1/odata/Agencias"
CORRESPONDENTES = "Informes_Correspondentes/versao/v1/odata/Correspondentes"
POSTOS = "Informes_PostosDeAtendimento/versao/v1/odata/PostosAtendimento"
ELETRONICOS = "Informes_PostosDeAtendimentoEletronico/versao/v1/odata/PostosAtendimentoEletronico"
FILIAIS = "Informes_FiliaisAdministradorasConsorcios/versao/v1/odata/Filiais"
BASE = "BcBase/versao/v2/odata"
NOVEMBRO = "(dataBase='11-30-2026')"
NINGUEM = {"cnpj8": "99999999"}
MUNICIPIOS = {"municipio_ibge": ["4117909", "4306403", "4208302"]}
NOS_MUNICIPIOS = "(MunicipioIbge eq '4117909' or MunicipioIbge eq '4306403' or MunicipioIbge eq '4208302')"


@pytest.fixture(autouse=True)
def _sem_espera(mocker):
    mocker.patch("time.sleep")


# método, parâmetros, rota, condição do $filter, cenário, número de linhas.
CENARIOS = [
    ("instituicoes", {"tipo": "BancoComMultCE", "uf": "mg"}, f"{SEDES}/SedesBancoComMultCE", "UF eq 'MG'",
     "typical", 7),
    ("instituicoes", {"tipo": "Cooperativas", "uf": "AC"}, f"{SEDES}/SedesCooperativas", "UF eq 'AC'",
     "single_page", 2),
    ("instituicoes", {"tipo": "Sociedades", **NINGUEM}, f"{SEDES}/SedesSociedades", "CNPJ eq '99999999'",
     "no_results", 0),
    ("instituicoes_dominios", {}, f"{SEDES}/DominiosVerificados", None, "typical", 11),
    ("tomadores_baas", {}, f"{SEDES}/TomadoresDeServicosBaas()", None, "typical", 10),
    ("correspondentes", {"cnpj_contratante": "00360305", "uf": "AC"}, CORRESPONDENTES,
     "CnpjContratante eq '00360305' and UF eq 'AC'", "typical", 10),
    ("correspondentes", {"cnpj_correspondente": "48630167"}, CORRESPONDENTES, "CnpjCorrespondente eq '48630167'",
     "single_page", 1),
    ("correspondentes", {"cnpj_correspondente": "99999999"}, CORRESPONDENTES, "CnpjCorrespondente eq '99999999'",
     "no_results", 0),
    ("agencias", MUNICIPIOS, AGENCIAS, NOS_MUNICIPIOS, "typical", 13),
    ("agencias", {"cnpj8": "34254279"}, AGENCIAS, "CnpjBase eq '34254279'", "single_page", 1),
    ("agencias", NINGUEM, AGENCIAS, "CnpjBase eq '99999999'", "no_results", 0),
    ("postos_atendimento", MUNICIPIOS, POSTOS, NOS_MUNICIPIOS, "typical", 30),
    ("postos_atendimento", {"municipio_ibge": "3523909"}, POSTOS, "MunicipioIbge eq '3523909'", "single_page", 21),
    ("postos_atendimento", NINGUEM, POSTOS, "Cnpj eq '99999999'", "no_results", 0),
    ("postos_eletronicos", MUNICIPIOS, ELETRONICOS, NOS_MUNICIPIOS, "typical", 15),
    ("postos_eletronicos", {"municipio_ibge": "3104502"}, ELETRONICOS, "MunicipioIbge eq '3104502'",
     "single_page", 4),
    ("postos_eletronicos", NINGUEM, ELETRONICOS, "Cnpj eq '99999999'", "no_results", 0),
    ("consorcios_filiais", MUNICIPIOS, FILIAIS, NOS_MUNICIPIOS, "typical", 4),
    ("consorcios_filiais", {"municipio_ibge": "3201209"}, FILIAIS, "MunicipioIbge eq '3201209'", "single_page", 2),
    ("consorcios_filiais", NINGUEM, FILIAIS, "CNPJ eq '99999999'", "no_results", 0),
    ("entidades", {"data": "30/11/2026", "nome": "sicoob norte"}, f"{BASE}/EntidadesSupervisionadas{NOVEMBRO}",
     "contains(toupper(nomeEntidadeInteresse),'SICOOB NORTE')", "typical", 6),
    ("entidades", {"data": "2020-12-31", "cnpj8": "00000000"},
     f"{BASE}/EntidadesSupervisionadas(dataBase='12-31-2020')", "codigoCNPJ8 eq '00000000'", "single_page", 1),
    ("entidades", {"data": "2026-11-30", **NINGUEM}, f"{BASE}/EntidadesSupervisionadas{NOVEMBRO}",
     "codigoCNPJ8 eq '99999999'", "no_results", 0),
    ("entidades_cooperativas", {"data": "2026-11-30", "nome": "sicoob norte"}, f"{BASE}/Cooperativas{NOVEMBRO}",
     "contains(toupper(nomeEntidadeInteresse),'SICOOB NORTE')", "typical", 6),
    ("entidades_cooperativas", {"data": "2020-12-31", "cnpj8": "23623636"},
     f"{BASE}/Cooperativas(dataBase='12-31-2020')", "codigoCNPJ8 eq '23623636'", "single_page", 1),
    ("entidades_cooperativas", {"data": "2026-11-30", **NINGUEM}, f"{BASE}/Cooperativas{NOVEMBRO}",
     "codigoCNPJ8 eq '99999999'", "no_results", 0),
    ("entidades_referencias", {"tabela": "TipoSituacaoPessoaJuridica"}, f"{BASE}/TipoSituacaoPessoaJuridica", None,
     "typical", 17),
    ("entidades_referencias", {"tabela": "ClasseCooperativa"}, f"{BASE}/ClasseCooperativa", None, "single_page", 4),
]

# Colunas sem valor nenhum na amostra, conferidas na resposta crua.
SEM_VALOR = {
    "instituicoes": {"classe", "associacao", "categcoopsing", "filiacao"},
    "entidades": {"codigo_esfera_publica"},
}


@responses.activate(assert_all_requests_are_fired=True)
@pytest.mark.parametrize(
    ("metodo", "parametros", "rota", "filtro", "cenario", "linhas"), CENARIOS, ids=[f"{c[0]}-{c[4]}" for c in CENARIOS]
)
def test_contrato(metodo, parametros, rota, filtro, cenario, linhas):
    """O endereço e a condição exatos num pedido só, ou três na busca vazia que é confirmada."""
    registrar_olinda(rota, f"bcb_{metodo}/{cenario}", filtro)
    confirma = not linhas and not metodo.startswith("entidades")
    if confirma:
        registrar_olinda(rota, f"bcb_{metodo}/typical", **{"$top": "1"})
    df = getattr(raspe.scraper("bcb"), metodo)(**parametros)
    saida = getattr(schemas, "OutputBcb" + "".join(parte.capitalize() for parte in metodo.split("_")))
    assert list(df.columns) == saida.colunas()
    assert len(df) == linhas
    assert len(responses.calls) == 1 + 2 * confirma
    if cenario == "typical":
        vazias = {coluna for coluna in df if df[coluna].isna().all()}
        assert vazias == SEM_VALOR.get(metodo, set()), "coluna sem valor: nome diferente do da API?"


@responses.activate(assert_all_requests_are_fired=True)
def test_sem_tipo_vem_uma_consulta_por_lista_com_o_tipo_em_cada_linha():
    for tipo in ("BancoComMultCE", "Sociedades", "Consorcios"):
        registrar_olinda(f"{SEDES}/Sedes{tipo}", "bcb_instituicoes/typical")
    registrar_olinda(f"{SEDES}/SedesCooperativas", "bcb_instituicoes/single_page")
    df = raspe.scraper("bcb").instituicoes()
    assert df["tipo"].value_counts().to_dict() == {
        "BancoComMultCE": 7, "Sociedades": 7, "Consorcios": 7, "Cooperativas": 2,
    }


@responses.activate(assert_all_requests_are_fired=True)
def test_historico_de_uma_instituicao_traz_o_dia_pedido_em_cada_linha():
    for dia in ("12-31-2020", "11-30-2026"):
        registrar_olinda(f"{BASE}/EntidadesSupervisionadas(dataBase='{dia}')", "bcb_entidades/single_page",
                         "codigoCNPJ8 eq '00000000'")
    df = raspe.scraper("bcb").entidades(data=["2020-12-31", "2026-11-30"], cnpj8="00000000")
    assert df["data"].tolist() == ["2020-12-31", "2026-11-30"]
    assert df["cnpj"].tolist() == ["00000000000191"] * 2


@responses.activate
@pytest.mark.parametrize(("metodo", "rota", "campo", "coluna"), [
    ("correspondentes", CORRESPONDENTES, "NomeCorrespondente", "nome_correspondente"),
    ("tomadores_baas", f"{SEDES}/TomadoresDeServicosBaas()", "TomadorDeServicos", "tomador_de_servicos"),
])
def test_cpf_no_nome_do_microempreendedor_sai_mascarado(metodo, rota, campo, coluna):
    nomes = ["FULANA DE TAL 12345678909", "FULANO CPF: 123.456.789-09", "EMPRESA 12345678900", "12.345.678 BELTRANO"]
    campos = {
        "CnpjContratante": "00000000", "NomeContratante": "BANCO", "CnpjCorrespondente": "11111111",
        "Posicao": "30/12/2026", "CnpjInstituicaoFinanceira": "00000000", "InstituicaoFinanceira": "BANCO",
        "CnpjTomadorDeServicos": "11111111",
    }
    responses.get(f"{API_OLINDA}/{rota}", json={"value": [{**campos, campo: nome} for nome in nomes]})
    df = getattr(raspe.scraper("bcb"), metodo)()
    assert df[coluna].tolist() == ["FULANA DE TAL ***.456.789-**", "FULANO CPF: ***.456.789-**", *nomes[2:]]


@responses.activate
def test_lista_inteira_vazia_e_falha_do_servico():
    registrar_olinda(AGENCIAS, "bcb_agencias/no_results")
    with pytest.raises(APIError, match="lista inteira vazia"):
        raspe.scraper("bcb").agencias()


@responses.activate
@pytest.mark.parametrize(("metodo", "parametros", "mensagem"), [
    ("agencias", {"uf": "Acre"}, "uf"),
    ("agencias", {"municipio_ibge": "120040"}, "7 dígitos"),
    ("correspondentes", {"cnpj_contratante": "360305"}, "raiz do CNPJ"),
    ("entidades", {}, "data"),
    ("entidades_referencias", {"tabela": "Tipo"}, "tabela"),
])
def test_parametro_errado_para_antes_do_pedido(metodo, parametros, mensagem):
    with pytest.raises(ValidationError, match=mensagem):
        getattr(raspe.scraper("bcb"), metodo)(**parametros)
