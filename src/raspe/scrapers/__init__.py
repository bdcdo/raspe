"""Raspadores concretos do pacote raspe.

Reexporta todas as classes de raspador para permitir importação direta:

    from raspe.scrapers import ScraperCFM, ScraperANS

Os raspadores baseados em Playwright podem ser importados sem o extra
``browser`` instalado: o Playwright só é carregado quando o navegador é
efetivamente aberto.
"""

from .anatel import ScraperAnatel, ScraperAnatelNormasTextos
from .ans import ScraperANS
from .ans_nip import ScraperANSNip
from .anvisa import ScraperANVISA
from .bcb_instituicoes import (
    ScraperBcbAgencias,
    ScraperBcbConsorciosFiliais,
    ScraperBcbCorrespondentes,
    ScraperBcbEntidades,
    ScraperBcbEntidadesCooperativas,
    ScraperBcbEntidadesReferencias,
    ScraperBcbInstituicoes,
    ScraperBcbInstituicoesDominios,
    ScraperBcbPostosAtendimento,
    ScraperBcbPostosEletronicos,
    ScraperBcbTomadoresBaas,
)
from .bcb_juros import (
    ScraperBcbJurosDiarios,
    ScraperBcbJurosMensais,
    ScraperBcbJurosModalidades,
    ScraperBcbJurosPeriodos,
)
from .bcb_supervisao import (
    ScraperBcbInabilitados,
    ScraperBcbMultas,
    ScraperBcbPenalidades,
    ScraperBcbProcessosAutorizacao,
    ScraperBcbProcessosAutorizacaoSituacao,
    ScraperBcbProibidos,
    ScraperBcbRegimesResolucao,
)
from .bcb_tarifas import (
    ScraperBcbOuvidorias,
    ScraperBcbOuvidoriasRanking,
    ScraperBcbOuvidoriasRankingPeriodos,
    ScraperBcbTarifas,
    ScraperBcbTarifasGrupos,
    ScraperBcbTarifasGruposInstituicoes,
    ScraperBcbTarifasPorServico,
    ScraperBcbTarifasServicos,
    ScraperBcbTarifasValores,
)
from .bdtd import ScraperBDTD
from .camara import ScraperCamaraDeputados
from .camara_arquivos import ScraperCamaraArquivos
from .camara_deputados import (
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
from .camara_discursos import ScraperCamaraDiscursos
from .camara_eventos import (
    ScraperCamaraEventos,
    ScraperCamaraEventosDeputados,
    ScraperCamaraEventosDetalhes,
    ScraperCamaraEventosOrgaos,
    ScraperCamaraEventosPauta,
)
from .camara_frentes import ScraperCamaraFrentes, ScraperCamaraFrentesDetalhes, ScraperCamaraFrentesMembros
from .camara_grupos import (
    ScraperCamaraGrupos,
    ScraperCamaraGruposDetalhes,
    ScraperCamaraGruposHistorico,
    ScraperCamaraGruposMembros,
)
from .camara_legislaturas import ScraperCamaraLegislaturas, ScraperCamaraLideres, ScraperCamaraMesa
from .camara_orgaos import ScraperCamaraOrgaos, ScraperCamaraOrgaosDetalhes, ScraperCamaraOrgaosMembros
from .camara_partidos import (
    ScraperCamaraBlocos,
    ScraperCamaraBlocosPartidos,
    ScraperCamaraPartidos,
    ScraperCamaraPartidosDetalhes,
    ScraperCamaraPartidosLideres,
    ScraperCamaraPartidosMembros,
)
from .camara_proposicoes import ScraperCamaraProposicoes
from .camara_proposicoes_busca import ScraperCamaraProposicoesBusca
from .camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from .camara_proposicoes_inteiro_teor import ScraperCamaraProposicoesInteiroTeor
from .camara_referencias import ScraperCamaraReferencias
from .camara_votacoes import (
    ScraperCamaraOrientacoes,
    ScraperCamaraVotacoes,
    ScraperCamaraVotacoesDetalhes,
    ScraperCamaraVotos,
)
from .capes import ScraperCapes
from .capes_docentes import ScraperCapesDocentes
from .carf import ScraperCarf, ScraperCarfInteiroTeor
from .cfm import ScraperCFM
from .cgu import ScraperCGUPedidos, ScraperCGUPedidosTextos, ScraperCGURecursos, ScraperCGURecursosTextos
from .corteidh import ScraperCorteIDH
from .datalegis import ScraperDatalegis
from .drj import ScraperDRJ
from .folha import ScraperFolha
from .ibama import ScraperIbamaAutos
from .inpi import (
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
)
from .ipea import IpeaScraper, ScraperIpea
from .nyt import ScraperNYT
from .ojs import ScraperOJS
from .presidencia import ScraperPresidencia
from .receita import ScraperReceita
from .receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from .saudelegis import ScraperSaudeLegis
from .senado import ScraperSenadoFederal
from .senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoGabinetes,
    ScraperSenadoQuantitativosSenadores,
    ScraperSenadoRecursosUtilizados,
)
from .senado_aposentados import (
    ScraperSenadoSenadoresAposentados,
    ScraperSenadoSenadoresAposentadosRegime,
    ScraperSenadoSenadoresPensionistas,
)
from .senado_blocos import ScraperSenadoBlocos, ScraperSenadoBlocosDetalhes, ScraperSenadoLiderancas
from .senado_comissoes import (
    ScraperSenadoComissoes,
    ScraperSenadoComissoesDetalhes,
    ScraperSenadoComissoesMembros,
    ScraperSenadoComissoesMistasMembros,
)
from .senado_composicoes import (
    ScraperSenadoComissoesMistas,
    ScraperSenadoComissoesMistasComposicao,
    ScraperSenadoComissoesTipo,
    ScraperSenadoComposicoes,
    ScraperSenadoComposicoesCongresso,
    ScraperSenadoMesaCongresso,
    ScraperSenadoMesaSenado,
)
from .senado_contratacoes import (
    ScraperSenadoAtasRegistroPreco,
    ScraperSenadoContratacoesDiretas,
    ScraperSenadoContratos,
    ScraperSenadoEmpresasContratadas,
    ScraperSenadoLicitacoes,
    ScraperSenadoLicitacoesConvocacoes,
    ScraperSenadoLicitacoesCredenciamentos,
    ScraperSenadoNotasEmpenho,
)
from .senado_contratacoes_detalhes import (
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
from .senado_discursos import (
    ScraperSenadoDiscursos,
    ScraperSenadoDiscursosArquivo,
    ScraperSenadoDiscursosTexto,
    ScraperSenadoSenadoresApartes,
    ScraperSenadoSenadoresDiscursos,
)
from .senado_gestao import (
    ScraperSenadoDiretoresCoordenadores,
    ScraperSenadoPrevisaoAposentadoria,
    ScraperSenadoQuadroCargosEfetivos,
    ScraperSenadoQuadroCargosEfetivosCategorias,
    ScraperSenadoQuadroEstabilidade,
    ScraperSenadoQuadroFuncoesComissionadas,
    ScraperSenadoQuantitativosCargosFuncoes,
    ScraperSenadoQuantitativosPessoal,
)
from .senado_normas import ScraperSenadoNormas, ScraperSenadoNormasDetalhes, ScraperSenadoTermos
from .senado_orcamento import ScraperSenadoOrcamentoLotes, ScraperSenadoOrcamentoOficios
from .senado_processos import ScraperSenadoProcessos
from .senado_processos_detalhes import (
    ScraperSenadoDocumentos,
    ScraperSenadoEmendas,
    ScraperSenadoPrazos,
    ScraperSenadoProcessosDetalhes,
    ScraperSenadoRelatorias,
)
from .senado_referencias import ScraperSenadoReferencias
from .senado_remuneracoes import ScraperSenadoHorasExtras, ScraperSenadoRemuneracoes
from .senado_reunioes import ScraperSenadoReunioes, ScraperSenadoReunioesDocumentos
from .senado_senadores import (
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
from .senado_servidores import (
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
from .senado_sessoes import (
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
from .senado_supridos import (
    ScraperSenadoSupridos,
    ScraperSenadoSupridosAtos,
    ScraperSenadoSupridosEmpenhos,
    ScraperSenadoSupridosMovimentacoes,
    ScraperSenadoSupridosTransacoes,
)
from .senado_taquigrafia import ScraperSenadoNotasTaquigraficas, ScraperSenadoReunioesNotas, ScraperSenadoVideos
from .senado_tramitacao import (
    ScraperSenadoAutores,
    ScraperSenadoDistribuicaoAutoria,
    ScraperSenadoDistribuicaoRelatoria,
    ScraperSenadoProcessosEmTramitacao,
)
from .senado_vetos import ScraperSenadoVetos, ScraperSenadoVetosDispositivos, ScraperSenadoVetosVotacoes
from .senado_votacoes import ScraperSenadoOrientacoes, ScraperSenadoVotacoes, ScraperSenadoVotacoesComissao

__all__ = [
    # Raspadores HTTP
    "ScraperBcbAgencias",
    "ScraperBcbConsorciosFiliais",
    "ScraperBcbCorrespondentes",
    "ScraperBcbEntidades",
    "ScraperBcbEntidadesCooperativas",
    "ScraperBcbEntidadesReferencias",
    "ScraperBcbInabilitados",
    "ScraperBcbInstituicoes",
    "ScraperBcbInstituicoesDominios",
    "ScraperBcbJurosDiarios",
    "ScraperBcbJurosMensais",
    "ScraperBcbJurosModalidades",
    "ScraperBcbJurosPeriodos",
    "ScraperBcbMultas",
    "ScraperBcbOuvidorias",
    "ScraperBcbOuvidoriasRanking",
    "ScraperBcbOuvidoriasRankingPeriodos",
    "ScraperBcbPenalidades",
    "ScraperBcbPostosAtendimento",
    "ScraperBcbPostosEletronicos",
    "ScraperBcbProcessosAutorizacao",
    "ScraperBcbProcessosAutorizacaoSituacao",
    "ScraperBcbProibidos",
    "ScraperBcbRegimesResolucao",
    "ScraperBcbTarifas",
    "ScraperBcbTarifasGrupos",
    "ScraperBcbTarifasGruposInstituicoes",
    "ScraperBcbTarifasPorServico",
    "ScraperBcbTarifasServicos",
    "ScraperBcbTarifasValores",
    "ScraperBcbTomadoresBaas",
    "ScraperCamaraDeputados",
    "ScraperCamaraReferencias",
    "ScraperCamaraGrupos",
    "ScraperCamaraGruposDetalhes",
    "ScraperCamaraGruposHistorico",
    "ScraperCamaraGruposMembros",
    "ScraperCamaraFrentes",
    "ScraperCamaraFrentesDetalhes",
    "ScraperCamaraFrentesMembros",
    "ScraperCamaraLegislaturas",
    "ScraperCamaraArquivos",
    "ScraperCamaraLideres",
    "ScraperCamaraMesa",
    "ScraperCamaraBlocos",
    "ScraperCamaraBlocosPartidos",
    "ScraperCamaraPartidos",
    "ScraperCamaraPartidosDetalhes",
    "ScraperCamaraPartidosLideres",
    "ScraperCamaraPartidosMembros",
    "ScraperCamaraEventos",
    "ScraperCamaraEventosDeputados",
    "ScraperCamaraEventosDetalhes",
    "ScraperCamaraEventosOrgaos",
    "ScraperCamaraEventosPauta",
    "ScraperCamaraOrgaos",
    "ScraperCamaraOrgaosDetalhes",
    "ScraperCamaraOrgaosMembros",
    "ScraperCamaraDiscursos",
    "ScraperCamaraProposicoesAutores",
    "ScraperCamaraProposicoesDetalhes",
    "ScraperCamaraProposicoesInteiroTeor",
    "ScraperCamaraProposicoesRelacionadas",
    "ScraperCamaraProposicoesTemas",
    "ScraperCamaraProposicoesTramitacoes",
    "ScraperCamaraDeputadosDetalhes",
    "ScraperCamaraDeputadosFrentes",
    "ScraperCamaraDeputadosHistorico",
    "ScraperCamaraDeputadosMandatosExternos",
    "ScraperCamaraDeputadosOcupacoes",
    "ScraperCamaraDeputadosOrgaos",
    "ScraperCamaraDeputadosProfissoes",
    "ScraperCamaraDespesas",
    "ScraperCamaraListaDeputados",
    "ScraperCamaraOrientacoes",
    "ScraperCamaraProposicoes",
    "ScraperCamaraProposicoesBusca",
    "ScraperCamaraVotacoes",
    "ScraperCamaraVotacoesDetalhes",
    "ScraperCamaraVotos",
    "ScraperBDTD",
    "ScraperCapes",
    "ScraperCapesDocentes",
    "ScraperCarf",
    "ScraperCarfInteiroTeor",
    "ScraperCFM",
    "ScraperCorteIDH",
    "ScraperDRJ",
    "ScraperOJS",
    "ScraperFolha",
    "ScraperIbamaAutos",
    "ScraperINPIMarcas",
    "ScraperINPIMarcasClasses",
    "ScraperINPIMarcasDepositantes",
    "ScraperINPIMarcasDespachos",
    "ScraperINPIPatentes",
    "ScraperINPIPatentesDepositantes",
    "ScraperINPIPatentesDespachos",
    "ScraperINPIPatentesIPC",
    "ScraperINPIPatentesInventores",
    "ScraperINPIPatentesPCT",
    "ScraperINPIPatentesPrioridades",
    "ScraperIpea",
    "ScraperNYT",
    "ScraperPresidencia",
    "ScraperReceita",
    "ScraperReceitaRelacoes",
    "ScraperReceitaTextos",
    "ScraperSenadoDiretoresCoordenadores",
    "ScraperSenadoFederal",
    "ScraperSenadoHorasExtras",
    "ScraperSenadoPrevisaoAposentadoria",
    "ScraperSenadoProcessos",
    "ScraperSenadoDocumentos",
    "ScraperSenadoEmendas",
    "ScraperSenadoPrazos",
    "ScraperSenadoProcessosDetalhes",
    "ScraperSenadoQuadroCargosEfetivos",
    "ScraperSenadoQuadroCargosEfetivosCategorias",
    "ScraperSenadoQuadroEstabilidade",
    "ScraperSenadoQuadroFuncoesComissionadas",
    "ScraperSenadoQuantitativosCargosFuncoes",
    "ScraperSenadoQuantitativosPessoal",
    "ScraperSenadoRelatorias",
    "ScraperSenadoBlocos",
    "ScraperSenadoBlocosDetalhes",
    "ScraperSenadoLiderancas",
    "ScraperSenadoComissoes",
    "ScraperSenadoComissoesDetalhes",
    "ScraperSenadoComissoesMembros",
    "ScraperSenadoComissoesMistasMembros",
    "ScraperSenadoComissoesMistas",
    "ScraperSenadoComissoesMistasComposicao",
    "ScraperSenadoComissoesTipo",
    "ScraperSenadoComposicoes",
    "ScraperSenadoComposicoesCongresso",
    "ScraperSenadoMesaCongresso",
    "ScraperSenadoMesaSenado",
    "ScraperSenadoRemuneracoes",
    "ScraperSenadoReunioes",
    "ScraperSenadoReunioesDocumentos",
    "ScraperSenadoReferencias",
    "ScraperSenadoSessoes",
    "ScraperSenadoVetos",
    "ScraperSenadoVetosDispositivos",
    "ScraperSenadoVetosVotacoes",
    "ScraperSenadoNormas",
    "ScraperSenadoNormasDetalhes",
    "ScraperSenadoTermos",
    "ScraperSenadoOrcamentoLotes",
    "ScraperSenadoOrcamentoOficios",
    "ScraperSenadoNotasTaquigraficas",
    "ScraperSenadoVideos",
    "ScraperSenadoReunioesNotas",
    "ScraperSenadoCeaps",
    "ScraperSenadoContratacoesItens",
    "ScraperSenadoContratacoesGarantias",
    "ScraperSenadoContratacoesPagamentos",
    "ScraperSenadoContratacoesPagamentosDocumentos",
    "ScraperSenadoContratacoesPagamentosEmpenhos",
    "ScraperSenadoContratosAditivos",
    "ScraperSenadoAtasAcionamentos",
    "ScraperSenadoLicitacoesDetalhamentos",
    "ScraperSenadoTerceirizados",
    "ScraperSenadoMenoresAprendizes",
    "ScraperSenadoRecursosUtilizados",
    "ScraperSenadoAuxilioMoradia",
    "ScraperSenadoEscritoriosApoio",
    "ScraperSenadoContratos",
    "ScraperSenadoAtasRegistroPreco",
    "ScraperSenadoNotasEmpenho",
    "ScraperSenadoEmpresasContratadas",
    "ScraperSenadoLicitacoes",
    "ScraperSenadoContratacoesDiretas",
    "ScraperSenadoLicitacoesConvocacoes",
    "ScraperSenadoLicitacoesCredenciamentos",
    "ScraperSenadoSenadoresAposentados",
    "ScraperSenadoSenadoresAposentadosRegime",
    "ScraperSenadoSenadoresPensionistas",
    "ScraperSenadoServidores",
    "ScraperSenadoServidoresAtivos",
    "ScraperSenadoServidoresAposentados",
    "ScraperSenadoServidoresCedidosAoSenado",
    "ScraperSenadoServidoresCedidosPeloSenado",
    "ScraperSenadoServidoresExonerados",
    "ScraperSenadoServidoresPensionistas",
    "ScraperSenadoServidoresReferencias",
    "ScraperSenadoEstagiarios",
    "ScraperSenadoGabinetes",
    "ScraperSenadoQuantitativosSenadores",
    "ScraperSenadoSupridos",
    "ScraperSenadoSupridosAtos",
    "ScraperSenadoSupridosEmpenhos",
    "ScraperSenadoSupridosTransacoes",
    "ScraperSenadoSupridosMovimentacoes",
    "ScraperSenadoAutores",
    "ScraperSenadoDistribuicaoAutoria",
    "ScraperSenadoDistribuicaoRelatoria",
    "ScraperSenadoProcessosEmTramitacao",
    "ScraperSenadoSessoesDetalhes",
    "ScraperSenadoSessoesPauta",
    "ScraperSenadoSessoesResultados",
    "ScraperSenadoSessoesCongresso",
    "ScraperSenadoSessoesResultadosCongresso",
    "ScraperSenadoLegislaturas",
    "ScraperSenadoSessoesResumo",
    "ScraperSenadoSessoesProximas",
    "ScraperSenadoSessoesRealizadas",
    "ScraperSenadoDiscursos",
    "ScraperSenadoDiscursosArquivo",
    "ScraperSenadoDiscursosTexto",
    "ScraperSenadoSenadoresApartes",
    "ScraperSenadoSenadoresDiscursos",
    "ScraperSenadoOrientacoes",
    "ScraperSenadoSenadores",
    "ScraperSenadoSenadoresAfastados",
    "ScraperSenadoSenadoresCargos",
    "ScraperSenadoSenadoresComissoes",
    "ScraperSenadoSenadoresDetalhes",
    "ScraperSenadoSenadoresFiliacoes",
    "ScraperSenadoSenadoresHistoricoAcademico",
    "ScraperSenadoSenadoresLegislatura",
    "ScraperSenadoSenadoresLicencas",
    "ScraperSenadoSenadoresMandatos",
    "ScraperSenadoSenadoresProfissoes",
    "ScraperSenadoVotacoes",
    "ScraperSenadoVotacoesComissao",
    # Raspadores Playwright
    "ScraperANS",
    "ScraperANSNip",
    "ScraperAnatel",
    "ScraperAnatelNormasTextos",
    "ScraperCGUPedidos",
    "ScraperCGURecursos",
    "ScraperCGUPedidosTextos",
    "ScraperCGURecursosTextos",
    "ScraperANVISA",
    "ScraperDatalegis",
    "ScraperSaudeLegis",
    # Alias de retrocompatibilidade
    "IpeaScraper",
]
