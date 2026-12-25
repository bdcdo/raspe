"""Script ad-hoc para capturar samples do suprimento de fundos (API administrativa do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_supridos [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_supridos/samples/<tabela>/`` e sobrescrevem
os commitados. Cenários (capturados em 2026-12-24), com os primeiros itens da resposta:

- Supridos, atos de concessão e empenhos: ``typical`` (2025: 198, 198 e 500 itens), em JSON e em
  CSV, e ``antigo`` (2013: 15, 15 e 22). Nos atos, ``sem_empenhos`` (2026, 274 atos) traz o primeiro
  com ``empenhos`` nulo.
- Transações: ``typical`` (2025: 1.428 transações, 1.660 linhas no CSV) inclui a primeira com mais de
  um objeto; ``sem_objetos`` (2023: 896 e 1.008) inclui a que não tem objetos. Os dois em JSON e em CSV.
- Movimentações: ``typical`` (2014: 190 movimentações, 262 linhas no CSV), com a primeira de mais de um
  subtipo, em JSON e em CSV; ``antigo`` (2013: 87); e ``no_results`` (2025), a lista vazia e o CSV só
  com o cabeçalho.

O ano fora da série responde 404 sem corpo, que o teste de contrato simula. O CPF do fornecedor
pessoa física, que a API também põe no nome do microempreendedor, vira ``CPF_FICTICIO``. As listas
dentro dos atos ficam com um item.
"""

import csv
import json
from collections.abc import Callable
from pathlib import Path

from raspe.scrapers.senado_supridos import (
    ScraperSenadoSupridos,
    ScraperSenadoSupridosAtos,
    ScraperSenadoSupridosEmpenhos,
    ScraperSenadoSupridosMovimentacoes,
    ScraperSenadoSupridosTransacoes,
)
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida, primeiros_e, sem_cpf

Caso = Callable[[dict], bool]


def _varios_objetos(transacao: dict) -> bool:
    return len(transacao["objetos"]) > 1


def _sem_objetos(transacao: dict) -> bool:
    return not transacao["objetos"]


def _varios_subtipos(movimentacao: dict) -> bool:
    return len(movimentacao["subTipos"]) > 1


def _sem_empenhos(ato: dict) -> bool:
    return ato["empenhos"] is None


def _json_enxuto(*casos: Caso, primeiros: int) -> Callable[[bytes], bytes]:
    """Os primeiros itens e os dos casos, com um item só em cada lista do ato, e sem CPF."""

    @enxugar_json
    def enxugar(resposta: list[dict]) -> list[dict]:
        itens = primeiros_e(resposta, *casos, primeiros=primeiros)
        for item in itens:
            for ato in (item, *item.get("atosConcessao", ())):
                for lista in ("empenhos", "transacoes", "movimentacoes"):
                    cortar_lista(ato, lista, itens=1)
        return itens

    return lambda corpo: sem_cpf(enxugar(corpo))


def _csv_enxuto(sample_json: Path) -> Callable[[bytes], bytes]:
    """As linhas do CSV, como a API as escreve, dos itens que ``sample_json``, do mesmo cenário, guardou.

    As linhas de mesmo ``ID`` são de um item só (os objetos de uma transação); sem ``ID``, cada linha é
    um item, na ordem do JSON. Nenhum campo destes CSVs traz quebra de linha.
    """

    def enxugar(corpo: bytes) -> bytes:
        itens = json.loads(sample_json.read_bytes())
        cabecalho, *linhas = corpo.decode("utf-8").splitlines(keepends=True)
        colunas, *valores = csv.reader([cabecalho, *linhas], delimiter=";")
        if "ID" in colunas:
            codigo, codigos = colunas.index("ID"), {str(item["id"]) for item in itens}
            linhas = [linha for linha, campos in zip(linhas, valores, strict=True) if campos[codigo] in codigos]
        else:
            linhas = linhas[:len(itens)]
        return sem_cpf("".join([cabecalho, *linhas]).encode())

    return enxugar


# (classe, cenário, ano, se grava também o CSV, casos do sample, quantos dos primeiros itens)
CENARIOS: tuple[tuple[type, str, int, bool, tuple[Caso, ...], int], ...] = (
    (ScraperSenadoSupridos, "typical", 2025, True, (), 4),
    (ScraperSenadoSupridos, "antigo", 2013, False, (), 2),
    (ScraperSenadoSupridosAtos, "typical", 2025, True, (), 4),
    (ScraperSenadoSupridosAtos, "antigo", 2013, False, (), 2),
    (ScraperSenadoSupridosAtos, "sem_empenhos", 2026, False, (_sem_empenhos,), 1),
    (ScraperSenadoSupridosEmpenhos, "typical", 2025, True, (), 4),
    (ScraperSenadoSupridosEmpenhos, "antigo", 2013, False, (), 2),
    (ScraperSenadoSupridosTransacoes, "typical", 2025, True, (_varios_objetos,), 4),
    (ScraperSenadoSupridosTransacoes, "sem_objetos", 2023, True, (_sem_objetos,), 1),
    (ScraperSenadoSupridosMovimentacoes, "typical", 2014, True, (_varios_subtipos,), 4),
    (ScraperSenadoSupridosMovimentacoes, "antigo", 2013, False, (), 2),
    (ScraperSenadoSupridosMovimentacoes, "no_results", 2025, True, (), 0),
)


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenario, ano, com_csv, casos, primeiros in CENARIOS:
        enxugar = _json_enxuto(*casos, primeiros=primeiros)
        capturar_tabela(classe, ((f"{cenario}.json", {"ano": ano}, 1),), saida, enxugar)
        if com_csv:
            sample_json = saida / classe.nome.lower() / f"{cenario}.json"
            capturar_tabela(
                classe, ((f"{cenario}.csv", {"ano": ano, "formato": "csv"}, 1),), saida, _csv_enxuto(sample_json)
            )


if __name__ == "__main__":
    main()
