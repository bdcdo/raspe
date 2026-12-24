"""Script ad-hoc para capturar samples das comissões e demais colegiados do Senado.

Cobre ``raspe.senado_comissoes()``, ``senado_comissoes_detalhes()``, ``senado_comissoes_membros()``
e ``senado_comissoes_mistas_membros()``. Faz requisições reais, fora do CI, a partir da raiz
do repositório:

    uv run python -m tests.fixtures.capture.senado_comissoes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.senado_comissoes --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/senado_comissoes/samples/<fábrica>/`` e
sobrescrevem os commitados. As requisições saem da sessão, da rota e da query dos
próprios raspadores. A API não pagina nem informa total; os totais abaixo são os
registros de cada resposta, em 24/12/2026 (34 é a CCJ, 38 a CAE, 449 a CCAI, 1664 a
CMO e 2805 a CPI da Pedofilia):

- ``senado_comissoes/typical.json`` — os 219 colegiados em atividade (a rota não tem filtro).
- ``senado_comissoes_detalhes/`` — ``34``, ``449`` (do Congresso, com deputados), ``2805`` (CPI),
  ``1664`` (com subcomissões e o local das reuniões) e ``2245`` (grupo parlamentar, com
  secretaria e subsecretaria); ``no_results``, código inexistente (99999999).
- ``senado_comissoes_membros/`` — ``34`` (53), ``38`` (52), ``2805``
  (1, vaga sem ninguém) e ``1363`` (CCT, 34, uma vaga sem ninguém e três ativas com data de fim);
  ``no_results``, o Plenário do Senado (1998), que não tem composição.
- ``senado_comissoes_mistas_membros/`` — ``449`` em 2025 (24), ``1664`` de 2024 a 2026;
  ``no_results``, 449 em 1990, antes da legislatura atual.
"""

from pathlib import Path

from raspe.scrapers.senado_comissoes import (
    ScraperSenadoComissoes,
    ScraperSenadoComissoesDetalhes,
    ScraperSenadoComissoesMembros,
    ScraperSenadoComissoesMistasMembros,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_comissoes" / "samples"

# Raspador -> (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = {
    ScraperSenadoComissoes: (("typical.json", {}, 1),),
    ScraperSenadoComissoesDetalhes: (
        *((f"{codigo}.json", {"id_colegiado": codigo}, 1) for codigo in (34, 449, 2805, 1664, 2245)),
        ("no_results.json", {"id_colegiado": 99999999}, 1),
    ),
    ScraperSenadoComissoesMembros: (
        *((f"{codigo}.json", {"id_colegiado": codigo}, 1) for codigo in (34, 38, 2805, 1363)),
        ("no_results.json", {"id_colegiado": 1998}, 1),
    ),
    ScraperSenadoComissoesMistasMembros: (
        ("449.json", {"id_colegiado": 449, "data_inicio": "2025-01-01", "data_fim": "2025-12-31"}, 1),
        ("1664.json", {"id_colegiado": 1664, "data_inicio": "2024-01-01", "data_fim": "2026-12-24"}, 1),
        ("no_results.json", {"id_colegiado": 449, "data_inicio": "1990-01-01", "data_fim": "1990-12-31"}, 1),
    ),
}


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios in CENARIOS.items():
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower())


if __name__ == "__main__":
    main()
