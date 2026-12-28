"""Script ad-hoc para capturar samples dos microdados do INPI (``raspe.inpi_*()``).

Faz requisições reais, fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.inpi
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.inpi --saida "$saida"

Baixa todas as tabelas de patentes e de marcas (uns 490 MB) para uma pasta temporária, porque o cache do raspador já
não tem os documentos mascarados, que os samples trazem para testar que são retirados. **Nenhuma pessoa, título ou
pedido real entra no sample:** passam os códigos, as siglas e as descrições do INPI, e o resto vira valor fictício.
Cenários de 28/12/2026, na versão 12 da base:

- ``pagina.html`` — o trecho da página da BADEPI com a versão e os endereços.
- ``badepiv12_ptn.zip`` e ``badepiv12_mrc.zip`` — os dois primeiros registros de cada tabela e os dos casos de
  :data:`TABELAS`, na codificação original.
- ``no_results.zip`` — as tabelas de patentes, só com o cabeçalho.
"""

import csv
import io
import re
import tempfile
import zipfile
from collections.abc import Callable, Iterable
from pathlib import Path

from bs4 import BeautifulSoup

from raspe.scrapers.inpi import (
    ScraperINPIMarcas,
    ScraperINPIMarcasClasses,
    ScraperINPIMarcasDepositantes,
    ScraperINPIMarcasDespachos,
    ScraperINPIPatentes,
    ScraperINPIPatentesDepositantes,
    ScraperINPIPatentesDespachos,
    ScraperINPIPatentesInventores,
    ScraperINPIPatentesIPC,
    ScraperINPIPatentesPCT,
    ScraperINPIPatentesPrioridades,
    _TabelaBADEPI,
)
from tests.fixtures.capture._util import pasta_saida

Caso = Callable[[dict], bool]
PRIMEIROS = 2


def _igual(coluna: str, valor: str) -> Caso:
    return lambda linha: linha[coluna].strip() == valor


def _titulo_com(trecho: str) -> Caso:
    return lambda linha: any(trecho in valor for coluna, valor in linha.items() if coluna.startswith("NM_TITULO"))


FISICA: Caso = lambda linha: linha["CD_TIPO_PFPJ"] == "F" and "*" in linha["NO_CNPJ_CPF"]
JURIDICA: Caso = lambda linha: (
    linha["CD_TIPO_PFPJ"] == "J" and linha["NO_CNPJ_CPF"].isdigit() and linha["CD_UF_PFPJ"] == "SP"
)
JURIDICA_COM_CPF: Caso = lambda linha: linha["CD_TIPO_PFPJ"] == "J" and "*" in linha["NO_CNPJ_CPF"]
SO_ZEROS: Caso = _igual("NO_CNPJ_CPF", "0" * 14)
RESIDENTE: Caso = lambda linha: linha["CD_UF_PFPJ"] == "SP" and "*" in linha["NO_CNPJ_CPF"]

TABELAS: dict[type[_TabelaBADEPI], tuple[Caso, ...]] = {
    ScraperINPIPatentes: (
        _igual("ANO", "2003"), _igual("ANO", "2013"), _titulo_com(";"), _titulo_com('"'), _titulo_com("\n"),
        _titulo_com("“"), _igual("NM_TITULO_PATENTE", ""),
    ),
    ScraperINPIPatentesDepositantes: (FISICA, JURIDICA, JURIDICA_COM_CPF, SO_ZEROS),
    ScraperINPIPatentesInventores: (RESIDENTE, _igual("CD_ANONIMA", "S")),
    ScraperINPIPatentesDespachos: (
        _igual("CD_DESPACH_RPI", "16.1"), _igual("DS_TIPO_DESPACH", "Arquivamento - Art.86 da LPI"),
    ),
    ScraperINPIPatentesIPC: (_igual("CD_CLASSIF", "A61K 8/18"), _igual("CD_CLASSIF", "")),
    ScraperINPIPatentesPCT: (_igual("DT_OMPI", ""),),
    ScraperINPIPatentesPrioridades: (),
    ScraperINPIMarcas: (
        _igual("ANO", "2003"), _igual("TP_ENTRADA", "T"), _igual("DS_NATUREZ_MARCA", "Marca de Serviço"),
        _igual("CD_APRESEN_MARCA", "D"),
        _igual("NM_TITULO_MARCA", ""), _titulo_com("\n"),
    ),
    ScraperINPIMarcasDepositantes: (FISICA, JURIDICA, _igual("NO_ORDEM", ""), _igual("NO_ORDEM", "2")),
    ScraperINPIMarcasDespachos: (_igual("CD_DESPACH_RPI", "IPAS158"),),
    ScraperINPIMarcasClasses: (lambda linha: linha["CD_CLASSE_NICE"] == "41" and linha["REV_CLASSE_NICE"] == "11"
                               and linha["ST_CLASSE_NICE"] == "Y",),
}


def _escolher(linhas: Iterable[dict], casos: tuple[Caso, ...]) -> list[dict]:
    """As primeiras linhas e a primeira de cada caso, sem guardar as demais: há tabela com 1 GB."""
    faltam = list(casos)
    escolhidas: list[dict] = []
    for i, linha in enumerate(linhas):
        achados = [caso for caso in faltam if caso(linha)]
        if i < PRIMEIROS or achados:
            escolhidas.append(linha)
        faltam = [caso for caso in faltam if caso not in achados]
        if i >= PRIMEIROS and not faltam:
            break
    if faltam:
        raise RuntimeError(f"{len(faltam)} casos não aparecem na tabela; revise os cenários.")
    return escolhidas


