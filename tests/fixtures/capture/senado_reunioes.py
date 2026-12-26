"""Script ad-hoc para capturar samples das reuniões de comissão do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_reunioes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_reunioes/samples/senado_reunioes/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Por período: ``janela_01`` e ``janela_02``, as duas janelas de um mês de 20/12/2023 a
  05/02/2024 (3 reuniões, duas não realizadas, e 1); ``single_page``, 28/11/2024 (4), da
  agenda do dia; ``no_results``, janeiro de 2024 (recesso), da agenda do mês. Os dois
  foram recapturados em 2026-12-26, quando a consulta de um dia passou a ir à agenda do
  dia e a de um mês inteiro, à do mês: os registros são os mesmos da agenda do período.
  Do mesmo dia, ``mes_inteiro``, abril de 2020 (4), da agenda do mês, e
  ``dia_sem_reuniao``, 07/01/2024 (um domingo), da agenda do dia.
- Por código, com os campos raros que nenhum dia pequeno traz junto: ``12437`` (grupo
  parlamentar do Congresso), ``13159`` (a primeira de 28/11/2024, a mesma da agenda),
  ``8508`` e ``8524`` (reunião suspensa de comissão mista e a continuação dela, com o
  motivo da mudança de data), ``10815`` (de subcomissão), ``14601`` (com parte
  secreta), ``4050`` (com observação de horário), ``4100`` (conjunta) e
  ``nao_existe``, código inexistente, que a API responde com 200 e corpo vazio.

``senado_reunioes_documentos/`` (26/12/2026) tem a pauta da ``CCJ`` e o resultado da ``CAE``. A
resposta é um redirecionamento sem corpo: o sample é a página que o raspador grava, com o endereço
de ``Location``.

O documento da reunião traz quem o enviou ("enviado por <login> em <data>"), e o login de
parte dos servidores é o CPF: ele entra trocado por ``CPF_FICTICIO`` (``sem_cpf``).
"""

import time
from pathlib import Path

from raspe.scrapers.senado_reunioes import ScraperSenadoReunioes, ScraperSenadoReunioesDocumentos
from tests.fixtures.capture._util import capturar_tabela, pasta_saida, requisitar_sem_url, sem_cpf

CODIGOS = (12437, 13159, 8508, 8524, 10815, 14601, 4050, 4100)

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("janela_01.json", {"data_inicio": "2023-12-20", "data_fim": "2024-01-19"}, 1),
    ("janela_02.json", {"data_inicio": "2024-01-20", "data_fim": "2024-02-05"}, 1),
    ("single_page.json", {"data_inicio": "2024-11-28", "data_fim": "2024-11-28"}, 1),
    ("no_results.json", {"data_inicio": "2024-01-01", "data_fim": "2024-01-31"}, 1),
    ("mes_inteiro.json", {"data_inicio": "2020-04-01", "data_fim": "2020-04-30"}, 1),
    ("dia_sem_reuniao.json", {"data_inicio": "2024-01-07", "data_fim": "2024-01-07"}, 1),
    *((f"{codigo}.json", {"id_reuniao": codigo}, 1) for codigo in CODIGOS),
    ("nao_existe.json", {"id_reuniao": 99999999}, 1),
)


def capturar_documentos(pasta: Path) -> None:
    """Grava a página de cada documento, que ``capturar_tabela`` não serve: a resposta não tem corpo."""
    pasta.mkdir(parents=True, exist_ok=True)
    raspador = ScraperSenadoReunioesDocumentos(debug=False)
    for sigla, tipo in (("CCJ", "pauta"), ("CAE", "resultado")):
        query = raspador._set_query_base(**raspador._validar_parametros(sigla_comissao=sigla, tipo_documento=tipo))
        resposta = requisitar_sem_url(lambda q=query: raspador._set_r(q), f"{sigla}.json")
        print(f"{sigla}.json: HTTP {resposta.status_code}, _find_n_pags={raspador._find_n_pags(resposta)}")
        raspador._gravar_pagina(resposta, str(pasta / f"{sigla}.json"))
        time.sleep(raspador.sleep_time)


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    capturar_tabela(ScraperSenadoReunioes, CENARIOS, saida, sem_cpf)
    capturar_documentos(saida / "senado_reunioes_documentos")


if __name__ == "__main__":
    main()
