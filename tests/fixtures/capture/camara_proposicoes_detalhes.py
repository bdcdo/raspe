"""Script ad-hoc para capturar samples das tabelas por proposição da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_proposicoes_detalhes()``, ``camara_proposicoes_autores()``,
``camara_proposicoes_relacionadas()``, ``camara_proposicoes_temas()`` e
``camara_proposicoes_tramitacoes()``. Faz requisições reais, fora do CI, a
partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_proposicoes_detalhes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_proposicoes_detalhes --saida "$saida"

Sem ``--saida``, os samples vão para
``tests/camara_proposicoes_detalhes/samples/<fábrica>/`` e sobrescrevem os
commitados. Nenhuma rota pagina. Contagens de 23/12/2026:

- ``proposicao_01.json`` (2239462, PL 696/2020) e ``proposicao_02.json`` (2350000,
  PL 861/2023) em cada fábrica: autores 16 e 1, relacionadas 7 e 21, temas 1 e 2,
  tramitações 27 e 27.
- ``camara_proposicoes_relacionadas/no_results.json`` — 2420000 (PL 668/2024): 0.
- ``camara_proposicoes_temas/no_results.json`` — 2370000 (PRL 1): 0.
- ``camara_proposicoes_tramitacoes/single_page.json`` — 2239462 em 2020-03-25: 22.
- ``camara_proposicoes_tramitacoes/no_results.json`` — 2239462 em 2019 (antes de ser apresentada): 0.
"""

from pathlib import Path

from raspe.scrapers.camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_proposicoes_detalhes" / "samples"

POR_PROPOSICAO = (
    ("proposicao_01.json", {"id_proposicao": 2239462}, 1),
    ("proposicao_02.json", {"id_proposicao": 2350000}, 1),
)
TRAMITACOES_POR_PERIODO = (
    ("single_page.json", {"id_proposicao": 2239462, "data_inicio": "2020-03-25", "data_fim": "2020-03-25"}, 1),
    ("no_results.json", {"id_proposicao": 2239462, "data_inicio": "2019-01-01", "data_fim": "2019-12-31"}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, pasta, vazio in (
        (ScraperCamaraProposicoesDetalhes, "camara_proposicoes_detalhes", ()),
        (ScraperCamaraProposicoesAutores, "camara_proposicoes_autores", ()),
        (
            ScraperCamaraProposicoesRelacionadas, "camara_proposicoes_relacionadas",
            (("no_results.json", {"id_proposicao": 2420000}, 1),),
        ),
        (
            ScraperCamaraProposicoesTemas, "camara_proposicoes_temas",
            (("no_results.json", {"id_proposicao": 2370000}, 1),),
        ),
        (ScraperCamaraProposicoesTramitacoes, "camara_proposicoes_tramitacoes", TRAMITACOES_POR_PERIODO),
    ):
        capturar_cenarios(classe(debug=False), POR_PROPOSICAO + vazio, saida / pasta)


if __name__ == "__main__":
    main()
