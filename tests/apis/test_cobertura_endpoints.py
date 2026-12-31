"""Cobertura dos endpoints das APIs da Câmara e do Senado (issue #29) e dos serviços do Olinda, do Banco Central.

Todo endpoint GET não descontinuado das cópias da especificação em ``tests/apis/`` (o Swagger da
Câmara e do Senado, o ``$metadata`` de cada serviço do Olinda)
precisa estar em um destes lugares:

- numa :class:`raspe.api_scraper.Rota` de uma tabela (a cobertura sai das
  próprias rotas, sem lista à mão), ou em ``FORA_DA_BASE``, atendido por um
  raspador que não usa a base declarativa, com o motivo;
- em ``EXCLUIDOS``, com o motivo de ficar fora do raspe;
- em ``PENDENTES``, com o método previsto e o PR da série. A lista só
  encolhe: o endpoint que ganha rota reprova aqui até sair dela, e ninguém
  pode acrescentar um endpoint que já não esteja no Swagger copiado.

Os descontinuados (``deprecated`` no Swagger) ficam fora sozinhos; o Senado
anunciou o desligamento deles para 01/02/2026. O teste ``integration`` compara
a cópia com o Swagger ao vivo: quando ele reprovar, atualize a cópia e as listas.
O passo a passo está no ``CONTRIBUTING.md``.
"""

import json
import re
from functools import cache
from pathlib import Path
from typing import Any, Literal, get_args, get_origin

import pytest
import requests

from raspe.api_scraper import API_CAMARA, API_SENADO, API_SENADO_ADM, APIScraper, Rota
from raspe.schemas.documentacao import descobrir_raspadores
from raspe.scrapers.camara_proposicoes import ScraperCamaraProposicoes
from raspe.scrapers.senado_processos import ScraperSenadoProcessos
from raspe.utils import API_OLINDA

PASTA = Path(__file__).parent


def _olinda(servico: str, versao: str = "v1") -> tuple[str, str, str, str]:
    """A entrada de um serviço do Olinda em ``SWAGGERS``."""
    raiz = f"{API_OLINDA}/{servico}/versao/{versao}/odata"
    return raiz, f"metadata-bcb-{servico}.xml", f"{raiz}/$metadata", ""


# API -> (raiz das rotas, cópia da especificação, endereço dela ao vivo, prefixo dos caminhos).
SWAGGERS = {
    "camara": (API_CAMARA, "swagger-camara.json", "https://dadosabertos.camara.leg.br/api/v2/api-docs", ""),
    "senado": (API_SENADO, "swagger-senado.json", "https://legis.senado.leg.br/dadosabertos/v3/api-docs",
               "/dadosabertos"),
    "senado_adm": (API_SENADO_ADM, "swagger-senado-adm.json", "https://adm.senado.gov.br/adm-dadosabertos/v3/api-docs",
                   "/api"),
    "bcb_juros": _olinda("taxaJuros", "v2"),
    "bcb_penalidades": _olinda("Gepad_QuadroPenalidades"),
    "bcb_quadros_gerais": _olinda("Gepad_QuadrosGeraisInternet"),
    "bcb_multas": _olinda("SGM"),
    "bcb_regimes": _olinda("regimes_especiais"),
    "bcb_autorizacao": _olinda("Processos_Autorizacao"),
    "bcb_tarifas": _olinda("Informes_ListaTarifasPorInstituicaoFinanceira"),
    "bcb_tarifas_por_servico": _olinda("Informes_ListaTarifaPorValores"),
    "bcb_tarifas_valores": _olinda("Informes_ListaValoresDeServicoBancario"),
    "bcb_ouvidorias": _olinda("Informes_Ouvidorias"),
    "bcb_ouvidorias_ranking": _olinda("RankingOuvidorias"),
    "bcb_instituicoes": _olinda("Instituicoes_em_funcionamento"),
    "bcb_entidades": _olinda("BcBase", "v2"),
    "bcb_correspondentes": _olinda("Informes_Correspondentes"),
    "bcb_agencias": _olinda("Informes_Agencias"),
    "bcb_postos": _olinda("Informes_PostosDeAtendimento"),
    "bcb_postos_eletronicos": _olinda("Informes_PostosDeAtendimentoEletronico"),
    "bcb_consorcios_filiais": _olinda("Informes_FiliaisAdministradorasConsorcios"),
}

_GRUPOS_REPETIDOS = "os mesmos 15 grupos de bcb.tarifas_grupos() (visto em 2026-12-31)"

