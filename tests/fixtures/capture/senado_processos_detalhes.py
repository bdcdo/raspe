"""Script ad-hoc para capturar samples dos detalhes, documentos, emendas, relatorias e prazos de processos do Senado.

Cobre ``raspe.senado_processos_detalhes()``, ``senado_documentos()``, ``senado_emendas()``,
``senado_relatorias()`` e ``senado_prazos()``. Faz requisições reais, fora do CI, a partir
da raiz do repositório:

    uv run python -m tests.fixtures.capture.senado_processos_detalhes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.senado_processos_detalhes --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/senado_processos_detalhes/samples/<fábrica>/``
e sobrescrevem os commitados. As requisições saem da sessão, da rota e da query dos
próprios raspadores. A API não pagina nem informa total; os totais abaixo são os
registros de cada resposta, em 23/12/2026 (8294609 é o PL 2253/2022, 5672 é Alan Rick):

- ``senado_processos_detalhes/<id>.json`` — um processo cada: 8294609, 8713398 (MPV 1253/2024, com
  calendário e deliberações da MPV), 579583 (com norma gerada), 8779887 (sem deliberação) e os que trazem
  os campos raros: 1392559 (apensado a outro), 1433284 (com apensados), 2518574 (observação), 3197143
  (deliberação sem destino), 2627587 (sem autoria da iniciativa), 2906866 (documento sem indexação),
  7919597 (publicação do documento), 4900674 (data do documento inicial) e 9160843 (autuação curta).
  ``nao_encontrado.json``: o 404 de 99999999.
- ``senado_documentos/`` — ``processo`` (38), ``autor`` (5672 em novembro de 2024: 24), ``colegiado``
  (pareceres da CCJ em junho de 2024: 13); ``no_results``, tipo ``XYZ``.
- ``senado_emendas/`` — ``processo`` (9), ``subemendas`` (8565454: 4, duas com subemenda), ``autor``
  (5672 em novembro de 2024: 12), ``single_page`` (19 e 20/12/2024: 44); ``no_results``, 01/01/2025.
- ``senado_relatorias/`` — ``processo`` (2), ``colegiado_extinto`` (8540831, da CPI da Braskem: 1),
  ``senador`` (5672 em PECs: 2), ``referencia`` (PECs em 12/11/2024: 24), ``hoje`` (PECs em curso na CCJ: 9);
  ``no_results``, tipo ``XYZ``.
- ``senado_prazos/`` — ``processo`` (7765027: 3), ``referencia`` (vigentes em 15/03/2010: 22),
  ``single_page`` (iniciados de 23 a 31/12/2024: 48); ``no_results``, 01/01/2025.
"""

from pathlib import Path

import requests

from raspe.scrapers.senado_processos_detalhes import (
    ScraperSenadoDocumentos,
    ScraperSenadoEmendas,
    ScraperSenadoPrazos,
    ScraperSenadoProcessosDetalhes,
    ScraperSenadoRelatorias,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_processos_detalhes" / "samples"
PL_2253 = 8294609
INEXISTENTE = 99999999

# Raspador -> (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = {
    ScraperSenadoProcessosDetalhes: (
        ("8294609.json", {"id_processo": PL_2253}, 1),
        ("8713398.json", {"id_processo": 8713398}, 1),
        ("579583.json", {"id_processo": 579583}, 1),
        ("8779887.json", {"id_processo": 8779887}, 1),
        ("1392559.json", {"id_processo": 1392559}, 1),
        ("1433284.json", {"id_processo": 1433284}, 1),
        ("2518574.json", {"id_processo": 2518574}, 1),
        ("3197143.json", {"id_processo": 3197143}, 1),
        ("2627587.json", {"id_processo": 2627587}, 1),
        ("2906866.json", {"id_processo": 2906866}, 1),
        ("7919597.json", {"id_processo": 7919597}, 1),
        ("4900674.json", {"id_processo": 4900674}, 1),
        ("9160843.json", {"id_processo": 9160843}, 1),
    ),
    ScraperSenadoDocumentos: (
        ("processo.json", {"id_processo": PL_2253}, 1),
        ("autor.json", {"id_autor": 5672, "data_inicio": "2024-11-01", "data_fim": "2024-11-30"}, 1),
        ("colegiado.json", {"sigla_colegiado": "CCJ", "sigla_tipo": "PARECER", "data_inicio": "2024-06-01",
                            "data_fim": "2024-06-30"}, 1),
        ("no_results.json", {"sigla_tipo": "XYZ", "data_inicio": "2024-11-01", "data_fim": "2024-11-30"}, 1),
    ),
    ScraperSenadoEmendas: (
        ("processo.json", {"id_processo": PL_2253}, 1),
        ("subemendas.json", {"id_processo": 8565454}, 1),
        ("autor.json", {"id_autor": 5672, "data_inicio": "2024-11-01", "data_fim": "2024-11-30"}, 1),
        ("single_page.json", {"data_inicio": "2024-12-19", "data_fim": "2024-12-20"}, 1),
        ("no_results.json", {"data_inicio": "2025-01-01", "data_fim": "2025-01-01"}, 1),
    ),
    ScraperSenadoRelatorias: (
        ("processo.json", {"id_processo": PL_2253}, 1),
        ("colegiado_extinto.json", {"id_processo": 8540831}, 1),
        ("senador.json", {"id_senador": 5672, "sigla_tipo": "PEC"}, 1),
        ("referencia.json", {"data_referencia": "2024-11-12", "sigla_tipo": "PEC"}, 1),
        ("hoje.json", {"codigo_colegiado": 34, "sigla_tipo": "PEC"}, 1),
        ("no_results.json", {"sigla_tipo": "XYZ"}, 1),
    ),
    ScraperSenadoPrazos: (
        ("processo.json", {"id_processo": 7765027}, 1),
        ("referencia.json", {"data_referencia": "2010-03-15"}, 1),
        ("single_page.json", {"data_inicio": "2024-12-23", "data_fim": "2024-12-31"}, 1),
        ("no_results.json", {"data_inicio": "2025-01-01", "data_fim": "2025-01-01"}, 1),
    ),
}


def capturar_inexistente(saida: Path) -> None:
    """Grava o 404 de ``/processo/{id}`` para id inexistente, que ``capturar_cenarios`` recusa."""
    raspador = ScraperSenadoProcessosDetalhes(debug=False)
    raspador._set_query_base(**raspador._validar_parametros(id_processo=INEXISTENTE))
    resposta = requests.get(raspador._url, headers={"Accept": "application/json"}, timeout=60)
    destino = saida / raspador.nome.lower() / "nao_encontrado.json"
    destino.write_bytes(resposta.content)
    print(f"nao_encontrado.json: HTTP {resposta.status_code}, {len(resposta.content)} bytes")


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    for classe, cenarios in CENARIOS.items():
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower())
    capturar_inexistente(saida)


if __name__ == "__main__":
    main()
