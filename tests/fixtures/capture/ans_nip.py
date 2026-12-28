"""Script ad-hoc para capturar samples das demandas NIP da ANS (``raspe.ans_nip()``).

Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.ans_nip
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.ans_nip --saida "$saida"

Baixa pelo cache do raspador, que evita repetir o download numa captura seguinte. Os arquivos
reais têm de 11 a 193 MB: o sample guarda o cabeçalho e poucas linhas, no formato da ANS. As
linhas são de pessoas reais, e por isso o número da demanda, o do processo, a idade, o sexo e os
municípios saem trocados por valores fixos. Totais de 28/12/2026:

- ``pasta.html`` — a listagem da pasta, inteira: os arquivos de 2011 a 2026.
- ``2011.csv``, ``2012.csv`` e ``2014.csv`` — as 4 primeiras demandas de cada ano, mais as dos casos de
  ``CASOS``. 2014 é o primeiro ano com a natureza da NIP preenchida.
- ``no_results.csv`` — só o cabeçalho.
"""

import csv
from collections.abc import Callable

from raspe.scrapers.ans_nip import ScraperANSNip
from tests.fixtures.capture._util import dump_response, pasta_saida, primeiros_e

ANOS = (2011, 2012, 2014)
REGISTROS = 4
CASOS: tuple[Callable[[dict], bool], ...] = (
    lambda linha: linha["REGISTRO_OPERADORA"] == "005711" and "Reembolso" in linha["ASSUNTO"],
    lambda linha: linha["ASSUNTO"].endswith(" "),
    lambda linha: linha["STATUS_AUTO"] == "Finalizado",
    lambda linha: linha["RESPOSTA_BENEFICIARIO"] == "Sim, resolvido",
    lambda linha: linha["RESPOSTA_BENEFICIARIO"] == "Não resolvido",
    lambda linha: linha["CD_MUNICIPIO_LOCAL_ATENDIMENTO"] != "",
)


def _com_natureza(linha: dict) -> bool:
    return linha["NATUREZA_NIP"] == "Assistencial"


def _sem_pessoa(linha: dict, numero: int) -> dict:
    """Troca o que identifica a demanda ou o beneficiário; a célula vazia continua vazia."""
    trocas = {
        "IDADE_BENEFICIARIO": "40", "SEXO_BENEFICIARIO": "F",
        "UF_BENEFICIARIO": "SP", "MUNICIPIO_BENEFICIARIO": "SAO PAULO",
        # A ANS completa este nome com espaços.
        "UF_LOCAL_ATENDIMENTO": "SP", "MUNICIPIO_LOCAL_ATENDIMENTO": "SAO PAULO".ljust(60),
        "CD_MUNICIPIO_LOCAL_ATENDIMENTO": "355030", "NR_PROCESSO": "0" * 17,
    }
    return {
        **linha, **{coluna: valor for coluna, valor in trocas.items() if linha[coluna]}, "NR_DEMANDA": str(numero),
    }


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    raspador = ScraperANSNip(debug=False)
    listagem = raspador._pedir_listagem()
    dump_response(listagem, saida / "pasta.html")

    numero = 1_000_000
    for ano, arquivo in raspador._ler_listagem(listagem.text).items():
        if ano not in ANOS:
            continue
        casos = (*CASOS, _com_natureza) if ano == 2014 else CASOS
        with open(raspador._em_cache(arquivo), encoding="utf-8", newline="") as f:
            leitor = csv.DictReader(f, delimiter=";")
            cabecalho = list(leitor.fieldnames or [])
            linhas = primeiros_e(list(leitor), *casos, primeiros=REGISTROS)
        for nome, registros in ((f"{ano}.csv", linhas), ("no_results.csv", [])):
            with open(saida / nome, "w", encoding="utf-8", newline="") as f:
                # O cabeçalho da ANS vem sem aspas, e os valores, com.
                f.write(";".join(cabecalho) + "\r\n")
                escritor = csv.DictWriter(f, cabecalho, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n")
                for registro in registros:
                    numero += 1
                    escritor.writerow(_sem_pessoa(registro, numero))


if __name__ == "__main__":
    main()
