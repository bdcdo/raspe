"""Script ad-hoc para capturar samples das votações da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_votacoes()``, ``camara_votacoes_detalhes()``,
``camara_votos()`` e ``camara_orientacoes()``. Faz requisições reais, fora do
CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_votacoes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_votacoes --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_votacoes/samples/<fábrica>/``
e sobrescrevem os commitados. As requisições saem da sessão, da rota e da query
dos próprios raspadores.

O sample guarda só o corpo. O total do header ``X-Total-Count`` (impresso como
``_find_n_pags`` e repetido à mão nos contratos) é de 23/12/2026:

- ``camara_votacoes/page_01.json`` e ``page_02.json`` — votações da CCJC
  (``id_orgao=2003``) em maio de 2023: 198 (100 + 98), duas páginas.
- ``camara_votacoes/single_page.json`` — ``/votacoes`` em 12/03/2024: 43 (a consulta vai
  até o dia seguinte; 42 são do dia 12 e 1 do dia 13, que o raspador corta).
- ``camara_votacoes/no_results.json`` — ``/votacoes`` de 01 a 10/01/2024 (recesso): 0.
- ``camara_votacoes/proposicao.json`` — ``/proposicoes/2239462/votacoes`` (PL 696/2020): 4.
- ``camara_votacoes/proposicao_sem_votacoes.json`` — ``/proposicoes/2420000/votacoes`` (PL 668/2024): 0.
- ``camara_votacoes/evento.json`` — ``/eventos/85781/votacoes``: 1.
- ``camara_votos/`` e ``camara_orientacoes/``, ``votacao_01.json`` e ``votacao_02.json`` —
  votações nominais da CCJC ``1713431-120`` (44 votos) e ``1713431-127`` (53 votos).
- ``camara_votacoes_detalhes/votacao_01.json`` e ``votacao_02.json`` — ``1713431-120``
  e ``2196833-395`` (PEC 45/2019 no Plenário, que cita uma proposição na última apresentação).
- ``camara_votos/no_results.json`` e ``camara_orientacoes/no_results.json`` —
  ``2196833-397``, votação sem votos nem orientações registrados.
"""

from pathlib import Path

from raspe.scrapers.camara_votacoes import (
    ScraperCamaraOrientacoes,
    ScraperCamaraVotacoes,
    ScraperCamaraVotacoesDetalhes,
    ScraperCamaraVotos,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_votacoes" / "samples"

CCJC_MAIO_2023 = {"id_orgao": 2003, "data_inicio": "2023-05-01", "data_fim": "2023-05-31"}
NOMINAIS = (("votacao_01.json", "1713431-120"), ("votacao_02.json", "1713431-127"))
SEM_VOTOS = "2196833-397"

# (arquivo de saída, parâmetros de raspar, página do raspe)
VOTACOES = (
    ("page_01.json", CCJC_MAIO_2023, 1),
    ("page_02.json", CCJC_MAIO_2023, 2),
    ("single_page.json", {"data_inicio": "2024-03-12", "data_fim": "2024-03-12"}, 1),
    ("no_results.json", {"data_inicio": "2024-01-01", "data_fim": "2024-01-10"}, 1),
    ("proposicao.json", {"id_proposicao": 2239462}, 1),
    ("proposicao_sem_votacoes.json", {"id_proposicao": 2420000}, 1),
    ("evento.json", {"id_evento": 85781}, 1),
)
POR_VOTACAO = tuple((arquivo, {"id_votacao": votacao}, 1) for arquivo, votacao in NOMINAIS)
DETALHES = (
    ("votacao_01.json", {"id_votacao": "1713431-120"}, 1),
    ("votacao_02.json", {"id_votacao": "2196833-395"}, 1),
)
SEM_VOTOS_REGISTRADOS = (("no_results.json", {"id_votacao": SEM_VOTOS}, 1),)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraVotacoes(debug=False), VOTACOES, saida / "camara_votacoes")
    capturar_cenarios(ScraperCamaraVotacoesDetalhes(debug=False), DETALHES, saida / "camara_votacoes_detalhes")
    capturar_cenarios(ScraperCamaraVotos(debug=False), POR_VOTACAO + SEM_VOTOS_REGISTRADOS, saida / "camara_votos")
    capturar_cenarios(
        ScraperCamaraOrientacoes(debug=False), POR_VOTACAO + SEM_VOTOS_REGISTRADOS, saida / "camara_orientacoes"
    )


if __name__ == "__main__":
    main()
