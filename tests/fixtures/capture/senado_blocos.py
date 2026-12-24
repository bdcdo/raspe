"""Script ad-hoc para capturar samples dos blocos parlamentares e das lideranças do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_blocos [--saida PASTA]``.

Cenários (capturados em 2026-12-24):

- ``senado_blocos/`` — ``typical``, os 6 blocos em atividade (a Minoria sem partidos).
- ``senado_blocos_detalhes/`` — ``346`` (Aliança), ``335`` (Resistência Democrática,
  com partidos que saíram), ``337`` (Minoria, sem composição), ``239`` (bloco antigo
  da Câmara) e ``no_results``, código inexistente.
- ``senado_liderancas/`` — ``vigentes_sf`` (sem filtro de vigência, as vigentes do
  Senado), ``cn_s`` e ``cn_n`` (vigentes e encerradas do Congresso, a história com
  ``vigente=["S", "N"]``), ``5012`` e ``5350`` (dois senadores; o segundo com
  observações), ``bloco_346`` (vigentes e encerradas do bloco) e ``no_results``.
"""

from pathlib import Path

from raspe.scrapers.senado_blocos import ScraperSenadoBlocos, ScraperSenadoBlocosDetalhes, ScraperSenadoLiderancas
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_blocos" / "samples"

# Raspador -> (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = {
    ScraperSenadoBlocos: (("typical.json", {}, 1),),
    ScraperSenadoBlocosDetalhes: (
        *((f"{codigo}.json", {"codigo_bloco": codigo}, 1) for codigo in (346, 335, 337, 239)),
        ("no_results.json", {"codigo_bloco": 999999}, 1),
    ),
    ScraperSenadoLiderancas: (
        ("vigentes_sf.json", {"casa": "SF"}, 1),
        *((f"cn_{vigente.lower()}.json", {"casa": "CN", "vigente": vigente}, 1) for vigente in ("S", "N")),
        *((f"{codigo}.json", {"codigo_parlamentar": codigo}, 1) for codigo in (5012, 5350)),
        ("bloco_346.json", {"codigo_bloco": 346}, 1),
        ("no_results.json", {"codigo_parlamentar": 99999999}, 1),
    ),
}


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios in CENARIOS.items():
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower())


if __name__ == "__main__":
    main()
