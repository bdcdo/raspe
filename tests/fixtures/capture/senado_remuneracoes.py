"""Script ad-hoc para capturar samples da folha e das horas extras do Senado (API administrativa).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_remuneracoes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_remuneracoes/samples/<tabela>/`` e sobrescrevem
os commitados. O nome de cada pessoa vira ``SERVIDOR 1``, ``SERVIDOR 2``..., para o repositório não
guardar nomes ao lado de salários; o resto fica como a API manda. Não é anonimização: a folha é
pública, e o código e os valores levam ao nome nela. Cenários (capturados em 2026-12-24):

- Folha (``senado_remuneracoes``): ``typical``, as primeiras linhas de 2026-11 (11.180) e a primeira
  da folha normal com desconto do teto; ``single_page``, as primeiras de 2026-12 (10.191);
  ``pensionistas``, 2026-11 pela rota de pensionistas, que devolve a mesma folha; ``typical.csv``, o
  ``formato="csv"`` de 2026-11, com os mesmos critérios.
- Horas extras (``senado_horas_extras``): ``typical``, os primeiros pagamentos de 2026-11 (870) e os
  primeiros com setor sem sigla e com valor negativo; ``single_page``, os primeiros de 2026-12
  (1.095); ``typical.csv``, o ``formato="csv"`` de 2026-11, com os mesmos critérios.

Fora o de valor negativo, só entram pagamentos de até cinco dias. O mês sem dados responde 404 sem corpo, que o teste de
contrato simula.
"""

import csv
import io

from raspe.scrapers.senado_remuneracoes import ScraperSenadoHorasExtras, ScraperSenadoRemuneracoes
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, primeiros_e

MAXIMO_DE_DIAS = 5

# (arquivo de saída, parâmetros de raspar, página do raspe)
TYPICAL = ("typical.json", {"ano": 2026, "mes": 11}, 1)
SINGLE_PAGE = ("single_page.json", {"ano": 2026, "mes": 12}, 1)
PENSIONISTAS = ("pensionistas.json", {"ano": 2026, "mes": 11, "grupo": "servidores/pensionistas"}, 1)
TYPICAL_CSV = ("typical.csv", {"ano": 2026, "mes": 11, "formato": "csv"}, 1)


def _sem_nomes(linhas: list[dict], campo: str) -> list[dict]:
    """Troca o nome de cada pessoa por um fictício, o mesmo em todas as linhas dela; o vazio do CSV fica."""
    ficticios: dict[str, str] = {}
    for linha in linhas:
        if linha[campo]:
            linha[campo] = ficticios.setdefault(linha[campo], f"SERVIDOR {len(ficticios) + 1}")
    return linhas


def _ler_csv(corpo: bytes) -> list[dict]:
    return list(csv.DictReader(io.StringIO(corpo.decode("utf-8-sig"), newline=""), delimiter=";"))


def _gravar_csv(linhas: list[dict]) -> bytes:
    saida = io.StringIO()
    escritor = csv.DictWriter(saida, fieldnames=list(linhas[0]), delimiter=";", quoting=csv.QUOTE_ALL,
                              lineterminator="\r\n")
    escritor.writeheader()
    escritor.writerows(linhas)
    return saida.getvalue().encode()


def _normal_com_teto(linha: dict) -> bool:
    return linha["tipo_folha"] == "Normal" and linha["reversao_teto_constitucional"].startswith("-")


def _normal_com_teto_csv(linha: dict) -> bool:
    return _normal_com_teto({
        coluna: linha[cabecalho] for cabecalho, coluna in ScraperSenadoRemuneracoes.colunas_csv.items()
    })


@enxugar_json
def _folha_enxuta(linhas: list[dict]) -> list[dict]:
    return _sem_nomes(primeiros_e(linhas, _normal_com_teto), "nome")


@enxugar_json
def _folha_suplementar_enxuta(linhas: list[dict]) -> list[dict]:
    """A folha de dezembro, que só tem a suplementar, sem o caso da normal."""
    return _sem_nomes(primeiros_e(linhas), "nome")


def _folha_csv_enxuta(corpo: bytes) -> bytes:
    return _gravar_csv(_sem_nomes(primeiros_e(_ler_csv(corpo), _normal_com_teto_csv), "NOME"))


def _setor_sem_sigla(pagamento: dict) -> bool:
    return any(hora["setor_prestacao"]["sigla"] is None for hora in pagamento["horas_extras"])


def _valor_negativo(pagamento: dict) -> bool:
    return pagamento["valorTotal"].startswith("-")


def _horas_escolhidas(pagamentos: list[dict]) -> list[dict]:
    curtos = [
        pagamento for pagamento in pagamentos
        if len(pagamento["horas_extras"]) <= MAXIMO_DE_DIAS or _valor_negativo(pagamento)
    ]
    return primeiros_e(curtos, _setor_sem_sigla, _valor_negativo)


@enxugar_json
def _horas_enxutas(pagamentos: list[dict]) -> list[dict]:
    return _sem_nomes(_horas_escolhidas(pagamentos), "nome")


def _horas_csv_enxutas(corpo: bytes) -> bytes:
    """Os mesmos pagamentos que :func:`_horas_enxutas` escolheria, com todas as linhas (os dias) de cada um."""
    pagamentos: list[dict] = []
    for linha in _ler_csv(corpo):
        if linha["SEQUENCIAL"]:
            pagamentos.append({"valorTotal": linha["VALOR TOTAL"], "horas_extras": [], "linhas": []})
        pagamentos[-1]["horas_extras"].append({"setor_prestacao": {"sigla": linha["SIGLA SETOR"] or None}})
        pagamentos[-1]["linhas"].append(linha)
    linhas = [linha for pagamento in _horas_escolhidas(pagamentos) for linha in pagamento["linhas"]]
    return _gravar_csv(_sem_nomes(linhas, "NOME"))


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios, enxugar in (
        (ScraperSenadoRemuneracoes, (TYPICAL, PENSIONISTAS), _folha_enxuta),
        (ScraperSenadoRemuneracoes, (SINGLE_PAGE,), _folha_suplementar_enxuta),
        (ScraperSenadoRemuneracoes, (TYPICAL_CSV,), _folha_csv_enxuta),
        (ScraperSenadoHorasExtras, (TYPICAL, SINGLE_PAGE), _horas_enxutas),
        (ScraperSenadoHorasExtras, (TYPICAL_CSV,), _horas_csv_enxutas),
    ):
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
