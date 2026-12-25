"""Guardas dos samples versionados em ``tests/<pasta>/samples/``.

Adaptadas de ``juscraper/tests/`` (``test_samples_proveniencia.py``,
``test_capture_drift.py`` e ``test_samples_pseudonimizados.py``), em versão mínima:

- **proveniência**: toda pasta com samples tem script de captura em
  ``tests/fixtures/capture/<pasta>.py``, ou está em ``SEM_SCRIPT`` com o motivo
  (lista que só encolhe);
- **drift da captura**: todo script de captura importa o raspador de
  ``raspe.scrapers``, para montar o pedido com o código dele, e não com URL e
  parâmetros copiados, que divergiriam do raspador em silêncio;
- **CPF**: nenhum sample traz CPF real. O de deputado (``/deputados/{id}``), o
  de fornecedor pessoa física (despesas), o de favorecido pessoa física (ofícios do
  orçamento do Senado) e o login que é CPF (``loginOperador`` e o "enviado por" dos
  documentos de reunião, no Senado) entram trocados por ``CPF_FICTICIO``. A guarda acusa o
  CPF com máscara, os 11 dígitos de campo com "cpf" ou "cnpj" no nome (no CSV, de coluna), o
  campo de login ou usuário com CPF válido e qualquer texto de 11 dígitos com dígito
  verificador de CPF válido fora de ``CAMPOS_SEM_CPF`` (número JSON não conta: o CPF perderia
  o zero à esquerda). O zip é lido por dentro. A saída dos raspadores não mascara nada: a
  regra vale só para os samples commitados.
"""

import ast
import csv
import io
import re
import zipfile
from pathlib import Path

import pytest

TESTS = Path(__file__).parent
CAPTURE = TESTS / "fixtures" / "capture"
SCRIPTS = sorted(caminho for caminho in CAPTURE.glob("*.py") if not caminho.name.startswith("_"))

#: Pastas com samples e sem script de captura -> motivo. Só encolhe.
SEM_SCRIPT: dict[str, str] = {}

#: O único CPF que pode aparecer num sample, com e sem máscara.
CPF_FICTICIO = "00000000000"
#: Campos JSON cujo texto de 11 dígitos com dígito verificador válido não é CPF -> motivo. Só vale para
#: campo JSON: em CSV, HTML ou texto, o número fica sem chave, e o script de captura o troca.
CAMPOS_SEM_CPF: dict[str, str] = {}
_CPF_COM_MASCARA = re.compile(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)")
# Campo JSON cujo nome tem "cpf" ou "cnpj" (cpf, cnpjCpfFornecedor, cnpjFavorecido...) com 11 dígitos, com ou sem
# máscara nem espaços em volta: há API que põe o CPF do favorecido pessoa física no campo do CNPJ, completado com
# espaços até os 14 caracteres do CNPJ.
_CAMPO_CPF = re.compile(r'"[a-z_]*(?:cpf|cnpj)[a-z_]*"\s*:\s*"\s*([\d.\-]+)\s*"', re.IGNORECASE)
# Campo JSON de login ou usuário (loginOperador): o login de parte dos servidores do Senado é o CPF. Aqui o valor
# conta como CPF se fecha o dígito verificador, para não trocar o id numérico (idUsuario).
_CAMPO_LOGIN = re.compile(r'"[a-z_]*(?:login|usuario)[a-z_]*"\s*:\s*"\s*(\d{11})\s*"', re.IGNORECASE)
# 11 dígitos soltos, fora de um número maior (decimal incluído).
_ONZE_DIGITOS = re.compile(r"(?<![\d.])\d{11}(?![\d.])")
# Número JSON (valor fora de aspas), que não leva CPF: este perderia o zero à esquerda.
_NUMERO_JSON = re.compile(r"[:\[,]\s*$")
_FIM_DE_NUMERO_JSON = re.compile(r"\s*[,\]}]")
_CHAVE_JSON = re.compile(r'"([^"]+)"\s*:')


