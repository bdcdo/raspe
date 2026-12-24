"""Script ad-hoc para capturar samples dos gastos e benefícios dos senadores (API administrativa do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_adm [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_adm/samples/<tabela>/`` e sobrescrevem
os commitados. Cenários (capturados em 2026-12-24):

- CEAPS (``senado_ceaps``): ``typical``, as primeiras despesas de 2025 pagas a pessoa
  jurídica e a primeira com detalhamento de passagem do próprio senador; ``antigo``, as
  primeiras de 2008, que só trazem o tipo de despesa e o valor. A despesa paga a pessoa
  física (CPF com os dígitos do meio ocultos pela API, e o nome dela) fica fora dos
  samples. O ano sem despesas responde 404 sem corpo, que o teste de contrato simula.
- Recursos utilizados (``senado_recursos_utilizados``): ``typical``, o senador 5012 em
  2024; ``ano_corrente``, o mesmo senador sem ``ano``. O senador fora de exercício
  responde 404 com a explicação, que o teste de contrato simula.
- Auxílio-moradia (``senado_auxilio_moradia``) e escritórios de apoio
  (``senado_escritorios_apoio``): ``typical``, os primeiros da lista e o primeiro com
  auxílio-moradia ou com telefone.
"""

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from raspe.scrapers.senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoRecursosUtilizados,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_adm" / "samples"
PRIMEIROS = 4
_CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")

# (arquivo de saída, parâmetros de raspar, página do raspe)
CEAPS = (("typical.json", {"ano": 2025}, 1), ("antigo.json", {"ano": 2008}, 1))
RECURSOS = (
    ("typical.json", {"id_senador": 5012, "ano": 2024}, 1),
    ("ano_corrente.json", {"id_senador": 5012}, 1),
)
SEM_FILTRO = (("typical.json", {}, 1),)


def _primeiros_e(itens: list[dict], caso: Callable[[dict], bool] | None = None) -> list[dict]:
    """Os primeiros itens e, com ``caso``, o primeiro item que o satisfaz, na ordem da resposta.

    Raises:
        RuntimeError: Se nenhum item satisfaz o caso, que o sample perderia sem avisar.
    """
    escolhidos = {id(item) for item in itens[:PRIMEIROS]}
    if caso is not None:
        achado = next((item for item in itens if caso(item)), None)
        if achado is None:
            raise RuntimeError(f"Nenhum item da resposta satisfaz o caso {caso.__name__}; revise os cenários.")
        escolhidos.add(id(achado))
    return [item for item in itens if id(item) in escolhidos]


def _compacto(resposta: Any) -> bytes:
    return json.dumps(resposta, ensure_ascii=False, separators=(",", ":")).encode()


def _pessoa_juridica_ou_sem_fornecedor(despesa: dict) -> bool:
    return despesa["cpfCnpj"] is None or bool(_CNPJ.fullmatch(despesa["cpfCnpj"]))


def _passagem_do_senador(despesa: dict) -> bool:
    return "PARLAMENTAR)" in (despesa["detalhamento"] or "") and _pessoa_juridica_ou_sem_fornecedor(despesa)


def _ceaps_enxuta(corpo: bytes) -> bytes:
    despesas = [d for d in json.loads(corpo) if _pessoa_juridica_ou_sem_fornecedor(d)]
    caso = _passagem_do_senador if any(map(_passagem_do_senador, despesas)) else None
    return _compacto(_primeiros_e(despesas, caso))


def _com_auxilio(senador: dict) -> bool:
    return senador["auxilioMoradia"] == "S"


def _com_telefone(escritorio: dict) -> bool:
    return bool(escritorio["setor"]["telefone"])


def _lista_enxuta(caso: Callable[[dict], bool]) -> Callable[[bytes], bytes]:
    def enxugar(corpo: bytes) -> bytes:
        resposta = json.loads(corpo)
        resposta["data"] = _primeiros_e(resposta["data"], caso)
        return _compacto(resposta)

    return enxugar


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios, enxugar in (
        (ScraperSenadoCeaps, CEAPS, _ceaps_enxuta),
        (ScraperSenadoRecursosUtilizados, RECURSOS, None),
        (ScraperSenadoAuxilioMoradia, SEM_FILTRO, _lista_enxuta(_com_auxilio)),
        (ScraperSenadoEscritoriosApoio, SEM_FILTRO, _lista_enxuta(_com_telefone)),
    ):
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower(), enxugar=enxugar)


if __name__ == "__main__":
    main()
