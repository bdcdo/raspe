"""Script ad-hoc para capturar samples das normas federais e do catálogo de termos (API de Dados Abertos do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_normas [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_normas/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Pesquisa (``senado_normas``), cortada nas primeiras normas de cada resposta:
  ``typical``, as leis de 2024; ``single_page``, a Lei 14.133; ``data``, as normas
  assinadas em 30/12/2024; ``sem_numero``, os atos internacionais de 2024 (sem número,
  com sequencial); ``no_results``, 1800.
- Detalhe (``senado_normas_detalhes``), com as listas cortadas nos primeiros itens:
  ``typical``, o Decreto 11.000/2022 pelo código (sem vides, dispositivos nem
  catalogação); ``identificacao``, a Lei 14.133 por tipo/número/ano; ``urn``, a Lei
  15.082 pela URN (duas classes); ``sem_numero``, o ato internacional
  ``AILEI/20240715/0``; ``observacao``, o Código Penal, com observação; ``no_results``,
  ``urn_inexistente`` e ``identificacao_inexistente``, uma norma inexistente por rota.
- Termos (``senado_termos``), cortados nos primeiros termos de cada tipo: ``typical``,
  o termo ``saude``; ``tipo``, os partidos políticos (tipo 31); ``single_page``, o termo
  ``aborto`` (um termo só); ``no_results``, um termo inexistente.
"""

from collections.abc import Callable
from typing import Any

from raspe.scrapers.senado_normas import ScraperSenadoNormas, ScraperSenadoNormasDetalhes, ScraperSenadoTermos
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida, pasta_samples

SAMPLES_DIR = pasta_samples(__file__)
ITENS_POR_LISTA = 3

# (arquivo de saída, parâmetros de raspar, página do raspe)
NORMAS = (
    ("typical.json", {"tipo": "LEI", "ano": 2024}, 1),
    ("single_page.json", {"tipo": "LEI", "numero": 14133}, 1),
    ("data.json", {"data": "2024-12-30"}, 1),
    ("sem_numero.json", {"tipo": "AILEI", "ano": 2024}, 1),
    ("no_results.json", {"ano": 1800}, 1),
)
DETALHES = (
    ("typical.json", {"codigo": 35577651}, 1),
    ("identificacao.json", {"identificacao": "LEI/14133/2021"}, 1),
    ("urn.json", {"urn": "urn:lex:br:federal:lei:2024-12-30;15082"}, 1),
    ("sem_numero.json", {"identificacao": "AILEI/20240715/0"}, 1),
    ("observacao.json", {"codigo": 527942}, 1),
    ("urn_inexistente.json", {"urn": "urn:lex:br:federal:lei:1900-01-01;1"}, 1),
    ("identificacao_inexistente.json", {"identificacao": "LEI/99999/2021"}, 1),
    ("no_results.json", {"codigo": 99999999}, 1),
)
TERMOS = (
    ("typical.json", {"pesquisa": "saude"}, 1),
    ("tipo.json", {"tipo": 31}, 1),
    ("single_page.json", {"pesquisa": "aborto"}, 1),
    ("no_results.json", {"pesquisa": "zzzzqqq"}, 1),
)


def _como_lista(no: Any) -> list:
    """O nó como lista: o XML convertido manda o item único como objeto, e a lista vazia some."""
    return no if isinstance(no, list) else [no] if no else []


def _cortar(objeto: Any, *chaves: str) -> None:
    cortar_lista(objeto, *chaves, itens=ITENS_POR_LISTA)


def _na_raiz(cortar: Callable[[dict], None]) -> Callable[[bytes], bytes]:
    """O ``enxugar`` que aplica ``cortar`` ao objeto da chave única da resposta."""

    @enxugar_json
    def enxugar(resposta: dict) -> dict:
        (raiz,) = resposta.values()
        cortar(raiz)
        return resposta

    return enxugar


@_na_raiz
def _primeiras_normas(raiz: dict) -> None:
    _cortar(raiz, "documentos", "documento")


@_na_raiz
def _detalhe_enxuto(raiz: dict) -> None:
    for documento in _como_lista((raiz.get("documentos") or {}).get("documento")):
        for lista, item in (
            ("publicacoes", "publicacao"), ("vides", "vide"), ("edivs", "ediv"), ("disps", "disp"),
            ("indexacao", "frase"),
        ):
            _cortar(documento, lista, item)
        for lista, item, *dentro in (
            ("vides", "vide", "itens", "item"),
            ("edivs", "ediv", "itens", "item"),
            ("disps", "disp", "refs", "ref"),
        ):
            for registro in _como_lista((documento.get(lista) or {}).get(item)):
                _cortar(registro, *dentro)


@_na_raiz
def _primeiros_termos(raiz: dict) -> None:
    for tipo in _como_lista((raiz.get("TiposTermo") or {}).get("TipoTermo")):
        _cortar(tipo, "Termos", "Termo")


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios, enxugar in (
        (ScraperSenadoNormas, NORMAS, _primeiras_normas),
        (ScraperSenadoNormasDetalhes, DETALHES, _detalhe_enxuto),
        (ScraperSenadoTermos, TERMOS, _primeiros_termos),
    ):
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
