"""Script ad-hoc para capturar samples das notas taquigráficas e dos vídeos (API de Dados Abertos do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_taquigrafia [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_taquigrafia/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Notas (``senado_notas_taquigraficas``): ``sessao``, a sessão 597365 (continuação da
  594175, com a data da anterior); ``reuniao``, a reunião 15066; ``quarto_unico``, a
  reunião 15014, cujo único quarto vem como objeto. Ficam os primeiros quartos, com o
  texto cortado e as primeiras falas.
- Vídeos (``senado_videos``): ``sessao``, os primeiros trechos da sessão 594169;
  ``reuniao``, os dois trechos da reunião 15014.

O encontro sem notas ou sem vídeo responde 404, que o teste de contrato simula.
"""

import json
from pathlib import Path
from typing import Any

from raspe.scrapers.senado_taquigrafia import ScraperSenadoNotasTaquigraficas, ScraperSenadoVideos
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_taquigrafia" / "samples"
QUARTOS = 3
FALAS_POR_QUARTO = 3
LETRAS_DO_TEXTO = 300
TRECHOS = 3

# (arquivo de saída, parâmetros de raspar, página do raspe)
NOTAS = (
    ("sessao.json", {"id_sessao": 597365}, 1),
    ("reuniao.json", {"id_reuniao": 15066}, 1),
    ("quarto_unico.json", {"id_reuniao": 15014}, 1),
)
VIDEOS = (
    ("sessao.json", {"id_sessao": 594169}, 1),
    ("reuniao.json", {"id_reuniao": 15014}, 1),
)


def _primeiros(valor: Any, n: int) -> Any:
    """Os ``n`` primeiros itens da lista; o objeto único fica como veio."""
    return valor[:n] if isinstance(valor, list) else valor


def _quarto_enxuto(quarto: dict) -> dict:
    if quarto.get("texto"):
        quarto["texto"] = quarto["texto"][:LETRAS_DO_TEXTO]
    if "itens" in quarto:
        quarto["itens"] = _primeiros(quarto["itens"], FALAS_POR_QUARTO)
    return quarto


def _compacto(resposta: Any) -> bytes:
    return json.dumps(resposta, ensure_ascii=False, separators=(",", ":")).encode()


def _notas_enxutas(corpo: bytes) -> bytes:
    resposta = json.loads(corpo)
    notas = resposta["notasTaquigraficas"]
    quartos = _primeiros(notas["quartos"], QUARTOS)
    notas["quartos"] = [_quarto_enxuto(q) for q in quartos] if isinstance(quartos, list) else _quarto_enxuto(quartos)
    return _compacto(resposta)


def _videos_enxutos(corpo: bytes) -> bytes:
    return _compacto(json.loads(corpo)[:TRECHOS])


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios, enxugar in (
        (ScraperSenadoNotasTaquigraficas, NOTAS, _notas_enxutas),
        (ScraperSenadoVideos, VIDEOS, _videos_enxutos),
    ):
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower(), enxugar=enxugar)


if __name__ == "__main__":
    main()
