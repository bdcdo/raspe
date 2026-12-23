"""Script ad-hoc para capturar samples dos deputados e das despesas da Câmara (API de Dados Abertos).

Cobre ``raspe.camara_deputados()``, ``camara_deputados_detalhes()``,
``camara_despesas()`` e as tabelas por deputado (frentes, histórico, mandatos
externos, ocupações, órgãos e profissões). Faz requisições reais, fora do CI, a
partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.camara_deputados
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.camara_deputados --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/camara_deputados/samples/<fábrica>/``
e sobrescrevem os commitados. O CPF do deputado (detalhes) e o de fornecedor
pessoa física (despesas) são trocados por ``CPF_FICTICIO`` antes de gravar.

O sample guarda só o corpo. Os totais do header ``X-Total-Count`` são de 23/12/2026:

- ``camara_deputados/page_01.json`` e ``page_02.json`` — 57ª legislatura em SP: 115 (100 + 15).
- ``camara_deputados/single_page.json`` — 57ª legislatura na PB: 22.
- ``camara_deputados/no_results.json`` — 57ª legislatura, PB e PSOL: 0.
- ``camara_deputados_detalhes/deputado_01.json`` e ``deputado_02.json`` — 74041 (Luiz Couto) e 204379.
- ``camara_despesas/page_01.json`` e ``page_02.json`` — 74041 em 2025, fornecedor TAM
  (``02012862000160``; a consulta leva ``idLegislatura=57``): 142 (100 + 42).
- ``camara_despesas/single_page.json`` — 204379 em 2023 na 56ª legislatura: 9 (janeiro).
- ``camara_despesas/no_results.json`` — 74041 em 2020 (fora da Câmara na 56ª): 0.
- ``camara_deputados_orgaos/page_01.json`` e ``page_02.json`` — 74041 desde 2000: 125 (100 + 25).
- ``camara_deputados_orgaos/single_page.json`` — 74041 desde 01/02/2023.
- ``camara_deputados_orgaos/no_results.json`` — deputado 1 (Império) desde 2000: 0.
- ``camara_deputados_frentes``, ``camara_deputados_historico``,
  ``camara_deputados_mandatos_externos``, ``camara_deputados_ocupacoes`` e
  ``camara_deputados_profissoes``: ``deputado_01.json`` (74041) e ``deputado_02.json``
  (204379), sem paginação. ``no_results.json`` (0 linhas): deputado 1 em frentes, ocupações e
  profissões; 221328 em mandatos externos. O histórico não tem vazio: todo deputado tem ao menos a
  linha de início de legislatura, e o id inexistente responde 404.
"""

import json
import re
from pathlib import Path

from raspe.scrapers.camara_deputados import (
    ScraperCamaraDeputadosDetalhes,
    ScraperCamaraDeputadosFrentes,
    ScraperCamaraDeputadosHistorico,
    ScraperCamaraDeputadosMandatosExternos,
    ScraperCamaraDeputadosOcupacoes,
    ScraperCamaraDeputadosOrgaos,
    ScraperCamaraDeputadosProfissoes,
    ScraperCamaraDespesas,
    ScraperCamaraListaDeputados,
)
from tests.fixtures.capture._util import capturar_cenarios, pasta_saida
from tests.test_samples_guardas import CPF_FICTICIO

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "camara_deputados" / "samples"


def sem_cpf(corpo: bytes) -> bytes:
    """Troca por ``CPF_FICTICIO`` o CPF do deputado e o de fornecedor pessoa física (11 dígitos)."""
    texto = re.sub(r'("cpf"\s*:\s*)"\d+"', rf'\1"{CPF_FICTICIO}"', corpo.decode("utf-8"))
    texto = re.sub(r'("cnpjCpfFornecedor"\s*:\s*)"\d{11}"', rf'\1"{CPF_FICTICIO}"', texto)
    json.loads(texto)  # continua JSON válido
    return texto.encode("utf-8")


DEPUTADOS = (
    ("page_01.json", {"id_legislatura": 57, "sigla_uf": "SP"}, 1),
    ("page_02.json", {"id_legislatura": 57, "sigla_uf": "SP"}, 2),
    ("single_page.json", {"id_legislatura": 57, "sigla_uf": "PB"}, 1),
    ("no_results.json", {"id_legislatura": 57, "sigla_uf": "PB", "sigla_partido": "PSOL"}, 1),
)
TAM_2025 = {"id_deputado": 74041, "ano": 2025, "cnpj_cpf_fornecedor": "02012862000160"}
DESPESAS = (
    ("page_01.json", TAM_2025, 1),
    ("page_02.json", TAM_2025, 2),
    ("single_page.json", {"id_deputado": 204379, "ano": 2023, "id_legislatura": 56}, 1),
    ("no_results.json", {"id_deputado": 74041, "ano": 2020}, 1),
)
DESDE_2000 = {"id_deputado": 74041, "data_inicio": "2000-01-01"}
ORGAOS = (
    ("page_01.json", DESDE_2000, 1),
    ("page_02.json", DESDE_2000, 2),
    ("single_page.json", {"id_deputado": 74041, "data_inicio": "2023-02-01"}, 1),
    ("no_results.json", {"id_deputado": 1, "data_inicio": "2000-01-01"}, 1),
)
POR_DEPUTADO = (("deputado_01.json", {"id_deputado": 74041}, 1), ("deputado_02.json", {"id_deputado": 204379}, 1))
# Deputado 1 (Império): sem frentes, ocupações nem profissões. 221328: sem mandatos externos.
SEM_LINHAS = (("no_results.json", {"id_deputado": 1}, 1),)
SEM_MANDATOS = (("no_results.json", {"id_deputado": 221328}, 1),)


def main() -> None:
    saida = pasta_saida(SAMPLES_DIR, __doc__.splitlines()[0])
    capturar_cenarios(ScraperCamaraListaDeputados(debug=False), DEPUTADOS, saida / "camara_deputados")
    capturar_cenarios(
        ScraperCamaraDeputadosDetalhes(debug=False), POR_DEPUTADO, saida / "camara_deputados_detalhes", sem_cpf
    )
    capturar_cenarios(ScraperCamaraDespesas(debug=False), DESPESAS, saida / "camara_despesas", sem_cpf)
    capturar_cenarios(ScraperCamaraDeputadosOrgaos(debug=False), ORGAOS, saida / "camara_deputados_orgaos")
    for classe, pasta, vazio in (
        (ScraperCamaraDeputadosFrentes, "camara_deputados_frentes", SEM_LINHAS),
        (ScraperCamaraDeputadosHistorico, "camara_deputados_historico", ()),
        (ScraperCamaraDeputadosMandatosExternos, "camara_deputados_mandatos_externos", SEM_MANDATOS),
        (ScraperCamaraDeputadosOcupacoes, "camara_deputados_ocupacoes", SEM_LINHAS),
        (ScraperCamaraDeputadosProfissoes, "camara_deputados_profissoes", SEM_LINHAS),
    ):
        capturar_cenarios(classe(debug=False), POR_DEPUTADO + vazio, saida / pasta)


if __name__ == "__main__":
    main()
