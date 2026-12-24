"""Script ad-hoc para capturar samples das legislaturas, dos líderes e da Mesa da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_legislaturas()``, ``camara_lideres()`` e ``camara_mesa()``.
Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_legislaturas
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_legislaturas --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_legislaturas/samples/<fábrica>/`` e
sobrescrevem os commitados.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``camara_legislaturas/single_page.json`` — todas: 57.
- ``camara_legislaturas/data.json`` — a legislatura em curso em 05/05/2010: 1.
- ``camara_legislaturas/legislatura.json`` — a 57ª (``/legislaturas/57``).
- ``camara_legislaturas/no_results.json`` — a legislatura em curso em 01/01/1500: 0.
- ``camara_lideres/page_01.json`` a ``page_06.json`` — 53ª legislatura: 536.
- ``camara_lideres/no_results.json`` — 51ª legislatura (sem dados antes da 52ª): 0.
- ``camara_mesa/legislatura_01.json`` e ``legislatura_02.json`` — 57ª (22) e 53ª (24).
- ``camara_mesa/no_results.json`` — 51ª: 0.
"""

from pathlib import Path

from raspe.scrapers.camara_legislaturas import ScraperCamaraLegislaturas, ScraperCamaraLideres, ScraperCamaraMesa
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_legislaturas" / "samples"

LEGISLATURAS = (
    ("single_page.json", {}, 1),
    ("data.json", {"data": "2010-05-05"}, 1),
    ("legislatura.json", {"id_legislatura": 57}, 1),
    ("no_results.json", {"data": "1500-01-01"}, 1),
)
LIDERES = (
    *((f"page_{pagina:02d}.json", {"id_legislatura": 53}, pagina) for pagina in range(1, 7)),
    ("no_results.json", {"id_legislatura": 51}, 1),
)
MESA = (
    ("legislatura_01.json", {"id_legislatura": 57}, 1),
    ("legislatura_02.json", {"id_legislatura": 53}, 1),
    ("no_results.json", {"id_legislatura": 51}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraLegislaturas(debug=False), LEGISLATURAS, saida / "camara_legislaturas")
    capturar_cenarios(ScraperCamaraLideres(debug=False), LIDERES, saida / "camara_lideres")
    capturar_cenarios(ScraperCamaraMesa(debug=False), MESA, saida / "camara_mesa")


if __name__ == "__main__":
    main()
