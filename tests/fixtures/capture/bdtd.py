"""Script ad-hoc para capturar samples da BDTD (``raspe.bdtd()``).

Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.bdtd
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.bdtd --saida "$saida"

Cenários de 28/12/2026:

- ``page_01.json`` e ``page_02.json`` — ``"ensino jurídico"`` no título (147 trabalhos: 100 + 47).
- ``single_page.json`` — a mesma busca, só as teses de 2004 a 2014 (14 trabalhos).
- ``no_results.json`` — ``pretuguês`` e ``"pesquisa em direito"`` em todos os campos.

O sample guarda, de cada registro, só as chaves que o raspador lê: as demais trazem documentos de autores e
orientadores, até CPF. Os resumos são cortados em ``MAX_RESUMO`` caracteres.
"""

import json

import requests

from raspe.scrapers.bdtd import _COORIENTADOR, _ORIENTADOR, ScraperBDTD
from tests.fixtures.capture._util import capturar_cenarios, json_compacto, pasta_saida

BUSCA = {"pesquisa": '"ensino jurídico"', "campo": "titulo"}
MAX_RESUMO = 300
LIDAS = {
    "id", "format", "title", "author", "publishDate", "instname_str", "instacron_str",
    "dc.publisher.program.fl_str_mv", "topic", "language", "description", "url",
}

# (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = (
    ("page_01.json", BUSCA, 1),
    ("page_02.json", BUSCA, 2),
    ("single_page.json", {**BUSCA, "tipo": "Tese", "ano_inicio": 2004, "ano_fim": 2014}, 1),
    ("no_results.json", {"pesquisa": 'pretuguês "pesquisa em direito"'}, 1),
)


def _so_o_que_se_le(corpo: bytes) -> bytes:
    """Tira de cada registro as chaves que o raspador não lê e corta o resumo."""
    resposta = json.loads(corpo)
    for registro in resposta.get("records", []):
        dados = {
            chave: valor for chave, valor in registro["rawData"].items()
            if chave in LIDAS or _ORIENTADOR.fullmatch(chave) or _COORIENTADOR.fullmatch(chave)
        }
        if dados.get("description"):
            dados["description"] = dados["description"][:MAX_RESUMO]
        registro["rawData"] = dados
    return json_compacto(resposta)


class _ComRetry(ScraperBDTD):
    """O raspador, com o retry também no pedido avulso: o servidor responde 503 de vez em quando."""

    def _set_r(self, query_atual: dict) -> requests.Response:
        enviar = super()._set_r
        return self._com_retry(lambda: enviar(query_atual))


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    capturar_cenarios(_ComRetry(debug=False), CENARIOS, saida, enxugar=_so_o_que_se_le)


if __name__ == "__main__":
    main()
