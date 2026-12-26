"""Script ad-hoc para capturar samples dos discursos e apartes do Senado.

Cobre ``raspe.senado_discursos()``, ``senado_senadores_discursos()``,
``senado_senadores_apartes()``, ``senado_discursos_texto()`` e ``senado_discursos_arquivo()``. Faz requisições reais,
fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.senado_discursos
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.senado_discursos --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/senado_discursos/samples/<fábrica>/`` e
sobrescrevem os commitados. As requisições saem da sessão, da rota e da query dos
próprios raspadores. A API não pagina nem informa total; os totais abaixo são os
registros de cada resposta, em 24/12/2026 (825 é Paulo Paim, 5672 é Alan Rick):

- ``senado_discursos/`` — ``typical`` (25/11/2024: 30, com autores externos, um deles
  estrangeiro), ``deputado`` (29/03/2019: 15, um de deputado), ``sem_resumo``
  (13/03/2019: 23, um sem resumo nem indexação), ``congresso`` (sessões do Congresso em
  maio de 1996: 1); ``no_results``, 01/12/2024 (domingo).
- ``senado_senadores_discursos/`` — ``typical`` (825 em novembro e dezembro de 2023: 21),
  ``aparteantes_lista`` (5672 em 2024: 19, um com aparteantes em lista), ``sem_sessao``
  (senador 70 em 1999: 6, todos sem a sessão plenária); ``no_results``, 825 em 1990.
- ``senado_senadores_apartes/`` — ``typical`` (825 em 2024: 11), ``sem_orador`` (825 em
  novembro de 2019: 14, dois sem orador), ``carreira`` (5672 sem datas: 7);
  ``no_results``, 825 em 1990.
- ``senado_discursos_texto/`` — ``510287.txt`` (de 28/11/2024) e ``452027.txt`` (de 2019,
  com o cabeçalho da taquigrafia) e ``sem_texto.json``, o 404 de 511915 (da sessão do Congresso de 20/12/2024),
  que o pronunciamento sem texto puro dá.
- ``senado_discursos_arquivo/`` (26/12/2026) — ``510287.docx`` e ``188633.rtf`` (de 1996), e
  ``sem_texto.json``, o 404 de 511915 nesta rota, com a mensagem em ``detail``.
"""


from raspe.scrapers.senado_discursos import (
    ScraperSenadoDiscursos,
    ScraperSenadoDiscursosArquivo,
    ScraperSenadoDiscursosTexto,
    ScraperSenadoSenadoresApartes,
    ScraperSenadoSenadoresDiscursos,
)
from tests.fixtures.capture._util import capturar_tabela, dump_response, pasta_saida

PAIM, ALAN_RICK = 825, 5672
SEM_TEXTO = 511915
_1990 = {"data_inicio": "1990-01-01", "data_fim": "1990-12-31"}

# Raspador -> (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = {
    ScraperSenadoDiscursos: (
        ("typical.json", {"data_inicio": "2024-11-25", "data_fim": "2024-11-25"}, 1),
        ("deputado.json", {"data_inicio": "2019-03-29", "data_fim": "2019-03-29"}, 1),
        ("sem_resumo.json", {"data_inicio": "2019-03-13", "data_fim": "2019-03-13"}, 1),
        ("congresso.json", {"sigla_casa": "CN", "data_inicio": "1996-05-01", "data_fim": "1996-05-31"}, 1),
        ("no_results.json", {"data_inicio": "2024-12-01", "data_fim": "2024-12-01"}, 1),
    ),
    ScraperSenadoSenadoresDiscursos: (
        ("typical.json", {"id_senador": PAIM, "data_inicio": "2023-11-01", "data_fim": "2023-12-31"}, 1),
        ("aparteantes_lista.json", {"id_senador": ALAN_RICK, "data_inicio": "2024-01-01", "data_fim": "2024-12-31"}, 1),
        ("sem_sessao.json", {"id_senador": 70, "data_inicio": "1999-01-01", "data_fim": "1999-12-31"}, 1),
        ("no_results.json", {"id_senador": PAIM, **_1990}, 1),
    ),
    ScraperSenadoSenadoresApartes: (
        ("typical.json", {"id_senador": PAIM, "data_inicio": "2024-01-01", "data_fim": "2024-12-31"}, 1),
        ("sem_orador.json", {"id_senador": PAIM, "data_inicio": "2019-11-01", "data_fim": "2019-11-30"}, 1),
        ("carreira.json", {"id_senador": ALAN_RICK}, 1),
        ("no_results.json", {"id_senador": PAIM, **_1990}, 1),
    ),
    ScraperSenadoDiscursosTexto: tuple(
        (f"{codigo}.txt", {"codigo_pronunciamento": codigo}, 1) for codigo in (510287, 452027)
    ),
    ScraperSenadoDiscursosArquivo: tuple(
        (arquivo, {"codigo_pronunciamento": int(arquivo.split(".")[0])}, 1) for arquivo in ("510287.docx", "188633.rtf")
    ),
}


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in CENARIOS.items():
        capturar_tabela(classe, cenarios, saida)
    # O 404 não passa por capturar_cenarios, que só grava resposta 2xx.
    for classe in (ScraperSenadoDiscursosTexto, ScraperSenadoDiscursosArquivo):
        raspador = classe(debug=False)
        query_base = raspador._set_query_base(**raspador._validar_parametros(codigo_pronunciamento=SEM_TEXTO))
        resposta = raspador._set_r(raspador._set_query_atual(query_base, 1))
        print(f"sem_texto.json: HTTP {resposta.status_code}, _find_n_pags={raspador._find_n_pags(resposta)}")
        dump_response(resposta, saida / raspador.nome.lower() / "sem_texto.json")


if __name__ == "__main__":
    main()