def pastas_sem_script(raiz: Path = TESTS) -> list[str]:
    """Pastas de ``raiz`` com samples e sem ``fixtures/capture/<pasta>.py``. Arquivo oculto não conta."""
    pastas = {
        arquivo.relative_to(raiz).parts[0]
        for arquivo in raiz.glob("*/samples/**/*")
        if arquivo.is_file() and not arquivo.name.startswith(".")
    }
    return sorted(pasta for pasta in pastas if not (raiz / "fixtures" / "capture" / f"{pasta}.py").is_file())


def test_toda_pasta_de_samples_tem_script_de_captura():
    sem_origem = sorted(set(pastas_sem_script()) - set(SEM_SCRIPT))
    assert not sem_origem, (
        f"samples sem script de captura: {sem_origem}. Grave-os por tests/fixtures/capture/<pasta>.py, "
        "ou ponha a pasta em SEM_SCRIPT com o motivo."
    )


def test_excecoes_ainda_valem():
    vencidas = sorted(set(SEM_SCRIPT) - set(pastas_sem_script()))
    assert not vencidas, f"tire de SEM_SCRIPT a pasta que ganhou script ou perdeu os samples: {vencidas}"


def test_guarda_de_proveniencia_reprova_pasta_nova_sem_script(tmp_path):
    for nome in ["xx/samples/raspar/a.json", "yy/samples/raspar/b.json", "zz/samples/.DS_Store",
                 "fixtures/capture/yy.py"]:
        (tmp_path / nome).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / nome).write_text("", encoding="utf-8")
    assert pastas_sem_script(tmp_path) == ["xx"]


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda caminho: caminho.stem)
def test_script_de_captura_usa_o_codigo_do_raspador(script):
    arvore = ast.parse(script.read_text(encoding="utf-8"))
    importados = {no.module for no in ast.walk(arvore) if isinstance(no, ast.ImportFrom) and no.module}
    assert any(modulo.startswith("raspe.scrapers.") for modulo in importados), (
        f"{script.name} não importa o raspador de raspe.scrapers: a captura tem de montar o pedido com o código "
        "dele (query, sessão, rota), para não divergir do raspador em silêncio."
    )


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda caminho: caminho.stem)
def test_script_de_captura_usa_os_helpers_de_util(script):
    texto = script.read_text(encoding="utf-8")
    copias = {
        "pasta dos samples": (r"""["']samples["']""", "pasta_saida(__file__, __doc__)"),
        "JSON gravado à mão": (r"json\.dumps\(", "json_compacto ou enxugar_json"),
    }
    achadas = [f"{nome}: use {helper}" for nome, (padrao, helper) in copias.items() if re.search(padrao, texto)]
    assert not achadas, f"{script.name} repete o que tests/fixtures/capture/_util.py já faz: {achadas}"


def e_cpf(valor: str) -> bool:
    return len(re.sub(r"\D", "", valor)) == 11


def _digito_verificador_valido(cpf: str) -> bool:
    """Diz se os 11 dígitos de ``cpf`` fecham os dois dígitos verificadores do CPF."""
    digitos = [int(d) for d in cpf]
    if len(set(digitos)) == 1:
        return False
    for tamanho in (9, 10):
        soma = sum(d * peso for d, peso in zip(digitos, range(tamanho + 1, 1, -1)))
        if soma * 10 % 11 % 10 != digitos[tamanho]:
            return False
    return True


def _chave(texto: str, posicao: int) -> str | None:
    """A última chave JSON antes de ``posicao``: o campo em que o número está."""
    chaves = _CHAVE_JSON.findall(texto, 0, posicao)
    return chaves[-1] if chaves else None


def _numero_json(texto: str, inicio: int, fim: int) -> bool:
    """Diz se ``texto[inicio:fim]`` é um número JSON, valor fora de aspas."""
    return bool(_NUMERO_JSON.search(texto, max(0, inicio - 8), inicio) and _FIM_DE_NUMERO_JSON.match(texto, fim))


