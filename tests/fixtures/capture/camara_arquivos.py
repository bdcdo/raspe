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
import shutil
import zipfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from raspe.scrapers.camara_arquivos import ScraperCamaraArquivos
from tests.fixtures.capture._util import dump_response, pasta_saida, primeiros_e
from tests.test_samples_guardas import colunas_de_cpf, e_cpf, trocar_cpf, trocar_cpfs

REGISTROS = 5


def _baixar(raspador: ScraperCamaraArquivos, **parametros: Any) -> str:
    """Baixa o arquivo com o código do raspador (retry, extração do zip) e devolve o texto do CSV."""
    pasta = raspador._download_data(**raspador._validar_parametros(**parametros))
    try:
        (caminho,) = Path(pasta).glob("*.csv")
        return caminho.read_text(encoding="utf-8-sig")
    finally:
        shutil.rmtree(pasta)


def _primeiros(texto: str, n: int | None, *casos: Callable[[dict], bool]) -> str:
    """Cabeçalho e os ``n`` primeiros registros (``None``: todos), mais o primeiro de cada caso, sem CPF real."""
    leitor = csv.DictReader(io.StringIO(texto, newline=""), delimiter=";")
    cabecalho = list(leitor.fieldnames or [])
    registros = list(leitor)
    registros = primeiros_e(registros, *casos, primeiros=len(registros) if n is None else n)
    for registro in registros:
        for coluna in colunas_de_cpf(cabecalho):
            registro[coluna] = trocar_cpf(registro[coluna])
    saida = io.StringIO(newline="")
    escritor = csv.DictWriter(saida, cabecalho, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    escritor.writeheader()
    escritor.writerows(registros)
    # O CPF fora das colunas de CPF (com máscara ou solto num texto) que a guarda acusa.
    return "\ufeff" + trocar_cpfs(saida.getvalue())


def _pessoa_fisica(linha: dict) -> bool:
    return e_cpf(linha["txtCNPJCPF"])


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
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
    with zipfile.ZipFile(saida / "Ano-2024.csv.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Ano-2024.csv", _primeiros(texto, REGISTROS, _pessoa_fisica))

    r = raspador.session.get(raspador.url("votacoesVotos", ano=2000), timeout=raspador.timeout)
    assert r.status_code == 404, f"404.html: HTTP {r.status_code}, esperado 404"
    dump_response(r, saida / "404.html")


if __name__ == "__main__":
    main()