# Endpoints GET não descontinuados que ficam fora do raspe, com o motivo.
# A API administrativa (senado_adm) entra inteira (decisão de 24/12/2026), e nenhuma rota dela pode vir para cá. A rota
# JSON e a gêmea em CSV são uma tabela só, com formato="csv".
EXCLUIDOS = {
    ("senado", "/comissao/agenda/atual/iCal"): (
        "sem amostra: 200 com corpo vazio em 2026-12-25, no recesso (a agenda das comissões em JSON também vem vazia "
        "nos 30 dias seguintes). Entra como SenadoICalScraper, igual a senado.sessoes_proximas(), quando houver reunião"
    ),
    ("senado", "/comissao/cpi/{comissao}/requerimentos"): (
        "sem dados: 200 com corpo vazio nas duas CPIs em atividade (CPIPED, CPIVD) e 400 \"colegiado não "
        "encontrado\" nas encerradas (visto em 2026-12-24)"
    ),
    ("bcb_juros", "/TaxasJurosDiariaPorInicioPeriodo"): (
        "HTTP 500 a toda consulta (visto em 2026-12-27), e o tipo dos registros é o mesmo de /ConsultaUnificada, "
        "que bcb.juros_diarios() usa"
    ),
    ("bcb_tarifas_por_servico", "/GruposConsolidados"): _GRUPOS_REPETIDOS,
    ("bcb_tarifas_valores", "/GruposConsolidados"): _GRUPOS_REPETIDOS,
}

# Endpoints atendidos por raspador fora da base declarativa -> (classe, motivo de ficar fora dela).
FORA_DA_BASE = {
    ("camara", "/proposicoes"): (
        ScraperCamaraProposicoes,
        "busca por termo (pesquisa e termo_busca), paginas e o atalho da data inicial, que a base não tem",
    ),
    ("senado", "/processo"): (
        ScraperSenadoProcessos,
        "busca por termo (pesquisa e termo_busca), paginas e tramitando booleano (S/N na API), que a base não tem",
    ),
}

# Endpoints ainda sem tabela -> método previsto e PR da série (ver CONTRIBUTING.md). Só encolhe.
PENDENTES: dict[tuple[str, str], str] = {}


def normalizar(caminho: str) -> str:
    """Troca o nome de cada parâmetro de caminho por ``{}``: ``/votacoes/{id}`` e ``/votacoes/{codigo}`` são o mesmo.

    A função do Olinda perde os parâmetros: ``/Situacao(numeroPE={id})`` é o ``/Situacao`` da especificação.
    """
    return re.sub(r"\(.*\)$", "", re.sub(r"\{[^}]+\}", "{}", caminho))


def endpoints_do_swagger(swagger: dict, prefixo: str) -> dict[str, bool]:
    """Caminho normalizado (sem o prefixo) de cada GET -> se está descontinuado."""
    return {
        normalizar(caminho.removeprefix(prefixo)): bool(operacoes["get"].get("deprecated"))
        for caminho, operacoes in swagger["paths"].items()
        if "get" in operacoes
    }


def endpoints_da_especificacao(texto: str, api: str) -> dict[str, bool]:
    """Os endpoints da especificação da API: os conjuntos e as funções do ``$metadata`` do Olinda, ou os do Swagger."""
    _, arquivo, _, prefixo = SWAGGERS[api]
    if arquivo.endswith(".xml"):
        # O conjunto de nome com "_" na frente é o que o Olinda cria para a função.
        nomes = re.findall(r'<(?:EntitySet|FunctionImport)\s[^>]*?\bName="([^_"]\w*)"', texto)
        return {f"/{nome}": False for nome in nomes}
    return endpoints_do_swagger(json.loads(texto), prefixo)


@cache
def _copia(api: str) -> dict[str, bool]:
    return endpoints_da_especificacao((PASTA / SWAGGERS[api][1]).read_text(encoding="utf-8"), api)


def ativos() -> set[tuple[str, str]]:
    return {(api, caminho) for api in SWAGGERS for caminho, descontinuado in _copia(api).items() if not descontinuado}


def _literais(anotacao: Any) -> list[str]:
    """Os valores dos ``Literal`` de uma anotação (``Tabela | list[Tabela]``), sem repetição e em ordem."""
    if get_origin(anotacao) is Literal:
        return list(get_args(anotacao))
    return list(dict.fromkeys(valor for argumento in get_args(anotacao) for valor in _literais(argumento)))


def _caminhos(classe: type[APIScraper], chave: str | None, rota: Rota) -> list[str]:
    """Os caminhos que uma rota atende (:attr:`Rota.caminhos`), ou um por valor do id em cada, quando o id é um
    ``Literal`` que preenche o caminho por ``padrao_id`` (as tabelas de ``camara.referencias()``)."""
    caminhos = list(rota.caminhos)
    if not rota.padrao_id:
        return caminhos
    valores = _literais(classe.schema_entrada.model_fields[chave].annotation)
    # Os demais parâmetros do caminho ({ano}, {mes}) ficam como estão.
    outros = {nome: f"{{{nome}}}" for caminho in caminhos for nome in re.findall(r"{(\w+)}", caminho)}
    por_valor = [
        caminho.format(**(outros | re.fullmatch(rota.padrao_id, valor).groupdict()))
        for caminho in caminhos for valor in valores
    ]
    return por_valor or caminhos


