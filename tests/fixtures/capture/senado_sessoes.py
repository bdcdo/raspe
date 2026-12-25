"""Script ad-hoc para capturar samples das sessões plenárias do Senado.

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_sessoes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_sessoes/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24):

- Agenda (``senado_sessoes``), cada sample do dia pedido ao fim do mês, salvo os de um dia só,
  que vêm da rota de um dia (capturados em 2026-12-25): ``janela_01``,
  de 19/12/2024 ao fim do mês (a 448189 em 19 e 20/12); ``single_page``, 31/10/2024 (uma sessão especial, com o
  requerimento que a pediu); ``oradores``, de 28/03/2018 ao fim do mês (uma sessão, com
  oradores e matérias); ``comunicado``, 30/09/2016; ``requerimentos``,
  de 24/10/2016 ao fim do mês (sessão pedida por mais de um requerimento);
  ``no_results``, janeiro de 2025 (recesso), também a segunda consulta do typical.
- Pauta (``senado_sessoes_pauta``): ``273718`` e ``162023`` (este com resultado),
  ``151303``, ``3869`` e ``166454``, com os campos raros; ``no_results``, a sessão
  solene 449578, sem pauta, que a API responde com 200 e corpo vazio.
- Detalhe (``senado_sessoes_detalhes``), os menores que cobrem os campos raros:
  ``83239``, ``69472`` (não realizada), ``3469`` (com comunicado), ``585268`` (com
  informação), ``465190`` (com o tipo geral de sessão), ``550528`` (com
  acesso remoto), ``70961`` (realizada, com leituras e numerações), ``273718`` (com
  pauta), ``550743`` (com vídeo), ``39183`` (com a pauta da sessão realizada) e
  ``70643`` (sessão de três dias, com os segmentos). O detalhe não tem resposta vazia:
  o código inexistente responde 404, que o teste de contrato simula.
- Resultados (``senado_sessoes_resultados``), cada sample do dia pedido ao fim do mês:
  ``janela_01``, de 19/12/2024 (a 448189 em 19 e 20/12); ``single_page``, de 10/01/2023
  (com o placar); ``datas_iso``, de 28/04/2011 (data em AAAA-MM-DD, com cabeçalho e
  origem); ``no_results``, janeiro de 2025 (recesso); ``lacuna``, outubro de 2022, um dos meses
  que a API não traz; ``dia``, 19/12/2024 pela rota de um dia, e ``corte``, de 18/12/2024 ao fim do
  mês, com os itens de cada sessão cortados nos 2 primeiros (os dois capturados em 2026-12-25).
"""


from raspe.scrapers.senado_sessoes import (
    ScraperSenadoSessoes,
    ScraperSenadoSessoesDetalhes,
    ScraperSenadoSessoesPauta,
    ScraperSenadoSessoesResultados,
)
from tests.fixtures.capture._util import capturar_tabela, cortar_lista, enxugar_json, pasta_saida

PAUTAS = (273718, 162023, 151303, 3869, 166454)
DETALHES = (83239, 69472, 3469, 585268, 465190, 550528, 70961, 273718, 550743, 39183, 70643)

# (arquivo de saída, parâmetros de raspar, página do raspe)
AGENDA = (
    ("janela_01.json", {"data_inicio": "2024-12-19", "data_fim": "2024-12-31"}, 1),
    ("single_page.json", {"data_inicio": "2024-10-31", "data_fim": "2024-10-31"}, 1),
    ("oradores.json", {"data_inicio": "2018-03-28", "data_fim": "2018-03-31"}, 1),
    ("comunicado.json", {"data_inicio": "2016-09-30", "data_fim": "2016-09-30"}, 1),
    ("requerimentos.json", {"data_inicio": "2016-10-24", "data_fim": "2016-10-31"}, 1),
    ("no_results.json", {"data_inicio": "2025-01-01", "data_fim": "2025-01-31"}, 1),
)
PAUTA = (
    *((f"{codigo}.json", {"id_sessao": codigo}, 1) for codigo in PAUTAS),
    ("no_results.json", {"id_sessao": 449578}, 1),
)
RESULTADOS = (
    ("janela_01.json", {"data_inicio": "2024-12-19", "data_fim": "2024-12-31"}, 1),
    ("single_page.json", {"data_inicio": "2023-01-10", "data_fim": "2023-01-31"}, 1),
    ("datas_iso.json", {"data_inicio": "2011-04-28", "data_fim": "2011-04-30"}, 1),
    ("no_results.json", {"data_inicio": "2025-01-01", "data_fim": "2025-01-31"}, 1),
    ("lacuna.json", {"data_inicio": "2022-10-01", "data_fim": "2022-10-31"}, 1),
    ("dia.json", {"data_inicio": "2024-12-19", "data_fim": "2024-12-19"}, 1),
)
RESULTADOS_CORTE = (("corte.json", {"data_inicio": "2024-12-18", "data_fim": "2024-12-19"}, 1),)
DETALHE = tuple((f"{codigo}.json", {"id_sessao": codigo}, 1) for codigo in DETALHES)


@enxugar_json
def _dois_itens(resposta: dict) -> dict:
    """Corta os itens de cada sessão nos 2 primeiros: o corte por data só lê a sessão."""
    for sessao in resposta["ResultadoPlenario"]["Sessoes"]["Sessao"]:
        cortar_lista(sessao, "Itens", "Item", itens=2)
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in (
        (ScraperSenadoSessoes, AGENDA), (ScraperSenadoSessoesPauta, PAUTA), (ScraperSenadoSessoesDetalhes, DETALHE),
        (ScraperSenadoSessoesResultados, RESULTADOS),
    ):
        capturar_tabela(classe, cenarios, saida)
    capturar_tabela(ScraperSenadoSessoesResultados, RESULTADOS_CORTE, saida, _dois_itens)


if __name__ == "__main__":
    main()
