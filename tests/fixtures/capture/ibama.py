"""Script ad-hoc para capturar samples dos autos de infração do IBAMA.

Como executar (faz requisições reais à API, fora do CI), a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.ibama
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.ibama --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/ibama/samples/raspar/`` e sobrescrevem os commitados.

Cenários capturados (contagens de 30/12/2026), com páginas de 5 autos, e não de 2.000:

- ``page_01.json`` e ``page_02.json``: Canavieiras (BA) em 2018, 8 autos.
- ``single_page.json``: Canavieiras (BA) em 2015, 3 autos.
- ``no_results.json``: termo absurdo.
- ``campos_recentes.json``: Acre em 2024 (402 autos, numa página do raspador), só com um auto para cada campo
  que falta nos antigos.
- ``municipio.json``: as grafias de Canavieiras (BA) na base.

A API traz nome e CPF dos autuados. Nos samples, o que identifica o autuado (nome, documento, números do auto,
do processo e dos termos, ``seq_auto_infracao``, descrição e coordenadas) é fictício, também o das empresas; os
demais campos são os da resposta.
"""

import time

from raspe.scrapers.ibama import ScraperIbamaAutos
from tests.fixtures.capture._util import capturar_cenarios, enxugar_json, json_compacto, pasta_saida, primeiros_e
from tests.test_samples_guardas import CPF_FICTICIO

CANAVIEIRAS = {"municipio": "Canavieiras", "uf": "BA"}
BUSCA = {**CANAVIEIRAS, "data_inicio": "2018-01-01", "data_fim": "2018-12-31"}

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("page_01.json", BUSCA, 1),
    ("page_02.json", BUSCA, 2),
    ("single_page.json", {**CANAVIEIRAS, "data_inicio": "2015-01-01", "data_fim": "2015-12-31"}, 1),
    ("no_results.json", {"pesquisa": "termoinexistentexyz123"}, 1),
)
RECENTES = (("campos_recentes.json", {"uf": "AC", "data_inicio": "2024-01-01", "data_fim": "2024-12-31"}, 1),)
CAMPOS_RECENTES = (
    "gravidade_infracao", "ds_enquadramento_complementar", "unidade_conservacao", "operacao", "cd_termos_apreensao",
    "cd_termos_embargos",
)


class _PaginaCurta(ScraperIbamaAutos):
    """O raspador, com páginas que cabem num sample."""

    ITENS_POR_PAGINA = 5


@enxugar_json
def _ficticio(resposta: dict) -> dict:
    """Troca por valores fictícios o que identifica o autuado."""
    for item in resposta["features"]:
        auto = item["attributes"]
        numero = auto["seq_auto_infracao"] % 1000
        empresa = auto["tp_pessoa_infrator"] == "PJ"
        nome = "EMPRESA FICTICIA LTDA" if empresa else "FULANO DE TAL FICTICIO"
        cpf = "000.000.000-00"
        auto.update({
            "seq_auto_infracao": 900_000 + numero,
            "num_auto_infracao": f"9{numero:05d}",
            "cd_termos_apreensao": auto["cd_termos_apreensao"] and "TERMO1",
            "cd_termos_embargos": auto["cd_termos_embargos"] and "TERMO2",
            "nu_processo_formatado": f"02006.000{numero:03d}/2018-00",
            "nome_infrator": nome,
            "cpf_cnpj_infrator": "00.000.000/0000-00" if empresa else cpf,
            "des_auto_infracao": f"Descrição fictícia da infração, por {nome}, CPF {cpf} ou {CPF_FICTICIO}.",
            "num_latitude_auto": -15.7,
            "num_longitude_auto": -39.0,
        })
    return resposta


@enxugar_json
def _recentes(resposta: dict) -> dict:
    """Só o primeiro auto que traz cada um de ``CAMPOS_RECENTES``."""
    casos = [lambda item, campo=campo: bool(item["attributes"][campo]) for campo in CAMPOS_RECENTES]
    resposta["features"] = primeiros_e(resposta["features"], *casos, primeiros=0)
    return resposta


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    scraper = _PaginaCurta(debug=False)
    capturar_cenarios(scraper, CENARIOS, saida, _ficticio)
    time.sleep(scraper.sleep_time)
    capturar_cenarios(ScraperIbamaAutos(debug=False), RECENTES, saida, lambda corpo: _ficticio(_recentes(corpo)))
    # As grafias já vieram com o primeiro cenário.
    grafias = scraper._municipios[CANAVIEIRAS["municipio"], CANAVIEIRAS["uf"]]
    (saida / "municipio.json").write_bytes(
        json_compacto({"features": [{"attributes": {"municipio": grafia}} for grafia in grafias]})
    )


if __name__ == "__main__":
    main()
