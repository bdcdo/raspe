"""Script ad-hoc para capturar samples dos quadros de pessoal e da gestão do Senado (API administrativa).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_gestao [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_gestao/samples/<tabela>/`` e sobrescrevem os
commitados. As listas vêm inteiras, sem filtro; cada ``typical`` guarda os primeiros itens (total de
2026-12-24 entre parênteses):

- ``senado_quantitativos_pessoal`` (52) e ``senado_quantitativos_cargos_funcoes`` (20), também em
  ``typical.csv``, o ``formato="csv"``, com as mesmas linhas;
- ``senado_previsao_aposentadoria`` (1.826), ``senado_quadro_estabilidade`` (5),
  ``senado_quadro_cargos_efetivos`` (43) e ``senado_quadro_funcoes_comissionadas`` (7);
- ``senado_quadro_cargos_efetivos_categorias`` (6 categorias e o total geral): a resposta inteira;
- ``senado_diretores_coordenadores`` (234), com o primeiro setor que tem substituto, o primeiro sem
  telefone e o primeiro fora do grupo do Senado Federal; ``agrupado.json`` é o ``formato="agrupado"``,
  com os mesmos setores.
"""

from collections.abc import Callable
from typing import Any

from raspe.scrapers.senado_gestao import (
    ScraperSenadoDiretoresCoordenadores,
    ScraperSenadoPrevisaoAposentadoria,
    ScraperSenadoQuadroCargosEfetivos,
    ScraperSenadoQuadroCargosEfetivosCategorias,
    ScraperSenadoQuadroEstabilidade,
    ScraperSenadoQuadroFuncoesComissionadas,
    ScraperSenadoQuantitativosCargosFuncoes,
    ScraperSenadoQuantitativosPessoal,
)
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, primeiros_e

PRIMEIROS = 4

# (arquivo de saída, parâmetros de raspar, página do raspe)
TYPICAL = (("typical.json", {}, 1),)
AGRUPADO = (("agrupado.json", {"formato": "agrupado"}, 1),)
TYPICAL_CSV = (("typical.csv", {"formato": "csv"}, 1),)


def _com_substituto(item: dict) -> bool:
    return item["substituto"] is not None


def _de_outro_grupo(item: dict) -> bool:
    return item["setor"]["siglaSetorSuperior"] != "SF"


def _sem_telefone(item: dict) -> bool:
    return item["setor"]["telefone"] is None


CASOS_DOS_DIRETORES = (_com_substituto, _sem_telefone, _de_outro_grupo)


def _enxuta(*casos: Callable[[dict], bool]) -> Callable[[bytes], bytes]:
    @enxugar_json
    def enxugar(resposta: Any) -> Any:
        if isinstance(resposta, list):
            return primeiros_e(resposta, *casos, primeiros=PRIMEIROS)
        resposta["data"] = primeiros_e(resposta["data"], *casos, primeiros=PRIMEIROS)
        return resposta

    return enxugar


@enxugar_json
def _agrupado_enxuto(resposta: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Os mesmos setores do ``typical``, cada um no seu grupo; o grupo que fica sem nenhum sai."""
    itens = [item for grupo in resposta.values() for item in grupo]
    escolhidos = {item["sequencia"] for item in primeiros_e(itens, *CASOS_DOS_DIRETORES, primeiros=PRIMEIROS)}
    grupos = {nome: [item for item in grupo if item["sequencia"] in escolhidos] for nome, grupo in resposta.items()}
    return {nome: grupo for nome, grupo in grupos.items() if grupo}


def _csv_enxuto(corpo: bytes) -> bytes:
    """O cabeçalho e as primeiras linhas, as mesmas do JSON (nenhum campo destes CSVs tem quebra de linha)."""
    return b"".join(corpo.splitlines(keepends=True)[:PRIMEIROS + 1])


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios, enxugar in (
        (ScraperSenadoQuantitativosPessoal, TYPICAL, _enxuta()),
        (ScraperSenadoQuantitativosPessoal, TYPICAL_CSV, _csv_enxuto),
        (ScraperSenadoQuantitativosCargosFuncoes, TYPICAL, _enxuta()),
        (ScraperSenadoQuantitativosCargosFuncoes, TYPICAL_CSV, _csv_enxuto),
        (ScraperSenadoPrevisaoAposentadoria, TYPICAL, _enxuta()),
        (ScraperSenadoQuadroEstabilidade, TYPICAL, _enxuta()),
        (ScraperSenadoDiretoresCoordenadores, TYPICAL, _enxuta(*CASOS_DOS_DIRETORES)),
        (ScraperSenadoDiretoresCoordenadores, AGRUPADO, _agrupado_enxuto),
        (ScraperSenadoQuadroCargosEfetivos, TYPICAL, _enxuta()),
        (ScraperSenadoQuadroCargosEfetivosCategorias, TYPICAL, None),
        (ScraperSenadoQuadroFuncoesComissionadas, TYPICAL, _enxuta()),
    ):
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
