"""Script ad-hoc para capturar samples das listas de referência do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_referencias [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_referencias/samples/senado_referencias/``
e sobrescrevem os commitados. O sample guarda o corpo inteiro, de 24/12/2026, salvo o de
``processo/entes`` (2,5 MB), cortado nos primeiros entes e nos primeiros com casa. Uma lista
por sample, as que cobrem as colunas: ``destinos`` (``processo/destinos``, 4 itens, o
single_page), ``tipos_colegiado``, ``partidos``, ``classes_legislacao``, ``tipos_norma``,
``legislaturas``, ``tipos_sessao`` e ``tipos_uso_palavra``, em XML convertido;
``assuntos``, ``classes_processo``, ``tipos_documento``, ``entes`` e ``tipos_atualizacao``,
em JSON.

Não há vazio: toda lista tem itens, e lista fora das 26 é recusada antes de pedir.
"""

import json
from pathlib import Path

from raspe.scrapers.senado_referencias import ScraperSenadoReferencias
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_referencias" / "samples"
ENTES = 5

# (arquivo de saída, parâmetros de raspar, página do raspe)
LISTAS = tuple(
    (f"{arquivo}.json", {"tabela": tabela}, 1)
    for arquivo, tabela in (
        ("destinos", "processo/destinos"),
        ("tipos_colegiado", "comissao/lista/tiposColegiado"),
        ("partidos", "composicao/lista/partidos"),
        ("classes_legislacao", "legislacao/classes"),
        ("tipos_norma", "legislacao/tiposNorma"),
        ("legislaturas", "plenario/lista/legislaturas"),
        ("tipos_sessao", "plenario/tiposSessao"),
        ("assuntos", "processo/assuntos"),
        ("classes_processo", "processo/classes"),
        ("tipos_documento", "processo/documento/tipos"),
        ("tipos_atualizacao", "processo/tipos-atualizacao"),
        ("tipos_uso_palavra", "senador/lista/tiposUsoPalavra"),
    )
)


def _primeiros_entes(corpo: bytes) -> bytes:
    """Os primeiros entes e os primeiros com casa, na ordem da resposta."""
    entes = json.loads(corpo)
    com_casa = [ente for ente in entes if ente["casa"]][:ENTES]
    guardados = [ente for i, ente in enumerate(entes) if i < ENTES or ente in com_casa]
    return json.dumps(guardados, ensure_ascii=False).encode()


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0]) / "senado_referencias"
    raspador = ScraperSenadoReferencias(debug=False)
    capturar_cenarios(raspador, LISTAS, saida)
    capturar_cenarios(raspador, (("entes.json", {"tabela": "processo/entes"}, 1),), saida, enxugar=_primeiros_entes)


if __name__ == "__main__":
    main()
