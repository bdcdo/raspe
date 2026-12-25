"""Script ad-hoc para capturar samples das listas de contratações do Senado (API administrativa).

Roda como módulo, da raiz do repositório:
``python -m tests.fixtures.capture.senado_contratacoes [--saida PASTA]``.

Sem ``--saida``, os samples vão para ``tests/senado_contratacoes/samples/<tabela>/`` e
sobrescrevem os commitados. Todos ficam com poucos itens, só de pessoa jurídica: a pessoa
física (CPF com os dígitos do meio ocultos pela API) e o microempreendedor, cujo nome
começa pelo número do CNPJ, ficam de fora. Cenários (capturados em 2026-12-24, com o
total que a API mandou):

- Contratos (``senado_contratos``): ``typical``, vigentes (2.410), com um de mão de obra, um acordo
  e um sem órgão gestor; ``em_renovacao`` (11); ``encerrado`` (6.109), com a ata 423, a primeira das atas;
  ``typical.csv``, os vigentes no CSV.
- Atas (``senado_atas_registro_preco``): ``vigente`` (114); ``typical``, encerradas (599);
  ``typical.csv``, as encerradas no CSV.
- Notas de empenho (``senado_notas_empenho``): ``vigente`` (165); ``typical``, encerradas (3.964);
  ``typical.csv``, as encerradas no CSV.
- Empresas (``senado_empresas_contratadas``): da lista inteira (3.000 linhas), ``typical``, uma
  empresa com um contrato e uma sem nenhum, ``typical.csv``, as mesmas no CSV, e ``repetida``, as duas
  linhas de uma empresa que a API repete; ``single_page``, as de nome ``zurich`` (1).
- Licitações (``senado_licitacoes``): ``typical``, a lista inteira (2.786), com uma sem situação, uma sem
  detalhamentos e uma de registro de preços; ``typical.csv``; ``single_page``, a 16/2018.
- Contratações diretas (``senado_contratacoes_diretas``): ``typical``, as de 2024 (116), com uma nota de
  empenho; ``single_page``, as vigentes de 2024 (29).
- Convocações (``senado_licitacoes_convocacoes``, 13) e credenciamentos
  (``senado_licitacoes_credenciamentos``, 10): ``typical``, os primeiros da lista.

A busca sem resultado responde 404 sem corpo (412 nas contratações diretas), que o teste de
contrato simula.
"""

import json
import re
from collections import Counter
from collections.abc import Callable

from raspe.scrapers.senado_contratacoes import (
    ScraperSenadoAtasRegistroPreco,
    ScraperSenadoContratacoesDiretas,
    ScraperSenadoContratos,
    ScraperSenadoEmpresasContratadas,
    ScraperSenadoLicitacoes,
    ScraperSenadoLicitacoesConvocacoes,
    ScraperSenadoLicitacoesCredenciamentos,
    ScraperSenadoNotasEmpenho,
)
from tests.fixtures.capture._util import capturar_tabela, csv_enxuto, enxugar_json, pasta_saida, primeiros_e

_CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
_NOME_DE_MEI = re.compile(r"\d")

Caso = Callable[[dict], bool]


def _pessoa_juridica(item: dict) -> bool:
    """Diz se o fornecedor, se o item tem um, é pessoa jurídica com CNPJ e não é microempreendedor."""
    fornecedor = item.get("empresa", item)
    cnpj = fornecedor.get("cpf_cnpj", fornecedor.get("cnpjCpfFornecedor"))
    nome = fornecedor.get("nome", fornecedor.get("nomeFornecedor", ""))
    sem_fornecedor = not {"cpf_cnpj", "cnpjCpfFornecedor"} & fornecedor.keys()
    return sem_fornecedor or (bool(_CNPJ.fullmatch(cnpj or "")) and not _NOME_DE_MEI.match(nome))


def _enxuto(*casos: Caso, primeiros: int = 2) -> Callable[[bytes], bytes]:
    """Os primeiros itens de pessoa jurídica e o primeiro de cada caso, com a resposta na mesma forma."""

    @enxugar_json
    def enxugar(resposta: dict | list[dict]) -> dict | list[dict]:
        itens = resposta["data"] if isinstance(resposta, dict) else resposta
        escolhidos = primeiros_e(list(filter(_pessoa_juridica, itens)), *casos, primeiros=primeiros)
        return {**resposta, "data": escolhidos} if isinstance(resposta, dict) else escolhidos

    return enxugar


def _csv_enxuto(ids: list[int]) -> Callable[[bytes], bytes]:
    """As linhas do CSV com estes códigos, os do sample JSON do mesmo cenário."""
    return lambda corpo: csv_enxuto(corpo, lambda linhas: [li for li in linhas if int(li["CODIGO"]) in ids])


def _com_mao_de_obra(item: dict) -> bool:
    return item["ind_mao_de_obra"]


def _acordo(item: dict) -> bool:
    return item["sub_especie"]["sigla"] == "AC"


def _ata_423(item: dict) -> bool:
    """A ata 423 na lista de contratos, para comparar as duas listas."""
    return item["id"] == 10_000_423


