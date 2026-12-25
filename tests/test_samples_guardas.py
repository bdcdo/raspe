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
  de fornecedor pessoa física (despesas) e o de favorecido pessoa física (ofícios do
  orçamento do Senado) entram trocados por ``CPF_FICTICIO``. Nos CSVs (arquivos da Câmara), vale
  para as colunas com "cpf" ou "cnpj" no nome; o zip é lido por dentro.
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
_CPF_COM_MASCARA = re.compile(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)")
# Campo JSON cujo nome tem "cpf" ou "cnpj" (cpf, cnpjCpfFornecedor, cnpjFavorecido...) com 11 dígitos, com ou sem
# máscara nem espaços em volta: há API que põe o CPF do favorecido pessoa física no campo do CNPJ, completado com
# espaços até os 14 caracteres do CNPJ.
_CAMPO_CPF = re.compile(r'"[a-z_]*(?:cpf|cnpj)[a-z_]*"\s*:\s*"\s*([\d.\-]+)\s*"', re.IGNORECASE)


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


def cpfs_reais(texto: str) -> list[str]:
    """CPFs de ``texto`` que não são o fictício: os com máscara e os de campo JSON com "cpf" ou "cnpj" no nome."""
    candidatos = _CPF_COM_MASCARA.findall(texto) + _CAMPO_CPF.findall(texto)
    return [cpf for cpf in candidatos if e_cpf(cpf) and re.sub(r"\D", "", cpf) != CPF_FICTICIO]


def trocar_cpfs(texto: str) -> str:
    """Troca por ``CPF_FICTICIO`` o CPF dos campos JSON que :func:`cpfs_reais` acusa, para os scripts de captura."""

    def trocar(casamento: re.Match) -> str:
        if not e_cpf(casamento[1]):
            return casamento[0]
        inicio, fim = casamento.start(1) - casamento.start(), casamento.end(1) - casamento.start()
        return casamento[0][:inicio] + CPF_FICTICIO + casamento[0][fim:]

    return _CAMPO_CPF.sub(trocar, texto)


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
    assert cpfs_reais('{"cnpjCpfFornecedor": "123.456.789-09"}') == ["123.456.789-09", "123.456.789-09"]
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


def test_trocar_cpfs_troca_so_o_cpf_de_campo_json():
    assert not cpfs_reais(trocar_cpfs('{"cnpjFavorecido":"12345678909   ","cpf":"123.456.789-09"}'))
    cnpj = '{"cnpjFavorecido":"12345678000199"}'
    assert trocar_cpfs(cnpj) == cnpj
    assert not cpfs_reais('{"cnpjFavorecido": "12345678000199"}')
