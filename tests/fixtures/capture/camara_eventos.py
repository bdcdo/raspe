"""Script ad-hoc para capturar samples dos eventos da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_eventos()``, ``camara_eventos_detalhes()``,
``camara_eventos_deputados()``, ``camara_eventos_orgaos()`` e
``camara_eventos_pauta()``. Faz requisições reais, fora do CI, a partir da raiz do
repositório:

    uv run python -m tests.fixtures.capture.camara_eventos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_eventos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_eventos/samples/<fábrica>/`` e
sobrescrevem os commitados.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` (vínculos entre
evento e órgão) são de 23/12/2026:

- ``camara_eventos/page_01.json`` e ``page_02.json`` — eventos de comissões permanentes
  (tipo de órgão 2) de 01/06/2024 a 15/06/2024: 160 vínculos, 158 pares sem repetição, 146 eventos.
- ``camara_eventos/orgao.json`` — eventos da Comissão de Defesa dos Direitos da Mulher (537870) em junho
  de 2024: 14 linhas, 9 eventos. 5 eventos saem duas vezes: os 4 conjuntos, com os dois órgãos em cada vez,
  e a 73020, que lista a comissão duas vezes.
- ``camara_eventos/deputado.json`` — eventos do deputado 74041 em junho de 2024: 34 vínculos, 29 eventos.
- ``camara_eventos/no_results.json`` — eventos em andamento (situação 3) em junho de 2024: 0.
- ``camara_eventos_detalhes/evento_01.json`` e ``evento_02.json`` — 73020 (audiência da Comissão da
  Mulher, que começa às 14:00 aqui e às 14:28 na lista) e 73166 (fora da Câmara, com requerimento). Não há
  vazio: evento inexistente responde 404.
- ``camara_eventos_deputados/evento.json`` — 72163: 104 deputados.
- ``camara_eventos_deputados/no_results.json`` — 72293 (cancelado): 0.
- ``camara_eventos_orgaos/evento_01.json`` e ``evento_02.json`` — 72163 (1 órgão) e 73293 (4 órgãos). Não
  há vazio visto: todo evento das amostras tem órgão.
- ``camara_eventos_pauta/evento.json`` — 72163: 17 itens.
- ``camara_eventos_pauta/no_results.json`` — 73020 (audiência pública, sem pauta): 0.
"""

from pathlib import Path

from raspe.scrapers.camara_eventos import (
    ScraperCamaraEventos,
    ScraperCamaraEventosDeputados,
    ScraperCamaraEventosDetalhes,
    ScraperCamaraEventosOrgaos,
    ScraperCamaraEventosPauta,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_eventos" / "samples"

COMISSOES_JUNHO = {"cod_tipo_orgao": 2, "data_inicio": "2024-06-01", "data_fim": "2024-06-15"}
JUNHO = {"data_inicio": "2024-06-01", "data_fim": "2024-06-30"}
EVENTOS = (
    ("page_01.json", COMISSOES_JUNHO, 1),
    ("page_02.json", COMISSOES_JUNHO, 2),
    ("orgao.json", {"id_orgao": 537870, **JUNHO}, 1),
    ("deputado.json", {"id_deputado": 74041, **JUNHO}, 1),
    ("no_results.json", {"cod_situacao": 3, **JUNHO}, 1),
)
DETALHES = (("evento_01.json", {"id_evento": 73020}, 1), ("evento_02.json", {"id_evento": 73166}, 1))
DEPUTADOS = (("evento.json", {"id_evento": 72163}, 1), ("no_results.json", {"id_evento": 72293}, 1))
ORGAOS = (("evento_01.json", {"id_evento": 72163}, 1), ("evento_02.json", {"id_evento": 73293}, 1))
PAUTA = (("evento.json", {"id_evento": 72163}, 1), ("no_results.json", {"id_evento": 73020}, 1))


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraEventos(debug=False), EVENTOS, saida / "camara_eventos")
    capturar_cenarios(ScraperCamaraEventosDetalhes(debug=False), DETALHES, saida / "camara_eventos_detalhes")
    capturar_cenarios(ScraperCamaraEventosDeputados(debug=False), DEPUTADOS, saida / "camara_eventos_deputados")
    capturar_cenarios(ScraperCamaraEventosOrgaos(debug=False), ORGAOS, saida / "camara_eventos_orgaos")
    capturar_cenarios(ScraperCamaraEventosPauta(debug=False), PAUTA, saida / "camara_eventos_pauta")


if __name__ == "__main__":
    main()