def _trechos_de_cpf(texto: str) -> list[tuple[int, int]]:
    """Início e fim de cada CPF de ``texto`` que não é o fictício (ver a docstring do módulo).

    O trecho dentro de outro (a máscara no valor do campo) sai: fica o de fora.
    """
    trechos = {casamento.span() for casamento in _CPF_COM_MASCARA.finditer(texto)}
    trechos |= {casamento.span(1) for casamento in _CAMPO_CPF.finditer(texto) if e_cpf(casamento[1])}
    trechos |= {
        casamento.span(1) for casamento in _CAMPO_LOGIN.finditer(texto) if _digito_verificador_valido(casamento[1])
    }
    trechos |= {
        casamento.span() for casamento in _ONZE_DIGITOS.finditer(texto)
        if _digito_verificador_valido(casamento[0])
        and not _numero_json(texto, *casamento.span())
        and _chave(texto, casamento.start()) not in CAMPOS_SEM_CPF
    }
    reais = [trecho for trecho in sorted(trechos) if re.sub(r"\D", "", texto[slice(*trecho)]) != CPF_FICTICIO]
    return [
        (inicio, fim) for inicio, fim in reais
        if not any(a <= inicio and fim <= b and (a, b) != (inicio, fim) for a, b in reais)
    ]


def cpfs_reais(texto: str) -> list[str]:
    """CPFs de ``texto`` que não são o fictício (ver a docstring do módulo)."""
    return [texto[inicio:fim] for inicio, fim in _trechos_de_cpf(texto)]


def trocar_cpfs(texto: str) -> str:
    """Troca cada CPF que :func:`cpfs_reais` acusa pelo fictício, na mesma forma, para os scripts de captura."""
    for inicio, fim in reversed(_trechos_de_cpf(texto)):
        texto = texto[:inicio] + trocar_cpf(texto[inicio:fim]) + texto[fim:]
    return texto


def colunas_de_cpf(cabecalho: list[str]) -> list[str]:
    """As colunas de CSV que podem trazer CPF: as com "cpf" ou "cnpj" no nome."""
    return [nome for nome in cabecalho if re.search("cpf|cnpj", nome, re.IGNORECASE)]


def trocar_cpf(valor: str) -> str:
    """Troca o CPF (11 dígitos, com ou sem máscara) por ``CPF_FICTICIO``, na mesma forma, para os scripts de captura."""
    if not e_cpf(valor):
        return valor
    return "000.000.000-00" if "." in valor else CPF_FICTICIO


def cpfs_em_csv(texto: str) -> list[str]:
    """CPFs que não são o fictício nas colunas de CSV (``;``) de :func:`colunas_de_cpf`."""
    leitor = csv.DictReader(io.StringIO(texto.lstrip("\ufeff"), newline=""), delimiter=";")
    colunas = colunas_de_cpf(list(leitor.fieldnames or []))
    valores = [linha[nome] or "" for linha in leitor for nome in colunas]
    return [cpf for cpf in valores if e_cpf(cpf) and re.sub(r"\D", "", cpf) != CPF_FICTICIO]


def _textos(sample: Path) -> dict[str, str]:
    """Nome -> texto do sample; o zip vira o texto de cada arquivo dele."""
    if sample.suffix != ".zip":
        return {sample.name: sample.read_text(encoding="utf-8", errors="replace")}
    with zipfile.ZipFile(sample) as z:
        return {nome: z.read(nome).decode("utf-8", errors="replace") for nome in z.namelist()}


SAMPLES = sorted(caminho for caminho in TESTS.glob("*/samples/**/*") if caminho.is_file())


@pytest.mark.parametrize("sample", SAMPLES, ids=lambda caminho: caminho.relative_to(TESTS).as_posix())
def test_sample_sem_cpf_real(sample):
    for nome, texto in _textos(sample).items():
        achados = cpfs_reais(texto) + (cpfs_em_csv(texto) if nome.endswith(".csv") else [])
        assert not achados, (
            f"{sample.relative_to(TESTS)} ({nome}) traz CPF real: troque por {CPF_FICTICIO!r} no script de captura."
        )