def das_rotas() -> dict[tuple[str, str], str]:
    """Endpoint -> tabela que o cobre, lido das rotas dos raspadores de :mod:`raspe.scrapers`.

    A tabela de outra API (Receita Federal) fica de fora: não há cópia do Swagger dela aqui.
    """
    apis = {raiz: api for api, (raiz, *_) in SWAGGERS.items()}
    return {
        (apis[classe.api_raiz], normalizar(caminho)): classe.__name__
        for classe in descobrir_raspadores()
        if issubclass(classe, APIScraper) and classe.api_raiz in apis
        for chave, rota in classe.rotas.items()
        for caminho in _caminhos(classe, chave, rota)
    }


def cobertos() -> dict[tuple[str, str], str]:
    """Endpoint -> tabela que o cobre: as rotas e ``FORA_DA_BASE``."""
    fora = {(api, normalizar(caminho)): classe.__name__ for (api, caminho), (classe, _) in FORA_DA_BASE.items()}
    return {**das_rotas(), **fora}


def _normalizadas(lista: dict[tuple[str, str], str]) -> set[tuple[str, str]]:
    return {(api, normalizar(caminho)) for api, caminho in lista}


def test_todo_endpoint_ativo_tem_tabela_exclusao_ou_pendencia():
    sem_destino = ativos() - set(cobertos()) - _normalizadas(EXCLUIDOS) - _normalizadas(PENDENTES)
    assert not sem_destino, (
        f"endpoints sem tabela, exclusão ou pendência: {sorted(sem_destino)}. Ponha uma Rota numa tabela, ou o "
        "endpoint em EXCLUIDOS (com o motivo) ou em PENDENTES (com o método previsto)."
    )


def test_endpoint_com_tabela_sai_de_pendentes():
    """A lista de pendentes só encolhe: o endpoint que ganhou rota sai dela no mesmo PR."""
    atendidos = _normalizadas(PENDENTES) & set(cobertos())
    assert not atendidos, f"tire de PENDENTES os endpoints que já têm tabela: {sorted(atendidos)}"


def test_listas_e_rotas_apontam_para_endpoints_ativos_do_swagger():
    """Nome errado, endpoint inventado ou descontinuado reprova (pendência nova só se o Swagger copiado a tiver)."""
    for nome, conjunto in [("PENDENTES", _normalizadas(PENDENTES)), ("EXCLUIDOS", _normalizadas(EXCLUIDOS)),
                           ("rotas", set(cobertos()))]:
        fora = conjunto - ativos()
        assert not fora, f"{nome} com endpoints que não são GET ativos no Swagger copiado: {sorted(fora)}"


def test_fora_da_base_aponta_para_raspador_fora_da_base_sem_rota_para_o_endpoint():
    """O raspador de ``FORA_DA_BASE`` existe e não é :class:`APIScraper`; se ganhar rota, sai de lá."""
    for endpoint, (classe, motivo) in FORA_DA_BASE.items():
        assert not issubclass(classe, APIScraper), f"{endpoint}: {classe.__name__} usa a base declarativa"
        assert motivo
    com_rota = _normalizadas(FORA_DA_BASE) & set(das_rotas())
    assert not com_rota, f"tire de FORA_DA_BASE os endpoints que ganharam rota: {sorted(com_rota)}"
    assert not _normalizadas(FORA_DA_BASE) & _normalizadas(EXCLUIDOS)


def test_exclusao_e_pendencia_nao_se_sobrepoem():
    assert not _normalizadas(EXCLUIDOS) & _normalizadas(PENDENTES)


def test_api_administrativa_entra_inteira():
    """Decisão de 24/12/2026: toda rota de ``senado_adm``, também a gêmea em CSV, tem tabela."""
    fora = {caminho for api, caminho in [*EXCLUIDOS, *PENDENTES, *FORA_DA_BASE] if api == "senado_adm"}
    assert not fora
    assert {rota for rota in ativos() if rota[0] == "senado_adm"} <= set(cobertos())


def test_rotas_sao_tabelas_registradas():
    """Garante que a cobertura não passa por vazia: as votações da Câmara estão nas rotas."""
    assert cobertos()[("camara", "/votacoes/{}/votos")] == "ScraperCamaraVotos"


@pytest.mark.integration
@pytest.mark.parametrize("api", list(SWAGGERS))
def test_copia_do_swagger_e_a_do_ar(api):
    """A cópia tem os mesmos GET, e com o mesmo status de descontinuado, que a especificação publicada hoje."""
    _, arquivo, endereco, _ = SWAGGERS[api]
    resposta = requests.get(endereco, timeout=60)
    resposta.raise_for_status()
    assert endpoints_da_especificacao(resposta.text, api) == _copia(api), (
        f"a especificação da API {api} mudou: baixe {endereco} para tests/apis/{arquivo} e revise as listas"
    )
