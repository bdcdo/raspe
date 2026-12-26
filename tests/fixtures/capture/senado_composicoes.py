"""Script ad-hoc para capturar samples das listas de comissões por tipo e das composições do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_composicoes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_composicoes/samples/<fábrica>/`` e sobrescrevem
os commitados. Capturados em 2026-12-26, com o número de colegiados de cada resposta:

- ``senado_comissoes_tipo/``: ``permanente`` (16), ``cpi`` (2), ``temporaria`` (3) e ``no_results``
  (``orgaos``, sem nenhum);
- ``senado_comissoes_mistas/typical`` (5) e as mesas, ``senado_mesa_senado/typical`` e
  ``senado_mesa_congresso/typical`` (1 cada): rotas sem parâmetro, sem como pedir a resposta vazia;
- ``senado_comissoes_mistas_composicao/``: ``1664`` (CMO), ``449`` (CCAI) e ``no_results`` (código
  inexistente);
- ``senado_composicoes/``: ``permanente`` (4 das 16, ver ``_cortar``), ``cpi`` (2) e ``temporaria`` (5).
  Nenhum dos três tipos veio vazio;
- ``senado_composicoes_congresso/``: ``permanente`` (5), ``orgaos`` (7, da rota geral), ``mpv`` (2 das 23)
  e ``no_results`` (``cpmi``).
"""

from typing import Any

from raspe.scrapers.senado_composicoes import (
    ScraperSenadoComissoesMistas,
    ScraperSenadoComissoesMistasComposicao,
    ScraperSenadoComissoesTipo,
    ScraperSenadoComposicoes,
    ScraperSenadoComposicoesCongresso,
    ScraperSenadoMesaCongresso,
    ScraperSenadoMesaSenado,
)
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, primeiros_e

# Raspador -> (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = {
    ScraperSenadoComissoesTipo: (
        *((f"{tipo}.json", {"tipo": tipo}, 1) for tipo in ("permanente", "cpi", "temporaria")),
        ("no_results.json", {"tipo": "orgaos"}, 1),
    ),
    ScraperSenadoComissoesMistas: (("typical.json", {}, 1),),
    ScraperSenadoMesaSenado: (("typical.json", {}, 1),),
    ScraperSenadoMesaCongresso: (("typical.json", {}, 1),),
    ScraperSenadoComissoesMistasComposicao: (
        *((f"{codigo}.json", {"id_colegiado": codigo}, 1) for codigo in (1664, 449)),
        ("no_results.json", {"id_colegiado": 99999999}, 1),
    ),
    ScraperSenadoComposicoes: tuple(
        (f"{tipo}.json", {"tipo": tipo}, 1) for tipo in ("permanente", "cpi", "temporaria")
    ),
    ScraperSenadoComposicoesCongresso: (
        *((f"{tipo}.json", {"tipo": tipo}, 1) for tipo in ("permanente", "mpv")),
        ("orgaos.json", {"tipo_geral": "orgaos"}, 1),
        ("no_results.json", {"tipo": "cpmi"}, 1),
    ),
}


def _com_fax(colegiado: dict) -> bool:
    return bool(colegiado.get("NumeroFax"))


def _com_subtitulo(colegiado: dict) -> bool:
    return bool(colegiado.get("DescricaoSubtitulo"))


def _com_local(colegiado: dict) -> bool:
    return bool(colegiado.get("LocalReuniao"))


def _com_subcomissoes(colegiado: dict) -> bool:
    return isinstance((colegiado.get("SubColegiados") or {}).get("SubColegiado"), list)


@enxugar_json
def _cortar(resposta: Any) -> Any:
    """Corta as respostas de mais de 500 KB: das permanentes, as que têm os campos raros; das MPs, as duas primeiras."""
    if "ComissoesPermanentes" in resposta:
        colegiados = resposta["ComissoesPermanentes"]["Colegiados"]
        colegiados["Colegiado"] = primeiros_e(
            colegiados["Colegiado"], _com_fax, _com_subtitulo, _com_local, _com_subcomissoes, primeiros=0
        )
    elif "ComissoesCongressoNacional" in resposta:
        colegiados = resposta["ComissoesCongressoNacional"].get("Colegiados") or {"Colegiado": []}
        if len(colegiados["Colegiado"]) > 5:
            colegiados["Colegiado"] = colegiados["Colegiado"][:2]
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in CENARIOS.items():
        capturar_tabela(classe, cenarios, saida, _cortar)


if __name__ == "__main__":
    main()
