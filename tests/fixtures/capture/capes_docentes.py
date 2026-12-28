"""Script ad-hoc para capturar samples dos docentes da pós-graduação (``raspe.capes_docentes()``).

Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.capes_docentes
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.capes_docentes --saida "$saida"

Baixa três arquivos (uns 140 MB) para uma pasta temporária, porque o cache do raspador já não tem os documentos,
que os samples trazem para testar que são retirados. **Nenhuma pessoa real entra no sample:** de cada linha passam só
as colunas do programa, a categoria, o vínculo e o regime; o resto, da pessoa, vira valor fixo (:data:`FICTICIAS`).
Cenários de 28/12/2026:

- ``catalogo.json`` — os conjuntos de docentes do catálogo, só com o nome, a data e o endereço dos arquivos.
- ``2015.csv``, ``2016.csv`` e ``2024.csv`` — o primeiro vínculo de cada ano e os dos casos de ``CASOS``. Em 2015 o
  cabeçalho tem um espaço antes de ``CD_ENTIDADE_EMEC``; em 2024, falta a coluna que vai só até 2016.
- ``no_results.csv`` — só o cabeçalho de 2016.
"""

import csv
import tempfile
from collections.abc import Callable
from pathlib import Path

from raspe.scrapers.capes_docentes import ScraperCapesDocentes
from tests.fixtures.capture._util import enxugar_json, pasta_saida, primeiros_e

Caso = Callable[[dict], bool]
PERMANENTE_DIREITO: Caso = lambda linha: (
    linha["NM_AREA_AVALIACAO"] == "DIREITO" and linha["DS_CATEGORIA_DOCENTE"] == "PERMANENTE"
    and next(valor for coluna, valor in linha.items() if coluna.strip() == "CD_ENTIDADE_EMEC") != ""
)
VISITANTE_DIREITO: Caso = lambda linha: (
    linha["NM_AREA_AVALIACAO"] == "DIREITO" and linha["DS_CATEGORIA_DOCENTE"] == "VISITANTE"
)
SEM_SIGLA: Caso = lambda linha: linha["SG_IES_TITULACAO"] == ""
# O travessão, que o cp1252 tem e o latin-1 não.
TRAVESSAO: Caso = lambda linha: "–" in linha["NM_ENTIDADE_ENSINO"]
CASOS: dict[int, tuple[Caso, ...]] = {
    2015: (PERMANENTE_DIREITO,),
    2016: (PERMANENTE_DIREITO, VISITANTE_DIREITO, SEM_SIGLA),
    2024: (PERMANENTE_DIREITO, TRAVESSAO),
}
#: Colunas da pessoa -> valor fixo. A célula vazia continua vazia.
FICTICIAS = {
    "TP_DOCUMENTO_DOCENTE": "PASSAPORTE", "NR_DOCUMENTO_DOCENTE": "DOCUMENTO FICTÍCIO",
    "AN_NASCIMENTO_DOCENTE": "1970", "DS_FAIXA_ETARIA": "45 A 49 ANOS",
    "DS_TIPO_NACIONALIDADE_DOCENTE": "BRASILEIRO", "NM_PAIS_NACIONALIDADE_DOCENTE": "BRASIL",
    "CD_CAT_BOLSA_PRODUTIVIDADE": "NA", "IN_DOUTOR": "S", "AN_TITULACAO": "2000", "NM_GRAU_TITULACAO": "DOUTORADO",
    "CD_AREA_BASICA_TITULACAO": "60100001", "NM_AREA_BASICA_TITULACAO": "DIREITO", "SG_IES_TITULACAO": "USP",
    "NM_IES_TITULACAO": "UNIVERSIDADE DE SÃO PAULO", "NM_PAIS_IES_TITULACAO": "BRASIL",
}


def _ficticia(linha: dict, numero: int) -> dict:
    """Troca os dados da pessoa; o primeiro nome tem aspas, para o sample ter um campo com elas."""
    aspas = ' "D\'ÁVILA"' if numero == 1 else ""
    return {
        **linha, **{coluna: valor for coluna, valor in FICTICIAS.items() if linha[coluna]},
        "ID_PESSOA": str(1_000_000 + numero), "NM_DOCENTE": f"DOCENTE FICTÍCIO {numero}{aspas}",
    }


@enxugar_json
def _catalogo_enxuto(resposta: dict) -> dict:
    """O catálogo só com o que o raspador lê e o nome dos arquivos."""
    conjuntos = [
        {
            "title": conjunto["title"],
            "resources": [
                {chave: recurso[chave] for chave in ("name", "url", "last_modified")}
                for recurso in conjunto["resources"]
            ],
        }
        for conjunto in resposta["result"]["results"]
    ]
    return {"success": True, "result": {"count": len(conjuntos), "results": conjuntos}}


class _ArquivoOriginal(ScraperCapesDocentes):
    """O raspador, que guarda o arquivo como veio."""

    def _antes_de_guardar(self, path: str) -> None:
        pass


def _capturar(raspador: ScraperCapesDocentes, saida: Path) -> None:
    """Grava os samples em ``saida``."""
    catalogo = raspador._pedir_catalogo()
    (saida / "catalogo.json").write_bytes(_catalogo_enxuto(catalogo.content))
    publicados = raspador._ler_catalogo(catalogo)

    numero = 0
    for ano, casos in CASOS.items():
        with open(raspador._em_cache(publicados[ano]), encoding=raspador.CODIFICACAO, newline="") as f:
            leitor = csv.DictReader(f, delimiter=";")
            cabecalho = list(leitor.fieldnames or [])
            linhas = primeiros_e(list(leitor), *casos, primeiros=1)
        nomes = {f"{ano}.csv": linhas, **({"no_results.csv": []} if ano == 2016 else {})}
        for nome, registros in nomes.items():
            with open(saida / nome, "w", encoding=raspador.CODIFICACAO, newline="") as f:
                escritor = csv.DictWriter(f, cabecalho, delimiter=";", lineterminator="\r\n")
                escritor.writeheader()
                for linha in registros:
                    numero += 1
                    escritor.writerow(_ficticia(linha, numero))


def main() -> None:
    saida = pasta_saida(__file__, __doc__, "raspar")
    saida.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as pasta:
        _capturar(_ArquivoOriginal(debug=False, pasta_cache=pasta), saida)


if __name__ == "__main__":
    main()