def _titulo(original: str, n: int, marca: bool) -> str:
    """Um título fictício com os caracteres do original que o CSV trata de modo especial."""
    partes = {
        ";": "; COM PONTO E VÍRGULA", '"': ' "COM ASPAS"', "\n": " \nSEGUNDA LINHA", "“": " “COM ASPAS CURVAS”",
    }
    nome = "MARCA FICTÍCIA" if marca else "FILTRO FICTÍCIO"
    return f"{nome} {n}" + "".join(parte for sinal, parte in partes.items() if sinal in original)


def _documento(original: str) -> str:
    """A mesma forma do documento, sem o número."""
    if "*" in original:
        return "***000000**"
    return "11222333000181" if original.strip("0") else original


def _ficticia(linha: dict, pedidos: dict[str, int], n: int) -> dict:
    """Troca o que identifica pessoa, título ou pedido; a célula vazia continua vazia."""
    pedido = linha["NO_PEDIDO"]
    ordem = pedidos.setdefault(pedido, len(pedidos) + 1)
    marca = len(pedido.strip()) == 9 and pedido.strip().isdigit()
    novo = f"{900_000_000 + ordem}" if marca else (
        f"PI{300_000 + ordem:07d}" if pedido[0].isalpha() else f"102012{ordem:06d}"
    )
    trocas = {"NO_PEDIDO": novo.ljust(len(pedido)), "NO_RPI": "2000", "DT_PUBLICACAO": "2010-03-02 00:00:00.000",
              "NM_COMPLET_PFPJ": f"PESSOA FICTÍCIA {n}", "NM_CIDADE_PFPJ": "São Paulo", "CD_IBGE_CIDADE": "3550308",
              "NO_PCT": f"BR2010{n:06d}", "DT_PCT": "2010-03-02 00:00:00.000", "CD_OMPI": f"2010/{n:06d}   ",
              "DT_OMPI": "2010-09-02 00:00:00.000", "NO_PEDIDO_ORIGEM": f"10/{n:06d}",
              "DT_PEDIDO_ORIGEM": f"10/{n:06d}".ljust(20)}
    if ano := linha.get("ANO"):
        trocas |= {nome: f"{ano}-03-01 17:00:00.000" for nome in ("DT_ENTRADA_INPI", "DT_DEPOSITO")}
    if documento := linha.get("NO_CNPJ_CPF"):
        trocas["NO_CNPJ_CPF"] = _documento(documento)
    for nome in linha:
        if nome.startswith("NM_TITULO"):
            trocas[nome] = _titulo(linha[nome], n, marca)
    return {nome: trocas.get(nome, valor) if valor else valor for nome, valor in linha.items()}


def _csv(cabecalho: list[str], linhas: list[dict], codificacao: str) -> bytes:
    """O CSV como o INPI o grava: ``;``, aspas só onde precisa e o fim de linha do Windows."""
    texto = io.StringIO(newline="")
    escritor = csv.DictWriter(texto, cabecalho, delimiter=";", lineterminator="\r\n")
    escritor.writeheader()
    escritor.writerows(linhas)
    return texto.getvalue().encode(codificacao)


def _pagina(html: bytes) -> str:
    """Só o texto da versão e os endereços da página da BADEPI."""
    soup = BeautifulSoup(html, "html.parser")
    versao = next(p for p in soup.find_all("p") if "em sua versão" in p.get_text())
    links = soup.find_all("a", href=re.compile("inpidrive"))
    itens = "\n".join(f'<a class="external-link" href="{a["href"]}">{a.get_text()}</a>' for a in links)
    return f"<html><body>\n<p>{versao.get_text()}</p>\n<p>{itens}</p>\n</body></html>\n"


def main() -> None:
    saida: Path = pasta_saida(__file__, __doc__, "raspar")
    saida.mkdir(parents=True, exist_ok=True)
    pagina = ScraperINPIPatentes(debug=False)._pedir_pagina().content
    (saida / "pagina.html").write_text(_pagina(pagina), encoding="utf-8")

    zips: dict[str, dict[str, bytes]] = {}
    for classe, casos in TABELAS.items():
        raspador = classe(debug=False)
        arquivo, = raspador._ler_pagina(pagina).values()
        with tempfile.TemporaryDirectory() as pasta:
            baixado = f"{pasta}/tabela.zip"
            raspador._baixar(arquivo.url, baixado, raspador.DICA_404)
            with zipfile.ZipFile(baixado) as z:
                nome = raspador._membro(z).filename
            with io.TextIOWrapper(raspador._abrir(baixado), raspador.CODIFICACAO, newline="") as f:
                leitor = csv.DictReader(f, delimiter=";")
                cabecalho = list(leitor.fieldnames or [])
                linhas = _escolher(leitor, casos)
        pedidos: dict[str, int] = {}
        ficticias = [_ficticia(linha, pedidos, n) for n, linha in enumerate(linhas, 1)]
        zips.setdefault(nome.split("_")[1], {})[nome] = _csv(cabecalho, ficticias, raspador.CODIFICACAO)
        if raspador.ativo == "Patentes":
            zips.setdefault("vazio", {})[nome] = _csv(cabecalho, [], raspador.CODIFICACAO)
    for ativo, membros in zips.items():
        destino = saida / ("no_results.zip" if ativo == "vazio" else f"badepiv12_{ativo}.zip")
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
            for nome, corpo in membros.items():
                z.writestr(nome, corpo)


if __name__ == "__main__":
    main()
