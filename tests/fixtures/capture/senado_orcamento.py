"""Script ad-hoc para capturar samples das emendas ao orçamento (API de Dados Abertos do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_orcamento [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_orcamento/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Lotes (``senado_orcamento_lotes``): ``typical``, a lista, que não tem filtro, cortada
  nos primeiros lotes e no primeiro sem e-mail do autor.
- Ofícios (``senado_orcamento_oficios``): ``typical``, a lista, cortada nos primeiros
  ofícios e nos primeiros sem protocolo de apresentação, com protocolo de retirada, sem
  nome, sem emendas e com emenda sem número, cada um com as primeiras emendas;
  ``single_page``, o ofício ``CD261249149000`` pelo protocolo. O protocolo inexistente
  responde 404, que o teste de contrato simula.

O CPF de favorecido pessoa física, que a API põe no campo ``cnpjFavorecido``, entra
trocado por ``CPF_FICTICIO``.
"""

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from raspe.scrapers.senado_orcamento import ScraperSenadoOrcamentoLotes, ScraperSenadoOrcamentoOficios
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida
from tests.test_samples_guardas import CPF_FICTICIO

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_orcamento" / "samples"
PRIMEIROS = 4
EMENDAS_POR_OFICIO = 3

# (arquivo de saída, parâmetros de raspar, página do raspe)
LOTES = (("typical.json", {}, 1),)
OFICIOS = (
    ("typical.json", {}, 1),
    ("single_page.json", {"protocolo": "CD261249149000"}, 1),
)


def _primeiros_e(itens: list[dict], *casos: Callable[[dict], bool]) -> list[dict]:
    """Os primeiros itens e, de cada caso, o primeiro item que o satisfaz, na ordem da resposta."""
    escolhidos = {id(item) for item in itens[:PRIMEIROS]}
    for caso in casos:
        escolhidos |= {id(next(item for item in itens if caso(item)))}
    return [item for item in itens if id(item) in escolhidos]


def _sem_cpf(casamento: re.Match) -> str:
    """Troca por ``CPF_FICTICIO`` o documento de 11 dígitos, que é CPF e não CNPJ."""
    if len(re.sub(r"\D", "", casamento[2])) != 11:
        return casamento[0]
    return f'{casamento[1]}"{CPF_FICTICIO}"'


def _gravar(resposta: Any) -> bytes:
    texto = json.dumps(resposta, ensure_ascii=False, separators=(",", ":"))
    return re.sub(r'("cnpjFavorecido":)"([^"]*)"', _sem_cpf, texto).encode()


def _lotes_enxutos(corpo: bytes) -> bytes:
    resposta = json.loads(corpo)
    lotes = next(v for v in resposta.values() if isinstance(v, dict))["LotesEmendasOrcamento"]
    lotes["LoteEmendasOrcamento"] = _primeiros_e(
        lotes["LoteEmendasOrcamento"], lambda lote: "EmailAutorOrcamento" not in lote
    )
    return _gravar(resposta)


def _oficios_enxutos(corpo: bytes) -> bytes:
    resposta = json.loads(corpo)
    if isinstance(resposta, list):
        resposta = _primeiros_e(
            resposta,
            lambda oficio: "numeroProtocoloApresentacao" not in oficio,
            lambda oficio: "numeroProtocoloRetirada" in oficio,
            lambda oficio: "nome" not in oficio,
            lambda oficio: not oficio.get("emendas"),
            lambda oficio: any("numero" not in emenda for emenda in oficio.get("emendas") or []),
        )
    for oficio in resposta if isinstance(resposta, list) else [resposta]:
        if oficio.get("emendas"):
            oficio["emendas"] = oficio["emendas"][:EMENDAS_POR_OFICIO]
    return _gravar(resposta)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios, enxugar in (
        (ScraperSenadoOrcamentoLotes, LOTES, _lotes_enxutos),
        (ScraperSenadoOrcamentoOficios, OFICIOS, _oficios_enxutos),
    ):
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower(), enxugar=enxugar)


if __name__ == "__main__":
    main()
