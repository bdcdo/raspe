"""Schemas pydantic de entrada e saída de ``raspar()``, um módulo por raspador.

O schema de entrada (``Input<Raspador>``) lista os parâmetros que ``raspar()``
aceita; o de saída (``Output<Raspador>``), as colunas do DataFrame que ele
devolve. Cada raspador aponta para os seus nos atributos de classe
``schema_entrada`` e ``schema_saida``. ``docs/colunas.md`` é gerado a partir dos
schemas de saída por :mod:`raspe.schemas.documentacao`.
"""

from .base import (
    AnoMixin,
    InputBase,
    IntervaloDatasMixin,
    OutputBase,
    OutputRaiz,
    PaginasMixin,
    PesquisaNavegadorMixin,
    PesquisaObrigatoriaMixin,
    PesquisaOpcionalMixin,
    conferir_saida,
    descrever_tipo,
    validar_entrada,
)
from .camara import InputCamara, OutputCamara
from .camara_deputados import (
    InputCamaraDeputados,
    InputCamaraDeputadosOrgaos,
    InputCamaraDespesas,
    InputCamaraPorDeputado,
    OutputCamaraDeputados,
    OutputCamaraDeputadosDetalhes,
    OutputCamaraDeputadosFrentes,
    OutputCamaraDeputadosHistorico,
    OutputCamaraDeputadosMandatosExternos,
    OutputCamaraDeputadosOcupacoes,
    OutputCamaraDeputadosOrgaos,
    OutputCamaraDeputadosProfissoes,
    OutputCamaraDespesas,
)
from .camara_discursos import InputCamaraDiscursos, OutputCamaraDiscursos
from .camara_eventos import (
    InputCamaraEventos,
    InputCamaraPorEvento,
    OutputCamaraEventos,
    OutputCamaraEventosDeputados,
    OutputCamaraEventosDetalhes,
    OutputCamaraEventosOrgaos,
    OutputCamaraEventosPauta,
)
from .camara_orgaos import (
    InputCamaraOrgaos,
    InputCamaraOrgaosMembros,
    InputCamaraPorOrgao,
    OutputCamaraOrgaos,
    OutputCamaraOrgaosDetalhes,
    OutputCamaraOrgaosMembros,
)
from .camara_proposicoes import InputCamaraProposicoes, OutputCamaraProposicoes
from .camara_proposicoes_detalhes import (
    InputCamaraPorProposicao,
    InputCamaraTramitacoes,
    OutputCamaraProposicoesAutores,
    OutputCamaraProposicoesDetalhes,
    OutputCamaraProposicoesRelacionadas,
    OutputCamaraProposicoesTemas,
    OutputCamaraProposicoesTramitacoes,
)
from .camara_votacoes import (
    InputCamaraPorVotacao,
    InputCamaraVotacoes,
    OutputCamaraOrientacoes,
    OutputCamaraVotacoes,
    OutputCamaraVotacoesDetalhes,
    OutputCamaraVotos,
)
from .capes import InputCapes, OutputCapes
from .cfm import InputCFM, OutputCFM
from .datalegis import InputDatalegis, OutputDatalegis
from .folha import InputFolha, OutputFolha
from .ipea import InputIpea, OutputIpea
from .nyt import InputNYT, OutputNYT
from .presidencia import InputPresidencia, OutputPresidencia
from .receita import InputReceita, OutputReceita
from .saudelegis import InputSaudeLegis, OutputSaudeLegis
from .senado import InputSenado, OutputSenado
from .senado_processos import InputSenadoProcessos, OutputSenadoProcessos
from .senado_votacoes import (
    InputSenadoOrientacoes,
    InputSenadoVotacoes,
    InputSenadoVotacoesComissao,
    OutputSenadoOrientacoes,
    OutputSenadoVotacoes,
    OutputSenadoVotacoesComissao,
)

__all__ = [
    "AnoMixin",
    "InputBase",
    "InputCFM",
    "InputCamara",
    "InputCamaraEventos",
    "InputCamaraPorEvento",
    "InputCamaraOrgaos",
    "InputCamaraOrgaosMembros",
    "InputCamaraPorOrgao",
    "InputCamaraDiscursos",
    "InputCamaraPorProposicao",
    "InputCamaraTramitacoes",
    "InputCamaraDeputados",
    "InputCamaraDeputadosOrgaos",
    "InputCamaraDespesas",
    "InputCamaraPorDeputado",
    "InputCamaraPorVotacao",
    "InputCamaraProposicoes",
    "InputCamaraVotacoes",
    "InputCapes",
    "InputDatalegis",
    "InputFolha",
    "InputIpea",
    "InputNYT",
    "InputPresidencia",
    "InputReceita",
    "InputSaudeLegis",
    "InputSenado",
    "InputSenadoProcessos",
    "InputSenadoOrientacoes",
    "InputSenadoVotacoes",
    "InputSenadoVotacoesComissao",
    "IntervaloDatasMixin",
    "OutputBase",
    "OutputCFM",
    "OutputCamara",
    "OutputCamaraEventos",
    "OutputCamaraEventosDeputados",
    "OutputCamaraEventosDetalhes",
    "OutputCamaraEventosOrgaos",
    "OutputCamaraEventosPauta",
    "OutputCamaraOrgaos",
    "OutputCamaraOrgaosDetalhes",
    "OutputCamaraOrgaosMembros",
    "OutputCamaraDiscursos",
    "OutputCamaraProposicoesAutores",
    "OutputCamaraProposicoesDetalhes",
    "OutputCamaraProposicoesRelacionadas",
    "OutputCamaraProposicoesTemas",
    "OutputCamaraProposicoesTramitacoes",
    "OutputCamaraDeputados",
    "OutputCamaraDeputadosDetalhes",
    "OutputCamaraDeputadosFrentes",
    "OutputCamaraDeputadosHistorico",
    "OutputCamaraDeputadosMandatosExternos",
    "OutputCamaraDeputadosOcupacoes",
    "OutputCamaraDeputadosOrgaos",
    "OutputCamaraDeputadosProfissoes",
    "OutputCamaraDespesas",
    "OutputCamaraOrientacoes",
    "OutputCamaraProposicoes",
    "OutputCamaraVotacoes",
    "OutputCamaraVotacoesDetalhes",
    "OutputCamaraVotos",
    "OutputCapes",
    "OutputDatalegis",
    "OutputFolha",
    "OutputIpea",
    "OutputNYT",
    "OutputRaiz",
    "OutputPresidencia",
    "OutputReceita",
    "OutputSaudeLegis",
    "OutputSenado",
    "OutputSenadoProcessos",
    "OutputSenadoOrientacoes",
    "OutputSenadoVotacoes",
    "OutputSenadoVotacoesComissao",
    "PaginasMixin",
    "PesquisaNavegadorMixin",
    "PesquisaObrigatoriaMixin",
    "PesquisaOpcionalMixin",
    "conferir_saida",
    "descrever_tipo",
    "validar_entrada",
]
