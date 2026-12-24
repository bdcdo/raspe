"""Script ad-hoc para capturar samples dos grupos interparlamentares da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_grupos()``, ``camara_grupos_detalhes()``,
``camara_grupos_historico()`` e ``camara_grupos_membros()``. Faz requisições
reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_grupos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_grupos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_grupos/samples/<fábrica>/`` e
sobrescrevem os commitados.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``camara_grupos/page_01.json`` e ``page_02.json`` — todos os grupos: 118 (100 + 18). Não há filtro,
  e por isso não há busca vazia.
- ``camara_grupos_detalhes/grupo_01.json`` e ``grupo_02.json`` — 4 (Brasil/Alemanha) e 12
  (Brasil/República do Azerbaijão, com o ofício da última mudança). Não há vazio: grupo inexistente responde 404.
- ``camara_grupos_historico/grupo.json`` — 4: 7 mudanças.
- ``camara_grupos_historico/no_results.json`` — 9999 (inexistente): 0.
- ``camara_grupos_membros/single_page.json`` — 4 desde 01/01/1990: 103 (sem paginação).
- ``camara_grupos_membros/periodo.json`` — 4 desde 01/02/2023: 19.
- ``camara_grupos_membros/no_results.json`` — 9999 (inexistente) desde 1990: 0.
"""

from pathlib import Path

from raspe.scrapers.camara_grupos import (
    ScraperCamaraGrupos,
    ScraperCamaraGruposDetalhes,
    ScraperCamaraGruposHistorico,
    ScraperCamaraGruposMembros,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_grupos" / "samples"

GRUPOS = (("page_01.json", {}, 1), ("page_02.json", {}, 2))
DETALHES = (("grupo_01.json", {"id_grupo": 4}, 1), ("grupo_02.json", {"id_grupo": 12}, 1))
HISTORICO = (("grupo.json", {"id_grupo": 4}, 1), ("no_results.json", {"id_grupo": 9999}, 1))
MEMBROS = (
    ("single_page.json", {"id_grupo": 4, "data_inicio": "1990-01-01"}, 1),
    ("periodo.json", {"id_grupo": 4, "data_inicio": "2023-02-01"}, 1),
    ("no_results.json", {"id_grupo": 9999, "data_inicio": "1990-01-01"}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraGrupos(debug=False), GRUPOS, saida / "camara_grupos")
    capturar_cenarios(ScraperCamaraGruposDetalhes(debug=False), DETALHES, saida / "camara_grupos_detalhes")
    capturar_cenarios(ScraperCamaraGruposHistorico(debug=False), HISTORICO, saida / "camara_grupos_historico")
    capturar_cenarios(ScraperCamaraGruposMembros(debug=False), MEMBROS, saida / "camara_grupos_membros")


if __name__ == "__main__":
    main()
