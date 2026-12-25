"""Script ad-hoc para capturar samples do cadastro de servidores do Senado (API administrativa).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_servidores [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_servidores/samples/<tabela>/`` e sobrescrevem
os commitados. Cada sample guarda os primeiros registros da resposta e o primeiro de cada caso
que o contrato confere. Os nomes de pessoas saem trocados por ``PESSOA FICTÍCIA <n>`` (o mesmo
nome, o mesmo número). Isso só tira os nomes do repositório, não anonimiza: a matrícula, o
``sequencial`` e os demais campos ficam como a API os manda. Os totais de cada tabela estão na
docstring de ``raspe.scrapers.senado_servidores``.

- ``senado_servidores``: ``typical`` (.json e .csv, o cadastro inteiro), ``ativos`` (.json e .csv, o
  recorte) e ``filtrado`` (os advogados efetivos ativos do NASSEM, 9 em 2026-12-24). O filtro que não
  acha nada responde 404 sem corpo, que o teste de contrato simula.
- ``senado_servidores_aposentados``: ``efetivos``, ``comissionados``, ``matricula_efetivo`` e
  ``matricula_comissionado``.
- ``senado_servidores_cedidos_ao_senado``: ``para_senado``, ``infraero`` e ``exercicio_provisorio``
  (vazio).
- ``senado_servidores_referencias``: ``cargos`` e ``lotacoes``.
- ``senado_servidores_pensionistas``: ``typical`` (.json e .csv).
- ``senado_servidores_ativos``, ``senado_servidores_cedidos_pelo_senado``,
  ``senado_servidores_exonerados`` e ``senado_estagiarios``: ``typical``.
"""

import csv
import json
from collections.abc import Callable, Mapping
from typing import Any

from raspe.api_scraper import APIScraper, achatar
from raspe.scrapers.senado_servidores import (
    ScraperSenadoEstagiarios,
    ScraperSenadoServidores,
    ScraperSenadoServidoresAposentados,
    ScraperSenadoServidoresAtivos,
    ScraperSenadoServidoresCedidosAoSenado,
    ScraperSenadoServidoresCedidosPeloSenado,
    ScraperSenadoServidoresExonerados,
    ScraperSenadoServidoresPensionistas,
    ScraperSenadoServidoresReferencias,
)
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, json_compacto, pasta_saida, primeiros_e

Caso = Callable[[dict], bool]

SEM_FILTRO = (("typical.json", {}, 1),)
JSON_E_CSV = (*SEM_FILTRO, ("typical.csv", {"formato": "csv"}, 1))
CADASTRO = (
    *JSON_E_CSV,
    ("ativos.json", {"recorte": "ativos"}, 1),
    ("ativos.csv", {"recorte": "ativos", "formato": "csv"}, 1),
)
FILTRADO = (
    ("filtrado.json", {"vinculo": "EFETIVO", "situacao": "ATIVO", "cargo": "ADVOGADO", "lotacao": "NASSEM"}, 1),
)
APOSENTADOS = (
    ("efetivos.json", {"vinculo": "efetivos"}, 1),
    ("comissionados.json", {"vinculo": "comissionados"}, 1),
    ("matricula_efetivo.json", {"matricula_efetivo": 38511}, 1),
    ("matricula_comissionado.json", {"matricula_comissionado": 141796}, 1),
)
CEDIDOS = (
    ("para_senado.json", {"grupo": "cedidos/para-senado"}, 1),
    ("infraero.json", {"grupo": "cedidos/infraero-para-senado"}, 1),
    ("exercicio_provisorio.json", {"grupo": "exercicio-provisorio"}, 1),
)
REFERENCIAS = (("cargos.json", {"tabela": "cargos"}, 1), ("lotacoes.json", {"tabela": "lotacoes"}, 1))


def _igual(coluna: str, valor: Any) -> Caso:
    def caso(linha: dict) -> bool:
        return linha.get(coluna) == valor

    caso.__name__ = f"{coluna}={valor}"
    return caso


# O recorte dos ativos também tem os quatro casos: o mesmo enxugamento serve aos dois.
CASOS_CADASTRO = (
    _igual("cedido_orgao_origem", "CÂMARA DOS DEPUTADOS"),
    _igual("cedido_orgao_destino", "STF"),
    _igual("funcao_nome", "AJUDANTE PARLAMENTAR JÚNIOR"),
    _igual("vinculo", "PARLAMENTAR"),
)


