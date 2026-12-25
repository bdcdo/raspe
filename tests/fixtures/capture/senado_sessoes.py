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

Capturados em 2026-12-25:

- Agenda do Congresso (``senado_sessoes_congresso``), com as matérias de cada sessão cortadas nas
  2 primeiras: ``typical``, dezembro de 2024 (4 sessões);
  pela rota de um dia, ``single_page``, 18/12/2024, ``oradores``, 25/08/2015, ``requerimentos``,
  21/05/2026 (a sessão pedida por requerimento), ``feriado``, 01/01/2023, e ``sem_evento``,
  06/08/2013 (sem o evento e o local); ``no_results``, janeiro de 2025 (recesso).
- Resultado do Congresso (``senado_sessoes_resultados_congresso``), com os itens de cada sessão
  cortados nos 2 primeiros, e os de cada parte da sessão, no primeiro: ``single_page``, 19/12/2024
  (um item); ``pautas``, 28/04/2015 (os itens por parte da sessão, sem código de sessão);
  ``cedulas``, 21/05/2026; ``continuacao``, 28/05/2024 (duas sessões, uma em duas partes);
  ``lista_presenca``, 26/04/2023; ``intervalo``, 28/11/2022 (sem itens, com o recesso da sessão
  legislativa); ``sem_codigo``, 17/03/2016 (sem código, sem itens); ``no_results``, 02/05/2018,
  dia de sessão que a API não traz.
- Legislaturas (``senado_legislaturas``): ``atual``, 19/12/2024 (a 57ª); ``antiga``, 01/01/1950 (a
  38ª); ``no_results``, 01/01/1800, antes da primeira.
- Resumo (``senado_sessoes_resumo``), com o login que é CPF trocado pelo fictício: ``449578``
  (sessão solene do Congresso), ``550743`` (com as partes, a Mesa e logins que são CPF),
  ``83239`` (realizada, sem Mesa) e ``69472`` (não realizada). O resumo não tem resposta vazia:
  o código inexistente responde 404, que o teste de contrato simula.
- Sessão realizada (``senado_sessoes_realizadas``), com os usos da palavra e os itens cortados nos 2
  primeiros, também dentro de cada item: ``449578`` (sem itens), ``83239`` (sem usos da palavra),
  ``448189`` (itens com resultados, usos da palavra e discussões), ``70961`` (com a verificação dos
  eventos) e ``no_results``, a 69472, não realizada, que a API responde com 200 e corpo vazio; o
  código inexistente responde 404, que o teste de contrato simula.
- Próximas sessões (``senado_sessoes_proximas``), o calendário iCal dos 30 dias seguintes ao dia da
  captura: ``typical``, de 25/12/2026, com a sessão solene de posse de 05/01/2027. A agenda muda a cada
  dia, e a recaptura troca o sample. Sem ``no_results``: a agenda do plenário não estava vazia; a vazia das
  comissões (``/comissao/agenda/atual/iCal``, no recesso) veio com 200 e corpo vazio, que o contrato simula.
