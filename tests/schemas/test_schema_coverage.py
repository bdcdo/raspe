"""Cobertura dos schemas: todo raspador público tem Input e Output.

Este módulo é o registro que os outros testes de ``tests/schemas/`` leem.
Raspador novo em ``src/raspe/scrapers/`` reprova aqui até entrar em
``ESPERADOS`` (com os schemas e as amostras). A descoberta varre os módulos de :mod:`raspe.scrapers` e é
conferida contra as fábricas de :mod:`raspe`, para que um raspador exposto
por fábrica não escape à varredura.
"""

import importlib
import inspect
import pkgutil
from collections.abc import Callable
from dataclasses import dataclass

import pytest

import raspe.schemas
from raspe.abstract_scraper import AbstractScraper
from raspe.schemas import (
    InputBase,
    InputCamara,
    InputCamaraBlocos,
    InputCamaraDeputados,
    InputCamaraDeputadosOrgaos,
    InputCamaraDespesas,
    InputCamaraDiscursos,
    InputCamaraEventos,
    InputCamaraFrentes,
    InputCamaraGrupos,
    InputCamaraGruposMembros,
    InputCamaraLegislaturas,
    InputCamaraOrgaos,
    InputCamaraOrgaosMembros,
    InputCamaraPartidos,
    InputCamaraPorBloco,
    InputCamaraPorDeputado,
    InputCamaraPorEvento,
    InputCamaraPorFrente,
    InputCamaraPorGrupo,
    InputCamaraPorLegislatura,
    InputCamaraPorOrgao,
    InputCamaraPorPartido,
    InputCamaraPorProposicao,
    InputCamaraPorVotacao,
    InputCamaraProposicoes,
    InputCamaraReferencias,
    InputCamaraTramitacoes,
    InputCamaraVotacoes,
    InputCapes,
    InputCFM,
    InputDatalegis,
    InputFolha,
    InputIpea,
    InputNYT,
    InputPresidencia,
    InputReceita,
    InputReceitaPorAto,
    InputSaudeLegis,
    InputSenado,
    InputSenadoAdmSemFiltro,
    InputSenadoAdmSoFormato,
    InputSenadoAtasAcionamentos,
    InputSenadoAtasNotas,
    InputSenadoAutores,
    InputSenadoBlocos,
    InputSenadoBlocosDetalhes,
    InputSenadoCeaps,
    InputSenadoComissoes,
    InputSenadoComissoesMistas,
    InputSenadoComissoesMistasComposicao,
    InputSenadoComissoesMistasMembros,
    InputSenadoComissoesTipo,
    InputSenadoComposicoes,
    InputSenadoComposicoesCongresso,
    InputSenadoContratacoesDiretas,
    InputSenadoContratacoesPagamentos,
    InputSenadoContratos,
    InputSenadoContratosAditivos,
    InputSenadoDiretoresCoordenadores,
    InputSenadoDiscursos,
    InputSenadoDiscursosTexto,
    InputSenadoDistribuicaoAutoria,
    InputSenadoDistribuicaoRelatoria,
    InputSenadoDocumentos,
    InputSenadoEmendas,
    InputSenadoEmpresasContratadas,
    InputSenadoGabinetes,
    InputSenadoHorasExtras,
    InputSenadoLegislaturas,
    InputSenadoLicitacoes,
    InputSenadoLicitacoesDetalhamentos,
    InputSenadoLiderancas,
    InputSenadoMesaCongresso,
    InputSenadoMesaSenado,
    InputSenadoNormas,
    InputSenadoNormasDetalhes,
    InputSenadoOrcamentoLotes,
    InputSenadoOrcamentoOficios,
    InputSenadoOrientacoes,
    InputSenadoPorColegiado,
    InputSenadoPorContratacao,
    InputSenadoPorPagamento,
    InputSenadoPorSenador,
    InputSenadoPorSessao,
    InputSenadoPrazos,
    InputSenadoProcessos,
    InputSenadoProcessosDetalhes,
    InputSenadoProcessosEmTramitacao,
    InputSenadoQuantitativos,
    InputSenadoRecursosUtilizados,
    InputSenadoReferencias,
    InputSenadoRelatorias,
    InputSenadoRemuneracoes,
    InputSenadoReunioes,
    InputSenadoReunioesDocumentos,
    InputSenadoReunioesNotas,
    InputSenadoSenadores,
    InputSenadoSenadoresAfastados,
    InputSenadoSenadoresAposentados,
    InputSenadoSenadoresAposentadosRegime,
    InputSenadoSenadoresComissoes,
    InputSenadoSenadoresDiscursos,
    InputSenadoSenadoresLegislatura,
    InputSenadoSenadoresLicencas,
    InputSenadoServidores,
    InputSenadoServidoresAposentados,
    InputSenadoServidoresCedidosAoSenado,
    InputSenadoServidoresPensionistas,
    InputSenadoServidoresReferencias,
    InputSenadoSessoes,
    InputSenadoSessoesCongresso,
    InputSenadoSessoesProximas,
    InputSenadoSessoesResultados,
    InputSenadoSessoesResultadosCongresso,
    InputSenadoSupridos,
    InputSenadoTaquigrafia,
    InputSenadoTerceirizados,
    InputSenadoTermos,
    InputSenadoVetos,
    InputSenadoVetosDispositivos,
    InputSenadoVetosVotacoes,
    InputSenadoVotacoes,
    InputSenadoVotacoesComissao,
    OutputBase,
    OutputCamara,
    OutputCamaraBlocos,
    OutputCamaraBlocosPartidos,
    OutputCamaraDeputados,
    OutputCamaraDeputadosDetalhes,
    OutputCamaraDeputadosFrentes,
    OutputCamaraDeputadosHistorico,
    OutputCamaraDeputadosMandatosExternos,
    OutputCamaraDeputadosOcupacoes,
    OutputCamaraDeputadosOrgaos,
    OutputCamaraDeputadosProfissoes,
    OutputCamaraDespesas,
    OutputCamaraDiscursos,
    OutputCamaraEventos,
    OutputCamaraEventosDeputados,
    OutputCamaraEventosDetalhes,
    OutputCamaraEventosOrgaos,
    OutputCamaraEventosPauta,
    OutputCamaraFrentes,
    OutputCamaraFrentesDetalhes,
    OutputCamaraFrentesMembros,
    OutputCamaraGrupos,
    OutputCamaraGruposDetalhes,
    OutputCamaraGruposHistorico,
    OutputCamaraGruposMembros,
    OutputCamaraLegislaturas,
    OutputCamaraLideres,
    OutputCamaraMesa,
    OutputCamaraOrgaos,
    OutputCamaraOrgaosDetalhes,
    OutputCamaraOrgaosMembros,
    OutputCamaraOrientacoes,
    OutputCamaraPartidos,
    OutputCamaraPartidosDetalhes,
    OutputCamaraPartidosLideres,
    OutputCamaraPartidosMembros,
    OutputCamaraProposicoes,
    OutputCamaraProposicoesAutores,
    OutputCamaraProposicoesDetalhes,
    OutputCamaraProposicoesRelacionadas,
    OutputCamaraProposicoesTemas,
    OutputCamaraProposicoesTramitacoes,
    OutputCamaraReferencias,
    OutputCamaraVotacoes,
    OutputCamaraVotacoesDetalhes,
    OutputCamaraVotos,
    OutputCapes,
    OutputCFM,
    OutputDatalegis,
    OutputFolha,
    OutputIpea,
    OutputNYT,
    OutputPresidencia,
    OutputRaiz,
    OutputReceita,
    OutputReceitaRelacoes,
    OutputReceitaTextos,
    OutputSaudeLegis,
    OutputSenado,
    OutputSenadoAtasAcionamentos,
    OutputSenadoAtasNotas,
    OutputSenadoAutores,
    OutputSenadoAuxilioMoradia,
    OutputSenadoBlocos,
    OutputSenadoBlocosDetalhes,
    OutputSenadoCeaps,
    OutputSenadoComissoes,
    OutputSenadoComissoesDetalhes,
    OutputSenadoComissoesMembros,
    OutputSenadoComissoesMistas,
    OutputSenadoComissoesMistasComposicao,
    OutputSenadoComissoesMistasMembros,
    OutputSenadoComissoesTipo,
    OutputSenadoComposicoes,
    OutputSenadoComposicoesCongresso,
    OutputSenadoContratacoesDiretas,
    OutputSenadoContratacoesGarantias,
    OutputSenadoContratacoesItens,
    OutputSenadoContratacoesPagamentos,
    OutputSenadoContratacoesPagamentosDocumentos,
    OutputSenadoContratacoesPagamentosEmpenhos,
    OutputSenadoContratos,
    OutputSenadoContratosAditivos,
    OutputSenadoDiretoresCoordenadores,
    OutputSenadoDiscursos,
    OutputSenadoDiscursosArquivo,
    OutputSenadoDiscursosTexto,
    OutputSenadoDistribuicaoAutoria,
    OutputSenadoDistribuicaoRelatoria,
    OutputSenadoDocumentos,
    OutputSenadoEmendas,
    OutputSenadoEmpresasContratadas,
    OutputSenadoEscritoriosApoio,
    OutputSenadoEstagiarios,
    OutputSenadoGabinetes,
    OutputSenadoHorasExtras,
    OutputSenadoLegislaturas,
    OutputSenadoLicitacoes,
    OutputSenadoLicitacoesConvocacoes,
    OutputSenadoLicitacoesCredenciamentos,
    OutputSenadoLicitacoesDetalhamentos,
    OutputSenadoLiderancas,
    OutputSenadoMenoresAprendizes,
    OutputSenadoMesaCongresso,
    OutputSenadoMesaSenado,
    OutputSenadoNormas,
    OutputSenadoNormasDetalhes,
    OutputSenadoNotasTaquigraficas,
    OutputSenadoOrcamentoLotes,
    OutputSenadoOrcamentoOficios,
    OutputSenadoOrientacoes,
    OutputSenadoPrazos,
    OutputSenadoPrevisaoAposentadoria,
    OutputSenadoProcessos,
    OutputSenadoProcessosDetalhes,
    OutputSenadoProcessosEmTramitacao,
    OutputSenadoQuadroCargosEfetivos,
    OutputSenadoQuadroCargosEfetivosCategorias,
    OutputSenadoQuadroEstabilidade,
    OutputSenadoQuadroFuncoesComissionadas,
    OutputSenadoQuantitativosCargosFuncoes,
    OutputSenadoQuantitativosPessoal,
    OutputSenadoQuantitativosSenadores,
    OutputSenadoRecursosUtilizados,
    OutputSenadoReferencias,
    OutputSenadoRelatorias,
    OutputSenadoRemuneracoes,
    OutputSenadoReunioes,
    OutputSenadoReunioesDocumentos,
    OutputSenadoReunioesNotas,
    OutputSenadoSenadores,
    OutputSenadoSenadoresApartes,
    OutputSenadoSenadoresAposentados,
    OutputSenadoSenadoresAposentadosRegime,
    OutputSenadoSenadoresCargos,
    OutputSenadoSenadoresComissoes,
    OutputSenadoSenadoresDetalhes,
    OutputSenadoSenadoresDiscursos,
    OutputSenadoSenadoresFiliacoes,
    OutputSenadoSenadoresHistoricoAcademico,
    OutputSenadoSenadoresLegislatura,
    OutputSenadoSenadoresLicencas,
    OutputSenadoSenadoresMandatos,
    OutputSenadoSenadoresPensionistas,
    OutputSenadoSenadoresProfissoes,
    OutputSenadoServidores,
    OutputSenadoServidoresAposentados,
    OutputSenadoServidoresAtivos,
    OutputSenadoServidoresCedidosAoSenado,
    OutputSenadoServidoresCedidosPeloSenado,
    OutputSenadoServidoresExonerados,
    OutputSenadoServidoresPensionistas,
    OutputSenadoServidoresReferencias,
    OutputSenadoSessoes,
    OutputSenadoSessoesCongresso,
    OutputSenadoSessoesDetalhes,
    OutputSenadoSessoesPauta,
    OutputSenadoSessoesProximas,
    OutputSenadoSessoesRealizadas,
    OutputSenadoSessoesResultados,
    OutputSenadoSessoesResultadosCongresso,
    OutputSenadoSessoesResumo,
    OutputSenadoSupridos,
    OutputSenadoSupridosAtos,
    OutputSenadoSupridosEmpenhos,
    OutputSenadoSupridosMovimentacoes,
    OutputSenadoSupridosTransacoes,
    OutputSenadoTerceirizados,
    OutputSenadoTermos,
    OutputSenadoVetos,
    OutputSenadoVetosDispositivos,
    OutputSenadoVetosVotacoes,
    OutputSenadoVideos,
    OutputSenadoVotacoes,
    OutputSenadoVotacoesComissao,
)
from raspe.schemas.documentacao import descobrir_raspadores, fabricas_por_raspador
from raspe.scrapers.ans import ScraperANS
from raspe.scrapers.anvisa import ScraperANVISA
from raspe.scrapers.camara import ScraperCamaraDeputados
from raspe.scrapers.camara_arquivos import ScraperCamaraArquivos
from raspe.scrapers.camara_deputados import (
    ScraperCamaraDeputadosDetalhes,
    ScraperCamaraDeputadosFrentes,
    ScraperCamaraDeputadosHistorico,
    ScraperCamaraDeputadosMandatosExternos,
    ScraperCamaraDeputadosOcupacoes,
    ScraperCamaraDeputadosOrgaos,
    ScraperCamaraDeputadosProfissoes,
    ScraperCamaraDespesas,
    ScraperCamaraListaDeputados,
)
from raspe.scrapers.camara_discursos import ScraperCamaraDiscursos
from raspe.scrapers.camara_eventos import (
    ScraperCamaraEventos,
    ScraperCamaraEventosDeputados,
    ScraperCamaraEventosDetalhes,
    ScraperCamaraEventosOrgaos,
    ScraperCamaraEventosPauta,
)
from raspe.scrapers.camara_frentes import (
    ScraperCamaraFrentes,
    ScraperCamaraFrentesDetalhes,
    ScraperCamaraFrentesMembros,
)
from raspe.scrapers.camara_grupos import (
    ScraperCamaraGrupos,
    ScraperCamaraGruposDetalhes,
    ScraperCamaraGruposHistorico,
    ScraperCamaraGruposMembros,
)
from raspe.scrapers.camara_legislaturas import ScraperCamaraLegislaturas, ScraperCamaraLideres, ScraperCamaraMesa
from raspe.scrapers.camara_orgaos import ScraperCamaraOrgaos, ScraperCamaraOrgaosDetalhes, ScraperCamaraOrgaosMembros
from raspe.scrapers.camara_partidos import (
    ScraperCamaraBlocos,
    ScraperCamaraBlocosPartidos,
    ScraperCamaraPartidos,
    ScraperCamaraPartidosDetalhes,
    ScraperCamaraPartidosLideres,
    ScraperCamaraPartidosMembros,
)
from raspe.scrapers.camara_proposicoes import ScraperCamaraProposicoes
from raspe.scrapers.camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from raspe.scrapers.camara_referencias import ScraperCamaraReferencias
from raspe.scrapers.camara_votacoes import (
    ScraperCamaraOrientacoes,
    ScraperCamaraVotacoes,
    ScraperCamaraVotacoesDetalhes,
    ScraperCamaraVotos,
)
from raspe.scrapers.capes import ScraperCapes
from raspe.scrapers.cfm import ScraperCFM
from raspe.scrapers.datalegis import ScraperDatalegis
from raspe.scrapers.folha import ScraperFolha
from raspe.scrapers.ipea import ScraperIpea
from raspe.scrapers.nyt import ScraperNYT
from raspe.scrapers.presidencia import ScraperPresidencia
from raspe.scrapers.receita import ScraperReceita
from raspe.scrapers.receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from raspe.scrapers.saudelegis import ScraperSaudeLegis
from raspe.scrapers.senado import ScraperSenadoFederal
from raspe.scrapers.senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoGabinetes,
    ScraperSenadoQuantitativosSenadores,
    ScraperSenadoRecursosUtilizados,
)
from raspe.scrapers.senado_aposentados import (
    ScraperSenadoSenadoresAposentados,
    ScraperSenadoSenadoresAposentadosRegime,
    ScraperSenadoSenadoresPensionistas,
)
from raspe.scrapers.senado_blocos import ScraperSenadoBlocos, ScraperSenadoBlocosDetalhes, ScraperSenadoLiderancas
from raspe.scrapers.senado_comissoes import (
    ScraperSenadoComissoes,
    ScraperSenadoComissoesDetalhes,
    ScraperSenadoComissoesMembros,
    ScraperSenadoComissoesMistasMembros,
)
from raspe.scrapers.senado_composicoes import (
    ScraperSenadoComissoesMistas,
    ScraperSenadoComissoesMistasComposicao,
    ScraperSenadoComissoesTipo,
    ScraperSenadoComposicoes,
    ScraperSenadoComposicoesCongresso,
    ScraperSenadoMesaCongresso,
    ScraperSenadoMesaSenado,
)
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
from raspe.scrapers.senado_contratacoes_detalhes import (
    ScraperSenadoAtasAcionamentos,
    ScraperSenadoContratacoesGarantias,
    ScraperSenadoContratacoesItens,
    ScraperSenadoContratacoesPagamentos,
    ScraperSenadoContratacoesPagamentosDocumentos,
    ScraperSenadoContratacoesPagamentosEmpenhos,
    ScraperSenadoContratosAditivos,
    ScraperSenadoLicitacoesDetalhamentos,
    ScraperSenadoMenoresAprendizes,
    ScraperSenadoTerceirizados,
)
from raspe.scrapers.senado_discursos import (
    ScraperSenadoDiscursos,
    ScraperSenadoDiscursosArquivo,
    ScraperSenadoDiscursosTexto,
    ScraperSenadoSenadoresApartes,
    ScraperSenadoSenadoresDiscursos,
)
from raspe.scrapers.senado_gestao import (
    ScraperSenadoDiretoresCoordenadores,
    ScraperSenadoPrevisaoAposentadoria,
    ScraperSenadoQuadroCargosEfetivos,
    ScraperSenadoQuadroCargosEfetivosCategorias,
    ScraperSenadoQuadroEstabilidade,
    ScraperSenadoQuadroFuncoesComissionadas,
    ScraperSenadoQuantitativosCargosFuncoes,
    ScraperSenadoQuantitativosPessoal,
)
from raspe.scrapers.senado_normas import ScraperSenadoNormas, ScraperSenadoNormasDetalhes, ScraperSenadoTermos
from raspe.scrapers.senado_orcamento import ScraperSenadoOrcamentoLotes, ScraperSenadoOrcamentoOficios
from raspe.scrapers.senado_processos import ScraperSenadoProcessos
from raspe.scrapers.senado_processos_detalhes import (
    ScraperSenadoDocumentos,
    ScraperSenadoEmendas,
    ScraperSenadoPrazos,
    ScraperSenadoProcessosDetalhes,
    ScraperSenadoRelatorias,
)
from raspe.scrapers.senado_referencias import ScraperSenadoReferencias
from raspe.scrapers.senado_remuneracoes import ScraperSenadoHorasExtras, ScraperSenadoRemuneracoes
from raspe.scrapers.senado_reunioes import ScraperSenadoReunioes, ScraperSenadoReunioesDocumentos
from raspe.scrapers.senado_senadores import (
    ScraperSenadoSenadores,
    ScraperSenadoSenadoresAfastados,
    ScraperSenadoSenadoresCargos,
    ScraperSenadoSenadoresComissoes,
    ScraperSenadoSenadoresDetalhes,
    ScraperSenadoSenadoresFiliacoes,
    ScraperSenadoSenadoresHistoricoAcademico,
    ScraperSenadoSenadoresLegislatura,
    ScraperSenadoSenadoresLicencas,
    ScraperSenadoSenadoresMandatos,
    ScraperSenadoSenadoresProfissoes,
)
from raspe.scrapers.senado_servidores import (
    ScraperSenadoEstagiarios,
    ScraperSenadoServidores,
    ScraperSenadoServidoresAposentados,
    ScraperSenadoServidoresAtivos,
    ScraperSenadoServidoresCedidosAoSenado,
    ScraperSenadoServidoresCedidosPeloSenado,
    ScraperSenadoServidoresExonerados,
    ScraperSenadoServidoresPensionistas,
    ScraperSenadoServidoresReferencias,
)
from raspe.scrapers.senado_sessoes import (
    ScraperSenadoLegislaturas,
    ScraperSenadoSessoes,
    ScraperSenadoSessoesCongresso,
    ScraperSenadoSessoesDetalhes,
    ScraperSenadoSessoesPauta,
    ScraperSenadoSessoesProximas,
    ScraperSenadoSessoesRealizadas,
    ScraperSenadoSessoesResultados,
    ScraperSenadoSessoesResultadosCongresso,
    ScraperSenadoSessoesResumo,
)
from raspe.scrapers.senado_supridos import (
    ScraperSenadoSupridos,
    ScraperSenadoSupridosAtos,
    ScraperSenadoSupridosEmpenhos,
    ScraperSenadoSupridosMovimentacoes,
    ScraperSenadoSupridosTransacoes,
)
from raspe.scrapers.senado_taquigrafia import (
    ScraperSenadoNotasTaquigraficas,
    ScraperSenadoReunioesNotas,
    ScraperSenadoVideos,
)
from raspe.scrapers.senado_tramitacao import (
    ScraperSenadoAutores,
    ScraperSenadoDistribuicaoAutoria,
    ScraperSenadoDistribuicaoRelatoria,
    ScraperSenadoProcessosEmTramitacao,
)
from raspe.scrapers.senado_vetos import ScraperSenadoVetos, ScraperSenadoVetosDispositivos, ScraperSenadoVetosVotacoes
from raspe.scrapers.senado_votacoes import (
    ScraperSenadoOrientacoes,
    ScraperSenadoVotacoes,
    ScraperSenadoVotacoesComissao,
)