def _enxugar(classe: type[APIScraper], *casos: Caso) -> Callable[[bytes], bytes]:
    """Enxugador das respostas de ``classe``, em JSON ou CSV: os dois formatos guardam os mesmos registros.

    Cada registro é lido nas colunas do schema, que os casos conferem, e leva em ``bruto`` o original,
    que vai para o sample.
    """

    def enxugar(corpo: bytes) -> bytes:
        if corpo.lstrip()[:1] not in (b"[", b"{"):
            cabecalho, planos = _planos_csv(corpo, classe.colunas_csv)
            escolhidos = primeiros_e(planos, *casos)
            return _trocar_nomes("".join([cabecalho, *(plano["bruto"] for plano in escolhidos)]), escolhidos)
        resposta = json.loads(corpo)
        registros = resposta if isinstance(resposta, list) else resposta["data"]
        escolhidos = primeiros_e([{**achatar(registro), "bruto": registro} for registro in registros], *casos)
        registros[:] = [plano["bruto"] for plano in escolhidos]
        return _trocar_nomes(json_compacto(resposta).decode(), escolhidos)

    return enxugar


def _planos_csv(corpo: bytes, colunas: Mapping[str, str]) -> tuple[str, list[dict]]:
    """A linha do cabeçalho e os registros do CSV, estes com a linha em ``bruto``, como a API as escreve."""
    cabecalho, *linhas = corpo.decode().splitlines(keepends=True)
    registros = list(csv.DictReader([cabecalho.removeprefix("\ufeff"), *linhas], delimiter=";"))
    if len(registros) != len(linhas):
        raise RuntimeError("Há campo com quebra de linha no CSV: uma linha já não é um registro; revise o recorte.")
    return cabecalho, [
        {**{coluna: registro[chave] or None for chave, coluna in colunas.items()}, "bruto": linha}
        for registro, linha in zip(registros, linhas)
    ]


def _trocar_nomes(sample: str, planos: list[dict]) -> bytes:
    """O sample com cada pessoa dos registros trocada por ``PESSOA FICTÍCIA <n>``, na ordem em que aparece."""
    pessoas = dict.fromkeys(
        plano[coluna] for plano in planos for coluna in ("nome", "nome_instituidor") if coluna in plano
    )
    for numero, pessoa in enumerate(pessoas, 1):
        if f'"{pessoa}"' not in sample:
            # As aspas dentro do nome saem escapadas, e o nome real ficaria no sample.
            raise RuntimeError(f"O nome da pessoa {numero} não foi achado no sample; revise a troca de nomes.")
        sample = sample.replace(f'"{pessoa}"', f'"PESSOA FICTÍCIA {numero}"')
    return sample.encode()


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios, casos in (
        (ScraperSenadoServidores, CADASTRO, CASOS_CADASTRO),
        (ScraperSenadoServidores, FILTRADO, ()),
        (ScraperSenadoServidoresAtivos, SEM_FILTRO, (_igual("afastamento", "SERVIDOR EM FÉRIAS"),)),
        (ScraperSenadoServidoresAposentados, APOSENTADOS, ()),
        (ScraperSenadoServidoresCedidosAoSenado, CEDIDOS, ()),
        (ScraperSenadoServidoresCedidosPeloSenado, SEM_FILTRO, ()),
        (ScraperSenadoServidoresExonerados, SEM_FILTRO, (_igual("forma_vacancia", "EXONERAÇÃO A PEDIDO"),)),
        (ScraperSenadoServidoresPensionistas, JSON_E_CSV, (_igual("funcao_nome", "CHEFE DE SEÇÃO (APOSENTADO)"),)),
        (ScraperSenadoEstagiarios, SEM_FILTRO, ()),
    ):
        capturar_tabela(classe, cenarios, saida, _enxugar(classe, *casos))
    # Os nomes das referências são de cargos e lotações, e ficam.
    capturar_tabela(ScraperSenadoServidoresReferencias, REFERENCIAS, saida, enxugar_json(primeiros_e))


if __name__ == "__main__":
    main()
