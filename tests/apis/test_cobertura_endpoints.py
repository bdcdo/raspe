"""Cobertura dos endpoints das APIs de Dados Abertos da Câmara e do Senado (issue #29).

Todo endpoint GET não descontinuado das cópias do Swagger em ``tests/apis/``
precisa estar em um de três lugares:

- numa :class:`raspe.api_scraper.Rota` de uma tabela (a cobertura sai das
  próprias rotas, sem lista à mão);
- em ``EXCLUIDOS``, com o motivo de ficar fora do raspe;
- em ``PENDENTES``, com a fábrica prevista e o PR da série. A lista só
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

import pytest
import requests

from raspe.api_scraper import API_CAMARA, API_SENADO, APIScraper
from raspe.schemas.documentacao import descobrir_raspadores

PASTA = Path(__file__).parent

# API -> (raiz das rotas, cópia do Swagger, endereço do Swagger ao vivo, prefixo dos caminhos no Swagger).
SWAGGERS = {
    "camara": (API_CAMARA, "swagger-camara.json", "https://dadosabertos.camara.leg.br/api/v2/api-docs", ""),
    "senado": (API_SENADO, "swagger-senado.json", "https://legis.senado.leg.br/dadosabertos/v3/api-docs",
               "/dadosabertos"),
}

# Endpoints GET não descontinuados que ficam fora do raspe, com o motivo.
EXCLUIDOS = {
    ("senado", "/plenario/agenda/atual/iCal"): "calendário iCal, não é tabela",
    ("senado", "/discurso/texto-binario/{codigoPronunciamento}"): (
        "arquivo binário; o texto puro está em senado_discursos_texto"
    ),
    ("senado", "/comissao/reuniao/{sigla}/documento/{tipoDocumento}"): "devolve um link para um documento",
    ("senado", "/comissao/agenda/atual/iCal"): "calendário iCal, não é tabela",
}

# Endpoints ainda sem tabela -> fábrica prevista e PR da série (ver CONTRIBUTING.md). Só encolhe.
PENDENTES = {
    ("senado", "/plenario/votacao/orientacaoBancada/{dataInicio}/{dataFim}"): "senado_orientacoes (PR 2)",
    ("senado", "/plenario/votacao/orientacaoBancada/{dataSessao}"): "senado_orientacoes (PR 2)",
    ("senado", "/votacao"): "senado_votacoes (PR 2)",
    ("senado", "/votacaoComissao/comissao/{siglaComissao}"): "senado_votacoes_comissao (PR 2)",
    ("senado", "/votacaoComissao/materia/{sigla}/{numero}/{ano}"): "senado_votacoes_comissao (PR 2)",
    ("senado", "/votacaoComissao/parlamentar/{codigo}"): "senado_votacoes_comissao (PR 2)",
    ("camara", "/deputados"): "camara_deputados (PR 3)",
    ("camara", "/deputados/{id}"): "camara_deputados_detalhes (PR 3)",
    ("camara", "/deputados/{id}/despesas"): "camara_despesas (PR 3)",
    ("camara", "/deputados/{id}/frentes"): "camara_deputados_frentes (PR 3)",
    ("camara", "/deputados/{id}/historico"): "camara_deputados_historico (PR 3)",
    ("camara", "/deputados/{id}/mandatosExternos"): "camara_deputados_mandatos_externos (PR 3)",
    ("camara", "/deputados/{id}/ocupacoes"): "camara_deputados_ocupacoes (PR 3)",
    ("camara", "/deputados/{id}/orgaos"): "camara_deputados_orgaos (PR 3)",
    ("camara", "/deputados/{id}/profissoes"): "camara_deputados_profissoes (PR 3)",
    ("senado", "/senador/afastados"): "senado_senadores (PR 3)",
    ("senado", "/senador/lista/atual"): "senado_senadores (PR 3)",
    ("senado", "/senador/lista/legislatura/{legislaturaInicio}/{legislaturaFim}"): "senado_senadores (PR 3)",
    ("senado", "/senador/lista/legislatura/{legislatura}"): "senado_senadores (PR 3)",
    ("senado", "/senador/{codigo}"): "senado_senadores_detalhes (PR 3)",
    ("senado", "/senador/{codigo}/cargos"): "senado_senadores_cargos (PR 3)",
    ("senado", "/senador/{codigo}/comissoes"): "senado_senadores_comissoes (PR 3)",
    ("senado", "/senador/{codigo}/filiacoes"): "senado_senadores_filiacoes (PR 3)",
    ("senado", "/senador/{codigo}/historicoAcademico"): "senado_senadores_historico_academico (PR 3)",
    ("senado", "/senador/{codigo}/licencas"): "senado_senadores_licencas (PR 3)",
    ("senado", "/senador/{codigo}/mandatos"): "senado_senadores_mandatos (PR 3)",
    ("senado", "/senador/{codigo}/profissao"): "senado_senadores_profissoes (PR 3)",
    ("camara", "/proposicoes"): "camara_proposicoes (existente, sem a base declarativa; PR 4)",
    ("camara", "/proposicoes/{id}"): "camara_proposicoes_detalhes (PR 4)",
    ("camara", "/proposicoes/{id}/autores"): "camara_proposicoes_autores (PR 4)",
    ("camara", "/proposicoes/{id}/relacionadas"): "camara_proposicoes_relacionadas (PR 4)",
    ("camara", "/proposicoes/{id}/temas"): "camara_proposicoes_temas (PR 4)",
    ("camara", "/proposicoes/{id}/tramitacoes"): "camara_proposicoes_tramitacoes (PR 4)",
    ("senado", "/processo"): "senado_processos (existente, sem a base declarativa; PR 5)",
    ("senado", "/processo/documento"): "senado_documentos (PR 5)",
    ("senado", "/processo/emenda"): "senado_emendas (PR 5)",
    ("senado", "/processo/prazo"): "senado_prazos (PR 5)",
    ("senado", "/processo/relatoria"): "senado_relatorias (PR 5)",
    ("senado", "/processo/{id}"): "senado_processos_detalhes (PR 5)",
    ("camara", "/deputados/{id}/discursos"): "camara_discursos (PR 6)",
    ("senado", "/discurso/texto-integral/{codigoPronunciamento}"): "senado_discursos_texto (PR 6)",
    ("senado", "/plenario/lista/discursos/{dataInicio}/{dataFim}"): "senado_discursos (PR 6)",
    ("senado", "/senador/{codigo}/apartes"): "senado_apartes (PR 6)",
    ("senado", "/senador/{codigo}/discursos"): "senado_discursos (PR 6)",
    ("camara", "/orgaos"): "camara_orgaos (PR 7)",
    ("camara", "/orgaos/{id}"): "camara_orgaos_detalhes (PR 7)",
    ("camara", "/orgaos/{id}/membros"): "camara_orgaos_membros (PR 7)",
    ("senado", "/comissao/lista/colegiados"): "senado_comissoes (PR 7)",
    ("senado", "/comissao/lista/mistas"): "senado_comissoes (PR 7)",
    ("senado", "/comissao/lista/{tipo}"): "senado_comissoes (PR 7)",
    ("senado", "/comissao/{codigo}"): "senado_comissoes (PR 7)",
    ("senado", "/composicao/bloco/{codigo}"): "senado_blocos (PR 7)",
    ("senado", "/composicao/comissao/atual/mista/{codigo}"): "senado_comissoes_membros (PR 7)",
    ("senado", "/composicao/comissao/resumida/mista/{codigo}/{dataInicio}/{dataFim}"): (
        "senado_comissoes_membros (PR 7)"
    ),
    ("senado", "/composicao/comissao/{codigo}"): "senado_comissoes_membros (PR 7)",
    ("senado", "/composicao/lideranca"): "senado_liderancas (PR 7)",
    ("senado", "/composicao/lista/blocos"): "senado_blocos (PR 7)",
    ("senado", "/composicao/lista/cn/{tipo}"): "senado_comissoes_membros (PR 7)",
    ("senado", "/composicao/lista/{tipo}"): "senado_comissoes_membros (PR 7)",
    ("senado", "/composicao/mesaCN"): "senado_mesa (PR 7)",
    ("senado", "/composicao/mesaSF"): "senado_mesa (PR 7)",
    ("camara", "/deputados/{id}/eventos"): "camara_eventos (PR 8)",
    ("camara", "/eventos"): "camara_eventos (PR 8)",
    ("camara", "/eventos/{id}"): "camara_eventos_detalhes (PR 8)",
    ("camara", "/eventos/{id}/deputados"): "camara_eventos_deputados (PR 8)",
    ("camara", "/eventos/{id}/orgaos"): "camara_eventos_orgaos (PR 8)",
    ("camara", "/eventos/{id}/pauta"): "camara_eventos_pauta (PR 8)",
    ("camara", "/orgaos/{id}/eventos"): "camara_eventos (PR 8)",
    ("senado", "/comissao/agenda/mes/{mesReferencia}"): "senado_reunioes (PR 8)",
    ("senado", "/comissao/agenda/{dataInicio}/{dataFim}"): "senado_reunioes (PR 8)",
    ("senado", "/comissao/agenda/{dataReferencia}"): "senado_reunioes (PR 8)",
    ("senado", "/comissao/cpi/{comissao}/requerimentos"): "senado_requerimentos_cpi (PR 8)",
    ("senado", "/comissao/reuniao/{codigoReuniao}"): "senado_reunioes (PR 8)",
    ("senado", "/plenario/agenda/cn/{data}"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/agenda/cn/{inicio}/{fim}"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/agenda/dia/{data}"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/agenda/mes/{data}"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/encontro/{codigo}"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/encontro/{codigo}/pauta"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/encontro/{codigo}/resultado"): "senado_resultados_plenario (PR 8)",
    ("senado", "/plenario/encontro/{codigo}/resumo"): "senado_sessoes (PR 8)",
    ("senado", "/plenario/resultado/cn/{data}"): "senado_resultados_plenario (PR 8)",
    ("senado", "/plenario/resultado/mes/{data}"): "senado_resultados_plenario (PR 8)",
    ("senado", "/plenario/resultado/{data}"): "senado_resultados_plenario (PR 8)",
    ("camara", "/blocos"): "camara_blocos (PR 9)",
    ("camara", "/blocos/{id}"): "camara_blocos (PR 9)",
    ("camara", "/blocos/{id}/partidos"): "camara_blocos_partidos (PR 9)",
    ("camara", "/frentes"): "camara_frentes (PR 9)",
    ("camara", "/frentes/{id}"): "camara_frentes_detalhes (PR 9)",
    ("camara", "/frentes/{id}/membros"): "camara_frentes_membros (PR 9)",
    ("camara", "/grupos"): "camara_grupos (PR 9)",
    ("camara", "/grupos/{id}"): "camara_grupos (PR 9)",
    ("camara", "/grupos/{id}/historico"): "camara_grupos_historico (PR 9)",
    ("camara", "/grupos/{id}/membros"): "camara_grupos_membros (PR 9)",
    ("camara", "/legislaturas"): "camara_legislaturas (PR 9)",
    ("camara", "/legislaturas/{id}"): "camara_legislaturas (PR 9)",
    ("camara", "/legislaturas/{id}/lideres"): "camara_lideres (PR 9)",
    ("camara", "/legislaturas/{id}/mesa"): "camara_mesa (PR 9)",
    ("camara", "/partidos"): "camara_partidos (PR 9)",
    ("camara", "/partidos/{id}"): "camara_partidos_detalhes (PR 9)",
    ("camara", "/partidos/{id}/lideres"): "camara_lideres (PR 9)",
    ("camara", "/partidos/{id}/membros"): "camara_partidos_membros (PR 9)",
    ("camara", "/referencias/deputados"): "camara_referencias (PR 9)",
    ("camara", "/referencias/deputados/codSituacao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/deputados/codTipoProfissao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/deputados/siglaUF"): "camara_referencias (PR 9)",
    ("camara", "/referencias/deputados/tipoDespesa"): "camara_referencias (PR 9)",
    ("camara", "/referencias/eventos"): "camara_referencias (PR 9)",
    ("camara", "/referencias/eventos/codSituacaoEvento"): "camara_referencias (PR 9)",
    ("camara", "/referencias/eventos/codTipoEvento"): "camara_referencias (PR 9)",
    ("camara", "/referencias/orgaos"): "camara_referencias (PR 9)",
    ("camara", "/referencias/orgaos/codSituacao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/orgaos/codTipoOrgao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/proposicoes"): "camara_referencias (PR 9)",
    ("camara", "/referencias/proposicoes/codSituacao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/proposicoes/codTema"): "camara_referencias (PR 9)",
    ("camara", "/referencias/proposicoes/codTipoAutor"): "camara_referencias (PR 9)",
    ("camara", "/referencias/proposicoes/codTipoTramitacao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/proposicoes/siglaTipo"): "camara_referencias (PR 9)",
    ("camara", "/referencias/situacoesDeputado"): "camara_referencias (PR 9)",
    ("camara", "/referencias/situacoesEvento"): "camara_referencias (PR 9)",
    ("camara", "/referencias/situacoesOrgao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/situacoesProposicao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/tiposAutor"): "camara_referencias (PR 9)",
    ("camara", "/referencias/tiposEvento"): "camara_referencias (PR 9)",
    ("camara", "/referencias/tiposOrgao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/tiposProposicao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/tiposTramitacao"): "camara_referencias (PR 9)",
    ("camara", "/referencias/uf"): "camara_referencias (PR 9)",
    ("senado", "/comissao/lista/tiposColegiado"): "senado_referencias (PR 9)",
    ("senado", "/composicao/lideranca/tipos"): "senado_referencias (PR 9)",
    ("senado", "/composicao/lideranca/tipos-unidade"): "senado_referencias (PR 9)",
    ("senado", "/composicao/lista/partidos"): "senado_referencias (PR 9)",
    ("senado", "/composicao/lista/tiposCargo"): "senado_referencias (PR 9)",
    ("senado", "/legislacao/classes"): "senado_referencias (PR 9)",
    ("senado", "/legislacao/tiposNorma"): "senado_referencias (PR 9)",
    ("senado", "/legislacao/tiposPublicacao"): "senado_referencias (PR 9)",
    ("senado", "/legislacao/tiposVide"): "senado_referencias (PR 9)",
    ("senado", "/legislacao/tiposdeclaracao/detalhe"): "senado_referencias (PR 9)",
    ("senado", "/plenario/legislatura/{data}"): "senado_referencias (PR 9)",
    ("senado", "/plenario/lista/legislaturas"): "senado_referencias (PR 9)",
    ("senado", "/plenario/lista/tiposComparecimento"): "senado_referencias (PR 9)",
    ("senado", "/plenario/tiposSessao"): "senado_referencias (PR 9)",
    ("senado", "/processo/assuntos"): "senado_referencias (PR 9)",
    ("senado", "/processo/classes"): "senado_referencias (PR 9)",
    ("senado", "/processo/destinos"): "senado_referencias (PR 9)",
    ("senado", "/processo/documento/tipos"): "senado_referencias (PR 9)",
    ("senado", "/processo/documento/tipos-conteudo"): "senado_referencias (PR 9)",
    ("senado", "/processo/entes"): "senado_referencias (PR 9)",
    ("senado", "/processo/prazo/tipos"): "senado_referencias (PR 9)",
    ("senado", "/processo/siglas"): "senado_referencias (PR 9)",
    ("senado", "/processo/tipos-atualizacao"): "senado_referencias (PR 9)",
    ("senado", "/processo/tipos-autor"): "senado_referencias (PR 9)",
    ("senado", "/processo/tipos-decisao"): "senado_referencias (PR 9)",
    ("senado", "/processo/tipos-situacao"): "senado_referencias (PR 9)",
    ("senado", "/senador/lista/tiposUsoPalavra"): "senado_referencias (PR 9)",
    ("senado", "/senador/partidos"): "senado_referencias (PR 9)",
    ("senado", "/autor/lista/atual"): "senado_autores (PR 10)",
    ("senado", "/comissao/reuniao/notas/{codigoReuniao}"): "senado_notas_taquigraficas (PR 10)",
    ("senado", "/legislacao/lista"): "senado_normas (PR 10)",
    ("senado", "/legislacao/termos"): "senado_termos (PR 10)",
    ("senado", "/legislacao/urn"): "senado_normas_detalhes (PR 10)",
    ("senado", "/legislacao/{codigo}"): "senado_normas_detalhes (PR 10)",
    ("senado", "/legislacao/{tipo}/{numdata}/{anoseq}"): "senado_normas_detalhes (PR 10)",
    ("senado", "/materia/distribuicao/autoria"): "senado_distribuicao_autoria (PR 10)",
    ("senado", "/materia/distribuicao/autoria/{siglaComissao}"): "senado_distribuicao_autoria (PR 10)",
    ("senado", "/materia/distribuicao/relatoria/{sigla}"): "senado_distribuicao_relatoria (PR 10)",
    ("senado", "/materia/lista/tramitacao"): "senado_processos_em_tramitacao (PR 10)",
    ("senado", "/materia/vetos/antesrcn"): "senado_vetos (PR 10)",
    ("senado", "/materia/vetos/aposrcn"): "senado_vetos (PR 10)",
    ("senado", "/materia/vetos/encerrados"): "senado_vetos (PR 10)",
    ("senado", "/materia/vetos/{ano}"): "senado_vetos (PR 10)",
    ("senado", "/orcamento/lista"): "senado_orcamento_lotes (PR 10)",
    ("senado", "/orcamento/oficios"): "senado_orcamento_oficios (PR 10)",
    ("senado", "/orcamento/oficios/{numeroSedol}"): "senado_orcamento_oficios (PR 10)",
    ("senado", "/plenario/resultado/veto/dispositivo/{codigo}"): "senado_vetos (PR 10)",
    ("senado", "/plenario/resultado/veto/materia/{codigo}"): "senado_vetos (PR 10)",
    ("senado", "/plenario/resultado/veto/{codigo}"): "senado_vetos (PR 10)",
    ("senado", "/taquigrafia/notas/reuniao/{idReuniao}"): "senado_notas_taquigraficas (PR 10)",
    ("senado", "/taquigrafia/notas/sessao/{idSessao}"): "senado_notas_taquigraficas (PR 10)",
    ("senado", "/taquigrafia/videos/reuniao/{idReuniao}"): "senado_videos (PR 10)",
    ("senado", "/taquigrafia/videos/sessao/{idSessao}"): "senado_videos (PR 10)",
}


def normalizar(caminho: str) -> str:
    """Troca o nome de cada parâmetro de caminho por ``{}``: ``/votacoes/{id}`` e ``/votacoes/{codigo}`` são o mesmo."""
    return re.sub(r"\{[^}]+\}", "{}", caminho)


def endpoints_do_swagger(swagger: dict, prefixo: str) -> dict[str, bool]:
    """Caminho normalizado (sem o prefixo) de cada GET -> se está descontinuado."""
    return {
        normalizar(caminho.removeprefix(prefixo)): bool(operacoes["get"].get("deprecated"))
        for caminho, operacoes in swagger["paths"].items()
        if "get" in operacoes
    }


@cache
def _copia(api: str) -> dict[str, bool]:
    _, arquivo, _, prefixo = SWAGGERS[api]
    return endpoints_do_swagger(json.loads((PASTA / arquivo).read_text(encoding="utf-8")), prefixo)


def ativos() -> set[tuple[str, str]]:
    return {(api, caminho) for api in SWAGGERS for caminho, descontinuado in _copia(api).items() if not descontinuado}


def cobertos() -> dict[tuple[str, str], str]:
    """Endpoint -> tabela que o cobre, lido das rotas dos raspadores de :mod:`raspe.scrapers`."""
    apis = {raiz: api for api, (raiz, *_) in SWAGGERS.items()}
    return {
        (apis[classe.api_raiz], normalizar(rota.caminho)): classe.__name__
        for classe in descobrir_raspadores()
        if issubclass(classe, APIScraper)
        for rota in classe.rotas.values()
    }


def _normalizadas(lista: dict[tuple[str, str], str]) -> set[tuple[str, str]]:
    return {(api, normalizar(caminho)) for api, caminho in lista}


def test_todo_endpoint_ativo_tem_tabela_exclusao_ou_pendencia():
    sem_destino = ativos() - set(cobertos()) - _normalizadas(EXCLUIDOS) - _normalizadas(PENDENTES)
    assert not sem_destino, (
        f"endpoints sem tabela, exclusão ou pendência: {sorted(sem_destino)}. Ponha uma Rota numa tabela, ou o "
        "endpoint em EXCLUIDOS (com o motivo) ou em PENDENTES (com a fábrica prevista)."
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


def test_exclusao_e_pendencia_nao_se_sobrepoem():
    assert not _normalizadas(EXCLUIDOS) & _normalizadas(PENDENTES)


def test_rotas_sao_tabelas_registradas():
    """Garante que a cobertura não passa por vazia: as votações da Câmara estão nas rotas."""
    assert cobertos()[("camara", "/votacoes/{}/votos")] == "ScraperCamaraVotos"


@pytest.mark.integration
@pytest.mark.parametrize("api", list(SWAGGERS))
def test_copia_do_swagger_e_a_do_ar(api):
    """A cópia tem os mesmos GET, e com o mesmo status de descontinuado, que o Swagger publicado hoje."""
    _, _, endereco, prefixo = SWAGGERS[api]
    resposta = requests.get(endereco, timeout=60)
    resposta.raise_for_status()
    assert endpoints_do_swagger(resposta.json(), prefixo) == _copia(api), (
        f"o Swagger da API {api} mudou: baixe {endereco} para tests/apis/{SWAGGERS[api][1]} e revise as listas"
    )