@dataclass(frozen=True)
class Registro:
    """O que a suíte anti-drift sabe de um raspador ligado a schema.

    Atributos:
        entrada: Schema dos parâmetros de ``raspar()``.
        saida: Schema das colunas do DataFrame.
        construir: Cria o raspador sem rede (o NYT exige chave, mesmo falsa).
        pasta: Pasta do raspador em ``tests/``, onde ficam as amostras.
        amostras: Caminhos dentro de ``samples/``. A primeira é a ``typical``,
            que o parser lê no teste de paridade de colunas; todas servem à
            conferência dos exemplos dos schemas.
    """

    entrada: type[InputBase]
    saida: type[OutputRaiz]
    construir: Callable[[], AbstractScraper]
    pasta: str
    amostras: tuple[str, ...]


_PAGINAS_HTML = ("raspar/page_01.html", "raspar/page_02.html", "raspar/single_page.html")
_PAGINAS_JSON = ("raspar/page_01.json", "raspar/page_02.json", "raspar/single_page.json")
_PARSE_HTML = ("parse/typical.html",)
# A API do Senado não pagina: as amostras são as consultas de uma busca dividida por período.
_JANELAS_JSON = ("raspar/janela_01.json", "raspar/janela_02.json", "raspar/single_page.json")
# Tabelas das APIs de Dados Abertos: uma pasta por área, uma subpasta de samples por fábrica.
_VOTACOES_CAMARA = tuple(
    f"camara_votacoes/{arquivo}.json"
    for arquivo in ("page_01", "page_02", "single_page", "proposicao", "evento")
)


