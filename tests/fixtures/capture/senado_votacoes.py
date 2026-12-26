"""Script ad-hoc para capturar samples das votações do Senado (API de Dados Abertos).

Cobre ``raspe.senado_votacoes()``, ``senado_votacoes_comissao()`` e
``senado_orientacoes()``. Faz requisições reais, fora do CI, a partir da raiz do
repositório:

    uv run python -m tests.fixtures.capture.senado_votacoes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.senado_votacoes --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/senado_votacoes/samples/<fábrica>/``
e sobrescrevem os commitados. As requisições saem da sessão, da rota e da query
dos próprios raspadores. A API do Senado não pagina nem informa total; os totais
abaixo são as linhas de cada resposta, em 23/12/2026:

- ``senado_votacoes/single_page.json`` — 17 a 18/12/2024: 7 votações, 81 votos cada.
- ``senado_votacoes/no_results.json`` — janeiro de 2024 (recesso): 0.
- ``senado_votacoes/senador.json`` — ``id_senador=5672`` (Alan Rick), 17 a 18/12/2024: 7,
  só com o voto dele em ``votos``.
- ``senado_votacoes/processo.json`` — ``id_processo=8503515`` (PEC 45/2019): 5.
- ``senado_votacoes/sessao.json`` — ``codigo_sessao=412080`` (19/06/2024): 7 votações
  secretas, com os totais.
- ``senado_votacoes_comissao/comissao.json`` — CCJ de 18 a 25/11/2026 (a consulta vai
  até 26/11): 5.
- ``senado_votacoes_comissao/voto_unico.json`` — CCJ em 11/12/2024: 5, uma delas com um
  voto só (``Votos.Voto`` como objeto).
- ``senado_votacoes_comissao/senador.json`` — ``id_senador=5672`` em dezembro de 2024: 8.
- ``senado_votacoes_comissao/materia.json`` — PEC 45/2019: 5.
- ``senado_votacoes_comissao/no_results.json`` — PL 2253/2022, sem votação nominal em
  comissão: 0.
- ``senado_orientacoes/single_page.json`` — 10 a 12/12/2024 (a consulta vai até 13/12): 20.
- ``senado_orientacoes/no_results.json`` — 11/12/2024 (sem sessão), pela rota de um dia: 0.
- ``senado_orientacoes/dia.json`` — 10/12/2024, pela rota de um dia (capturado em 25/12/2026): 10, cortadas nas
  2 primeiras.
- ``senado_orientacoes/typical.json`` — 17 a 19/12/2024 (a consulta vai até 20/12): 14.
"""


from raspe.scrapers.senado_votacoes import (
    ScraperSenadoOrientacoes,
    ScraperSenadoVotacoes,
    ScraperSenadoVotacoesComissao,
)
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida

DEZ_2024 = {"data_inicio": "2024-12-17", "data_fim": "2024-12-18"}

# (arquivo de saída, parâmetros de raspar, página do raspe)
VOTACOES = (
    ("single_page.json", DEZ_2024, 1),
    ("no_results.json", {"data_inicio": "2024-01-01", "data_fim": "2024-01-31"}, 1),
    ("senador.json", {"id_senador": 5672, **DEZ_2024}, 1),
    ("processo.json", {"id_processo": 8503515}, 1),
    ("sessao.json", {"codigo_sessao": 412080}, 1),
)
COMISSAO = (
    ("comissao.json", {"sigla_comissao": "CCJ", "data_inicio": "2026-11-18", "data_fim": "2026-11-25"}, 1),
    ("voto_unico.json", {"sigla_comissao": "CCJ", "data_inicio": "2024-12-11", "data_fim": "2024-12-11"}, 1),
    ("senador.json", {"id_senador": 5672, "data_inicio": "2024-12-01", "data_fim": "2024-12-31"}, 1),
    ("materia.json", {"materia": "PEC 45/2019"}, 1),
    ("no_results.json", {"materia": "PL 2253/2022"}, 1),
)
ORIENTACOES = (
    ("single_page.json", {"data_inicio": "2024-12-10", "data_fim": "2024-12-12"}, 1),
    ("no_results.json", {"data_inicio": "2024-12-11", "data_fim": "2024-12-11"}, 1),
    ("typical.json", {"data_inicio": "2024-12-17", "data_fim": "2024-12-19"}, 1),
)
ORIENTACOES_DIA = (("dia.json", {"data_inicio": "2024-12-10", "data_fim": "2024-12-10"}, 1),)


@enxugar_json
def _duas_votacoes(resposta: dict) -> dict:
    """Corta a rota de um dia nas 2 primeiras votações: as demais repetem os campos."""
    cortar_lista(resposta, "votacoes", itens=2)
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    capturar_tabela(ScraperSenadoVotacoes, VOTACOES, saida)
    capturar_tabela(ScraperSenadoVotacoesComissao, COMISSAO, saida)
    capturar_tabela(ScraperSenadoOrientacoes, ORIENTACOES, saida)
    capturar_tabela(ScraperSenadoOrientacoes, ORIENTACOES_DIA, saida, _duas_votacoes)


if __name__ == "__main__":
    main()
