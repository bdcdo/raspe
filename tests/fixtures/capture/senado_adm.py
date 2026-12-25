"""Script ad-hoc para capturar samples dos gastos, benefícios e gabinetes dos senadores (API administrativa do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_adm [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_adm/samples/<tabela>/`` e sobrescrevem
os commitados. Cenários (capturados em 2026-12-24):

- CEAPS (``senado_ceaps``): ``typical``, as primeiras despesas de 2025 pagas a pessoa
  jurídica e a primeira com detalhamento de passagem do próprio senador; ``antigo``, as
  primeiras de 2008, que só trazem o tipo de despesa e o valor. A despesa paga a pessoa
  física (CPF com os dígitos do meio ocultos pela API, e o nome dela) fica fora dos
  samples. O ano sem despesas responde 404 sem corpo, que o teste de contrato simula.
  ``typical.csv``: o ``formato="csv"`` de 2025, com os mesmos critérios.
- Recursos utilizados (``senado_recursos_utilizados``): ``typical``, o senador 5012 em
  2024; ``ano_corrente``, o mesmo senador sem ``ano``. O senador fora de exercício
  responde 404 com a explicação, que o teste de contrato simula.
- Auxílio-moradia (``senado_auxilio_moradia``) e escritórios de apoio
  (``senado_escritorios_apoio``): ``typical``, os primeiros da lista e o primeiro com
  auxílio-moradia ou com telefone.
- Gabinetes (``senado_gabinetes``): ``typical``, os primeiros dos 81 senadores e o primeiro com
  fax; ``hal``, os mesmos em ``/v2/senadores``, com os links; ``single_page``, o senador 5012.
  O senador fora de exercício responde 404 sem corpo, que o teste de contrato simula.
- Quantitativos (``senado_quantitativos_senadores``): ``typical.json`` e ``typical.csv``, a
  série inteira (13 datas).
"""

import csv
import io
import re
from collections.abc import Callable

from raspe.scrapers.senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoGabinetes,
    ScraperSenadoQuantitativosSenadores,
    ScraperSenadoRecursosUtilizados,
)
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, primeiros_e

_CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")

# (arquivo de saída, parâmetros de raspar, página do raspe)
CEAPS = (("typical.json", {"ano": 2025}, 1), ("antigo.json", {"ano": 2008}, 1))
CEAPS_CSV = (("typical.csv", {"ano": 2025, "formato": "csv"}, 1),)
# Cabeçalho do CSV da CEAPS -> chave do JSON, para os mesmos critérios de enxugamento.
_CEAPS_CSV_JSON = {"CPF_CNPJ_FORNECEDOR": "cpfCnpj", "DETALHAMENTO": "detalhamento"}
RECURSOS = (
    ("typical.json", {"id_senador": 5012, "ano": 2024}, 1),
    ("ano_corrente.json", {"id_senador": 5012}, 1),
)
SEM_FILTRO = (("typical.json", {}, 1),)
GABINETES = (("typical.json", {}, 1), ("hal.json", {"formato": "hal"}, 1))
GABINETE = (("single_page.json", {"id_senador": 5012}, 1),)
QUANTITATIVOS = (("typical.json", {}, 1), ("typical.csv", {"formato": "csv"}, 1))


def _pessoa_juridica_ou_sem_fornecedor(despesa: dict) -> bool:
    return despesa["cpfCnpj"] is None or bool(_CNPJ.fullmatch(despesa["cpfCnpj"]))


def _passagem_do_senador(despesa: dict) -> bool:
    """Passagem só do senador: um passageiro, o PARLAMENTAR, sem nome de servidor ou terceiro."""
    detalhamento = despesa["detalhamento"] or ""
    return (
        detalhamento.count("Matrícula") == 1
        and "PARLAMENTAR)" in detalhamento
    )


@enxugar_json
def _ceaps_enxuta(resposta: list[dict]) -> list[dict]:
    despesas = [d for d in resposta if _pessoa_juridica_ou_sem_fornecedor(d)]
    # O ano antigo não traz detalhamento: a passagem do senador entra no sample quando existe.
    casos = [_passagem_do_senador] if any(map(_passagem_do_senador, despesas)) else []
    return primeiros_e(despesas, *casos)


def _ceaps_csv_enxuta(corpo: bytes) -> bytes:
    """As mesmas despesas que :func:`_ceaps_enxuta` escolheria, no CSV (o vazio do CSV é o nulo do JSON)."""
    leitor = csv.DictReader(io.StringIO(corpo.decode("utf-8-sig")), delimiter=";")
    linhas = list(leitor)
    for linha in linhas:
        linha.update({chave: linha[cabecalho] or None for cabecalho, chave in _CEAPS_CSV_JSON.items()})
    despesas = [linha for linha in linhas if _pessoa_juridica_ou_sem_fornecedor(linha)]
    saida = io.StringIO()
    escritor = csv.DictWriter(saida, fieldnames=leitor.fieldnames or [], delimiter=";", quoting=csv.QUOTE_ALL,
                              extrasaction="ignore", lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(primeiros_e(despesas, _passagem_do_senador))
    return saida.getvalue().encode()


def _com_auxilio(senador: dict) -> bool:
    return senador["auxilioMoradia"] == "S"


def _com_telefone(escritorio: dict) -> bool:
    return bool(escritorio["setor"]["telefone"])


def _lista_enxuta(caso: Callable[[dict], bool]) -> Callable[[bytes], bytes]:
    @enxugar_json
    def enxugar(resposta: dict) -> dict:
        # O HAL (/v2) traz a lista em _embedded.
        dono, chave = (resposta["_embedded"], "senadorDtoList") if "_embedded" in resposta else (resposta, "data")
        dono[chave] = primeiros_e(dono[chave], caso)
        return resposta

    return enxugar


def _com_fax(senador: dict) -> bool:
    return senador["fax"] != "-"


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios, enxugar in (
        (ScraperSenadoCeaps, CEAPS, _ceaps_enxuta),
        (ScraperSenadoCeaps, CEAPS_CSV, _ceaps_csv_enxuta),
        (ScraperSenadoRecursosUtilizados, RECURSOS, None),
        (ScraperSenadoAuxilioMoradia, SEM_FILTRO, _lista_enxuta(_com_auxilio)),
        (ScraperSenadoEscritoriosApoio, SEM_FILTRO, _lista_enxuta(_com_telefone)),
        (ScraperSenadoGabinetes, GABINETES, _lista_enxuta(_com_fax)),
        (ScraperSenadoGabinetes, GABINETE, None),
        (ScraperSenadoQuantitativosSenadores, QUANTITATIVOS, None),
    ):
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