def _sem_gestor(item: dict) -> bool:
    return not item["orgaos_gestores"]


def _com_gestor(item: dict) -> bool:
    return bool(item["orgaos_gestores"])


def _com_contrato(empresa: dict) -> bool:
    return len(empresa["contratos"]) == 1


def _sem_contrato(empresa: dict) -> bool:
    return not empresa["contratos"]


def _sem_situacao(licitacao: dict) -> bool:
    return licitacao["situacao"] is None


def _registro_de_preco(licitacao: dict) -> bool:
    return licitacao["registro_preco"]


def _sem_detalhamentos(licitacao: dict) -> bool:
    return not licitacao["detalhamentos"]


def _com_um_detalhamento(licitacao: dict) -> bool:
    return len(licitacao["detalhamentos"]) == 1


def _nota_de_empenho(contratacao: dict) -> bool:
    return contratacao["numeroContratacao"].startswith("NE ")


def _com_termino(contratacao: dict) -> bool:
    return contratacao["terminoVigencia"] is not None and contratacao["especieValor"] is not None


def _serpro(contratacao: dict) -> bool:
    """A contratação 7985, a dos exemplos do schema."""
    return contratacao["idContratacao"] == 7985


@enxugar_json
def _empresa_repetida(resposta: list[dict]) -> list[dict]:
    """As linhas da empresa que a API repete, a de menos contratos."""
    empresas = list(filter(_pessoa_juridica, resposta))
    linhas = Counter(empresa["id"] for empresa in empresas)
    repetidas = [empresa for empresa in empresas if linhas[empresa["id"]] > 1]
    if not repetidas:
        raise RuntimeError("A API não repetiu nenhuma empresa; revise o aviso da tabela e o cenário.")
    menor = min(repetidas, key=lambda empresa: len(empresa["contratos"]))["id"]
    return [empresa for empresa in repetidas if empresa["id"] == menor]


def main() -> None:
    saida = pasta_saida(__file__, __doc__)

    def capturar(classe: type, arquivo: str, params: dict, enxugar: Callable[[bytes], bytes]) -> None:
        capturar_tabela(classe, [(arquivo, params, 1)], saida, enxugar)

    def capturar_com_csv(classe: type, params: dict, enxugar: Callable[[bytes], bytes]) -> None:
        """O cenário ``typical`` em JSON e, com os mesmos itens, em CSV."""
        capturar(classe, "typical.json", params, enxugar)
        itens = json.loads((saida / classe.nome.lower() / "typical.json").read_bytes())
        ids = [item["id"] for item in itens]
        capturar(classe, "typical.csv", {**params, "formato": "csv"}, _csv_enxuto(ids))

    def empresas_enxutas(corpo: bytes) -> bytes:
        """O ``typical`` das empresas; grava também o ``repetida``, da mesma resposta de 14 MB."""
        repetida = saida / ScraperSenadoEmpresasContratadas.nome.lower() / "repetida.json"
        repetida.write_bytes(_empresa_repetida(corpo))
        return _enxuto(_com_contrato, _sem_contrato, primeiros=0)(corpo)

    capturar_com_csv(ScraperSenadoContratos, {"status": "VIGENTE"},
                     _enxuto(_com_mao_de_obra, _acordo, _sem_gestor))
    capturar(ScraperSenadoContratos, "em_renovacao.json", {"status": "EM_RENOVACAO"}, _enxuto(primeiros=1))
    capturar(ScraperSenadoContratos, "encerrado.json", {"status": "ENCERRADO"}, _enxuto(_ata_423, primeiros=1))
    for classe in (ScraperSenadoAtasRegistroPreco, ScraperSenadoNotasEmpenho):
        capturar_com_csv(classe, {"status": "ENCERRADO"}, _enxuto(_com_gestor))
        capturar(classe, "vigente.json", {"status": "VIGENTE"}, _enxuto(primeiros=1))
    capturar_com_csv(ScraperSenadoEmpresasContratadas, {}, empresas_enxutas)
    capturar(ScraperSenadoEmpresasContratadas, "single_page.json", {"nome": "zurich"}, _enxuto(primeiros=1))
    capturar_com_csv(ScraperSenadoLicitacoes, {},
                     _enxuto(_com_um_detalhamento, _sem_situacao, _sem_detalhamentos, _registro_de_preco, primeiros=0))
    capturar(ScraperSenadoLicitacoes, "single_page.json", {"numero": "16/2018"}, _enxuto())
    capturar(ScraperSenadoContratacoesDiretas, "typical.json", {"ano": 2024},
             _enxuto(_nota_de_empenho, _com_termino, _serpro))
    capturar(ScraperSenadoContratacoesDiretas, "single_page.json", {"ano": 2024, "vigentes": True},
             _enxuto(primeiros=1))
    capturar(ScraperSenadoLicitacoesConvocacoes, "typical.json", {}, _enxuto(primeiros=5))
    capturar(ScraperSenadoLicitacoesCredenciamentos, "typical.json", {}, _enxuto(primeiros=3))


if __name__ == "__main__":
    main()
