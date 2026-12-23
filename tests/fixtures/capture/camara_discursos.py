"""Script ad-hoc para capturar samples dos discursos de deputados da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_discursos()``. Faz requisições reais, fora do CI, a partir
da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_discursos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_discursos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_discursos/samples/camara_discursos/``
e sobrescrevem os commitados. A transcrição de cada discurso é cortada em
``TRANSCRICAO_MAX`` caracteres antes de gravar, para o sample não passar do limite
de arquivo grande do pre-commit.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``page_01.json`` e ``page_02.json`` — 160541 na 56ª legislatura (01/02/2019 a 31/01/2023): 121 (100 + 21).
- ``single_page.json`` — 74041 de 01/02/2023 a 31/12/2023: 94.
- ``no_results.json`` — 74041 na 56ª legislatura (fora da Câmara): 0.
"""

import json
from pathlib import Path

from raspe.scrapers.camara_discursos import ScraperCamaraDiscursos
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_discursos" / "samples"
TRANSCRICAO_MAX = 200


def transcricao_curta(corpo: bytes) -> bytes:
    """Corta a transcrição de cada discurso em ``TRANSCRICAO_MAX`` caracteres."""
    dados = json.loads(corpo)
    for discurso in dados["dados"]:
        if discurso.get("transcricao"):
            discurso["transcricao"] = discurso["transcricao"][:TRANSCRICAO_MAX]
    return json.dumps(dados, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


LEGISLATURA_56 = {"data_inicio": "2019-02-01", "data_fim": "2023-01-31"}
DISCURSOS = (
    ("page_01.json", {"id_deputado": 160541, **LEGISLATURA_56}, 1),
    ("page_02.json", {"id_deputado": 160541, **LEGISLATURA_56}, 2),
    ("single_page.json", {"id_deputado": 74041, "data_inicio": "2023-02-01", "data_fim": "2023-12-31"}, 1),
    ("no_results.json", {"id_deputado": 74041, **LEGISLATURA_56}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraDiscursos(debug=False), DISCURSOS, saida / "camara_discursos", transcricao_curta)


if __name__ == "__main__":
    main()
