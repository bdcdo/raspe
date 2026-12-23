"""Raspadores concretos do pacote raspe.

Reexporta todas as classes de raspador para permitir importação direta:

    from raspe.scrapers import ScraperCFM, ScraperANS

Os raspadores baseados em Playwright podem ser importados sem o extra
``browser`` instalado: o Playwright só é carregado quando o navegador é
efetivamente aberto.
"""

from .ans import ScraperANS
from .anvisa import ScraperANVISA
from .camara import ScraperCamaraDeputados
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
from .camara_orgaos import ScraperCamaraOrgaos, ScraperCamaraOrgaosDetalhes, ScraperCamaraOrgaosMembros
from .camara_proposicoes import ScraperCamaraProposicoes
from .camara_proposicoes_detalhes import (
    ScraperCamaraProposicoesAutores,
    ScraperCamaraProposicoesDetalhes,
    ScraperCamaraProposicoesRelacionadas,
    ScraperCamaraProposicoesTemas,
    ScraperCamaraProposicoesTramitacoes,
)
from .camara_votacoes import (
    ScraperCamaraOrientacoes,
    ScraperCamaraVotacoes,
    ScraperCamaraVotacoesDetalhes,
    ScraperCamaraVotos,
)
from .capes import ScraperCapes
from .cfm import ScraperCFM
from .datalegis import ScraperDatalegis
from .folha import ScraperFolha
from .ipea import IpeaScraper, ScraperIpea
from .nyt import ScraperNYT
from .presidencia import ScraperPresidencia
from .receita import ScraperReceita
from .receita_atos import ScraperReceitaRelacoes, ScraperReceitaTextos
from .saudelegis import ScraperSaudeLegis
from .senado import ScraperSenadoFederal
from .senado_processos import ScraperSenadoProcessos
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
from .senado_votacoes import ScraperSenadoOrientacoes, ScraperSenadoVotacoes, ScraperSenadoVotacoesComissao

__all__ = [
    # Raspadores HTTP
    "ScraperCamaraDeputados",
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
    "ScraperCamaraVotacoes",
    "ScraperCamaraVotacoesDetalhes",
    "ScraperCamaraVotos",
    "ScraperCapes",
    "ScraperCFM",
    "ScraperFolha",
    "ScraperIpea",
    "ScraperNYT",
    "ScraperPresidencia",
    "ScraperReceita",
    "ScraperReceitaRelacoes",
    "ScraperReceitaTextos",
    "ScraperSenadoFederal",
    "ScraperSenadoProcessos",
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
    "ScraperANVISA",
    "ScraperDatalegis",
    "ScraperSaudeLegis",
    # Alias de retrocompatibilidade
    "IpeaScraper",
]
