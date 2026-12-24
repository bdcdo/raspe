"""Script ad-hoc para capturar samples das frentes parlamentares da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_frentes()``, ``camara_frentes_detalhes()`` e
``camara_frentes_membros()``. Faz requisições reais, fora do CI, a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.camara_frentes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_frentes --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_frentes/samples/<fábrica>/`` e
sobrescrevem os commitados.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``camara_frentes/page_01.json`` e ``page_02.json`` — 52ª legislatura: 113 (100 + 13).
- ``camara_frentes/single_page.json`` — 53ª legislatura: 99.
- ``camara_frentes/no_results.json`` — 51ª legislatura (sem dados antes da 52ª): 0.
- ``camara_frentes_detalhes/frente_01.json`` e ``frente_02.json`` — 55703 (57ª) e 52171 (52ª). Não há
  vazio: frente inexistente responde 404.
- ``camara_frentes_membros/frente_01.json`` e ``frente_02.json`` — 55703 (197) e 52171 (1).
"""

from pathlib import Path

from raspe.scrapers.camara_frentes import (
    ScraperCamaraFrentes,
    ScraperCamaraFrentesDetalhes,
    ScraperCamaraFrentesMembros,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_frentes" / "samples"

FRENTES = (
    ("page_01.json", {"id_legislatura": 52}, 1),
    ("page_02.json", {"id_legislatura": 52}, 2),
    ("single_page.json", {"id_legislatura": 53}, 1),
    ("no_results.json", {"id_legislatura": 51}, 1),
)
DETALHES = (("frente_01.json", {"id_frente": 55703}, 1), ("frente_02.json", {"id_frente": 52171}, 1))
MEMBROS = (("frente_01.json", {"id_frente": 55703}, 1), ("frente_02.json", {"id_frente": 52171}, 1))


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraFrentes(debug=False), FRENTES, saida / "camara_frentes")
    capturar_cenarios(ScraperCamaraFrentesDetalhes(debug=False), DETALHES, saida / "camara_frentes_detalhes")
    capturar_cenarios(ScraperCamaraFrentesMembros(debug=False), MEMBROS, saida / "camara_frentes_membros")


if __name__ == "__main__":
    main()
