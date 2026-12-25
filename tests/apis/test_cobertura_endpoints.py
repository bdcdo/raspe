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
                   "/api"),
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
# API administrativa: entra inteira (decisão de 24/12/2026), um grupo por PR da série de #29. Até lá, as rotas
# que faltam ficam aqui. Cada rota JSON tem uma gêmea em CSV, que entra como formato="csv" da tabela JSON (a da
# CEAPS já é a de senado_ceaps).
_ADM_CSV = (
    "/v1/contratacoes/atas_registro_preco/csv",
    "/v1/contratacoes/atas_registro_preco/{id}/acionamentos/csv",
    "/v1/contratacoes/contratos/csv",
    "/v1/contratacoes/contratos/terceirizados/{id}/csv",
    "/v1/contratacoes/contratos/{id}/aditivos/csv",
    "/v1/contratacoes/empresas/csv",
    "/v1/contratacoes/licitacoes/csv",
    "/v1/contratacoes/licitacoes/{id}/detalhamentos/csv",
    "/v1/contratacoes/menores_aprendizes/csv",
    "/v1/contratacoes/notas_empenho/csv",
    "/v1/contratacoes/terceirizados/csv",
    "/v1/contratacoes/{tipoContratacao}/{id}/garantias/csv",
    "/v1/contratacoes/{tipoContratacao}/{id}/itens/csv",
    "/v1/contratacoes/{tipoContratacao}/{id}/pagamentos/csv",
    "/v1/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/documentos_fiscais/csv",
    "/v1/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/empenhos/csv",
    "/v1/senadores/aposentados/csv",
    "/v1/senadores/quantitativos/senadores/csv",
    "/v1/servidores/horas-extras/{ano}/{mes}/csv",
    "/v1/servidores/pensionistas/csv",
    "/v1/servidores/pensionistas/remuneracoes/{ano}/{mes}/csv",
    "/v1/servidores/quantitativos/cargos-funcoes/csv",
    "/v1/servidores/quantitativos/pessoal/csv",
    "/v1/servidores/remuneracoes/{ano}/{mes}/csv",
    "/v1/servidores/servidores/ativos/csv",
    "/v1/servidores/servidores/comissionados/csv",
    "/v1/servidores/servidores/csv",
    "/v1/servidores/servidores/efetivos/csv",
    "/v1/servidores/servidores/inativos/csv",
    "/v1/supridos/atosConcessao/{ano}/csv",
    "/v1/supridos/empenhos/{ano}/csv",
    "/v1/supridos/movimentacoes/{ano}/csv",
    "/v1/supridos/transacoes/{ano}/csv",
    "/v1/supridos/{ano}/csv",
)
_ADM_SERVIDORES = (
    "/v1/colaboradores/estagiarios",
    "/v1/gestao/diretores-e-coordenadores",
    "/v1/gestao/diretores-e-coordenadores/agrupado",
    "/v1/gestao/quadro-cargos-efetivos",
    "/v1/gestao/quadro-cargos-efetivos/agrupado",
    "/v1/gestao/quadro-funcoes-comissionadas",
    "/v1/servidores",
    "/v1/servidores/aposentados-comissionados",
    "/v1/servidores/aposentados-comissionados/{matricula}",
    "/v1/servidores/aposentados-efetivos",
    "/v1/servidores/aposentados-efetivos/{matricula}",
    "/v1/servidores/cargos",
    "/v1/servidores/cedidos/infraero-para-senado",
    "/v1/servidores/cedidos/para-senado",
    "/v1/servidores/cedidos/pelo-senado",
    "/v1/servidores/exercicio-provisorio",
    "/v1/servidores/exonerados",
    "/v1/servidores/horas-extras/{ano}/{mes}",
    "/v1/servidores/lotacoes",
    "/v1/servidores/pensionistas",
    "/v1/servidores/pensionistas/remuneracoes/{ano}/{mes}",
    "/v1/servidores/previsao-aposentadoria",
    "/v1/servidores/quadro-servidores-estaveis-e-nao-estaveis",
    "/v1/servidores/quantitativos/cargos-funcoes",
    "/v1/servidores/quantitativos/pessoal",
    "/v1/servidores/remuneracoes/{ano}/{mes}",
    "/v1/servidores/servidores",
    "/v1/servidores/servidores/ativos",
    "/v1/servidores/servidores/comissionados",
    "/v1/servidores/servidores/efetivos",
    "/v1/servidores/servidores/inativos",
    "/v1/supridos/atosConcessao/{ano}",
    "/v1/supridos/empenhos/{ano}",
    "/v1/supridos/movimentacoes/{ano}",
    "/v1/supridos/transacoes/{ano}",
    "/v1/supridos/{ano}",
)
_ADM_CONTRATACOES = (
    "/v1/contratacoes/atas_registro_preco",
    "/v1/contratacoes/atas_registro_preco/{id}/acionamentos",
    "/v1/contratacoes/contratacoes-diretas",
    "/v1/contratacoes/contratos",
    "/v1/contratacoes/contratos/terceirizados/{id}",
    "/v1/contratacoes/contratos/{id}/aditivos",
    "/v1/contratacoes/empresas",
    "/v1/contratacoes/licitacoes",
    "/v1/contratacoes/licitacoes/{id}/detalhamentos",
    "/v1/contratacoes/licitacoes/{id}/detalhamentos/{id_detalhamento}",
    "/v1/contratacoes/menores_aprendizes",
    "/v1/contratacoes/notas_empenho",
    "/v1/contratacoes/terceirizados",
    "/v1/contratacoes/{tipoContratacao}/{id}/garantias",
    "/v1/contratacoes/{tipoContratacao}/{id}/itens",
    "/v1/contratacoes/{tipoContratacao}/{id}/pagamentos",
    "/v1/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/documentos_fiscais",
    "/v1/contratacoes/{tipoContratacao}/{id}/pagamentos/{id_pagamento}/empenhos",
    "/v1/licitacoes/convocacoes",
    "/v1/licitacoes/credenciamentos",
)