"""


from raspe.scrapers.senado_sessoes import (
    ScraperSenadoLegislaturas,
    ScraperSenadoSessoes,
    ScraperSenadoSessoesCongresso,
    ScraperSenadoSessoesDetalhes,
    ScraperSenadoSessoesPauta,
    ScraperSenadoSessoesProximas,
    ScraperSenadoSessoesRealizadas,
    ScraperSenadoSessoesResultados,
    ScraperSenadoSessoesResultadosCongresso,
    ScraperSenadoSessoesResumo,
)
from tests.fixtures.capture._util import capturar_tabela, como_lista, cortar_lista, enxugar_json, pasta_saida, sem_cpf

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
AGENDA_CONGRESSO = (
    ("typical.json", {"data_inicio": "2024-12-01", "data_fim": "2024-12-31"}, 1),
    *(
        (f"{cenario}.json", {"data_inicio": dia, "data_fim": dia}, 1)
        for cenario, dia in (
            ("single_page", "2024-12-18"), ("oradores", "2015-08-25"), ("requerimentos", "2026-05-21"),
            ("feriado", "2023-01-01"), ("sem_evento", "2013-08-06"),
        )
    ),
    ("no_results.json", {"data_inicio": "2025-01-01", "data_fim": "2025-01-31"}, 1),
)
RESULTADOS_CONGRESSO = tuple(
    (f"{cenario}.json", {"data_sessao": dia}, 1)
    for cenario, dia in (
        ("single_page", "2024-12-19"), ("pautas", "2015-04-28"), ("cedulas", "2026-05-21"),
        ("continuacao", "2024-05-28"), ("lista_presenca", "2023-04-26"), ("intervalo", "2022-11-28"),
        ("sem_codigo", "2016-03-17"), ("no_results", "2018-05-02"),
    )
)
RESUMO = tuple((f"{codigo}.json", {"id_sessao": codigo}, 1) for codigo in (449578, 550743, 83239, 69472))
REALIZADAS = (
    *((f"{codigo}.json", {"id_sessao": codigo}, 1) for codigo in (449578, 83239, 448189, 70961)),
    ("no_results.json", {"id_sessao": 69472}, 1),
)
PROXIMAS = (("typical.ics", {}, 1),)
LEGISLATURAS = tuple(
    (f"{cenario}.json", {"data": dia}, 1)
    for cenario, dia in (("atual", "2024-12-19"), ("antiga", "1950-01-01"), ("no_results", "1800-01-01"))
)


@enxugar_json
def _dois_itens(resposta: dict) -> dict:
    """Corta os itens de cada sessão nos 2 primeiros: o corte por data só lê a sessão."""
    for sessao in resposta["ResultadoPlenario"]["Sessoes"]["Sessao"]:
        cortar_lista(sessao, "Itens", "Item", itens=2)
    return resposta


@enxugar_json
def _dois_itens_do_congresso(resposta: dict) -> dict:
    """Corta os itens de cada sessão do Congresso nos 2 primeiros, e os de cada parte da sessão no primeiro."""
    for sessao in como_lista(resposta["ResultadoPlenarioCN"].get("Sessoes", {}).get("Sessao")):
        cortar_lista(sessao, "Itens", "Item", itens=2)
        for parte in como_lista(sessao.get("Pautas", {}).get("Pauta")):
            cortar_lista(parte, "Itens", "Item", itens=1)
    return resposta


@enxugar_json
def _duas_materias(resposta: dict) -> dict:
    """Corta as matérias de cada sessão da agenda do Congresso nas 2 primeiras."""
    for sessao in como_lista(resposta["AgendaPlenarioCN"].get("Sessoes", {}).get("Sessao")):
        cortar_lista(sessao, "Materias", "Materia", itens=2)
    return resposta


@enxugar_json
def _realizada_enxuta(resposta: dict) -> dict:
    """Corta os usos da palavra e os itens da sessão nos 2 primeiros, e as listas de cada item também."""
    for sessao in como_lista(resposta["ServicoPlenario"]["encontros"]["encontro"]):
        cortar_lista(sessao, "usosPalavra", "usoPalavra", itens=2)
        cortar_lista(sessao, "itensPauta", "itemPauta", itens=2)
        for item in como_lista((sessao.get("itensPauta") or {}).get("itemPauta")):
            for lista, chave in (("itensResultado", "itemResultado"), ("usosPalavra", "usoPalavra"),
                                 ("itensDiscussao", "itemDiscussao")):
                cortar_lista(item, lista, chave, itens=2)
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in (
        (ScraperSenadoSessoes, AGENDA), (ScraperSenadoSessoesPauta, PAUTA), (ScraperSenadoSessoesDetalhes, DETALHE),
        (ScraperSenadoSessoesResultados, RESULTADOS), (ScraperSenadoLegislaturas, LEGISLATURAS),
        (ScraperSenadoSessoesProximas, PROXIMAS),
    ):
        capturar_tabela(classe, cenarios, saida)
    capturar_tabela(ScraperSenadoSessoesCongresso, AGENDA_CONGRESSO, saida, _duas_materias)
    capturar_tabela(ScraperSenadoSessoesResultados, RESULTADOS_CORTE, saida, _dois_itens)
    capturar_tabela(ScraperSenadoSessoesResultadosCongresso, RESULTADOS_CONGRESSO, saida, _dois_itens_do_congresso)
    capturar_tabela(ScraperSenadoSessoesResumo, RESUMO, saida, sem_cpf)
    capturar_tabela(ScraperSenadoSessoesRealizadas, REALIZADAS, saida, _realizada_enxuta)


if __name__ == "__main__":
    main()