def _amostras(fabrica: str, *arquivos: str) -> tuple[str, ...]:
    return tuple(f"{fabrica}/{arquivo}.json" for arquivo in arquivos)


_POR_VOTACAO = ("votacao_01", "votacao_02")
_POR_DEPUTADO = ("deputado_01", "deputado_02")
_POR_PROPOSICAO = ("proposicao_01", "proposicao_02")


ESPERADOS: dict[type[AbstractScraper], Registro] = {
    ScraperPresidencia: Registro(InputPresidencia, OutputPresidencia, ScraperPresidencia, "presidencia", _PAGINAS_HTML),
    ScraperIpea: Registro(InputIpea, OutputIpea, ScraperIpea, "ipea", _PAGINAS_HTML),
    ScraperCapes: Registro(InputCapes, OutputCapes, ScraperCapes, "capes", _PAGINAS_HTML),
    ScraperCFM: Registro(InputCFM, OutputCFM, ScraperCFM, "cfm", _PAGINAS_HTML),
    ScraperFolha: Registro(InputFolha, OutputFolha, ScraperFolha, "folha", _PAGINAS_HTML),
    ScraperNYT: Registro(InputNYT, OutputNYT, lambda: ScraperNYT(api_key="chave-de-teste"), "nyt", _PAGINAS_JSON),
    ScraperCamaraDeputados: Registro(InputCamara, OutputCamara, ScraperCamaraDeputados, "camara", _PAGINAS_HTML),
    ScraperSenadoFederal: Registro(InputSenado, OutputSenado, ScraperSenadoFederal, "senado", _PAGINAS_HTML),
    ScraperCamaraProposicoes: Registro(
        InputCamaraProposicoes, OutputCamaraProposicoes, ScraperCamaraProposicoes, "camara_proposicoes", _PAGINAS_JSON
    ),
    ScraperSenadoProcessos: Registro(
        InputSenadoProcessos, OutputSenadoProcessos, ScraperSenadoProcessos, "senado_processos", _JANELAS_JSON
    ),
    ScraperSenadoProcessosDetalhes: Registro(
        InputSenadoProcessosDetalhes, OutputSenadoProcessosDetalhes, ScraperSenadoProcessosDetalhes,
        "senado_processos_detalhes", _amostras(
            "senado_processos_detalhes", "8294609", "8713398", "579583", "8779887", "1392559", "1433284",
            "2518574", "3197143", "2627587", "2906866", "7919597", "4900674", "9160843",
        ),
    ),
    ScraperSenadoDocumentos: Registro(
        InputSenadoDocumentos, OutputSenadoDocumentos, ScraperSenadoDocumentos,
        "senado_processos_detalhes", _amostras("senado_documentos", "processo", "autor", "colegiado"),
    ),
    ScraperSenadoEmendas: Registro(
        InputSenadoEmendas, OutputSenadoEmendas, ScraperSenadoEmendas,
        "senado_processos_detalhes", _amostras("senado_emendas", "processo", "subemendas", "autor", "single_page"),
    ),
    ScraperSenadoRelatorias: Registro(
        InputSenadoRelatorias, OutputSenadoRelatorias, ScraperSenadoRelatorias, "senado_processos_detalhes",
        _amostras("senado_relatorias", "processo", "colegiado_extinto", "senador", "referencia", "hoje"),
    ),
    ScraperSenadoPrazos: Registro(
        InputSenadoPrazos, OutputSenadoPrazos, ScraperSenadoPrazos,
        "senado_processos_detalhes", _amostras("senado_prazos", "processo", "referencia", "single_page"),
    ),
    ScraperSenadoBlocos: Registro(
        InputSenadoBlocos, OutputSenadoBlocos, ScraperSenadoBlocos, "senado_blocos",
        _amostras("senado_blocos", "typical"),
    ),
    ScraperSenadoBlocosDetalhes: Registro(
        InputSenadoBlocosDetalhes, OutputSenadoBlocosDetalhes, ScraperSenadoBlocosDetalhes, "senado_blocos",
        _amostras("senado_blocos_detalhes", "346", "335", "337", "239"),
    ),
    ScraperSenadoLiderancas: Registro(
        InputSenadoLiderancas, OutputSenadoLiderancas, ScraperSenadoLiderancas, "senado_blocos",
        _amostras("senado_liderancas", "vigentes_sf", "cn_s", "cn_n", "5012", "5350", "bloco_346"),
    ),
    ScraperSenadoComissoes: Registro(
        InputSenadoComissoes, OutputSenadoComissoes, ScraperSenadoComissoes, "senado_comissoes",
        _amostras("senado_comissoes", "typical"),
    ),
    ScraperSenadoComissoesDetalhes: Registro(
        InputSenadoPorColegiado, OutputSenadoComissoesDetalhes, ScraperSenadoComissoesDetalhes, "senado_comissoes",
        _amostras("senado_comissoes_detalhes", "34", "449", "2805", "1664", "2245"),
    ),
    ScraperSenadoComissoesMembros: Registro(
        InputSenadoPorColegiado, OutputSenadoComissoesMembros, ScraperSenadoComissoesMembros, "senado_comissoes",
        _amostras("senado_comissoes_membros", "34", "38", "2805", "1363"),
    ),
    ScraperSenadoComissoesMistasMembros: Registro(
        InputSenadoComissoesMistasMembros, OutputSenadoComissoesMistasMembros, ScraperSenadoComissoesMistasMembros,
        "senado_comissoes", _amostras("senado_comissoes_mistas_membros", "449", "1664"),
    ),
    ScraperSenadoComissoesTipo: Registro(
        InputSenadoComissoesTipo, OutputSenadoComissoesTipo, ScraperSenadoComissoesTipo,
        "senado_composicoes", _amostras("senado_comissoes_tipo", "permanente", "cpi", "temporaria"),
    ),
    ScraperSenadoComissoesMistas: Registro(
        InputSenadoComissoesMistas, OutputSenadoComissoesMistas, ScraperSenadoComissoesMistas,
        "senado_composicoes", _amostras("senado_comissoes_mistas", "typical"),
    ),
    ScraperSenadoComissoesMistasComposicao: Registro(
        InputSenadoComissoesMistasComposicao, OutputSenadoComissoesMistasComposicao,
        ScraperSenadoComissoesMistasComposicao,
        "senado_composicoes", _amostras("senado_comissoes_mistas_composicao", "1664", "449"),
    ),
    ScraperSenadoComposicoes: Registro(
        InputSenadoComposicoes, OutputSenadoComposicoes, ScraperSenadoComposicoes,
        "senado_composicoes", _amostras("senado_composicoes", "permanente", "cpi", "temporaria"),
    ),
    ScraperSenadoComposicoesCongresso: Registro(
        InputSenadoComposicoesCongresso, OutputSenadoComposicoesCongresso, ScraperSenadoComposicoesCongresso,
        "senado_composicoes", _amostras("senado_composicoes_congresso", "permanente", "orgaos", "mpv"),
    ),
    ScraperSenadoMesaSenado: Registro(
        InputSenadoMesaSenado, OutputSenadoMesaSenado, ScraperSenadoMesaSenado,
        "senado_composicoes", _amostras("senado_mesa_senado", "typical"),
    ),
    ScraperSenadoMesaCongresso: Registro(
        InputSenadoMesaCongresso, OutputSenadoMesaCongresso, ScraperSenadoMesaCongresso,
        "senado_composicoes", _amostras("senado_mesa_congresso", "typical"),
    ),
    ScraperSenadoReunioesDocumentos: Registro(
        InputSenadoReunioesDocumentos, OutputSenadoReunioesDocumentos, ScraperSenadoReunioesDocumentos,
        "senado_reunioes", _amostras("senado_reunioes_documentos", "CCJ", "CAE"),
    ),
    ScraperSenadoReunioes: Registro(
        InputSenadoReunioes, OutputSenadoReunioes, ScraperSenadoReunioes, "senado_reunioes",
        _amostras(
            "senado_reunioes", "janela_01", "janela_02", "single_page", "12437", "13159", "8508", "8524", "10815",
            "14601", "4050", "4100",
        ),
    ),
    ScraperSenadoReferencias: Registro(
        InputSenadoReferencias, OutputSenadoReferencias, ScraperSenadoReferencias, "senado_referencias",
        _amostras(
            "senado_referencias", "destinos", "tipos_colegiado", "partidos", "classes_legislacao", "tipos_norma",
            "legislaturas", "tipos_sessao", "assuntos", "classes_processo", "tipos_documento", "entes",
            "tipos_atualizacao", "tipos_uso_palavra",
        ),
    ),
    ScraperSenadoSessoes: Registro(
        InputSenadoSessoes, OutputSenadoSessoes, ScraperSenadoSessoes, "senado_sessoes",
        _amostras("senado_sessoes", "janela_01", "single_page", "oradores", "comunicado", "requerimentos"),
    ),
    ScraperSenadoSessoesPauta: Registro(
        InputSenadoPorSessao, OutputSenadoSessoesPauta, ScraperSenadoSessoesPauta, "senado_sessoes",
        _amostras("senado_sessoes_pauta", "273718", "162023", "151303", "3869", "166454"),
    ),
    ScraperSenadoSessoesDetalhes: Registro(
        InputSenadoPorSessao, OutputSenadoSessoesDetalhes, ScraperSenadoSessoesDetalhes, "senado_sessoes",
        _amostras(
            "senado_sessoes_detalhes", "83239", "69472", "3469", "585268", "465190", "550528", "70961", "273718",
            "550743", "39183", "70643",
        ),
    ),
    ScraperSenadoSessoesResultados: Registro(
        InputSenadoSessoesResultados, OutputSenadoSessoesResultados, ScraperSenadoSessoesResultados, "senado_sessoes",
        _amostras("senado_sessoes_resultados", "janela_01", "single_page", "datas_iso"),
    ),
    ScraperSenadoSessoesCongresso: Registro(
        InputSenadoSessoesCongresso, OutputSenadoSessoesCongresso, ScraperSenadoSessoesCongresso, "senado_sessoes",
        _amostras("senado_sessoes_congresso", "typical", "oradores", "requerimentos", "feriado", "sem_evento"),
    ),
    ScraperSenadoSessoesResultadosCongresso: Registro(
        InputSenadoSessoesResultadosCongresso, OutputSenadoSessoesResultadosCongresso,
        ScraperSenadoSessoesResultadosCongresso, "senado_sessoes",
        _amostras(
            "senado_sessoes_resultados_congresso", "single_page", "pautas", "cedulas", "continuacao",
            "lista_presenca", "intervalo", "sem_codigo",
        ),
    ),
    ScraperSenadoLegislaturas: Registro(
        InputSenadoLegislaturas, OutputSenadoLegislaturas, ScraperSenadoLegislaturas, "senado_sessoes",
        _amostras("senado_legislaturas", "atual", "antiga"),
    ),
    ScraperSenadoSessoesResumo: Registro(
        InputSenadoPorSessao, OutputSenadoSessoesResumo, ScraperSenadoSessoesResumo, "senado_sessoes",
        _amostras("senado_sessoes_resumo", "449578", "550743", "83239", "69472"),
    ),
    ScraperSenadoSessoesRealizadas: Registro(
        InputSenadoPorSessao, OutputSenadoSessoesRealizadas, ScraperSenadoSessoesRealizadas, "senado_sessoes",
        _amostras("senado_sessoes_realizadas", "449578", "83239", "448189", "70961"),
    ),
    ScraperSenadoSessoesProximas: Registro(
        InputSenadoSessoesProximas, OutputSenadoSessoesProximas, ScraperSenadoSessoesProximas, "senado_sessoes",
        ("senado_sessoes_proximas/typical.ics",),
    ),
    ScraperSenadoAutores: Registro(
        InputSenadoAutores, OutputSenadoAutores, ScraperSenadoAutores, "senado_tramitacao",
        _amostras("senado_autores", "typical"),
    ),
    ScraperSenadoProcessosEmTramitacao: Registro(
        InputSenadoProcessosEmTramitacao, OutputSenadoProcessosEmTramitacao, ScraperSenadoProcessosEmTramitacao,
        "senado_tramitacao", _amostras("senado_processos_em_tramitacao", "typical", "single_page", "filtros"),
    ),
    ScraperSenadoDistribuicaoAutoria: Registro(
        InputSenadoDistribuicaoAutoria, OutputSenadoDistribuicaoAutoria, ScraperSenadoDistribuicaoAutoria,
        "senado_tramitacao", _amostras("senado_distribuicao_autoria", "typical", "senador"),
    ),
    ScraperSenadoDistribuicaoRelatoria: Registro(
        InputSenadoDistribuicaoRelatoria, OutputSenadoDistribuicaoRelatoria, ScraperSenadoDistribuicaoRelatoria,
        "senado_tramitacao", _amostras("senado_distribuicao_relatoria", "typical", "single_page"),
    ),
    ScraperSenadoVetos: Registro(
        InputSenadoVetos, OutputSenadoVetos, ScraperSenadoVetos, "senado_vetos",
        _amostras(
            "senado_vetos", "typical", "single_page", "milhar", "no_results", "encerrados", "aposrcn", "antesrcn"
        ),
    ),
    ScraperSenadoVetosDispositivos: Registro(
        InputSenadoVetosDispositivos, OutputSenadoVetosDispositivos, ScraperSenadoVetosDispositivos, "senado_vetos",
        _amostras("senado_vetos_dispositivos", "typical", "veto_total", "materia"),
    ),
    ScraperSenadoVetosVotacoes: Registro(
        InputSenadoVetosVotacoes, OutputSenadoVetosVotacoes, ScraperSenadoVetosVotacoes, "senado_vetos",
        _amostras("senado_vetos_votacoes", "typical", "cedula", "sem_votos"),
    ),
    ScraperSenadoNormas: Registro(
        InputSenadoNormas, OutputSenadoNormas, ScraperSenadoNormas, "senado_normas",
        _amostras("senado_normas", "typical", "single_page", "data", "sem_numero", "no_results"),
    ),
    ScraperSenadoNormasDetalhes: Registro(
        InputSenadoNormasDetalhes, OutputSenadoNormasDetalhes, ScraperSenadoNormasDetalhes, "senado_normas",
        _amostras(
            "senado_normas_detalhes", "identificacao", "typical", "urn", "sem_numero", "observacao", "no_results",
            "urn_inexistente", "identificacao_inexistente",
        ),
    ),
    ScraperSenadoTermos: Registro(
        InputSenadoTermos, OutputSenadoTermos, ScraperSenadoTermos, "senado_normas",
        _amostras("senado_termos", "typical", "tipo", "single_page", "no_results"),
    ),
    ScraperSenadoOrcamentoLotes: Registro(
        InputSenadoOrcamentoLotes, OutputSenadoOrcamentoLotes, ScraperSenadoOrcamentoLotes, "senado_orcamento",
        _amostras("senado_orcamento_lotes", "typical"),
    ),
    ScraperSenadoOrcamentoOficios: Registro(
        InputSenadoOrcamentoOficios, OutputSenadoOrcamentoOficios, ScraperSenadoOrcamentoOficios, "senado_orcamento",
        _amostras("senado_orcamento_oficios", "typical", "single_page", "codigo"),
    ),
    ScraperSenadoNotasTaquigraficas: Registro(
        InputSenadoTaquigrafia, OutputSenadoNotasTaquigraficas, ScraperSenadoNotasTaquigraficas, "senado_taquigrafia",
        _amostras("senado_notas_taquigraficas", "sessao", "reuniao", "quarto_unico"),
    ),
    ScraperSenadoVideos: Registro(
        InputSenadoTaquigrafia, OutputSenadoVideos, ScraperSenadoVideos, "senado_taquigrafia",
        _amostras("senado_videos", "sessao", "reuniao"),
    ),
    ScraperSenadoReunioesNotas: Registro(
        InputSenadoReunioesNotas, OutputSenadoReunioesNotas, ScraperSenadoReunioesNotas, "senado_taquigrafia",
        _amostras("senado_reunioes_notas", "com_notas", "sem_notas"),
    ),
    ScraperSenadoCeaps: Registro(
        InputSenadoCeaps, OutputSenadoCeaps, ScraperSenadoCeaps, "senado_adm",
        _amostras("senado_ceaps", "typical", "antigo"),
    ),
    ScraperSenadoRecursosUtilizados: Registro(
        InputSenadoRecursosUtilizados, OutputSenadoRecursosUtilizados, ScraperSenadoRecursosUtilizados, "senado_adm",
        _amostras("senado_recursos_utilizados", "typical", "ano_corrente"),
    ),
    ScraperSenadoAuxilioMoradia: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoAuxilioMoradia, ScraperSenadoAuxilioMoradia, "senado_adm",
        _amostras("senado_auxilio_moradia", "typical"),
    ),
    ScraperSenadoEscritoriosApoio: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoEscritoriosApoio, ScraperSenadoEscritoriosApoio, "senado_adm",
        _amostras("senado_escritorios_apoio", "typical"),
    ),
    ScraperSenadoSenadoresAposentados: Registro(
        InputSenadoSenadoresAposentados, OutputSenadoSenadoresAposentados, ScraperSenadoSenadoresAposentados,
        "senado_aposentados", _amostras("senado_senadores_aposentados", "typical"),
    ),
    ScraperSenadoSenadoresAposentadosRegime: Registro(
        InputSenadoSenadoresAposentadosRegime, OutputSenadoSenadoresAposentadosRegime,
        ScraperSenadoSenadoresAposentadosRegime, "senado_aposentados",
        _amostras("senado_senadores_aposentados_regime", "ipc", "pssc"),
    ),
    ScraperSenadoSenadoresPensionistas: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoSenadoresPensionistas, ScraperSenadoSenadoresPensionistas,
        "senado_aposentados", _amostras("senado_senadores_pensionistas", "typical"),
    ),
    ScraperSenadoServidores: Registro(
        InputSenadoServidores, OutputSenadoServidores, ScraperSenadoServidores, "senado_servidores",
        _amostras("senado_servidores", "typical", "ativos", "filtrado"),
    ),
    ScraperSenadoServidoresAtivos: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoServidoresAtivos, ScraperSenadoServidoresAtivos, "senado_servidores",
        _amostras("senado_servidores_ativos", "typical"),
    ),
    ScraperSenadoServidoresAposentados: Registro(
        InputSenadoServidoresAposentados, OutputSenadoServidoresAposentados, ScraperSenadoServidoresAposentados,
        "senado_servidores",
        _amostras(
            "senado_servidores_aposentados", "efetivos", "comissionados", "matricula_efetivo", "matricula_comissionado",
        ),
    ),
    ScraperSenadoServidoresCedidosAoSenado: Registro(
        InputSenadoServidoresCedidosAoSenado, OutputSenadoServidoresCedidosAoSenado,
        ScraperSenadoServidoresCedidosAoSenado,
        "senado_servidores",
        _amostras("senado_servidores_cedidos_ao_senado", "para_senado", "infraero"),
    ),
    ScraperSenadoServidoresCedidosPeloSenado: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoServidoresCedidosPeloSenado, ScraperSenadoServidoresCedidosPeloSenado,
        "senado_servidores",
        _amostras("senado_servidores_cedidos_pelo_senado", "typical"),
    ),
    ScraperSenadoServidoresExonerados: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoServidoresExonerados, ScraperSenadoServidoresExonerados,
        "senado_servidores",
        _amostras("senado_servidores_exonerados", "typical"),
    ),
    ScraperSenadoServidoresPensionistas: Registro(
        InputSenadoServidoresPensionistas, OutputSenadoServidoresPensionistas, ScraperSenadoServidoresPensionistas,
        "senado_servidores",
        _amostras("senado_servidores_pensionistas", "typical"),
    ),
    ScraperSenadoServidoresReferencias: Registro(
        InputSenadoServidoresReferencias, OutputSenadoServidoresReferencias, ScraperSenadoServidoresReferencias,
        "senado_servidores",
        _amostras("senado_servidores_referencias", "lotacoes", "cargos"),
    ),
    ScraperSenadoEstagiarios: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoEstagiarios, ScraperSenadoEstagiarios, "senado_servidores",
        _amostras("senado_estagiarios", "typical"),
    ),
    ScraperSenadoGabinetes: Registro(
        InputSenadoGabinetes, OutputSenadoGabinetes, ScraperSenadoGabinetes, "senado_adm",
        _amostras("senado_gabinetes", "typical", "single_page", "hal"),
    ),
    ScraperSenadoQuantitativosSenadores: Registro(
        InputSenadoAdmSoFormato, OutputSenadoQuantitativosSenadores, ScraperSenadoQuantitativosSenadores,
        "senado_adm", _amostras("senado_quantitativos_senadores", "typical"),
    ),
    ScraperSenadoSupridos: Registro(
        InputSenadoSupridos, OutputSenadoSupridos, ScraperSenadoSupridos, "senado_supridos",
        _amostras("senado_supridos", "typical", "antigo"),
    ),
    ScraperSenadoSupridosAtos: Registro(
        InputSenadoSupridos, OutputSenadoSupridosAtos, ScraperSenadoSupridosAtos, "senado_supridos",
        _amostras("senado_supridos_atos", "typical", "antigo", "sem_empenhos"),
    ),
    ScraperSenadoSupridosEmpenhos: Registro(
        InputSenadoSupridos, OutputSenadoSupridosEmpenhos, ScraperSenadoSupridosEmpenhos, "senado_supridos",
        _amostras("senado_supridos_empenhos", "typical", "antigo"),
    ),
    ScraperSenadoSupridosTransacoes: Registro(
        InputSenadoSupridos, OutputSenadoSupridosTransacoes, ScraperSenadoSupridosTransacoes, "senado_supridos",
        _amostras("senado_supridos_transacoes", "typical", "sem_objetos"),
    ),
    ScraperSenadoSupridosMovimentacoes: Registro(
        InputSenadoSupridos, OutputSenadoSupridosMovimentacoes, ScraperSenadoSupridosMovimentacoes, "senado_supridos",
        _amostras("senado_supridos_movimentacoes", "typical", "antigo"),
    ),
    ScraperSenadoContratos: Registro(
        InputSenadoContratos, OutputSenadoContratos, ScraperSenadoContratos,
        "senado_contratacoes", _amostras("senado_contratos", "typical", "em_renovacao", "encerrado"),
    ),
    ScraperSenadoAtasRegistroPreco: Registro(
        InputSenadoAtasNotas, OutputSenadoAtasNotas, ScraperSenadoAtasRegistroPreco,
        "senado_contratacoes", _amostras("senado_atas_registro_preco", "typical", "vigente"),
    ),
    ScraperSenadoNotasEmpenho: Registro(
        InputSenadoAtasNotas, OutputSenadoAtasNotas, ScraperSenadoNotasEmpenho,
        "senado_contratacoes", _amostras("senado_notas_empenho", "typical", "vigente"),
    ),
    ScraperSenadoEmpresasContratadas: Registro(
        InputSenadoEmpresasContratadas, OutputSenadoEmpresasContratadas, ScraperSenadoEmpresasContratadas,
        "senado_contratacoes", _amostras("senado_empresas_contratadas", "typical", "single_page"),
    ),
    ScraperSenadoLicitacoes: Registro(
        InputSenadoLicitacoes, OutputSenadoLicitacoes, ScraperSenadoLicitacoes,
        "senado_contratacoes", _amostras("senado_licitacoes", "typical", "single_page"),
    ),
    ScraperSenadoContratacoesDiretas: Registro(
        InputSenadoContratacoesDiretas, OutputSenadoContratacoesDiretas, ScraperSenadoContratacoesDiretas,
        "senado_contratacoes", _amostras("senado_contratacoes_diretas", "typical", "single_page"),
    ),
    ScraperSenadoLicitacoesConvocacoes: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoLicitacoesConvocacoes, ScraperSenadoLicitacoesConvocacoes,
        "senado_contratacoes", _amostras("senado_licitacoes_convocacoes", "typical"),
    ),
    ScraperSenadoLicitacoesCredenciamentos: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoLicitacoesCredenciamentos, ScraperSenadoLicitacoesCredenciamentos,
        "senado_contratacoes", _amostras("senado_licitacoes_credenciamentos", "typical"),
    ),
    ScraperSenadoRemuneracoes: Registro(
        InputSenadoRemuneracoes, OutputSenadoRemuneracoes, ScraperSenadoRemuneracoes,
        "senado_remuneracoes", _amostras("senado_remuneracoes", "typical", "single_page", "pensionistas"),
    ),
    ScraperSenadoHorasExtras: Registro(
        InputSenadoHorasExtras, OutputSenadoHorasExtras, ScraperSenadoHorasExtras,
        "senado_remuneracoes", _amostras("senado_horas_extras", "typical", "single_page"),
    ),
    ScraperSenadoQuantitativosPessoal: Registro(
        InputSenadoQuantitativos, OutputSenadoQuantitativosPessoal, ScraperSenadoQuantitativosPessoal,
        "senado_gestao", _amostras("senado_quantitativos_pessoal", "typical"),
    ),
    ScraperSenadoQuantitativosCargosFuncoes: Registro(
        InputSenadoQuantitativos, OutputSenadoQuantitativosCargosFuncoes, ScraperSenadoQuantitativosCargosFuncoes,
        "senado_gestao", _amostras("senado_quantitativos_cargos_funcoes", "typical"),
    ),
    ScraperSenadoPrevisaoAposentadoria: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoPrevisaoAposentadoria, ScraperSenadoPrevisaoAposentadoria,
        "senado_gestao", _amostras("senado_previsao_aposentadoria", "typical"),
    ),
    ScraperSenadoQuadroEstabilidade: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoQuadroEstabilidade, ScraperSenadoQuadroEstabilidade,
        "senado_gestao", _amostras("senado_quadro_estabilidade", "typical"),
    ),
    ScraperSenadoDiretoresCoordenadores: Registro(
        InputSenadoDiretoresCoordenadores, OutputSenadoDiretoresCoordenadores,
        ScraperSenadoDiretoresCoordenadores, "senado_gestao",
        _amostras("senado_diretores_coordenadores", "typical", "agrupado"),
    ),
    ScraperSenadoQuadroCargosEfetivos: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoQuadroCargosEfetivos, ScraperSenadoQuadroCargosEfetivos,
        "senado_gestao", _amostras("senado_quadro_cargos_efetivos", "typical"),
    ),
    ScraperSenadoQuadroCargosEfetivosCategorias: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoQuadroCargosEfetivosCategorias,
        ScraperSenadoQuadroCargosEfetivosCategorias, "senado_gestao",
        _amostras("senado_quadro_cargos_efetivos_categorias", "typical"),
    ),
    ScraperSenadoQuadroFuncoesComissionadas: Registro(
        InputSenadoAdmSemFiltro, OutputSenadoQuadroFuncoesComissionadas, ScraperSenadoQuadroFuncoesComissionadas,
        "senado_gestao", _amostras("senado_quadro_funcoes_comissionadas", "typical"),
    ),
    ScraperSenadoContratacoesItens: Registro(
        InputSenadoPorContratacao, OutputSenadoContratacoesItens,
        ScraperSenadoContratacoesItens, "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_itens", "typical", "ata", "nota_empenho", "single_page"),
    ),
    ScraperSenadoContratacoesGarantias: Registro(
        InputSenadoPorContratacao, OutputSenadoContratacoesGarantias,
        ScraperSenadoContratacoesGarantias, "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_garantias", "typical", "single_page"),
    ),
    ScraperSenadoContratacoesPagamentos: Registro(
        InputSenadoContratacoesPagamentos, OutputSenadoContratacoesPagamentos,
        ScraperSenadoContratacoesPagamentos, "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_pagamentos", "typical", "single_page"),
    ),
    ScraperSenadoContratacoesPagamentosDocumentos: Registro(
        InputSenadoPorPagamento, OutputSenadoContratacoesPagamentosDocumentos,
        ScraperSenadoContratacoesPagamentosDocumentos, "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_pagamentos_documentos", "typical", "single_page"),
    ),
    ScraperSenadoContratacoesPagamentosEmpenhos: Registro(
        InputSenadoPorPagamento, OutputSenadoContratacoesPagamentosEmpenhos,
        ScraperSenadoContratacoesPagamentosEmpenhos, "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_pagamentos_empenhos", "typical", "single_page"),
    ),
    ScraperSenadoContratosAditivos: Registro(
        InputSenadoContratosAditivos, OutputSenadoContratosAditivos,
        ScraperSenadoContratosAditivos, "senado_contratacoes_detalhes",
        _amostras("senado_contratos_aditivos", "typical", "single_page"),
    ),
    ScraperSenadoAtasAcionamentos: Registro(
        InputSenadoAtasAcionamentos, OutputSenadoAtasAcionamentos,
        ScraperSenadoAtasAcionamentos, "senado_contratacoes_detalhes",
        _amostras("senado_atas_acionamentos", "typical", "single_page"),
    ),
    ScraperSenadoLicitacoesDetalhamentos: Registro(
        InputSenadoLicitacoesDetalhamentos, OutputSenadoLicitacoesDetalhamentos,
        ScraperSenadoLicitacoesDetalhamentos, "senado_contratacoes_detalhes",
        _amostras("senado_licitacoes_detalhamentos", "typical", "single_page", "detalhamento"),
    ),
    ScraperSenadoTerceirizados: Registro(
        InputSenadoTerceirizados, OutputSenadoTerceirizados,
        ScraperSenadoTerceirizados, "senado_contratacoes_detalhes",
        _amostras("senado_terceirizados", "typical", "contrato"),
    ),
    ScraperSenadoMenoresAprendizes: Registro(
        InputSenadoAdmSoFormato, OutputSenadoMenoresAprendizes,
        ScraperSenadoMenoresAprendizes, "senado_contratacoes_detalhes",
        _amostras("senado_menores_aprendizes", "typical"),
    ),
    ScraperSenadoDiscursosArquivo: Registro(
        InputSenadoDiscursosTexto, OutputSenadoDiscursosArquivo, ScraperSenadoDiscursosArquivo, "senado_discursos",
        ("senado_discursos_arquivo/510287.docx", "senado_discursos_arquivo/188633.rtf"),
    ),
    ScraperSenadoDiscursos: Registro(
        InputSenadoDiscursos, OutputSenadoDiscursos, ScraperSenadoDiscursos, "senado_discursos",
        _amostras("senado_discursos", "typical", "deputado", "sem_resumo", "congresso"),
    ),
    ScraperSenadoSenadoresDiscursos: Registro(
        InputSenadoSenadoresDiscursos, OutputSenadoSenadoresDiscursos, ScraperSenadoSenadoresDiscursos,
        "senado_discursos", _amostras("senado_senadores_discursos", "typical", "aparteantes_lista", "sem_sessao"),
    ),
    ScraperSenadoSenadoresApartes: Registro(
        InputSenadoSenadoresDiscursos, OutputSenadoSenadoresApartes, ScraperSenadoSenadoresApartes,
        "senado_discursos", _amostras("senado_senadores_apartes", "typical", "sem_orador", "carreira"),
    ),
    ScraperSenadoDiscursosTexto: Registro(
        InputSenadoDiscursosTexto, OutputSenadoDiscursosTexto, ScraperSenadoDiscursosTexto, "senado_discursos",
        ("senado_discursos_texto/510287.txt", "senado_discursos_texto/452027.txt"),
    ),
    ScraperReceita: Registro(InputReceita, OutputReceita, ScraperReceita, "receita", _PAGINAS_JSON),
    ScraperReceitaTextos: Registro(
        InputReceitaPorAto, OutputReceitaTextos, ScraperReceitaTextos, "receita_atos",
        _amostras("receita_textos", "ato_01", "ato_02", "anexo_html", "so_original"),
    ),
    ScraperReceitaRelacoes: Registro(
        InputReceitaPorAto, OutputReceitaRelacoes, ScraperReceitaRelacoes, "receita_atos",
        _amostras("receita_relacoes", "ato_01", "ato_02"),
    ),
    ScraperCamaraVotacoes: Registro(
        InputCamaraVotacoes, OutputCamaraVotacoes, ScraperCamaraVotacoes, "camara_votacoes", _VOTACOES_CAMARA
    ),
    ScraperCamaraVotacoesDetalhes: Registro(
        InputCamaraPorVotacao, OutputCamaraVotacoesDetalhes, ScraperCamaraVotacoesDetalhes, "camara_votacoes",
        _amostras("camara_votacoes_detalhes", *_POR_VOTACAO),
    ),
    ScraperCamaraVotos: Registro(
        InputCamaraPorVotacao, OutputCamaraVotos, ScraperCamaraVotos, "camara_votacoes",
        _amostras("camara_votos", *_POR_VOTACAO),
    ),
    ScraperCamaraOrientacoes: Registro(
        InputCamaraPorVotacao, OutputCamaraOrientacoes, ScraperCamaraOrientacoes, "camara_votacoes",
        _amostras("camara_orientacoes", *_POR_VOTACAO),
    ),
    ScraperCamaraListaDeputados: Registro(
        InputCamaraDeputados, OutputCamaraDeputados, ScraperCamaraListaDeputados, "camara_deputados",
        _amostras("camara_deputados", "page_01", "page_02", "single_page"),
    ),
    ScraperCamaraDeputadosDetalhes: Registro(
        InputCamaraPorDeputado, OutputCamaraDeputadosDetalhes, ScraperCamaraDeputadosDetalhes, "camara_deputados",
        _amostras("camara_deputados_detalhes", *_POR_DEPUTADO),
    ),
    ScraperCamaraDespesas: Registro(
        InputCamaraDespesas, OutputCamaraDespesas, ScraperCamaraDespesas, "camara_deputados",
        _amostras("camara_despesas", "page_01", "page_02", "single_page"),
    ),
    ScraperCamaraDeputadosOrgaos: Registro(
        InputCamaraDeputadosOrgaos, OutputCamaraDeputadosOrgaos, ScraperCamaraDeputadosOrgaos, "camara_deputados",
        _amostras("camara_deputados_orgaos", "page_01", "page_02", "single_page"),
    ),
    ScraperCamaraDeputadosFrentes: Registro(
        InputCamaraPorDeputado, OutputCamaraDeputadosFrentes, ScraperCamaraDeputadosFrentes, "camara_deputados",
        _amostras("camara_deputados_frentes", *_POR_DEPUTADO),
    ),
    ScraperCamaraDeputadosHistorico: Registro(
        InputCamaraPorDeputado, OutputCamaraDeputadosHistorico, ScraperCamaraDeputadosHistorico, "camara_deputados",
        _amostras("camara_deputados_historico", *_POR_DEPUTADO),
    ),
    ScraperCamaraDeputadosMandatosExternos: Registro(
        InputCamaraPorDeputado, OutputCamaraDeputadosMandatosExternos, ScraperCamaraDeputadosMandatosExternos,
        "camara_deputados",
        _amostras("camara_deputados_mandatos_externos", *_POR_DEPUTADO),
    ),
    ScraperCamaraDeputadosOcupacoes: Registro(
        InputCamaraPorDeputado, OutputCamaraDeputadosOcupacoes, ScraperCamaraDeputadosOcupacoes, "camara_deputados",
        _amostras("camara_deputados_ocupacoes", *_POR_DEPUTADO),
    ),
    ScraperCamaraDeputadosProfissoes: Registro(
        InputCamaraPorDeputado, OutputCamaraDeputadosProfissoes, ScraperCamaraDeputadosProfissoes, "camara_deputados",
        _amostras("camara_deputados_profissoes", *_POR_DEPUTADO),
    ),
    ScraperSenadoVotacoes: Registro(
        InputSenadoVotacoes, OutputSenadoVotacoes, ScraperSenadoVotacoes, "senado_votacoes",
        _amostras("senado_votacoes", "single_page", "processo", "sessao", "senador"),
    ),
    ScraperSenadoVotacoesComissao: Registro(
        InputSenadoVotacoesComissao, OutputSenadoVotacoesComissao, ScraperSenadoVotacoesComissao, "senado_votacoes",
        _amostras("senado_votacoes_comissao", "comissao", "voto_unico", "senador", "materia"),
    ),
    ScraperSenadoOrientacoes: Registro(
        InputSenadoOrientacoes, OutputSenadoOrientacoes, ScraperSenadoOrientacoes, "senado_votacoes",
        ("senado_orientacoes/typical.json", "senado_orientacoes/single_page.json"),
    ),
    ScraperCamaraProposicoesDetalhes: Registro(
        InputCamaraPorProposicao, OutputCamaraProposicoesDetalhes, ScraperCamaraProposicoesDetalhes,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_detalhes", *_POR_PROPOSICAO),
    ),
    ScraperCamaraProposicoesAutores: Registro(
        InputCamaraPorProposicao, OutputCamaraProposicoesAutores, ScraperCamaraProposicoesAutores,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_autores", *_POR_PROPOSICAO),
    ),
    ScraperCamaraProposicoesRelacionadas: Registro(
        InputCamaraPorProposicao, OutputCamaraProposicoesRelacionadas, ScraperCamaraProposicoesRelacionadas,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_relacionadas", *_POR_PROPOSICAO),
    ),
    ScraperCamaraProposicoesTemas: Registro(
        InputCamaraPorProposicao, OutputCamaraProposicoesTemas, ScraperCamaraProposicoesTemas,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_temas", *_POR_PROPOSICAO),
    ),
    ScraperCamaraProposicoesTramitacoes: Registro(
        InputCamaraTramitacoes, OutputCamaraProposicoesTramitacoes, ScraperCamaraProposicoesTramitacoes,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_tramitacoes", *_POR_PROPOSICAO),
    ),
    ScraperCamaraOrgaos: Registro(
        InputCamaraOrgaos, OutputCamaraOrgaos, ScraperCamaraOrgaos, "camara_orgaos",
        _amostras("camara_orgaos", "page_01", "page_02", "single_page", "no_results"),
    ),
    ScraperCamaraOrgaosDetalhes: Registro(
        InputCamaraPorOrgao, OutputCamaraOrgaosDetalhes, ScraperCamaraOrgaosDetalhes, "camara_orgaos",
        _amostras("camara_orgaos_detalhes", "orgao_01", "orgao_02"),
    ),
    ScraperCamaraOrgaosMembros: Registro(
        InputCamaraOrgaosMembros, OutputCamaraOrgaosMembros, ScraperCamaraOrgaosMembros, "camara_orgaos",
        _amostras("camara_orgaos_membros", "page_01", "page_02", "single_page", "no_results"),
    ),
    ScraperCamaraDiscursos: Registro(
        InputCamaraDiscursos, OutputCamaraDiscursos, ScraperCamaraDiscursos, "camara_discursos",
        _amostras("camara_discursos", "page_01", "page_02", "single_page", "no_results"),
    ),
    ScraperCamaraPartidos: Registro(
        InputCamaraPartidos, OutputCamaraPartidos, ScraperCamaraPartidos, "camara_partidos",
        _amostras("camara_partidos", "single_page", "atual", "no_results"),
    ),
    ScraperCamaraPartidosDetalhes: Registro(
        InputCamaraPorPartido, OutputCamaraPartidosDetalhes, ScraperCamaraPartidosDetalhes, "camara_partidos",
        _amostras("camara_partidos_detalhes", "partido_01", "partido_02"),
    ),
    ScraperCamaraPartidosMembros: Registro(
        InputCamaraPorPartido, OutputCamaraPartidosMembros, ScraperCamaraPartidosMembros, "camara_partidos",
        _amostras("camara_partidos_membros", "page_01", "page_02", "single_page", "no_results"),
    ),
    ScraperCamaraPartidosLideres: Registro(
        InputCamaraPorPartido, OutputCamaraPartidosLideres, ScraperCamaraPartidosLideres, "camara_partidos",
        _amostras("camara_partidos_lideres", "single_page", "no_results"),
    ),
    ScraperCamaraBlocos: Registro(
        InputCamaraBlocos, OutputCamaraBlocos, ScraperCamaraBlocos, "camara_partidos",
        _amostras("camara_blocos", "legislatura", "atual", "bloco", "no_results"),
    ),
    ScraperCamaraBlocosPartidos: Registro(
        InputCamaraPorBloco, OutputCamaraBlocosPartidos, ScraperCamaraBlocosPartidos, "camara_partidos",
        _amostras("camara_blocos_partidos", "bloco", "no_results"),
    ),
    ScraperCamaraLegislaturas: Registro(
        InputCamaraLegislaturas, OutputCamaraLegislaturas, ScraperCamaraLegislaturas, "camara_legislaturas",
        _amostras("camara_legislaturas", "single_page", "data", "legislatura", "no_results"),
    ),
    ScraperCamaraLideres: Registro(
        InputCamaraPorLegislatura, OutputCamaraLideres, ScraperCamaraLideres, "camara_legislaturas",
        _amostras("camara_lideres", "page_01", "page_02", "page_03", "page_04", "page_05", "page_06", "no_results"),
    ),
    ScraperCamaraMesa: Registro(
        InputCamaraPorLegislatura, OutputCamaraMesa, ScraperCamaraMesa, "camara_legislaturas",
        _amostras("camara_mesa", "legislatura_01", "legislatura_02", "no_results"),
    ),
    ScraperCamaraFrentes: Registro(
        InputCamaraFrentes, OutputCamaraFrentes, ScraperCamaraFrentes, "camara_frentes",
        _amostras("camara_frentes", "page_01", "page_02", "single_page", "no_results"),
    ),
    ScraperCamaraFrentesDetalhes: Registro(
        InputCamaraPorFrente, OutputCamaraFrentesDetalhes, ScraperCamaraFrentesDetalhes, "camara_frentes",
        _amostras("camara_frentes_detalhes", "frente_01", "frente_02"),
    ),
    ScraperCamaraFrentesMembros: Registro(
        InputCamaraPorFrente, OutputCamaraFrentesMembros, ScraperCamaraFrentesMembros, "camara_frentes",
        _amostras("camara_frentes_membros", "frente_01", "frente_02"),
    ),
    ScraperCamaraGrupos: Registro(
        InputCamaraGrupos, OutputCamaraGrupos, ScraperCamaraGrupos, "camara_grupos",
        _amostras("camara_grupos", "page_01", "page_02"),
    ),
    ScraperCamaraGruposDetalhes: Registro(
        InputCamaraPorGrupo, OutputCamaraGruposDetalhes, ScraperCamaraGruposDetalhes, "camara_grupos",
        _amostras("camara_grupos_detalhes", "grupo_01", "grupo_02"),
    ),
    ScraperCamaraGruposHistorico: Registro(
        InputCamaraPorGrupo, OutputCamaraGruposHistorico, ScraperCamaraGruposHistorico, "camara_grupos",
        _amostras("camara_grupos_historico", "grupo", "no_results"),
    ),
    ScraperCamaraGruposMembros: Registro(
        InputCamaraGruposMembros, OutputCamaraGruposMembros, ScraperCamaraGruposMembros, "camara_grupos",
        _amostras("camara_grupos_membros", "single_page", "periodo", "no_results"),
    ),
    ScraperCamaraReferencias: Registro(
        InputCamaraReferencias, OutputCamaraReferencias, ScraperCamaraReferencias, "camara_referencias",
        _amostras(
            "camara_referencias", "tipos_evento", "situacoes_deputado", "uf", "area_deputados", "area_proposicoes"
        ),
    ),
    ScraperCamaraEventos: Registro(
        InputCamaraEventos, OutputCamaraEventos, ScraperCamaraEventos, "camara_eventos",
        _amostras("camara_eventos", "page_01", "page_02", "orgao", "deputado", "no_results"),
    ),
    ScraperCamaraEventosDetalhes: Registro(
        InputCamaraPorEvento, OutputCamaraEventosDetalhes, ScraperCamaraEventosDetalhes, "camara_eventos",
        _amostras("camara_eventos_detalhes", "evento_01", "evento_02"),
    ),
    ScraperCamaraEventosDeputados: Registro(
        InputCamaraPorEvento, OutputCamaraEventosDeputados, ScraperCamaraEventosDeputados, "camara_eventos",
        _amostras("camara_eventos_deputados", "evento", "no_results"),
    ),
    ScraperCamaraEventosOrgaos: Registro(
        InputCamaraPorEvento, OutputCamaraEventosOrgaos, ScraperCamaraEventosOrgaos, "camara_eventos",
        _amostras("camara_eventos_orgaos", "evento_01", "evento_02"),
    ),
    ScraperCamaraEventosPauta: Registro(
        InputCamaraPorEvento, OutputCamaraEventosPauta, ScraperCamaraEventosPauta, "camara_eventos",
        _amostras("camara_eventos_pauta", "evento", "no_results"),
    ),
    ScraperSenadoSenadores: Registro(
        InputSenadoSenadores, OutputSenadoSenadores, ScraperSenadoSenadores,
        "senado_senadores", _amostras("senado_senadores", "single_page", "uf", "suplentes"),
    ),
    ScraperSenadoSenadoresAfastados: Registro(
        InputSenadoSenadoresAfastados, OutputSenadoSenadores, ScraperSenadoSenadoresAfastados,
        "senado_senadores", _amostras("senado_senadores_afastados", "single_page"),
    ),
    ScraperSenadoSenadoresLegislatura: Registro(
        InputSenadoSenadoresLegislatura, OutputSenadoSenadoresLegislatura, ScraperSenadoSenadoresLegislatura,
        "senado_senadores", _amostras("senado_senadores_legislatura", "single_page", "leg_56", "leg_57", "intervalo"),
    ),
    ScraperSenadoSenadoresDetalhes: Registro(
        InputSenadoPorSenador, OutputSenadoSenadoresDetalhes, ScraperSenadoSenadoresDetalhes,
        "senado_senadores", _amostras("senado_senadores_detalhes", "5672", "5012", "4981", "5666"),
    ),
    ScraperSenadoSenadoresProfissoes: Registro(
        InputSenadoPorSenador, OutputSenadoSenadoresProfissoes, ScraperSenadoSenadoresProfissoes,
        "senado_senadores", _amostras("senado_senadores_profissoes", "4981", "5012"),
    ),
    ScraperSenadoSenadoresMandatos: Registro(
        InputSenadoPorSenador, OutputSenadoSenadoresMandatos, ScraperSenadoSenadoresMandatos,
        "senado_senadores", _amostras("senado_senadores_mandatos", "4981", "5672", "6358"),
    ),
    ScraperSenadoSenadoresLicencas: Registro(
        InputSenadoSenadoresLicencas, OutputSenadoSenadoresLicencas, ScraperSenadoSenadoresLicencas,
        "senado_senadores", _amostras("senado_senadores_licencas", "5672", "4981_2020"),
    ),
    ScraperSenadoSenadoresHistoricoAcademico: Registro(
        InputSenadoPorSenador, OutputSenadoSenadoresHistoricoAcademico, ScraperSenadoSenadoresHistoricoAcademico,
        "senado_senadores", _amostras("senado_senadores_historico_academico", "5012", "35"),
    ),
    ScraperSenadoSenadoresFiliacoes: Registro(
        InputSenadoPorSenador, OutputSenadoSenadoresFiliacoes, ScraperSenadoSenadoresFiliacoes,
        "senado_senadores", _amostras("senado_senadores_filiacoes", "5672", "4981", "1451", "1569"),
    ),
    ScraperSenadoSenadoresComissoes: Registro(
        InputSenadoSenadoresComissoes, OutputSenadoSenadoresComissoes, ScraperSenadoSenadoresComissoes,
        "senado_senadores", _amostras("senado_senadores_comissoes", "ativas", "ccj"),
    ),
    ScraperSenadoSenadoresCargos: Registro(
        InputSenadoSenadoresComissoes, OutputSenadoSenadoresCargos, ScraperSenadoSenadoresCargos,
        "senado_senadores", _amostras("senado_senadores_cargos", "5672", "5012"),
    ),
    ScraperSaudeLegis: Registro(InputSaudeLegis, OutputSaudeLegis, ScraperSaudeLegis, "saudelegis", _PARSE_HTML),
    ScraperANS: Registro(InputDatalegis, OutputDatalegis, ScraperANS, "datalegis", _PARSE_HTML),
    ScraperANVISA: Registro(InputDatalegis, OutputDatalegis, ScraperANVISA, "datalegis", _PARSE_HTML),
}