EXCLUIDOS = {
    ("senado", "/plenario/agenda/atual/iCal"): "calendário iCal, não é tabela",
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
    **{
        ("senado_adm", caminho): (
            "o mesmo dado da rota JSON gêmea, em CSV; entra como formato='csv' da tabela no PR do grupo"
        )
        for caminho in _ADM_CSV
    },
    **{
        ("senado_adm", caminho): (
            "servidores, aposentados e pensionistas do quadro, estagiários, gestão e suprimento de fundos: entram no "
            "PR dos servidores da série de #29"
        )
        for caminho in _ADM_SERVIDORES
    },
    **{
        ("senado_adm", caminho): (
            "contratos, licitações, empresas e empenhos do Senado: entram no PR das contratações da série de #29"
        )
        for caminho in _ADM_CONTRATACOES
    },
    ("senado_adm", "/v1/senadores"): (
        "senadores em exercício com o contato do gabinete e o chefe de gabinete: entra no PR dos senadores da série "
        "de #29"
    ),
    ("senado_adm", "/v2/senadores"): "a mesma lista de /senadores, com links HATEOAS: entra no PR dos senadores",
    ("senado_adm", "/v1/senadores/{codigoParlamentar}"): "um senador da lista de /senadores: entra no PR dos senadores",
    ("senado_adm", "/v1/senadores/quantitativos/senadores"): "contagem dos senadores: entra no PR dos senadores",
    **{
        ("senado_adm", caminho): (
            "ex-senadores aposentados e pensionistas: entram no PR dos aposentados da série de #29"
        )
        for caminho in (
            "/v1/senadores/aposentados", "/v1/senadores/aposentados-ipc", "/v1/senadores/aposentados-pssc",
            "/v1/senadores/pensionistas-ipc",
        )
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
PENDENTES: dict[tuple[str, str], str] = {}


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
    """Os caminhos que uma rota atende: o dela e os de ``formatos``, ou um por valor do id em cada, quando o id
    é um ``Literal`` que preenche o caminho por ``padrao_id`` (as tabelas de ``camara_referencias``)."""
    caminhos = [rota.caminho, *rota.formatos.values()]
    if not rota.padrao_id:
        return caminhos
    valores = _literais(classe.schema_entrada.model_fields[chave].annotation)
    por_valor = [
        caminho.format(**re.fullmatch(rota.padrao_id, valor).groupdict()) for caminho in caminhos for valor in valores
    ]
    return por_valor or caminhos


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
