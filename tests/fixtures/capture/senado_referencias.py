"""Script ad-hoc para capturar samples das listas de referência do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_referencias [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_referencias/samples/senado_referencias/``
e sobrescrevem os commitados. O sample guarda o corpo inteiro, de 24/12/2026, salvo o de
``processo/entes`` (2,5 MB), cortado nos primeiros entes e nos primeiros com casa. Uma lista
por sample, as que cobrem as colunas: ``tipos_colegiado``, ``partidos``,
``classes_legislacao``, ``tipos_norma``, ``legislaturas``, ``tipos_sessao`` e
``tipos_uso_palavra``, em XML convertido; ``destinos`` (``processo/destinos``, 4 itens, o
single_page), ``assuntos``, ``classes_processo``, ``tipos_documento``, ``entes`` e
``tipos_atualizacao``, em JSON.

Não há vazio: toda lista tem itens, e lista fora das 26 é recusada antes de pedir.
"""


from raspe.scrapers.senado_referencias import ScraperSenadoReferencias
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, pasta_samples

SAMPLES_DIR = pasta_samples(__file__)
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


@enxugar_json
def _primeiros_entes(entes: list[dict]) -> list[dict]:
    """Os primeiros entes e os primeiros com casa, na ordem da resposta."""
    com_casa = [ente for ente in entes if ente["casa"]][:ENTES]
    return [ente for i, ente in enumerate(entes) if i < ENTES or ente in com_casa]


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_tabela(ScraperSenadoReferencias, LISTAS, saida)
    capturar_tabela(ScraperSenadoReferencias, (("entes.json", {"tabela": "processo/entes"}, 1),), saida,
                    _primeiros_entes)


if __name__ == "__main__":
    main()