# Schema de entrada de cada raspador, incluídas as bases intermediárias.
ENTRADAS: dict[type[AbstractScraper], type[InputBase]] = {
    classe: classe.schema_entrada for classe in descobrir_raspadores() if classe.schema_entrada is not None
}

# Raspadores sem schema de saída -> motivo e onde fica a guarda equivalente. Só a exceção aprovada na #29.
SEM_SCHEMA_DE_SAIDA: dict[type[AbstractScraper], str] = {
    ScraperCamaraArquivos: (
        "Cada arquivo da Câmara tem colunas próprias, que ela muda sem aviso. As colunas saem do cabeçalho do "
        "CSV; os contratos de tests/camara_arquivos/ as conferem por igualdade, e o catálogo de arquivos "
        "(raspe.schemas.camara_arquivos.ARQUIVOS) é conferido contra a página da Câmara no teste integration."
    ),
}

BASES_INTERMEDIARIAS: dict[type[AbstractScraper], str] = {
    ScraperDatalegis: "Base de ScraperANS e ScraperANVISA, sem fábrica pública; os schemas são os das filhas.",
}

_FABRICAS = fabricas_por_raspador()


def _fabricas(classe: type[AbstractScraper]) -> list[str]:
    return _FABRICAS.get(classe.__name__, [])


