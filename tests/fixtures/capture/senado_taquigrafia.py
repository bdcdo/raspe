"""Script ad-hoc para capturar samples das notas taquigráficas e dos vídeos (API de Dados Abertos do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_taquigrafia [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_taquigrafia/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Notas (``senado_notas_taquigraficas``): ``sessao``, a sessão 597365 (continuação da
  594175, com a data da anterior); ``reuniao``, a reunião 15066; ``quarto_unico``, a
  reunião 15014, cujo único quarto vem como objeto. Ficam os primeiros quartos, com o
  texto cortado e as primeiras falas.
- Vídeos (``senado_videos``): ``sessao``, os primeiros trechos da sessão 594169;
  ``reuniao``, os dois trechos da reunião 15014.
- Indicador de notas (``senado_reunioes_notas``): ``com_notas``, a reunião 15061;
  ``sem_notas``, a reunião 15032; ``no_results``, a reunião inexistente 99999999 (200 sem corpo).

O 404 do encontro sem notas ou sem vídeo, que o teste de contrato simula, está descrito no
módulo do raspador.
"""

from raspe.scrapers.senado_taquigrafia import (
    ScraperSenadoNotasTaquigraficas,
    ScraperSenadoReunioesNotas,
    ScraperSenadoVideos,
)
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida

QUARTOS = 3
FALAS_POR_QUARTO = 3
LETRAS_DO_TEXTO = 300
TRECHOS = 3

# (arquivo de saída, parâmetros de raspar, página do raspe)
NOTAS = (
    ("sessao.json", {"id_sessao": 597365}, 1),
    ("reuniao.json", {"id_reuniao": 15066}, 1),
    ("quarto_unico.json", {"id_reuniao": 15014}, 1),
)
VIDEOS = (
    ("sessao.json", {"id_sessao": 594169}, 1),
    ("reuniao.json", {"id_reuniao": 15014}, 1),
)
INDICADOR = (
    ("com_notas.json", {"id_reuniao": 15061}, 1),
    ("sem_notas.json", {"id_reuniao": 15032}, 1),
    ("no_results.json", {"id_reuniao": 99999999}, 1),
)


def _quarto_enxuto(quarto: dict) -> dict:
    if quarto.get("texto"):
        quarto["texto"] = quarto["texto"][:LETRAS_DO_TEXTO]
    cortar_lista(quarto, "itens", itens=FALAS_POR_QUARTO)
    return quarto


@enxugar_json
def _notas_enxutas(resposta: dict) -> dict:
    notas = resposta["notasTaquigraficas"]
    quartos = notas["quartos"]
    # O quarto único vem como objeto, que fica como veio.
    notas["quartos"] = (
        [_quarto_enxuto(q) for q in quartos[:QUARTOS]] if isinstance(quartos, list) else _quarto_enxuto(quartos)
    )
    return resposta


@enxugar_json
def _videos_enxutos(trechos: list) -> list:
    return trechos[:TRECHOS]


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios, enxugar in (
        (ScraperSenadoNotasTaquigraficas, NOTAS, _notas_enxutas),
        (ScraperSenadoVideos, VIDEOS, _videos_enxutos),
        (ScraperSenadoReunioesNotas, INDICADOR, None),
    ):
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
