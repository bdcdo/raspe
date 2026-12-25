"""Script ad-hoc para capturar samples do que cada contratação do Senado traz por id (API administrativa).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_contratacoes_detalhes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_contratacoes_detalhes/samples/<tabela>/`` e
sobrescrevem os commitados. Cenários (capturados em 2026-12-24; os ``.csv`` são o ``formato="csv"``
da mesma consulta):

- Itens (``senado_contratacoes_itens``): ``typical``, os primeiros dos 21 do contrato 9373; ``ata``, os
  primeiros dos 32 da ata 423; ``nota_empenho``, os 2 da nota 7593, com quantidade fracionada;
  ``single_page``, o único do contrato 2412.
- Garantias (``senado_contratacoes_garantias``): ``typical``, as 3 do contrato 7232, sem vencimento;
  ``single_page``, a do contrato 9373.
- Pagamentos (``senado_contratacoes_pagamentos``): ``typical``, os primeiros dos 132 do contrato 2412 e o
  primeiro com observação; ``single_page``, o primeiro dos 119 do contrato 3931. Nos dois, a lista de
  documentos fiscais, que a API repete inteira em cada pagamento, fica nos dois primeiros.
  ``no_results.json``, a lista vazia do contrato 9373. ``no_results.csv``, o CSV do contrato 3931, só com o
  cabeçalho apesar dos 119 pagamentos (capturado em 2026-12-25).
- Documentos fiscais (``senado_contratacoes_pagamentos_documentos``): ``typical``, os 10 do pagamento 3173
  do contrato 3842; ``single_page``, o do 3862 do contrato 3931; ``no_results``, a lista vazia do 835 do 2412.
- Empenhos (``senado_contratacoes_pagamentos_empenhos``): ``typical``, os 2 do pagamento 3862 do contrato
  3931; ``single_page``, o único do pagamento 10081 do contrato 3729.
- Aditivos (``senado_contratos_aditivos``): ``typical``, os 3 do contrato 6103, um negativo e um sem valor;
  ``single_page``, o do contrato 9077; ``repetido``, os do contrato 6245, em que a API repete três (capturado
  em 2026-12-25).
- Acionamentos (``senado_atas_acionamentos``): ``typical``, os 3 da ata 423; ``single_page``, o da ata 1016.
- Detalhamentos (``senado_licitacoes_detalhamentos``): ``typical``, os primeiros dos 10 da licitação 202 e o
  primeiro com descrição; ``single_page``, o único da licitação 203; ``detalhamento``, só o 322 da 202.
- Terceirizados (``senado_terceirizados``): ``typical``, os primeiros dos 3.278; ``contrato``, os 2 do
  contrato 6176; ``no_results``, a lista vazia dos substitutos do contrato 9373.
- Menores aprendizes (``senado_menores_aprendizes``): ``typical``, os primeiros dos 89.

Os nomes e os CPFs de terceirizados e de aprendizes entram trocados por fictícios. O id sem
registros responde 404 sem corpo, que o teste de contrato simula.
"""

from collections.abc import Callable
from typing import Any

from raspe.scrapers.senado_contratacoes_detalhes import (
    ScraperSenadoAtasAcionamentos,
    ScraperSenadoContratacoesGarantias,
    ScraperSenadoContratacoesItens,
    ScraperSenadoContratacoesPagamentos,
    ScraperSenadoContratacoesPagamentosDocumentos,
    ScraperSenadoContratacoesPagamentosEmpenhos,
    ScraperSenadoContratosAditivos,
    ScraperSenadoLicitacoesDetalhamentos,
    ScraperSenadoMenoresAprendizes,
    ScraperSenadoTerceirizados,
)
from tests.fixtures.capture._util import capturar_tabela, csv_enxuto, enxugar_json, pasta_saida, primeiros_e

Registros = list[dict[str, Any]]
_CSV = {"formato": "csv"}


def _com_observacao(pagamento: dict) -> bool:
    return bool(pagamento["observacao"])


def _pagamentos(registros: Registros) -> Registros:
    return [
        {**pagamento, "documentos_fiscais": pagamento["documentos_fiscais"][:2]}
        for pagamento in primeiros_e(registros, _com_observacao, primeiros=2)
    ]


def _um_pagamento(registros: Registros) -> Registros:
    return _pagamentos(registros)[:1]


def _com_descricao(detalhamento: dict) -> bool:
    return bool(detalhamento.get("descricao") or detalhamento.get("DESCRICAO"))


def _detalhamentos(registros: Registros) -> Registros:
    return primeiros_e(registros, _com_descricao, primeiros=2)


