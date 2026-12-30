"""Script ad-hoc para capturar samples da busca de proposições do site da Câmara.

Como executar (faz requisições reais ao site, fora do CI), a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_proposicoes_busca
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_proposicoes_busca --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_proposicoes_busca/samples/raspar/`` e
sobrescrevem os commitados.

Cenários capturados (contagens de 28/12/2026):

- ``page_01.json`` e ``page_02.json`` — ``aborto`` nos PLs de 2019 (37), em páginas de
  ``ITENS_POR_PAGINA`` para o sample ficar pequeno.
- ``single_page.json`` — ``telemedicina`` nos PLs apresentados em 18/03/2020.
- ``no_results.json`` — termo absurdo, total zero.

De cada proposição ficam só os campos que o raspador lê (a resposta traz uns 90, e uma proposição
chega a pesar 600 KB), e das contagens por filtro, nenhuma.
"""

from raspe.scrapers.camara_proposicoes_busca import ScraperCamaraProposicoesBusca
from tests.fixtures.capture._util import capturar_cenarios, enxugar_json, pasta_saida

ITENS_POR_PAGINA = 20
CENARIOS = (
    ("page_01.json", {"pesquisa": "aborto", "sigla_tipo": "PL", "ano": 2019}, 1),
    ("page_02.json", {"pesquisa": "aborto", "sigla_tipo": "PL", "ano": 2019}, 2),
    (
        "single_page.json",
        {"pesquisa": "telemedicina", "sigla_tipo": "PL", "data_inicio": "2020-03-18", "data_fim": "2020-03-18"},
        1,
    ),
    ("no_results.json", {"pesquisa": "termoinexistentexyz123"}, 1),
)
CAMPOS = (
    "id", "siglaProposicao", "codTipoProposicao", "numero", "ano", "ementa", "dataApresentacao", "titulo",
    "explicacaoEmenta", "indexacao", "temaPortal", "situacaoAtual", "tipoSituacaoProposicao", "emTramitacao",
    "dataDaUltimaTramitacao", "txtApreciacao", "txtRegime", "autores", "relatores", "codArquivoTeor",
)


@enxugar_json
def _so_o_que_se_le(resposta: dict) -> dict:
    """Tira as contagens por filtro e os campos que o raspador não lê."""
    resposta.pop("aggregations", None)
    for item in resposta["hits"]["hits"]:
        item["_source"] = {campo: item["_source"][campo] for campo in CAMPOS if campo in item["_source"]}
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    scraper = ScraperCamaraProposicoesBusca(debug=False)
    scraper.ITENS_POR_PAGINA = ITENS_POR_PAGINA
    capturar_cenarios(scraper, CENARIOS, saida, _so_o_que_se_le)


if __name__ == "__main__":
    main()
