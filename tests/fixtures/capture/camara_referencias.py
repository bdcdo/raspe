"""Script ad-hoc para capturar samples das tabelas de referência da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_referencias()``. Faz requisições reais, fora do CI, a partir
da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_referencias
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_referencias --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_referencias/samples/camara_referencias/`` e
sobrescrevem os commitados.

O sample guarda só o corpo, de 23/12/2026:

- ``tipos_evento.json`` — ``eventos/codTipoEvento``: 41.
- ``situacoes_deputado.json`` — ``deputados/codSituacao``: 8, com ``cod`` vazio e a sigla.

Não há vazio: toda tabela tem linhas, e tabela fora da lista é recusada antes de pedir.
"""

from pathlib import Path

from raspe.scrapers.camara_referencias import ScraperCamaraReferencias
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_referencias" / "samples"

REFERENCIAS = (
    ("tipos_evento.json", {"tabela": "eventos/codTipoEvento"}, 1),
    ("situacoes_deputado.json", {"tabela": "deputados/codSituacao"}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraReferencias(debug=False), REFERENCIAS, saida / "camara_referencias")


if __name__ == "__main__":
    main()
