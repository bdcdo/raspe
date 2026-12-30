"""Script ad-hoc para capturar samples dos pedidos de acesso à informação da CGU (``raspe.scraper("cgu")``).

Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.cgu
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.cgu --saida "$saida"

Baixa pelo cache do raspador, que evita repetir o download numa captura seguinte. O sample guarda o cabeçalho e
poucas linhas, em ZIP e UTF-16, como a CGU publica. **Nenhum dado de solicitante entra nele:** o CSV de
solicitantes não é lido, e nas demais tabelas só passam as colunas de :data:`COPIADAS`, que são categorias do
Fala.BR, e o órgão. As datas mudam de dia, os números viram uma sequência e todo o resto vira texto fictício.
Cenários de 28/12/2026:

- ``Pedidos_csv_2024.zip`` e ``Pedidos_csv_2025.zip`` — 3 pedidos de cada ano, mais os casos de :data:`CENARIOS`.
- ``Recursos_Reclamacoes_csv_2025.zip`` e ``Recursos_Reclamacoes_csv_2026.zip`` — o mesmo, com os recursos.
- ``Arquivos_csv_2015.zip`` e ``Arquivos_csv_2025.zip`` — pedidos e recursos da Busca LAI.
- ``no_results.zip`` — pedidos, só com o cabeçalho.
"""

import csv
import io
import zipfile
from collections.abc import Callable
from pathlib import Path

from raspe.scrapers.cgu import (
    ScraperCGUPedidos,
    ScraperCGUPedidosTextos,
    ScraperCGURecursos,
    ScraperCGURecursosTextos,
    _TabelaCGU,
)
from tests.fixtures.capture._util import pasta_saida, primeiros_e

REGISTROS = 3
#: Colunas que passam como estão: categorias do Fala.BR e nomes de órgãos.
COPIADAS = {
    "Esfera", "OrgaoDestinatario", "OrgaoPedido", "Situacao", "FoiProrrogado", "FoiReencaminhado", "FormaResposta",
    "OrigemSolicitacao", "Decisao", "EspecificacaoDecisao", "PrazoRestricaoAcesso", "Instancia", "TipoRecurso",
    "TipoResposta", "EspecificacaoRecurso", "InformacaoConcedida",
}
#: As demais: coluna -> valor fixo. A coluna que não está aqui nem acima derruba a captura.
FICTICIAS = {
    "UF": "UF fictícia", "Municipio": "Município fictício", "IdSolicitante": "0", "AssuntoPedido": "Assunto fictício",
    "SubAssuntoPedido": "Subassunto fictício", "Tag": "Tag fictícia",
    "DetalhamentoDecisao": "Detalhamento fictício", "DetalhamentoRecurso": "Detalhamento fictício",
    "MotivoNegativaAcesso": 'Motivo fictício', "ResumoSolicitacao": "Resumo fictício",
    # Aspas no começo do campo: o arquivo não as usa para delimitar, e elas são do texto.
    "DetalhamentoSolicitacao": '"Pedido" fictício', "Resposta": "Resposta fictícia",
    "DescRecurso": "Recurso fictício", "RespostaRecurso": "Resposta fictícia",
}
Caso = Callable[[dict], bool]
NEGADO: Caso = lambda linha: linha["Decisao"] == "Acesso Negado" and "Dados pessoais" in linha["EspecificacaoDecisao"]
MOTIVO: Caso = lambda linha: linha["MotivoNegativaAcesso"].strip(" \0") != "" and linha["PrazoRestricaoAcesso"] == "100"
MUNICIPAL: Caso = lambda linha: linha["Esfera"] == "Municipal"
MARCADO: Caso = lambda linha: linha["Tag"].strip() != "" and linha["SubAssuntoPedido"].strip() != ""
DETALHADO: Caso = lambda linha: linha["DetalhamentoDecisao"].strip(" \0") != ""
NA_CGU: Caso = lambda linha: linha["Instancia"] == "CGU" and linha["IdRecursoPrecedente"].strip() != ""
RECURSO_DETALHADO: Caso = lambda linha: linha["DetalhamentoRecurso"].strip(" \0") != ""
RECURSO_MUNICIPAL: Caso = lambda linha: linha["Municipio"].strip() != ""
RECURSO_INDEFERIDO: Caso = lambda linha: linha["TipoResposta"] == "Indeferido"
NAO_CONCEDIDO: Caso = lambda linha: linha["InformacaoConcedida"].startswith("Não foi concedido")
DO_INSS: Caso = lambda linha: linha["OrgaoDestinatario"].startswith("INSS ")