def test_todo_raspador_esta_registrado():
    """Raspador fora das duas listas reprova, com o nome dele na mensagem."""
    fora = [
        f"{classe.__name__} (fábricas: {_fabricas(classe) or 'nenhuma'})"
        for classe in descobrir_raspadores()
        if classe not in ESPERADOS and classe not in BASES_INTERMEDIARIAS and classe not in SEM_SCHEMA_DE_SAIDA
    ]
    assert not fora, (
        "Raspadores sem schema registrado em tests/schemas/test_schema_coverage.py: "
        f"{fora}. Declare schema_entrada e schema_saida e inclua o raspador em ESPERADOS."
    )


def test_listas_apontam_para_raspadores_que_existem():
    """Entrada velha nas listas reprova, para o registro não acumular nome morto."""
    descobertos = set(descobrir_raspadores())
    assert set(ESPERADOS) <= descobertos
    assert set(BASES_INTERMEDIARIAS) <= descobertos
    assert set(SEM_SCHEMA_DE_SAIDA) <= descobertos
    assert not set(ESPERADOS) & set(BASES_INTERMEDIARIAS)
    assert not set(SEM_SCHEMA_DE_SAIDA) & (set(ESPERADOS) | set(BASES_INTERMEDIARIAS))


@pytest.mark.parametrize("classe", list(SEM_SCHEMA_DE_SAIDA), ids=lambda classe: classe.__name__)
def test_sem_schema_de_saida_tem_entrada_e_fabrica(classe):
    """A exceção é só a saída: a entrada continua validada, e a fábrica pública existe."""
    assert classe.schema_saida is None and classe.schema_entrada is not None
    assert _fabricas(classe), f"{classe.__name__} não tem fábrica pública"