def test_guarda_de_cpf_acha_as_duas_formas_e_deixa_o_ficticio():
    assert cpfs_reais('{"cpf": "12345678909"}') == ["12345678909"]
    assert cpfs_reais('{"cnpjCpfFornecedor": "123.456.789-09"}') == ["123.456.789-09"]
    assert cpfs_reais('<td>CPF 123.456.789-09</td>') == ["123.456.789-09"]
    assert not cpfs_reais(f'{{"cpf": "{CPF_FICTICIO}"}}')
    assert not cpfs_reais('{"cnpjCpfFornecedor": "12345678000199"}')  # CNPJ, 14 dígitos
    assert cpfs_reais('{"cnpjFavorecido": "12345678909"}') == ["12345678909"]
    assert cpfs_reais('{"cnpjFavorecido":"12345678909   "}') == ["12345678909"]


def test_guarda_de_cpf_le_a_coluna_do_csv():
    assert cpfs_em_csv('\ufeff"nome";"txtCNPJCPF"\n"A";"12345678909"\n"B";"12345678000199"\n') == ["12345678909"]
    assert not cpfs_em_csv(f'"cpf";"outra"\n"{CPF_FICTICIO}";"12345678909"\n')


def test_trocar_cpf_mantem_a_forma_e_deixa_o_cnpj():
    assert trocar_cpf("123.456.789-09") == "000.000.000-00" and not cpfs_reais(trocar_cpf("123.456.789-09"))
    assert trocar_cpf("12345678909") == CPF_FICTICIO
    assert trocar_cpf("503.132.750/0015-3") == "503.132.750/0015-3"


def test_guarda_de_cpf_le_o_zip_por_dentro(tmp_path):
    caminho = tmp_path / "a.zip"
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr("a.csv", '"cpf"\n"123.456.789-09"\n')
    assert _textos(caminho) == {"a.csv": '"cpf"\n"123.456.789-09"\n'}


def test_guarda_de_cpf_acha_o_login_com_cara_de_cpf():
    # No campo de login, o valor conta se fecha o dígito verificador; o id numérico (idUsuario) fica.
    assert cpfs_reais('{"loginOperador":"12345678909"}') == ["12345678909"]
    assert cpfs_reais('{"usuarioCadastro":"12345678909"}') == ["12345678909"]
    assert not cpfs_reais('{"loginOperador":"jsilva","codOperador":"16433","idUsuario":"10000000001"}')
    assert cpfs_reais('"loginOperador";"nome"\n"12345678909";"A"\n') == ["12345678909"]


def test_guarda_de_cpf_acha_o_cpf_valido_fora_dos_campos_de_cpf(monkeypatch):
    descricao = '{"descricao":"Emenda (enviado por 12345678909 em 18-06-2024 10:31)"}'
    assert cpfs_reais(descricao) == ["12345678909"]
    assert cpfs_reais('{"codigo":"12345678909"}') == ["12345678909"]
    # Dígito verificador que não fecha, 12 dígitos, dígitos repetidos, número JSON e decimal não são CPF.
    assert not cpfs_reais(
        '{"codigo":"12345678900","id":"123456789091","outro":"11111111111","n":12345678909,"v":[12345678909.5]}'
    )
    monkeypatch.setitem(CAMPOS_SEM_CPF, "dc:codigo", "código da API, não CPF")
    assert not cpfs_reais('{"dc:codigo":"12345678909"}')
    assert cpfs_reais(descricao) == ["12345678909"]


def test_trocar_cpfs_troca_o_que_a_guarda_acusa():
    texto = (
        '{"cnpjFavorecido":"12345678909   ","cpf":"123.456.789-09","loginOperador":"12345678909",'
        '"cnpj":"-123.456.789-09","descricao":"enviado por 12345678909 em 18-06-2024"}'
    )
    trocado = trocar_cpfs(texto)
    assert not cpfs_reais(trocado)
    assert trocado == (
        f'{{"cnpjFavorecido":"{CPF_FICTICIO}   ","cpf":"000.000.000-00","loginOperador":"{CPF_FICTICIO}",'
        f'"cnpj":"000.000.000-00","descricao":"enviado por {CPF_FICTICIO} em 18-06-2024"}}'
    )
    cnpj = '{"cnpjFavorecido":"12345678000199"}'
    assert trocar_cpfs(cnpj) == cnpj