CENARIOS: tuple[tuple[type[_TabelaCGU], int, tuple[Caso, ...]], ...] = (
    (ScraperCGUPedidos, 2024, (NEGADO, MUNICIPAL, MARCADO)),
    (ScraperCGUPedidos, 2025, (NEGADO, MOTIVO, DETALHADO, DO_INSS)),
    (ScraperCGURecursos, 2025, (NA_CGU, RECURSO_DETALHADO, RECURSO_INDEFERIDO, NAO_CONCEDIDO, DO_INSS)),
    (ScraperCGURecursos, 2026, (NA_CGU, RECURSO_MUNICIPAL)),
    (ScraperCGUPedidosTextos, 2015, (NEGADO,)),
    (ScraperCGURecursosTextos, 2015, (NA_CGU,)),
    (ScraperCGUPedidosTextos, 2025, (NEGADO, MOTIVO, DETALHADO, MARCADO, DO_INSS)),
    (
        ScraperCGURecursosTextos, 2025,
        (NA_CGU, RECURSO_DETALHADO, RECURSO_INDEFERIDO, NAO_CONCEDIDO, DO_INSS),
    ),
)


def _ficticia(linha: dict, ordem: int, ano: int) -> dict:
    """Troca tudo o que não é categoria do Fala.BR; a célula vazia fica como está."""
    trocas = {
        **FICTICIAS, "IdPedido": str(1_000_000 + ordem), "ProtocoloPedido": f"{ordem:017d}",
        "IdRecurso": str(2_000_000 + ordem), "IdRecursoPrecedente": "2000001",
        "DataRegistro": f"{ordem:02d}/03/{ano}", "PrazoAtendimento": f"{ordem + 10:02d}/03/{ano}",
        "DataResposta": f"{ordem + 5:02d}/03/{ano}",
    }
    return {
        coluna: valor if coluna in COPIADAS or not valor.strip(" \0") else trocas[coluna]
        for coluna, valor in linha.items()
    }


def _csv(cabecalho: list[str], linhas: list[dict]) -> bytes:
    """O CSV como a CGU o grava: UTF-16, sem aspas, com o fim de linha do Windows."""
    texto = "\r\n".join(";".join(linha) for linha in (cabecalho, *(list(linha.values()) for linha in linhas)))
    return f"{texto}\r\n".encode("utf-16")


def main() -> None:
    saida: Path = pasta_saida(__file__, __doc__, "raspar")
    saida.mkdir(parents=True, exist_ok=True)
    zips: dict[str, dict[str, bytes]] = {}
    for classe, ano, casos in CENARIOS:
        raspador = classe(debug=False)
        arquivo = raspador._publicados()[ano]
        with raspador._abrir(str(raspador._em_cache(arquivo))) as f:
            leitor = csv.DictReader(io.TextIOWrapper(f, "utf-16", newline=""), delimiter=";", quoting=csv.QUOTE_NONE)
            cabecalho = list(leitor.fieldnames or [])
            linhas = primeiros_e(list(leitor), *casos, primeiros=REGISTROS)
        ficticias = [_ficticia(linha, ordem, ano) for ordem, linha in enumerate(linhas, 1)]
        dentro = zips.setdefault(arquivo.url.rsplit("/", 1)[1], {})
        dentro[f"{ano}1227_{raspador.membro}_csv_{ano}.csv"] = _csv(cabecalho, ficticias)
        if classe is ScraperCGUPedidos:
            zips["no_results.zip"] = {f"20251227_Pedidos_csv_{ano}.csv": _csv(cabecalho, [])}
    for nome, membros in zips.items():
        with zipfile.ZipFile(saida / nome, "w", zipfile.ZIP_DEFLATED) as z:
            for membro, corpo in membros.items():
                z.writestr(membro, corpo)


if __name__ == "__main__":
    main()