def test_toda_fabrica_publica_devolve_raspador_descoberto():
    """Rede de segurança da descoberta: a fábrica não pode devolver classe que a varredura não viu."""
    nomes_descobertos = {classe.__name__ for classe in descobrir_raspadores()}
    assert set(_FABRICAS) <= nomes_descobertos


@pytest.mark.parametrize("classe", list(ESPERADOS), ids=lambda classe: classe.__name__)
def test_esperado_declara_os_schemas_registrados(classe):
    registro = ESPERADOS[classe]
    assert classe.schema_entrada is registro.entrada
    assert classe.schema_saida is registro.saida
    assert _fabricas(classe), f"{classe.__name__} tem schema mas nenhuma fábrica pública o devolve"


def test_base_intermediaria_tem_os_schemas_das_filhas():
    for base in BASES_INTERMEDIARIAS:
        filhas = [classe for classe in ESPERADOS if issubclass(classe, base)]
        assert filhas, f"{base.__name__} não tem filha registrada"
        for filha in filhas:
            assert filha.schema_entrada is base.schema_entrada
            assert filha.schema_saida is base.schema_saida


def _schemas_definidos(base: type) -> set[type]:
    """Subclasses de ``base`` definidas nos módulos de raspe.schemas, fora de raspe.schemas.base.

    As bases e os mixins moram em ``raspe.schemas.base``; os schemas concretos,
    nos módulos por raspador. A base privada de um módulo (``_Evento``, que outro
    schema do módulo herda) não conta. A varredura lê os módulos, e não ``__all__``,
    para pegar também o schema que alguém esqueceu de exportar.
    """
    encontrados: set[type] = set()
    for info in pkgutil.iter_modules(raspe.schemas.__path__):
        modulo = importlib.import_module(f"raspe.schemas.{info.name}")
        classes = [
            classe for _, classe in inspect.getmembers(modulo, inspect.isclass)
            if issubclass(classe, base) and classe.__module__ == modulo.__name__ != "raspe.schemas.base"
        ]
        bases_privadas = {
            mae for classe in classes for mae in classe.__mro__[1:]
            if mae.__name__.startswith("_") and mae.__module__ == modulo.__name__
        }
        encontrados.update(classe for classe in classes if classe not in bases_privadas)
    return encontrados


def test_todo_schema_do_pacote_tem_raspador():
    """Schema concreto sem raspador é código morto que a documentação mostraria."""
    assert _schemas_definidos(InputBase) == set(ENTRADAS.values())
    assert _schemas_definidos(OutputRaiz) == {registro.saida for registro in ESPERADOS.values()}
