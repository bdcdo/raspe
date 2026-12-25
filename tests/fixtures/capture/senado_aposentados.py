"""Script ad-hoc para capturar samples dos ex-senadores aposentados e pensionistas (API administrativa do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_aposentados [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_aposentados/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Aposentados (``senado_senadores_aposentados``): ``typical.json`` e ``typical.csv``, os quatro
  primeiros dos 59 e o primeiro do PSSC, os mesmos nos dois formatos.
- Aposentados por regime (``senado_senadores_aposentados_regime``): ``ipc`` e ``pssc``, os
  quatro primeiros dos 37 e dos 21.
- Pensionistas (``senado_senadores_pensionistas``): ``typical``, os quatro primeiros dos 71 e o
  primeiro com data de fim. São particulares: o nome de cada um entra trocado
  (``PENSIONISTA 1``, ``PENSIONISTA 2``...) para não ficar no repositório. Não é
  anonimização: as datas são as reais, e a API publica as mesmas ao lado do nome.

As listas não têm filtro: a vazia, que a API não devolveu, é simulada no teste de contrato.
"""

import csv
import io

from raspe.scrapers.senado_aposentados import (
    ScraperSenadoSenadoresAposentados,
    ScraperSenadoSenadoresAposentadosRegime,
    ScraperSenadoSenadoresPensionistas,
)
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida, primeiros_e

# (arquivo de saída, parâmetros de raspar, página do raspe)
SEM_FILTRO = (("typical.json", {}, 1),)
APOSENTADOS_CSV = (("typical.csv", {"formato": "csv"}, 1),)
POR_REGIME = (("ipc.json", {"regime": "ipc"}, 1), ("pssc.json", {"regime": "pssc"}, 1))


def _do_pssc(aposentado: dict) -> bool:
    """No JSON (``tipo``) e no CSV (``TIPO``)."""
    return (aposentado.get("tipo") or aposentado.get("TIPO")) == "EX-SENADOR PSSC"


def _com_fim(pensionista: dict) -> bool:
    return pensionista["dataFim"] != "---"


@enxugar_json
def _aposentados_enxutos(resposta: list[dict]) -> list[dict]:
    return primeiros_e(resposta, _do_pssc)


def _aposentados_csv_enxutos(corpo: bytes) -> bytes:
    """As mesmas linhas que :func:`_aposentados_enxutos` escolheria, no CSV."""
    leitor = csv.DictReader(io.StringIO(corpo.decode()), delimiter=";")
    escolhidos = primeiros_e(list(leitor), _do_pssc)
    saida = io.StringIO()
    escritor = csv.DictWriter(saida, fieldnames=leitor.fieldnames or [], delimiter=";", quoting=csv.QUOTE_ALL)
    escritor.writeheader()
    escritor.writerows(escolhidos)
    return saida.getvalue().encode()


@enxugar_json
def _por_regime_enxutos(resposta: dict) -> dict:
    cortar_lista(resposta, "data", itens=4)
    return resposta


@enxugar_json
def _pensionistas_enxutos(resposta: dict) -> dict:
    resposta["data"] = [
        {**pensionista, "nome": f"PENSIONISTA {numero}"}
        for numero, pensionista in enumerate(primeiros_e(resposta["data"], _com_fim), 1)
    ]
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios, enxugar in (
        (ScraperSenadoSenadoresAposentados, SEM_FILTRO, _aposentados_enxutos),
        (ScraperSenadoSenadoresAposentados, APOSENTADOS_CSV, _aposentados_csv_enxutos),
        (ScraperSenadoSenadoresAposentadosRegime, POR_REGIME, _por_regime_enxutos),
        (ScraperSenadoSenadoresPensionistas, SEM_FILTRO, _pensionistas_enxutos),
    ):
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
