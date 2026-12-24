"""Script ad-hoc para capturar samples dos partidos e blocos da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_partidos()``, ``camara_partidos_detalhes()``,
``camara_partidos_membros()``, ``camara_partidos_lideres()``, ``camara_blocos()`` e
``camara_blocos_partidos()``. Faz requisições reais, fora do CI, a partir da raiz do
repositório:

    uv run python -m tests.fixtures.capture.camara_partidos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_partidos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_partidos/samples/<fábrica>/`` e
sobrescrevem os commitados.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``camara_partidos/single_page.json`` — partidos com deputados desde 1990: 67 (não há busca com mais de 100).
- ``camara_partidos/atual.json`` — sem filtro, os partidos com deputados em exercício: 21.
- ``camara_partidos/no_results.json`` — sigla XYZ: 0.
- ``camara_partidos_detalhes/partido_01.json`` e ``partido_02.json`` — 36898 (Avante, ativo) e 36783 (PDC,
  inativo). Não há vazio: partido inexistente responde 404.
- ``camara_partidos_membros/page_01.json`` e ``page_02.json`` — PL (37906), sem filtro: 146 (100 + 46).
- ``camara_partidos_membros/single_page.json`` — PT (36844), sem filtro: 81.
- ``camara_partidos_membros/no_results.json`` — PDC (36783): 0.
- ``camara_partidos_lideres/single_page.json`` — PL (37906): 25.
- ``camara_partidos_lideres/no_results.json`` — PDC (36783): 0.
- ``camara_blocos/legislatura.json`` — blocos da 57ª legislatura: 7.
- ``camara_blocos/atual.json`` — sem filtro, os blocos em vigor: 4.
- ``camara_blocos/bloco.json`` — o bloco 584 (federação Brasil da Esperança).
- ``camara_blocos/no_results.json`` — 50ª legislatura: 0.
- ``camara_blocos_partidos/bloco.json`` — 589: 8 partidos, 2 deles pela federação 585.
- ``camara_blocos_partidos/no_results.json`` — 590 (em vigor, sem partidos na API): 0.
"""

from pathlib import Path

from raspe.scrapers.camara_partidos import (
    ScraperCamaraBlocos,
    ScraperCamaraBlocosPartidos,
    ScraperCamaraPartidos,
    ScraperCamaraPartidosDetalhes,
    ScraperCamaraPartidosLideres,
    ScraperCamaraPartidosMembros,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_partidos" / "samples"

PARTIDOS = (
    ("single_page.json", {"data_inicio": "1990-01-01"}, 1),
    ("atual.json", {}, 1),
    ("no_results.json", {"sigla": "XYZ"}, 1),
)
DETALHES = (("partido_01.json", {"id_partido": 36898}, 1), ("partido_02.json", {"id_partido": 36783}, 1))
MEMBROS = (
    ("page_01.json", {"id_partido": 37906}, 1),
    ("page_02.json", {"id_partido": 37906}, 2),
    ("single_page.json", {"id_partido": 36844}, 1),
    ("no_results.json", {"id_partido": 36783}, 1),
)
LIDERES = (("single_page.json", {"id_partido": 37906}, 1), ("no_results.json", {"id_partido": 36783}, 1))
BLOCOS = (
    ("legislatura.json", {"id_legislatura": 57}, 1),
    ("atual.json", {}, 1),
    ("bloco.json", {"id_bloco": 584}, 1),
    ("no_results.json", {"id_legislatura": 50}, 1),
)
BLOCOS_PARTIDOS = (("bloco.json", {"id_bloco": 589}, 1), ("no_results.json", {"id_bloco": 590}, 1))


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraPartidos(debug=False), PARTIDOS, saida / "camara_partidos")
    capturar_cenarios(ScraperCamaraPartidosDetalhes(debug=False), DETALHES, saida / "camara_partidos_detalhes")
    capturar_cenarios(ScraperCamaraPartidosMembros(debug=False), MEMBROS, saida / "camara_partidos_membros")
    capturar_cenarios(ScraperCamaraPartidosLideres(debug=False), LIDERES, saida / "camara_partidos_lideres")
    capturar_cenarios(ScraperCamaraBlocos(debug=False), BLOCOS, saida / "camara_blocos")
    capturar_cenarios(ScraperCamaraBlocosPartidos(debug=False), BLOCOS_PARTIDOS, saida / "camara_blocos_partidos")


if __name__ == "__main__":
    main()
