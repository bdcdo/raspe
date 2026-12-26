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

De 26/12/2026:

- ``uf.json`` — o endereço curto ``uf``: as 27 UFs de ``deputados/siglaUF``.
- ``area_deputados.json`` — a área ``deputados``: as listas ``siglaUF``, ``siglaSituacao`` e
  ``codTipoProfissao`` (sem ``tipoDespesa``), cada uma cortada nos 2 primeiros itens.
- ``area_proposicoes.json`` — a área ``proposicoes``: as cinco listas, com os nomes da API
  (``tiposTramitacao`` no lugar de ``codTipoTramitacao``), cortadas nos 2 primeiros itens.

Não há vazio: toda tabela tem linhas, e tabela fora da lista é recusada antes de pedir.
"""


from raspe.scrapers.camara_referencias import ScraperCamaraReferencias
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida

REFERENCIAS = (
    ("tipos_evento.json", {"tabela": "eventos/codTipoEvento"}, 1),
    ("situacoes_deputado.json", {"tabela": "deputados/codSituacao"}, 1),
    ("uf.json", {"tabela": "uf"}, 1),
)
AREA = (
    ("area_deputados.json", {"tabela": "deputados"}, 1),
    ("area_proposicoes.json", {"tabela": "proposicoes"}, 1),
)


@enxugar_json
def _dois_por_lista(resposta: dict) -> dict:
    """Corta cada lista da área nos 2 primeiros itens."""
    for lista in resposta["dados"]:
        cortar_lista(resposta, "dados", lista, itens=2)
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    capturar_tabela(ScraperCamaraReferencias, REFERENCIAS, saida)
    capturar_tabela(ScraperCamaraReferencias, AREA, saida, _dois_por_lista)


if __name__ == "__main__":
    main()
