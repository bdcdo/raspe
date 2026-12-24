"""Script ad-hoc para capturar samples dos vetos presidenciais (API de Dados Abertos do Senado).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_vetos [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_vetos/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Vetos (``senado_vetos``), cortados nos primeiros vetos de cada resposta: ``typical``, os
  de 2024; ``single_page``, 1994 (um veto só, que a API manda como objeto); ``milhar``,
  2000 (número da mensagem com e sem ponto de milhar); ``no_results``, 1996 (``Vetos``
  nulo); ``encerrados``, ``aposrcn`` e ``antesrcn``, as três situações. O ano fora da
  série responde 404, que o teste de contrato simula.
- Dispositivos (``senado_vetos_dispositivos``): ``typical``, o veto parcial 17011 (três
  dispositivos); ``veto_total``, o 12987 (um dispositivo sem código, rejeitado);
  ``materia``, a matéria 166968 do veto 17011, pela outra rota. Não há veto sem
  dispositivo; o inexistente responde 404.
- Votações (``senado_vetos_votacoes``): ``typical``, o dispositivo 32549, votado no painel
  da Câmara; ``cedula``, o 32486, votado por cédula, só com os votos do Senado;
  ``sem_votos``, o 45256, ainda não votado.
"""

import json
from pathlib import Path

from raspe.scrapers.senado_vetos import ScraperSenadoVetos, ScraperSenadoVetosDispositivos, ScraperSenadoVetosVotacoes
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_vetos" / "samples"
VETOS_POR_SAMPLE = 6

# (arquivo de saída, parâmetros de raspar, página do raspe)
VETOS = (
    ("typical.json", {"ano": 2024}, 1),
    ("single_page.json", {"ano": 1994}, 1),
    ("milhar.json", {"ano": 2000}, 1),
    ("no_results.json", {"ano": 1996}, 1),
    *((f"{situacao}.json", {"situacao": situacao}, 1) for situacao in ("encerrados", "aposrcn", "antesrcn")),
)
DISPOSITIVOS = (
    ("typical.json", {"id_veto": 17011}, 1),
    ("veto_total.json", {"id_veto": 12987}, 1),
    ("materia.json", {"codigo_materia": 166968}, 1),
)
VOTACOES = (
    ("typical.json", {"id_dispositivo": 32549}, 1),
    ("cedula.json", {"id_dispositivo": 32486}, 1),
    ("sem_votos.json", {"id_dispositivo": 45256}, 1),
)


def _primeiros_vetos(corpo: bytes) -> bytes:
    """Os primeiros vetos da resposta (o veto único, que vem como objeto, e a resposta sem vetos ficam como estão)."""
    resposta = json.loads(corpo)
    (lista,) = resposta.values()
    vetos = lista.get("Vetos")
    if vetos and isinstance(vetos["Veto"], list):
        vetos["Veto"] = vetos["Veto"][:VETOS_POR_SAMPLE]
    return json.dumps(resposta, ensure_ascii=False, separators=(",", ":")).encode()


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    vetos = ScraperSenadoVetos(debug=False)
    capturar_cenarios(vetos, VETOS, saida / vetos.nome.lower(), enxugar=_primeiros_vetos)
    for classe, cenarios in ((ScraperSenadoVetosDispositivos, DISPOSITIVOS), (ScraperSenadoVetosVotacoes, VOTACOES)):
        raspador = classe(debug=False)
        capturar_cenarios(raspador, cenarios, saida / raspador.nome.lower())


if __name__ == "__main__":
    main()
