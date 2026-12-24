"""Cobertura dos endpoints das APIs de Dados Abertos da Câmara e do Senado, legislativa e administrativa (issue #29).

Todo endpoint GET não descontinuado das cópias do Swagger em ``tests/apis/``
precisa estar em um destes lugares:

- numa :class:`raspe.api_scraper.Rota` de uma tabela (a cobertura sai das
  próprias rotas, sem lista à mão), ou em ``FORA_DA_BASE``, atendido por um
  raspador que não usa a base declarativa, com o motivo;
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
from typing import Any, Literal, get_args, get_origin

import pytest
import requests

from raspe.api_scraper import API_CAMARA, API_SENADO, API_SENADO_ADM, APIScraper, Rota
from raspe.schemas.documentacao import descobrir_raspadores
from raspe.scrapers.camara_proposicoes import ScraperCamaraProposicoes
from raspe.scrapers.senado_processos import ScraperSenadoProcessos

PASTA = Path(__file__).parent

# API -> (raiz das rotas, cópia do Swagger, endereço do Swagger ao vivo, prefixo dos caminhos no Swagger).
SWAGGERS = {
    "camara": (API_CAMARA, "swagger-camara.json", "https://dadosabertos.camara.leg.br/api/v2/api-docs", ""),
    "senado": (API_SENADO, "swagger-senado.json", "https://legis.senado.leg.br/dadosabertos/v3/api-docs",
               "/dadosabertos"),
    "senado_adm": (API_SENADO_ADM, "swagger-senado-adm.json", "https://adm.senado.gov.br/adm-dadosabertos/v3/api-docs",
                   "/api/v1"),
}

#: Endereços curtos de /referencias que repetem uma tabela de /referencias/<area>/<tabela>.
_APELIDOS_DE_REFERENCIA = {
    "situacoesDeputado": "deputados/codSituacao",
    "uf": "deputados/siglaUF",
    "situacoesEvento": "eventos/codSituacaoEvento",
    "tiposEvento": "eventos/codTipoEvento",
    "situacoesOrgao": "orgaos/codSituacao",
    "tiposOrgao": "orgaos/codTipoOrgao",
    "situacoesProposicao": "proposicoes/codSituacao",
    "tiposAutor": "proposicoes/codTipoAutor",
    "tiposTramitacao": "proposicoes/codTipoTramitacao",
    "tiposProposicao": "proposicoes/siglaTipo",
}

# Endpoints GET não descontinuados que ficam fora do raspe, com o motivo.
# API administrativa: o recorte de #29 são os gastos e benefícios dos senadores (CEAPS, auxílio-moradia e
# imóveis funcionais, escritórios de apoio). Cada rota JSON tem uma gêmea em CSV, com o mesmo dado.
_ADM_CSV = (
    "/contratacoes/atas_registro_preco/csv",
    "/contratacoes/atas_registro_preco/{id}/acionamentos/csv",
    "/contratacoes/contratos/csv",
    "/contratacoes/contratos/terceirizados/{id}/csv",
    "/contratacoes/contratos/{id}/aditivos/csv",
    "/contratacoes/empresas/csv",
    "/contratacoes/licitacoes/csv",
    "/contratacoes/licitacoes/{id}/detalhamentos/csv",
    "/contratacoes/menores_aprendizes/csv",
    "/contratacoes/notas_empenho/csv",
    "/contratacoes/terceirizados/csv",
    "/contratacoes/{tipoContratacao}/{id}/garantias/csv",
    "/contratacoes/{tipoContratacao}/{id}/itens/csv",
    "/contratacoes/{tipoContratacao}/{id}/pagamentos/csv",
    "/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/documentos_fiscais/csv",
    "/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/empenhos/csv",
    "/senadores/aposentados/csv",
    "/senadores/despesas_ceaps/{ano}/csv",
    "/senadores/quantitativos/senadores/csv",
    "/servidores/horas-extras/{ano}/{mes}/csv",
    "/servidores/pensionistas/csv",
    "/servidores/pensionistas/remuneracoes/{ano}/{mes}/csv",
    "/servidores/quantitativos/cargos-funcoes/csv",
    "/servidores/quantitativos/pessoal/csv",
    "/servidores/remuneracoes/{ano}/{mes}/csv",
    "/servidores/servidores/ativos/csv",
    "/servidores/servidores/comissionados/csv",
    "/servidores/servidores/csv",
    "/servidores/servidores/efetivos/csv",
    "/servidores/servidores/inativos/csv",
    "/supridos/atosConcessao/{ano}/csv",
    "/supridos/empenhos/{ano}/csv",
    "/supridos/movimentacoes/{ano}/csv",
    "/supridos/transacoes/{ano}/csv",
    "/supridos/{ano}/csv",
)
_ADM_SERVIDORES = (
    "/colaboradores/estagiarios",
    "/gestao/diretores-e-coordenadores",
    "/gestao/diretores-e-coordenadores/agrupado",
    "/gestao/quadro-cargos-efetivos",
    "/gestao/quadro-cargos-efetivos/agrupado",
    "/gestao/quadro-funcoes-comissionadas",
    "/servidores",
    "/servidores/aposentados-comissionados",
    "/servidores/aposentados-comissionados/{matricula}",
    "/servidores/aposentados-efetivos",
    "/servidores/aposentados-efetivos/{matricula}",
    "/servidores/cargos",
    "/servidores/cedidos/infraero-para-senado",
    "/servidores/cedidos/para-senado",
    "/servidores/cedidos/pelo-senado",
    "/servidores/exercicio-provisorio",
    "/servidores/exonerados",
    "/servidores/horas-extras/{ano}/{mes}",
    "/servidores/lotacoes",
    "/servidores/pensionistas",
    "/servidores/pensionistas/remuneracoes/{ano}/{mes}",
    "/servidores/previsao-aposentadoria",
    "/servidores/quadro-servidores-estaveis-e-nao-estaveis",
    "/servidores/quantitativos/cargos-funcoes",
    "/servidores/quantitativos/pessoal",
    "/servidores/remuneracoes/{ano}/{mes}",
    "/servidores/servidores",
    "/servidores/servidores/ativos",
    "/servidores/servidores/comissionados",
    "/servidores/servidores/efetivos",
    "/servidores/servidores/inativos",
    "/supridos/atosConcessao/{ano}",
    "/supridos/empenhos/{ano}",
    "/supridos/movimentacoes/{ano}",
    "/supridos/transacoes/{ano}",
    "/supridos/{ano}",
)
_ADM_CONTRATACOES = (
    "/contratacoes/atas_registro_preco",
    "/contratacoes/atas_registro_preco/{id}/acionamentos",
    "/contratacoes/contratacoes-diretas",
    "/contratacoes/contratos",
    "/contratacoes/contratos/terceirizados/{id}",
    "/contratacoes/contratos/{id}/aditivos",
    "/contratacoes/empresas",
    "/contratacoes/licitacoes",
    "/contratacoes/licitacoes/{id}/detalhamentos",
    "/contratacoes/licitacoes/{id}/detalhamentos/{id_detalhamento}",
    "/contratacoes/menores_aprendizes",
    "/contratacoes/notas_empenho",
    "/contratacoes/terceirizados",
    "/contratacoes/{tipoContratacao}/{id}/garantias",
    "/contratacoes/{tipoContratacao}/{id}/itens",
    "/contratacoes/{tipoContratacao}/{id}/pagamentos",
    "/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/documentos_fiscais",
    "/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/empenhos",
    "/licitacoes/convocacoes",
    "/licitacoes/credenciamentos",
)

EXCLUIDOS = {
    ("senado", "/plenario/agenda/atual/iCal"): "calendário iCal, não é tabela",
    **{("senado_adm", caminho): "o mesmo dado da rota JSON gêmea, em CSV" for caminho in _ADM_CSV},
    **{
        ("senado_adm", caminho): (
            "servidores, aposentados e pensionistas do quadro, estagiários, gestão e suprimento de fundos: dados "
            "administrativos que não são dos senadores, fora do recorte de #29"
        )
        for caminho in _ADM_SERVIDORES
    },
    **{
        ("senado_adm", caminho): "contratos, licitações, empresas e empenhos do Senado, fora do recorte de #29"
        for caminho in _ADM_CONTRATACOES
    },
    ("senado_adm", "/senadores"): (
        "senadores em exercício, que senado_senadores já traz da API legislativa; esta só acrescenta o contato do "
        "gabinete e o nome do chefe de gabinete"
    ),
    ("senado_adm", "/api/v2/senadores"): "a mesma lista de /senadores, com links HATEOAS",
    ("senado_adm", "/senadores/{codigoParlamentar}"): "um senador da lista de /senadores",
    ("senado_adm", "/senadores/quantitativos/senadores"): "contagem dos senadores, não é dado por senador",
    ("senado_adm", "/senadores/{codigoParlamentar}/recursos-utilizados"): (
        "resumo anual de um senador (totais por tipo de cota, benefícios e pessoal), fora do recorte de #29"
    ),
    **{
        ("senado_adm", caminho): (
            "ex-senadores aposentados e pensionistas: benefício de quem não exerce mandato, com dados pessoais, fora "
            "do recorte de #29"
        )
        for caminho in (
            "/senadores/aposentados", "/senadores/aposentados-ipc", "/senadores/aposentados-pssc",
            "/senadores/pensionistas-ipc",
        )
    },
    ("senado", "/comissao/reuniao/notas/{codigoReuniao}"): (
        "só diz se a reunião tem notas taquigráficas (S/N) e dá o endereço da página; o texto das notas está em "
        "senado_notas_taquigraficas (/taquigrafia/notas/reuniao)"
    ),
    ("senado", "/comissao/lista/{tipo}"): (
        "subconjunto de senado_comissoes, com menos campos (visto em 2026-12-24: os 16, 2 e 3 colegiados de "
        "permanente, cpi e temporaria estão todos entre os 219 de /comissao/lista/colegiados; orgaos vem vazio)"
    ),
    ("senado", "/comissao/lista/mistas"): (
        "as 5 comissões mistas permanentes, que estão em senado_comissoes, com os detalhes de "
        "senado_comissoes_detalhes aninhados (visto em 2026-12-24)"
    ),
    ("senado", "/composicao/comissao/atual/mista/{codigo}"): (
        "a composição de hoje, que senado_comissoes_mistas_membros dá com o período de hoje (visto em "
        "2026-12-24: os mesmos 12 membros da CCAI)"
    ),
    ("senado", "/composicao/lista/{tipo}"): (
        "a composição atual de todas as comissões do tipo, aninhada por bloco: a de senado_comissoes_membros, "
        "mais as vagas vazias (visto em 2026-12-24: na CAE, os mesmos 52 membros e duas vagas VAGO)"
    ),
    ("senado", "/composicao/lista/cn/{tipo}"): (
        "os detalhes das comissões do Congresso do tipo, no formato de senado_comissoes_detalhes (visto em "
        "2026-12-24: na permanente, a CMO e a CCAI com os mesmos campos e membros por bloco; cpmi e veto vazios)"
    ),
    ("senado", "/composicao/mesaCN"): (
        "o colegiado 1616 (Mesa do Congresso) de senado_comissoes_detalhes, com os mesmos cargos e a composição por "
        "bloco (visto em 2026-12-24)"
    ),
    ("senado", "/composicao/mesaSF"): (
        "o colegiado 2015 (Comissão Diretora) de senado_comissoes_detalhes, com os mesmos 11 cargos e códigos de "
        "parlamentar (visto em 2026-12-24)"
    ),
    ("senado", "/discurso/texto-binario/{codigoPronunciamento}"): (
        "arquivo binário; o texto puro está em senado_discursos_texto"
    ),
    ("senado", "/comissao/reuniao/{sigla}/documento/{tipoDocumento}"): "devolve um link para um documento",
    ("senado", "/comissao/agenda/atual/iCal"): "calendário iCal, não é tabela",
    ("senado", "/comissao/agenda/{dataReferencia}"): (
        "recorte de um dia da agenda por período de senado_reunioes (as 4 reuniões de 28/11/2024 nas duas, visto "
        "em 2026-12-24)"
    ),
    ("senado", "/comissao/agenda/mes/{mesReferencia}"): (
        "recorte de um mês da agenda por período de senado_reunioes (as 83 reuniões de novembro de 2024 nas duas, "
        "visto em 2026-12-24)"
    ),
    ("senado", "/senador/partidos"): (
        "repete composicao/lista/partidos de senado_referencias (os 108 partidos, iguais campo a campo, visto em "
        "2026-12-24)"
    ),
    ("senado", "/plenario/legislatura/{data}"): (
        "a legislatura de uma data, uma linha de plenario/lista/legislaturas de senado_referencias (a 57ª em "
        "19/12/2024, com as mesmas sessões legislativas, visto em 2026-12-24)"
    ),
    ("senado", "/plenario/agenda/dia/{data}"): (
        "recorte de um dia da agenda do mês de senado_sessoes (as 2 sessões de 19/12/2024, iguais campo a campo, "
        "visto em 2026-12-24)"
    ),
    ("senado", "/plenario/agenda/cn/{data}"): (
        "recorte das sessões do Congresso (casa CN) da agenda do mês de senado_sessoes; a mais, só o código e a "
        "sigla do tipo de sessão, que senado_sessoes_detalhes traz (visto em 2026-12-24)"
    ),
    ("senado", "/plenario/agenda/cn/{inicio}/{fim}"): (
        "recorte das sessões do Congresso (casa CN) da agenda do mês de senado_sessoes (as 4 de dezembro de 2024 "
        "nas duas); a mais, só o código e a sigla do tipo de sessão (visto em 2026-12-24)"
    ),
    ("senado", "/plenario/resultado/{data}"): (
        "recorte de um dia do resultado do mês de senado_sessoes_resultados (as 2 sessões de 19/12/2024, iguais "
        "campo a campo, visto em 2026-12-24)"
    ),
    ("senado", "/plenario/resultado/cn/{data}"): (
        "as sessões do Congresso do resultado do mês de senado_sessoes_resultados, em outro formato; o que traz a "
        "mais (o processo e a origem da matéria) está em senado_sessoes_pauta (visto em 2026-12-24)"
    ),
    ("senado", "/plenario/encontro/{codigo}/resultado"): (
        "igual ao encontroRealizado de senado_sessoes_detalhes (a sessão 449578 campo a campo, visto em 2026-12-24)"
    ),
    ("senado", "/plenario/encontro/{codigo}/resumo"): (
        "repete o registro de senado_sessoes_detalhes e traz o login dos operadores do painel (loginOperador, "
        "em parte com 11 dígitos, como CPF; visto em 2026-12-24)"
    ),
    ("senado", "/comissao/cpi/{comissao}/requerimentos"): (
        "sem dados: 200 com corpo vazio nas duas CPIs em atividade (CPIPED, CPIVD) e 400 \"colegiado não "
        "encontrado\" nas encerradas (visto em 2026-12-24)"
    ),
    ("senado", "/senador/lista/legislatura/{legislaturaInicio}/{legislaturaFim}"): (
        "os mesmos senadores que senado_senadores_legislatura com a lista das legislaturas, um registro por "
        "senador (visto em 2026-12-23: de 55 a 57, 474, a união exata das três)"
    ),
    ("senado", "/plenario/votacao/orientacaoBancada/{dataSessao}"): (
        "o mesmo que o período de um dia de senado_orientacoes (visto em 2026-12-23: 10 votações em 10/12/2024 "
        "nas duas rotas)"
    ),
    **{
        ("camara", f"/referencias/{area}"): (
            f"junta num objeto as tabelas de /referencias/{area}/<tabela>, que camara_referencias traz uma a uma"
        )
        for area in ("deputados", "eventos", "orgaos", "proposicoes")
    },
    **{
        ("camara", f"/referencias/{apelido}"): (
            f'as mesmas linhas de camara_referencias(tabela="{tabela}") (visto em 2026-12-23)'
        )
        for apelido, tabela in _APELIDOS_DE_REFERENCIA.items()
    },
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

# Endpoints ainda sem tabela -> fábrica prevista e PR da série (ver CONTRIBUTING.md). Só encolhe.
PENDENTES: dict[tuple[str, str], str] = {
    ("senado_adm", "/senadores/despesas_ceaps/{ano}"): "senado_ceaps (PR 10)",
    ("senado_adm", "/senadores/auxilio-moradia-imoveis-funcionais"): "senado_auxilio_moradia (PR 10)",
    ("senado_adm", "/senadores/escritorios-apoio"): "senado_escritorios_apoio (PR 10)",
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


def _literais(anotacao: Any) -> list[str]:
    """Os valores dos ``Literal`` de uma anotação (``Tabela | list[Tabela]``), sem repetição e em ordem."""
    if get_origin(anotacao) is Literal:
        return list(get_args(anotacao))
    return list(dict.fromkeys(valor for argumento in get_args(anotacao) for valor in _literais(argumento)))


def _caminhos(classe: type[APIScraper], chave: str | None, rota: Rota) -> list[str]:
    """Os caminhos que uma rota atende: o dela, ou um por valor do id, quando o id é um ``Literal`` que
    preenche o caminho por ``padrao_id`` (as tabelas de ``camara_referencias``)."""
    if not rota.padrao_id:
        return [rota.caminho]
    valores = _literais(classe.schema_entrada.model_fields[chave].annotation)
    caminhos = [rota.caminho.format(**re.fullmatch(rota.padrao_id, valor).groupdict()) for valor in valores]
    return caminhos or [rota.caminho]


def das_rotas() -> dict[tuple[str, str], str]:
    """Endpoint -> tabela que o cobre, lido das rotas dos raspadores de :mod:`raspe.scrapers`."""
    apis = {raiz: api for api, (raiz, *_) in SWAGGERS.items()}
    return {
        (apis[classe.api_raiz], normalizar(caminho)): classe.__name__
        for classe in descobrir_raspadores()
        if issubclass(classe, APIScraper)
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
