"""Script ad-hoc para capturar samples dos arquivos de dados abertos da Câmara (``raspe.camara_arquivos()``).

Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_arquivos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_arquivos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_arquivos/samples/raspar/`` e sobrescrevem
os commitados. Os arquivos reais têm de dezenas de KB a dezenas de MB: o sample guarda o
cabeçalho e os primeiros registros, regravados no formato da Câmara (``;``, aspas em todo
campo, UTF-8 com BOM). Na cota parlamentar, o CPF de fornecedor pessoa física e o de
deputado vão trocados por ``CPF_FICTICIO``. Totais de 24/12/2026:

- ``votacoesVotos-2024.csv`` — 5 dos votos de 2024 (o arquivo inteiro tem 39 MB).
- ``legislaturas.csv`` — as 58 legislaturas, inteiro.
- ``orgaosDeputados-L57.csv`` — 5 das 13.440 linhas da 57ª legislatura.
- ``Ano-2024.csv.zip`` — 5 das 174.454 despesas de 2024, mais a primeira de fornecedor
  pessoa física, num zip como o da Câmara.
- ``no_results.csv`` — só o cabeçalho de ``votacoes-2024.csv`` (arquivo sem registros).
- ``404.html`` — o corpo do 404 de ``votacoesVotos-2000.csv``, ano sem arquivo.
"""

import csv
import io
import re
import shutil
import zipfile
from pathlib import Path
from typing import Any

from raspe.scrapers.camara_arquivos import ScraperCamaraArquivos
from tests.fixtures.capture._util import pasta_saida
from tests.test_samples_guardas import CPF_FICTICIO

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_arquivos" / "samples" / "raspar"
REGISTROS = 5


def _baixar(raspador: ScraperCamaraArquivos, **parametros: Any) -> str:
    """Baixa o arquivo com o código do raspador (retry, extração do zip) e devolve o texto do CSV."""
    pasta = raspador._download_data(**raspador._validar_parametros(**parametros))
    try:
        (caminho,) = Path(pasta).glob("*.csv")
        return caminho.read_text(encoding="utf-8-sig")
    finally:
        shutil.rmtree(pasta)


def _sem_cpf(valor: str) -> str:
    """Troca o CPF (11 dígitos, com ou sem máscara) por ``CPF_FICTICIO``, com a mesma máscara."""
    if len(re.sub(r"\D", "", valor)) != 11:
        return valor
    return "000.000.000-00" if "." in valor else CPF_FICTICIO


def _primeiros(texto: str, n: int | None, extra=None) -> str:
    """Cabeçalho e os ``n`` primeiros registros (``None``: todos), mais o primeiro que ``extra`` aceita."""
    leitor = csv.reader(io.StringIO(texto, newline=""), delimiter=";")
    cabecalho = next(leitor)
    registros = []
    for i, registro in enumerate(leitor):
        if n is None or i < n:
            registros.append(registro)
        elif extra is None:
            break
        elif extra(dict(zip(cabecalho, registro))):
            registros.append(registro)
            break
    colunas_cpf = [i for i, nome in enumerate(cabecalho) if re.search("cpf|cnpj", nome, re.IGNORECASE)]
    for registro in registros:
        for i in colunas_cpf:
            registro[i] = _sem_cpf(registro[i])
    saida = io.StringIO(newline="")
    escritor = csv.writer(saida, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    escritor.writerow(cabecalho)
    escritor.writerows(registros)
    return "\ufeff" + saida.getvalue()


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    saida.mkdir(parents=True, exist_ok=True)
    raspador = ScraperCamaraArquivos(debug=False)

    cenarios = (
        ("votacoesVotos-2024.csv", {"arquivo": "votacoesVotos", "ano": 2024}, REGISTROS),
        ("legislaturas.csv", {"arquivo": "legislaturas"}, None),
        ("orgaosDeputados-L57.csv", {"arquivo": "orgaosDeputados", "legislatura": 57}, REGISTROS),
        ("no_results.csv", {"arquivo": "votacoes", "ano": 2024}, 0),
    )
    for nome, parametros, n in cenarios:
        (saida / nome).write_text(_primeiros(_baixar(raspador, **parametros), n), encoding="utf-8", newline="")

    texto = _baixar(raspador, arquivo="cotas", ano=2024)
    pessoa_fisica = lambda linha: len(re.sub(r"\D", "", linha["txtCNPJCPF"])) == 11  # noqa: E731
    with zipfile.ZipFile(saida / "Ano-2024.csv.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Ano-2024.csv", _primeiros(texto, REGISTROS, pessoa_fisica))

    r = raspador.session.get(raspador.url("votacoesVotos", ano=2000), timeout=raspador.timeout)
    assert r.status_code == 404, f"404.html: HTTP {r.status_code}, esperado 404"
    (saida / "404.html").write_bytes(r.content)


if __name__ == "__main__":
    main()