def _sem_dados_pessoais(registros: Registros) -> Registros:
    """Os primeiros, com o nome trocado e os dígitos do CPF zerados, que a API já publica em parte ocultos."""
    trocados = []
    for numero, pessoa in enumerate(primeiros_e(registros), 1):
        nome, cpf = ("nome", "cpf") if "nome" in pessoa else ("NOME", "CPF")
        trocados.append({
            **pessoa,
            nome: f"PESSOA FICTÍCIA {numero}",
            cpf: "".join("0" if letra.isdigit() else letra for letra in pessoa[cpf]),
        })
    return trocados


def _no_corpo(escolher: Callable[[Registros], Registros]) -> Callable[[bytes], bytes]:
    """Aplica ``escolher`` aos registros do corpo, em JSON ou em CSV, e o escreve de volta no mesmo formato."""

    def enxugar(corpo: bytes) -> bytes:
        if corpo.lstrip().startswith(b"["):
            return enxugar_json(escolher)(corpo)
        return csv_enxuto(corpo, escolher)

    return enxugar


# (raspador, enxugamento dos registros, [(arquivo de saída, parâmetros de raspar)])
CENARIOS = (
    (ScraperSenadoContratacoesItens, primeiros_e, [
        ("typical.json", {"id_contratacao": "contratos/9373"}),
        ("ata.json", {"id_contratacao": "atas_registro_preco/423"}),
        ("nota_empenho.json", {"id_contratacao": "notas_empenho/7593"}),
        ("nota_empenho.csv", {"id_contratacao": "notas_empenho/7593", **_CSV}),
        ("single_page.json", {"id_contratacao": "contratos/2412"}),
    ]),
    (ScraperSenadoContratacoesGarantias, None, [
        ("typical.json", {"id_contratacao": "contratos/7232"}),
        ("typical.csv", {"id_contratacao": "contratos/7232", **_CSV}),
        ("single_page.json", {"id_contratacao": "contratos/9373"}),
    ]),
    (ScraperSenadoContratacoesPagamentos, _pagamentos, [("typical.json", {"id_contratacao": "contratos/2412"})]),
    (ScraperSenadoContratacoesPagamentos, _um_pagamento, [("single_page.json", {"id_contratacao": "contratos/3931"})]),
    (ScraperSenadoContratacoesPagamentos, None, [
        ("no_results.json", {"id_contratacao": "contratos/9373"}),
        ("no_results.csv", {"id_contratacao": "contratos/3931", **_CSV}),
    ]),
    (ScraperSenadoContratacoesPagamentosDocumentos, None, [
        ("typical.json", {"id_pagamento": "contratos/3842/3173"}),
        ("single_page.json", {"id_pagamento": "contratos/3931/3862"}),
        ("single_page.csv", {"id_pagamento": "contratos/3931/3862", **_CSV}),
        ("no_results.json", {"id_pagamento": "contratos/2412/835"}),
    ]),
    (ScraperSenadoContratacoesPagamentosEmpenhos, None, [
        ("typical.json", {"id_pagamento": "contratos/3931/3862"}),
        ("typical.csv", {"id_pagamento": "contratos/3931/3862", **_CSV}),
        ("single_page.json", {"id_pagamento": "contratos/3729/10081"}),
    ]),
    (ScraperSenadoContratosAditivos, None, [
        ("typical.json", {"id_contrato": 6103}),
        ("typical.csv", {"id_contrato": 6103, **_CSV}),
        ("single_page.json", {"id_contrato": 9077}),
        ("repetido.json", {"id_contrato": 6245}),
    ]),
    (ScraperSenadoAtasAcionamentos, None, [
        ("typical.json", {"id_ata": 423}),
        ("typical.csv", {"id_ata": 423, **_CSV}),
        ("single_page.json", {"id_ata": 1016}),
    ]),
    (ScraperSenadoLicitacoesDetalhamentos, _detalhamentos, [
        ("typical.json", {"id_licitacao": 202}),
        ("typical.csv", {"id_licitacao": 202, **_CSV}),
    ]),
    (ScraperSenadoLicitacoesDetalhamentos, None, [
        ("single_page.json", {"id_licitacao": 203}),
        ("detalhamento.json", {"id_detalhamento": "202/322"}),
    ]),
    (ScraperSenadoTerceirizados, _sem_dados_pessoais, [
        ("typical.json", {}),
        ("typical.csv", _CSV),
        ("contrato.json", {"id_contrato": 6176}),
        ("contrato.csv", {"id_contrato": 6176, **_CSV}),
    ]),
    (ScraperSenadoTerceirizados, None, [("no_results.json", {"id_contrato": 9373, "situacao": "SUBSTITUTO"})]),
    (ScraperSenadoMenoresAprendizes, _sem_dados_pessoais, [("typical.json", {}), ("typical.csv", _CSV)]),
)


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, escolher, cenarios in CENARIOS:
        capturar_tabela(
            classe,
            [(arquivo, parametros, 1) for arquivo, parametros in cenarios],
            saida,
            enxugar=_no_corpo(escolher) if escolher else None,
        )


if __name__ == "__main__":
    main()
