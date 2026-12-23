"""Script ad-hoc para capturar samples dos órgãos da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_orgaos()``, ``camara_orgaos_detalhes()`` e
``camara_orgaos_membros()``. Faz requisições reais, fora do CI, a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.camara_orgaos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_orgaos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_orgaos/samples/<fábrica>/`` e
sobrescrevem os commitados.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``camara_orgaos/page_01.json`` e ``page_02.json`` — CPIs (tipo 4) criadas desde 1900: 142 (100 + 42).
- ``camara_orgaos/single_page.json`` — comissões permanentes (tipo 2), sem data: 30.
- ``camara_orgaos/no_results.json`` — CPIs sem data (nenhuma sem data de fim): 0.
- ``camara_orgaos_detalhes/orgao_01.json`` e ``orgao_02.json`` — 2003 (CCJC) e 535409 (CPI da Nike,
  encerrada). Não há vazio: órgão inexistente responde 404.
- ``camara_orgaos_membros/page_01.json`` e ``page_02.json`` — CCJC de 01/02/2023 a 31/12/2023: 195 (100 + 95).
- ``camara_orgaos_membros/single_page.json`` — Mesa (4) de 01/02/2023 a 31/12/2023.
- ``camara_orgaos_membros/no_results.json`` — CPI da Nike desde 2000 (sem membros na API): 0.
"""

from pathlib import Path

from raspe.scrapers.camara_orgaos import ScraperCamaraOrgaos, ScraperCamaraOrgaosDetalhes, ScraperCamaraOrgaosMembros
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_orgaos" / "samples"

CPIS_DESDE_1900 = {"cod_tipo_orgao": 4, "data_inicio": "1900-01-01", "data_fim": "2026-12-23"}
ORGAOS = (
    ("page_01.json", CPIS_DESDE_1900, 1),
    ("page_02.json", CPIS_DESDE_1900, 2),
    ("single_page.json", {"cod_tipo_orgao": 2}, 1),
    ("no_results.json", {"cod_tipo_orgao": 4}, 1),
)
DETALHES = (("orgao_01.json", {"id_orgao": 2003}, 1), ("orgao_02.json", {"id_orgao": 535409}, 1))
PERIODO_2023 = {"data_inicio": "2023-02-01", "data_fim": "2023-12-31"}
MEMBROS = (
    ("page_01.json", {"id_orgao": 2003, **PERIODO_2023}, 1),
    ("page_02.json", {"id_orgao": 2003, **PERIODO_2023}, 2),
    ("single_page.json", {"id_orgao": 4, **PERIODO_2023}, 1),
    ("no_results.json", {"id_orgao": 535409, "data_inicio": "2000-01-01", "data_fim": "2026-12-23"}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraOrgaos(debug=False), ORGAOS, saida / "camara_orgaos")
    capturar_cenarios(ScraperCamaraOrgaosDetalhes(debug=False), DETALHES, saida / "camara_orgaos_detalhes")
    capturar_cenarios(ScraperCamaraOrgaosMembros(debug=False), MEMBROS, saida / "camara_orgaos_membros")


if __name__ == "__main__":
    main()
