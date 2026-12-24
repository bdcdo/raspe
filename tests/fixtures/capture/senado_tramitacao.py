"""Script ad-hoc para capturar samples das contagens do que tramita hoje no Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_tramitacao [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_tramitacao/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Autores (``senado_autores``): ``typical``, a lista de hoje cortada nos primeiros autores
  e nos dois de Alan Rick (como deputado, sem tratamento, e como senador). A tabela não
  tem parâmetro nem resposta vazia.
- Em tramitação (``senado_processos_em_tramitacao``): ``typical``, sem filtro (com os
  processos fora de colegiado e os dois ``PLEN``); ``single_page``, a CCJ; ``filtros``,
  as PECs de 2023; ``no_results``, a sigla ``XYZ``.
- Autoria (``senado_distribuicao_autoria``): ``typical``, a CCJ; ``senador``, Randolfe
  Rodrigues (5012), em várias comissões; ``no_results``, a comissão ``XYZ``.
- Relatoria (``senado_distribuicao_relatoria``): ``typical``, a CDH (o mesmo senador em
  mais de uma unidade, e unidade vazia); ``single_page``, a CCDD (um senador só, que a
  API manda como objeto); ``no_results``, a CMO (sem relatoria, ``Totais`` vazio).
"""


from raspe.scrapers.senado_tramitacao import (
    ScraperSenadoAutores,
    ScraperSenadoDistribuicaoAutoria,
    ScraperSenadoDistribuicaoRelatoria,
    ScraperSenadoProcessosEmTramitacao,
)
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, pasta_samples

SAMPLES_DIR = pasta_samples(__file__)
AUTORES = 8
REPETIDO = "5672"

# (arquivo de saída, parâmetros de raspar, página do raspe)
TRAMITACAO = (
    ("typical.json", {}, 1),
    ("single_page.json", {"sigla_comissao": "CCJ"}, 1),
    ("filtros.json", {"sigla_tipo": "PEC", "ano": 2023}, 1),
    ("no_results.json", {"sigla_tipo": "XYZ"}, 1),
)
AUTORIA = (
    ("typical.json", {"sigla_comissao": "CCJ"}, 1),
    ("senador.json", {"id_senador": 5012}, 1),
    ("no_results.json", {"sigla_comissao": "XYZ"}, 1),
)
RELATORIA = (
    ("typical.json", {"sigla_comissao": "CDH"}, 1),
    ("single_page.json", {"sigla_comissao": "CCDD"}, 1),
    ("no_results.json", {"sigla_comissao": "CMO"}, 1),
)


@enxugar_json
def _primeiros_autores(resposta: dict) -> dict:
    """Os primeiros autores e os do parlamentar repetido, na ordem da resposta."""
    autores = resposta["ListaAutores"]["Autores"]
    autores["Autor"] = [
        autor for i, autor in enumerate(autores["Autor"]) if i < AUTORES or autor["CodigoParlamentar"] == REPETIDO
    ]
    return resposta


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_tabela(ScraperSenadoAutores, (("typical.json", {}, 1),), saida, _primeiros_autores)
    for classe, cenarios in (
        (ScraperSenadoProcessosEmTramitacao, TRAMITACAO),
        (ScraperSenadoDistribuicaoAutoria, AUTORIA),
        (ScraperSenadoDistribuicaoRelatoria, RELATORIA),
    ):
        capturar_tabela(classe, cenarios, saida)


if __name__ == "__main__":
    main()
