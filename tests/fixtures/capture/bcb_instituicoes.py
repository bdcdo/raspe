"""Script ad-hoc para capturar samples do cadastro das instituições financeiras, do Banco Central (Olinda).

Cobre os métodos de ``raspe.scrapers.bcb_instituicoes``. Faz requisições reais, fora do CI, a partir da raiz do
repositório:

    uv run python -m tests.fixtures.capture.bcb_instituicoes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.bcb_instituicoes --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/bcb_instituicoes/samples/<tabela>/`` e sobrescrevem os commitados.

Nenhuma tabela é paginada. Os cenários têm filtro para o sample ficar pequeno. As tabelas de códigos não têm filtro
que as deixe vazias.
"""

import re
from typing import Callable

from raspe.scrapers.bcb_instituicoes import (
    ScraperBcbAgencias,
    ScraperBcbConsorciosFiliais,
    ScraperBcbCorrespondentes,
    ScraperBcbEntidades,
    ScraperBcbEntidadesCooperativas,
    ScraperBcbEntidadesReferencias,
    ScraperBcbInstituicoes,
    ScraperBcbInstituicoesDominios,
    ScraperBcbPostosAtendimento,
    ScraperBcbPostosEletronicos,
    ScraperBcbTomadoresBaas,
)
from tests.fixtures.capture._util import capturar_tabela, enxugar_json, pasta_saida, primeiros_e

SEM_INSTITUICAO = ("no_results.json", {"cnpj8": "99999999"}, 1)
LISTA_INTEIRA = (("typical.json", {}, 1),)


def _registros(*casos: Callable[[dict], bool]) -> Callable[[bytes], bytes]:
    """O corte da resposta: os primeiros registros e um de cada caso, sem microempreendedor individual.

    A razão social dele traz o nome e, às vezes, o CPF da pessoa.
    """
    def empresas(resposta: dict) -> dict:
        nomes = (item.get("NomeCorrespondente") or item.get("TomadorDeServicos") or "" for item in resposta["value"])
        itens = [item for item, nome in zip(resposta["value"], nomes) if not re.search(r"\d{3}\.?\d{3}", nome)]
        return {**resposta, "value": primeiros_e(itens, *casos, primeiros=10)}
    return enxugar_json(empresas)


# As duas primeiras recusam filtro, e a API só as entrega inteiras.
CORTADAS = (
    (ScraperBcbInstituicoesDominios, LISTA_INTEIRA, _registros(
        lambda item: item["TIPO_DE_DOMINIO"] == "Sem domínio verificado",
        lambda item: item["TIPO_DE_DOMINIO"].startswith("Domínio de"),
    )),
    (ScraperBcbTomadoresBaas, LISTA_INTEIRA, _registros(lambda item: item["DataFimVinculo"] != "AINDA VIGENTE")),
    (ScraperBcbCorrespondentes, (
        ("typical.json", {"cnpj_contratante": "00360305", "uf": "AC"}, 1),
        ("single_page.json", {"cnpj_correspondente": "48630167"}, 1),
        ("no_results.json", {"cnpj_correspondente": "99999999"}, 1),
    ), _registros()),
)
# Municípios pequenos que têm agência, os dois tipos de posto e filial de consórcio.
MUNICIPIOS = {"municipio_ibge": ["4117909", "4306403", "4208302"]}
CENARIOS = {
    ScraperBcbInstituicoes: (
        ("typical.json", {"tipo": "BancoComMultCE", "uf": "MG"}, 1),
        ("single_page.json", {"tipo": "Cooperativas", "uf": "AC"}, 1),
        ("no_results.json", {"tipo": "Sociedades", "cnpj8": "99999999"}, 1),
    ),
    ScraperBcbAgencias: (
        ("typical.json", MUNICIPIOS, 1),
        ("single_page.json", {"cnpj8": "34254279"}, 1),
        SEM_INSTITUICAO,
    ),
    ScraperBcbPostosAtendimento: (
        ("typical.json", MUNICIPIOS, 1),
        ("single_page.json", {"municipio_ibge": "3523909"}, 1),
        SEM_INSTITUICAO,
    ),
    ScraperBcbPostosEletronicos: (
        ("typical.json", MUNICIPIOS, 1),
        ("single_page.json", {"municipio_ibge": "3104502"}, 1),
        SEM_INSTITUICAO,
    ),
    ScraperBcbConsorciosFiliais: (
        ("typical.json", MUNICIPIOS, 1),
        ("single_page.json", {"municipio_ibge": "3201209"}, 1),
        SEM_INSTITUICAO,
    ),
    ScraperBcbEntidades: (
        ("typical.json", {"data": "2026-11-30", "nome": "sicoob norte"}, 1),
        ("single_page.json", {"data": "2020-12-31", "cnpj8": "00000000"}, 1),
        ("no_results.json", {"data": "2026-11-30", "cnpj8": "99999999"}, 1),
    ),
    ScraperBcbEntidadesCooperativas: (
        ("typical.json", {"data": "2026-11-30", "nome": "sicoob norte"}, 1),
        ("single_page.json", {"data": "2020-12-31", "cnpj8": "23623636"}, 1),
        ("no_results.json", {"data": "2026-11-30", "cnpj8": "99999999"}, 1),
    ),
    ScraperBcbEntidadesReferencias: (
        ("typical.json", {"tabela": "TipoSituacaoPessoaJuridica"}, 1),
        ("single_page.json", {"tabela": "ClasseCooperativa"}, 1),
    ),
}


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in CENARIOS.items():
        capturar_tabela(classe, cenarios, saida)
    for classe, cenarios, enxugar in CORTADAS:
        capturar_tabela(classe, cenarios, saida, enxugar)


if __name__ == "__main__":
    main()
