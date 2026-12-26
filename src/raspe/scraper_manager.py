"""Factory que resolve um raspador a partir do nome da fonte.

Permite escolher a fonte dinamicamente, a partir de uma string.
É uma alternativa às factories de `raspe` (`raspe.cfm()`, `raspe.ans()`, ...),
útil quando o nome da fonte vem de configuração ou entrada do usuário.
"""

from typing import Any, Type

from .abstract_scraper import AbstractScraper
from .scrapers.ans import ScraperANS
from .scrapers.anvisa import ScraperANVISA
from .scrapers.camara import ScraperCamaraDeputados
from .scrapers.camara_arquivos import ScraperCamaraArquivos
from .scrapers.camara_deputados import (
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
from .scrapers.camara_discursos import ScraperCamaraDiscursos
from .scrapers.camara_eventos import (
    ScraperCamaraEventos,
    ScraperCamaraEventosDeputados,
    ScraperCamaraEventosDetalhes,
    ScraperCamaraEventosOrgaos,
    ScraperCamaraEventosPauta,
)
from .scrapers.camara_frentes import ScraperCamaraFrentes, ScraperCamaraFrentesDetalhes, ScraperCamaraFrentesMembros
from .scrapers.camara_grupos import (
    ScraperCamaraGrupos,
    ScraperCamaraGruposDetalhes,
    ScraperCamaraGruposHistorico,
    ScraperCamaraGruposMembros,
)
from .scrapers.camara_legislaturas import ScraperCamaraLegislaturas, ScraperCamaraLideres, ScraperCamaraMesa
from .scrapers.camara_orgaos import ScraperCamaraOrgaos, ScraperCamaraOrgaosDetalhes, ScraperCamaraOrgaosMembros
from .scrapers.camara_partidos import (
    ScraperCamaraBlocos,
    ScraperCamaraBlocosPartidos,
    ScraperCamaraPartidos,
    ScraperCamaraPartidosDetalhes,
    ScraperCamaraPartidosLideres,
    ScraperCamaraPartidosMembros,
)
from .scrapers.camara_proposicoes import ScraperCamaraProposicoes
from .scrapers.camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from .scrapers.camara_referencias import ScraperCamaraReferencias
from .scrapers.camara_votacoes import (
    ScraperCamaraOrientacoes,
    ScraperCamaraVotacoes,
    ScraperCamaraVotacoesDetalhes,
    ScraperCamaraVotos,
)
from .scrapers.capes import ScraperCapes
from .scrapers.cfm import ScraperCFM
from .scrapers.folha import ScraperFolha
from .scrapers.ipea import ScraperIpea
from .scrapers.nyt import ScraperNYT
from .scrapers.presidencia import ScraperPresidencia
from .scrapers.receita import ScraperReceita
from .scrapers.receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from .scrapers.saudelegis import ScraperSaudeLegis
from .scrapers.senado import ScraperSenadoFederal
from .scrapers.senado_adm import (
    ScraperSenadoAuxilioMoradia,
    ScraperSenadoCeaps,
    ScraperSenadoEscritoriosApoio,
    ScraperSenadoGabinetes,
    ScraperSenadoQuantitativosSenadores,
    ScraperSenadoRecursosUtilizados,
)
from .scrapers.senado_aposentados import (
    ScraperSenadoSenadoresAposentados,
    ScraperSenadoSenadoresAposentadosRegime,
    ScraperSenadoSenadoresPensionistas,
)
from .scrapers.senado_blocos import ScraperSenadoBlocos, ScraperSenadoBlocosDetalhes, ScraperSenadoLiderancas
from .scrapers.senado_comissoes import (
    ScraperSenadoComissoes,
    ScraperSenadoComissoesDetalhes,
    ScraperSenadoComissoesMembros,
    ScraperSenadoComissoesMistasMembros,
)
from .scrapers.senado_composicoes import (
    ScraperSenadoComissoesMistas,
    ScraperSenadoComissoesMistasComposicao,
    ScraperSenadoComissoesTipo,
    ScraperSenadoComposicoes,
    ScraperSenadoComposicoesCongresso,
    ScraperSenadoMesaCongresso,
    ScraperSenadoMesaSenado,
)
from .scrapers.senado_contratacoes import (
    ScraperSenadoAtasRegistroPreco,
    ScraperSenadoContratacoesDiretas,
    ScraperSenadoContratos,
    ScraperSenadoEmpresasContratadas,
    ScraperSenadoLicitacoes,
    ScraperSenadoLicitacoesConvocacoes,
    ScraperSenadoLicitacoesCredenciamentos,
    ScraperSenadoNotasEmpenho,
)
from .scrapers.senado_contratacoes_detalhes import (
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
from .scrapers.senado_discursos import (
    ScraperSenadoDiscursos,
    ScraperSenadoDiscursosArquivo,
    ScraperSenadoDiscursosTexto,
    ScraperSenadoSenadoresApartes,
    ScraperSenadoSenadoresDiscursos,
)
from .scrapers.senado_gestao import (
    ScraperSenadoDiretoresCoordenadores,
    ScraperSenadoPrevisaoAposentadoria,
    ScraperSenadoQuadroCargosEfetivos,
    ScraperSenadoQuadroCargosEfetivosCategorias,
    ScraperSenadoQuadroEstabilidade,
    ScraperSenadoQuadroFuncoesComissionadas,
    ScraperSenadoQuantitativosCargosFuncoes,
    ScraperSenadoQuantitativosPessoal,
)
from .scrapers.senado_normas import ScraperSenadoNormas, ScraperSenadoNormasDetalhes, ScraperSenadoTermos
from .scrapers.senado_orcamento import ScraperSenadoOrcamentoLotes, ScraperSenadoOrcamentoOficios
from .scrapers.senado_processos import ScraperSenadoProcessos
from .scrapers.senado_processos_detalhes import (
    ScraperSenadoDocumentos,
    ScraperSenadoEmendas,
    ScraperSenadoPrazos,
    ScraperSenadoProcessosDetalhes,
    ScraperSenadoRelatorias,
)
from .scrapers.senado_referencias import ScraperSenadoReferencias
from .scrapers.senado_remuneracoes import ScraperSenadoHorasExtras, ScraperSenadoRemuneracoes
from .scrapers.senado_reunioes import ScraperSenadoReunioes, ScraperSenadoReunioesDocumentos
from .scrapers.senado_senadores import (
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
from .scrapers.senado_servidores import (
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
from .scrapers.senado_sessoes import (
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
from .scrapers.senado_supridos import (
    ScraperSenadoSupridos,
    ScraperSenadoSupridosAtos,
    ScraperSenadoSupridosEmpenhos,
    ScraperSenadoSupridosMovimentacoes,
    ScraperSenadoSupridosTransacoes,
)
from .scrapers.senado_taquigrafia import (
    ScraperSenadoNotasTaquigraficas,
    ScraperSenadoReunioesNotas,
    ScraperSenadoVideos,
)
from .scrapers.senado_tramitacao import (
    ScraperSenadoAutores,
    ScraperSenadoDistribuicaoAutoria,
    ScraperSenadoDistribuicaoRelatoria,
    ScraperSenadoProcessosEmTramitacao,
)
from .scrapers.senado_vetos import ScraperSenadoVetos, ScraperSenadoVetosDispositivos, ScraperSenadoVetosVotacoes
from .scrapers.senado_votacoes import ScraperSenadoOrientacoes, ScraperSenadoVotacoes, ScraperSenadoVotacoesComissao

# Mapeia o nome da fonte (em maiúsculas) para a classe do raspador.
# Deve cobrir todas as factories expostas em `raspe.__all__`.
_MAPPING: dict[str, Type[AbstractScraper]] = {
    # Raspadores HTTP
    "PRESIDENCIA": ScraperPresidencia,
    "IPEA": ScraperIpea,
    "SENADO": ScraperSenadoFederal,
    "SENADO_PROCESSOS": ScraperSenadoProcessos,
    "SENADO_PROCESSOS_DETALHES": ScraperSenadoProcessosDetalhes,
    "SENADO_DOCUMENTOS": ScraperSenadoDocumentos,
    "SENADO_EMENDAS": ScraperSenadoEmendas,
    "SENADO_RELATORIAS": ScraperSenadoRelatorias,
    "SENADO_PRAZOS": ScraperSenadoPrazos,
    "SENADO_BLOCOS": ScraperSenadoBlocos,
    "SENADO_BLOCOS_DETALHES": ScraperSenadoBlocosDetalhes,
    "SENADO_LIDERANCAS": ScraperSenadoLiderancas,
    "SENADO_COMISSOES": ScraperSenadoComissoes,
    "SENADO_COMISSOES_DETALHES": ScraperSenadoComissoesDetalhes,
    "SENADO_COMISSOES_MEMBROS": ScraperSenadoComissoesMembros,
    "SENADO_COMISSOES_MISTAS_MEMBROS": ScraperSenadoComissoesMistasMembros,
    "SENADO_COMISSOES_MISTAS": ScraperSenadoComissoesMistas,
    "SENADO_COMISSOES_MISTAS_COMPOSICAO": ScraperSenadoComissoesMistasComposicao,
    "SENADO_COMISSOES_TIPO": ScraperSenadoComissoesTipo,
    "SENADO_COMPOSICOES": ScraperSenadoComposicoes,
    "SENADO_COMPOSICOES_CONGRESSO": ScraperSenadoComposicoesCongresso,
    "SENADO_MESA_CONGRESSO": ScraperSenadoMesaCongresso,
    "SENADO_MESA_SENADO": ScraperSenadoMesaSenado,
    "SENADO_REUNIOES": ScraperSenadoReunioes,
    "SENADO_REUNIOES_DOCUMENTOS": ScraperSenadoReunioesDocumentos,
    "SENADO_REFERENCIAS": ScraperSenadoReferencias,
    "SENADO_SESSOES": ScraperSenadoSessoes,
    "SENADO_VETOS": ScraperSenadoVetos,
    "SENADO_VETOS_DISPOSITIVOS": ScraperSenadoVetosDispositivos,
    "SENADO_VETOS_VOTACOES": ScraperSenadoVetosVotacoes,
    "SENADO_NORMAS": ScraperSenadoNormas,
    "SENADO_NORMAS_DETALHES": ScraperSenadoNormasDetalhes,
    "SENADO_TERMOS": ScraperSenadoTermos,
    "SENADO_ORCAMENTO_LOTES": ScraperSenadoOrcamentoLotes,
    "SENADO_ORCAMENTO_OFICIOS": ScraperSenadoOrcamentoOficios,
    "SENADO_NOTAS_TAQUIGRAFICAS": ScraperSenadoNotasTaquigraficas,
    "SENADO_VIDEOS": ScraperSenadoVideos,
    "SENADO_REUNIOES_NOTAS": ScraperSenadoReunioesNotas,
    "SENADO_CEAPS": ScraperSenadoCeaps,
    "SENADO_RECURSOS_UTILIZADOS": ScraperSenadoRecursosUtilizados,
    "SENADO_AUXILIO_MORADIA": ScraperSenadoAuxilioMoradia,
    "SENADO_ESCRITORIOS_APOIO": ScraperSenadoEscritoriosApoio,
    "SENADO_CONTRATOS": ScraperSenadoContratos,
    "SENADO_ATAS_REGISTRO_PRECO": ScraperSenadoAtasRegistroPreco,
    "SENADO_NOTAS_EMPENHO": ScraperSenadoNotasEmpenho,
    "SENADO_EMPRESAS_CONTRATADAS": ScraperSenadoEmpresasContratadas,
    "SENADO_LICITACOES": ScraperSenadoLicitacoes,
    "SENADO_CONTRATACOES_DIRETAS": ScraperSenadoContratacoesDiretas,
    "SENADO_LICITACOES_CONVOCACOES": ScraperSenadoLicitacoesConvocacoes,
    "SENADO_LICITACOES_CREDENCIAMENTOS": ScraperSenadoLicitacoesCredenciamentos,
    "SENADO_SENADORES_APOSENTADOS": ScraperSenadoSenadoresAposentados,
    "SENADO_SENADORES_APOSENTADOS_REGIME": ScraperSenadoSenadoresAposentadosRegime,
    "SENADO_SENADORES_PENSIONISTAS": ScraperSenadoSenadoresPensionistas,
    "SENADO_SERVIDORES": ScraperSenadoServidores,
    "SENADO_SERVIDORES_ATIVOS": ScraperSenadoServidoresAtivos,
    "SENADO_SERVIDORES_APOSENTADOS": ScraperSenadoServidoresAposentados,
    "SENADO_SERVIDORES_CEDIDOS_AO_SENADO": ScraperSenadoServidoresCedidosAoSenado,
    "SENADO_SERVIDORES_CEDIDOS_PELO_SENADO": ScraperSenadoServidoresCedidosPeloSenado,
    "SENADO_SERVIDORES_EXONERADOS": ScraperSenadoServidoresExonerados,
    "SENADO_SERVIDORES_PENSIONISTAS": ScraperSenadoServidoresPensionistas,
    "SENADO_SERVIDORES_REFERENCIAS": ScraperSenadoServidoresReferencias,
    "SENADO_ESTAGIARIOS": ScraperSenadoEstagiarios,
    "SENADO_GABINETES": ScraperSenadoGabinetes,
    "SENADO_QUANTITATIVOS_SENADORES": ScraperSenadoQuantitativosSenadores,
    "SENADO_SUPRIDOS": ScraperSenadoSupridos,
    "SENADO_SUPRIDOS_ATOS": ScraperSenadoSupridosAtos,
    "SENADO_SUPRIDOS_EMPENHOS": ScraperSenadoSupridosEmpenhos,
    "SENADO_SUPRIDOS_TRANSACOES": ScraperSenadoSupridosTransacoes,
    "SENADO_SUPRIDOS_MOVIMENTACOES": ScraperSenadoSupridosMovimentacoes,
    "SENADO_REMUNERACOES": ScraperSenadoRemuneracoes,
    "SENADO_HORAS_EXTRAS": ScraperSenadoHorasExtras,
    "SENADO_QUANTITATIVOS_PESSOAL": ScraperSenadoQuantitativosPessoal,
    "SENADO_QUANTITATIVOS_CARGOS_FUNCOES": ScraperSenadoQuantitativosCargosFuncoes,
    "SENADO_PREVISAO_APOSENTADORIA": ScraperSenadoPrevisaoAposentadoria,
    "SENADO_QUADRO_ESTABILIDADE": ScraperSenadoQuadroEstabilidade,
    "SENADO_DIRETORES_COORDENADORES": ScraperSenadoDiretoresCoordenadores,
    "SENADO_QUADRO_CARGOS_EFETIVOS": ScraperSenadoQuadroCargosEfetivos,
    "SENADO_QUADRO_CARGOS_EFETIVOS_CATEGORIAS": ScraperSenadoQuadroCargosEfetivosCategorias,
    "SENADO_QUADRO_FUNCOES_COMISSIONADAS": ScraperSenadoQuadroFuncoesComissionadas,
    "SENADO_CONTRATACOES_ITENS": ScraperSenadoContratacoesItens,
    "SENADO_CONTRATACOES_GARANTIAS": ScraperSenadoContratacoesGarantias,
    "SENADO_CONTRATACOES_PAGAMENTOS": ScraperSenadoContratacoesPagamentos,
    "SENADO_CONTRATACOES_PAGAMENTOS_DOCUMENTOS": ScraperSenadoContratacoesPagamentosDocumentos,
    "SENADO_CONTRATACOES_PAGAMENTOS_EMPENHOS": ScraperSenadoContratacoesPagamentosEmpenhos,
    "SENADO_CONTRATOS_ADITIVOS": ScraperSenadoContratosAditivos,
    "SENADO_ATAS_ACIONAMENTOS": ScraperSenadoAtasAcionamentos,
    "SENADO_LICITACOES_DETALHAMENTOS": ScraperSenadoLicitacoesDetalhamentos,
    "SENADO_TERCEIRIZADOS": ScraperSenadoTerceirizados,
    "SENADO_MENORES_APRENDIZES": ScraperSenadoMenoresAprendizes,
    "SENADO_AUTORES": ScraperSenadoAutores,
    "SENADO_PROCESSOS_EM_TRAMITACAO": ScraperSenadoProcessosEmTramitacao,
    "SENADO_DISTRIBUICAO_AUTORIA": ScraperSenadoDistribuicaoAutoria,
    "SENADO_DISTRIBUICAO_RELATORIA": ScraperSenadoDistribuicaoRelatoria,
    "SENADO_SESSOES_PAUTA": ScraperSenadoSessoesPauta,
    "SENADO_SESSOES_DETALHES": ScraperSenadoSessoesDetalhes,
    "SENADO_SESSOES_RESULTADOS": ScraperSenadoSessoesResultados,
    "SENADO_SESSOES_CONGRESSO": ScraperSenadoSessoesCongresso,
    "SENADO_SESSOES_RESULTADOS_CONGRESSO": ScraperSenadoSessoesResultadosCongresso,
    "SENADO_LEGISLATURAS": ScraperSenadoLegislaturas,
    "SENADO_SESSOES_RESUMO": ScraperSenadoSessoesResumo,
    "SENADO_SESSOES_REALIZADAS": ScraperSenadoSessoesRealizadas,
    "SENADO_SESSOES_PROXIMAS": ScraperSenadoSessoesProximas,
    "SENADO_DISCURSOS": ScraperSenadoDiscursos,
    "SENADO_DISCURSOS_ARQUIVO": ScraperSenadoDiscursosArquivo,
    "SENADO_SENADORES_DISCURSOS": ScraperSenadoSenadoresDiscursos,
    "SENADO_SENADORES_APARTES": ScraperSenadoSenadoresApartes,
    "SENADO_DISCURSOS_TEXTO": ScraperSenadoDiscursosTexto,
    "SENADO_SENADORES": ScraperSenadoSenadores,
    "SENADO_SENADORES_AFASTADOS": ScraperSenadoSenadoresAfastados,
    "SENADO_SENADORES_LEGISLATURA": ScraperSenadoSenadoresLegislatura,
    "SENADO_SENADORES_DETALHES": ScraperSenadoSenadoresDetalhes,
    "SENADO_SENADORES_PROFISSOES": ScraperSenadoSenadoresProfissoes,
    "SENADO_SENADORES_MANDATOS": ScraperSenadoSenadoresMandatos,
    "SENADO_SENADORES_LICENCAS": ScraperSenadoSenadoresLicencas,
    "SENADO_SENADORES_HISTORICO_ACADEMICO": ScraperSenadoSenadoresHistoricoAcademico,
    "SENADO_SENADORES_FILIACOES": ScraperSenadoSenadoresFiliacoes,
    "SENADO_SENADORES_COMISSOES": ScraperSenadoSenadoresComissoes,
    "SENADO_SENADORES_CARGOS": ScraperSenadoSenadoresCargos,
    "SENADO_VOTACOES": ScraperSenadoVotacoes,
    "SENADO_VOTACOES_COMISSAO": ScraperSenadoVotacoesComissao,
    "SENADO_ORIENTACOES": ScraperSenadoOrientacoes,
    "CAMARA": ScraperCamaraDeputados,
    "CAMARA_PROPOSICOES": ScraperCamaraProposicoes,
    "CAMARA_VOTACOES": ScraperCamaraVotacoes,
    "CAMARA_VOTACOES_DETALHES": ScraperCamaraVotacoesDetalhes,
    "CAMARA_VOTOS": ScraperCamaraVotos,
    "CAMARA_ORIENTACOES": ScraperCamaraOrientacoes,
    "CAMARA_REFERENCIAS": ScraperCamaraReferencias,
    "CAMARA_GRUPOS": ScraperCamaraGrupos,
    "CAMARA_GRUPOS_DETALHES": ScraperCamaraGruposDetalhes,
    "CAMARA_GRUPOS_HISTORICO": ScraperCamaraGruposHistorico,
    "CAMARA_GRUPOS_MEMBROS": ScraperCamaraGruposMembros,
    "CAMARA_FRENTES": ScraperCamaraFrentes,
    "CAMARA_FRENTES_DETALHES": ScraperCamaraFrentesDetalhes,
    "CAMARA_FRENTES_MEMBROS": ScraperCamaraFrentesMembros,
    "CAMARA_LEGISLATURAS": ScraperCamaraLegislaturas,
    "CAMARA_ARQUIVOS": ScraperCamaraArquivos,
    "CAMARA_LIDERES": ScraperCamaraLideres,
    "CAMARA_MESA": ScraperCamaraMesa,
    "CAMARA_PARTIDOS": ScraperCamaraPartidos,
    "CAMARA_PARTIDOS_DETALHES": ScraperCamaraPartidosDetalhes,
    "CAMARA_PARTIDOS_MEMBROS": ScraperCamaraPartidosMembros,
    "CAMARA_PARTIDOS_LIDERES": ScraperCamaraPartidosLideres,
    "CAMARA_BLOCOS": ScraperCamaraBlocos,
    "CAMARA_BLOCOS_PARTIDOS": ScraperCamaraBlocosPartidos,
    "CAMARA_EVENTOS": ScraperCamaraEventos,
    "CAMARA_EVENTOS_DETALHES": ScraperCamaraEventosDetalhes,
    "CAMARA_EVENTOS_DEPUTADOS": ScraperCamaraEventosDeputados,
    "CAMARA_EVENTOS_ORGAOS": ScraperCamaraEventosOrgaos,
    "CAMARA_EVENTOS_PAUTA": ScraperCamaraEventosPauta,
    "CAMARA_ORGAOS": ScraperCamaraOrgaos,
    "CAMARA_ORGAOS_DETALHES": ScraperCamaraOrgaosDetalhes,
    "CAMARA_ORGAOS_MEMBROS": ScraperCamaraOrgaosMembros,
    "CAMARA_DISCURSOS": ScraperCamaraDiscursos,
    "CAMARA_PROPOSICOES_DETALHES": ScraperCamaraProposicoesDetalhes,
    "CAMARA_PROPOSICOES_AUTORES": ScraperCamaraProposicoesAutores,
    "CAMARA_PROPOSICOES_RELACIONADAS": ScraperCamaraProposicoesRelacionadas,
    "CAMARA_PROPOSICOES_TEMAS": ScraperCamaraProposicoesTemas,
    "CAMARA_PROPOSICOES_TRAMITACOES": ScraperCamaraProposicoesTramitacoes,
    "CAMARA_DEPUTADOS": ScraperCamaraListaDeputados,
    "CAMARA_DEPUTADOS_DETALHES": ScraperCamaraDeputadosDetalhes,
    "CAMARA_DESPESAS": ScraperCamaraDespesas,
    "CAMARA_DEPUTADOS_FRENTES": ScraperCamaraDeputadosFrentes,
    "CAMARA_DEPUTADOS_HISTORICO": ScraperCamaraDeputadosHistorico,
    "CAMARA_DEPUTADOS_MANDATOS_EXTERNOS": ScraperCamaraDeputadosMandatosExternos,
    "CAMARA_DEPUTADOS_OCUPACOES": ScraperCamaraDeputadosOcupacoes,
    "CAMARA_DEPUTADOS_ORGAOS": ScraperCamaraDeputadosOrgaos,
    "CAMARA_DEPUTADOS_PROFISSOES": ScraperCamaraDeputadosProfissoes,
    "CAPES": ScraperCapes,
    "CFM": ScraperCFM,
    "FOLHA": ScraperFolha,
    "NYT": ScraperNYT,
    "RECEITA": ScraperReceita,
    "RECEITA_RELACOES": ScraperReceitaRelacoes,
    "RECEITA_TEXTOS": ScraperReceitaTextos,
    # Raspadores Playwright (requerem o extra `browser` para rodar)
    "SAUDELEGIS": ScraperSaudeLegis,
    "ANS": ScraperANS,
    "ANVISA": ScraperANVISA,
}


def scraper(nome_buscador: str, **kwargs: Any) -> AbstractScraper:
    """Retorna o raspador correspondente à fonte solicitada.

    Args:
        nome_buscador: Nome da fonte, sem diferenciar maiúsculas de minúsculas
            (ex.: "CFM", "cfm", "Folha").
        **kwargs: Repassados ao construtor do raspador (ex.: `api_key` para o
            NYT, `headless` para os raspadores com navegador).

    Returns:
        AbstractScraper: Instância do raspador correspondente.

    Raises:
        ValueError: Se a fonte não for suportada.

    Examples:
        >>> scraper("CFM").raspar(pesquisa="doença rara")  # doctest: +SKIP
        >>> scraper("ans", headless=False)  # doctest: +SKIP
    """

    try:
        klas = _MAPPING[nome_buscador.upper()]
    except KeyError as exc:
        suportados = ", ".join(sorted(_MAPPING))
        raise ValueError(
            f"Buscador '{nome_buscador}' ainda não é suportado. Disponíveis: {suportados}."
        ) from exc

    return klas(**kwargs)
