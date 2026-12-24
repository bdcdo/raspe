"""Script ad-hoc para capturar samples das reuniões de comissão do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_reunioes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_reunioes/samples/senado_reunioes/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Por período: ``janela_01`` e ``janela_02``, as duas janelas de um mês de 20/12/2023 a
  05/02/2024 (3 reuniões, duas não realizadas, e 1); ``single_page``, 28/11/2024 (4);
  ``no_results``, janeiro de 2024 (recesso).
- Por código, com os campos raros que nenhum dia pequeno traz junto: ``12437`` (grupo
  parlamentar do Congresso), ``13159`` (a primeira de 28/11/2024, a mesma da agenda),
  ``8508`` e ``8524`` (reunião suspensa de comissão mista e a continuação dela, com o
  motivo da mudança de data), ``10815`` (de subcomissão), ``14601`` (com parte
  secreta), ``4050`` (com observação de horário), ``4100`` (conjunta) e
  ``nao_existe``, código inexistente, que a API responde com 200 e corpo vazio.
"""

from pathlib import Path

from raspe.scrapers.senado_reunioes import ScraperSenadoReunioes
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "senado_reunioes" / "samples"
CODIGOS = (12437, 13159, 8508, 8524, 10815, 14601, 4050, 4100)

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("janela_01.json", {"data_inicio": "2023-12-20", "data_fim": "2024-01-19"}, 1),
    ("janela_02.json", {"data_inicio": "2024-01-20", "data_fim": "2024-02-05"}, 1),
    ("single_page.json", {"data_inicio": "2024-11-28", "data_fim": "2024-11-28"}, 1),
    ("no_results.json", {"data_inicio": "2024-01-01", "data_fim": "2024-01-31"}, 1),
    *((f"{codigo}.json", {"id_reuniao": codigo}, 1) for codigo in CODIGOS),
    ("nao_existe.json", {"id_reuniao": 99999999}, 1),
)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    raspador = ScraperSenadoReunioes(debug=False)
    capturar_cenarios(raspador, CENARIOS, saida / raspador.nome.lower())


if __name__ == "__main__":
    main()
