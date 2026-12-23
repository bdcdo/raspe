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
    PaginasMixin,
    PesquisaNavegadorMixin,
    PesquisaObrigatoriaMixin,
    PesquisaOpcionalMixin,
    conferir_saida,
    descrever_tipo,
    validar_entrada,
)
from .camara import InputCamara
from .camara_proposicoes import InputCamaraProposicoes, OutputCamaraProposicoes
from .capes import InputCapes, OutputCapes
from .cfm import InputCFM, OutputCFM
from .datalegis import InputDatalegis, OutputDatalegis
from .folha import InputFolha, OutputFolha
from .ipea import InputIpea, OutputIpea
from .nyt import InputNYT, OutputNYT
from .presidencia import InputPresidencia, OutputPresidencia
from .receita import InputReceita, OutputReceita
from .saudelegis import InputSaudeLegis, OutputSaudeLegis
from .senado import InputSenado
from .senado_processos import InputSenadoProcessos, OutputSenadoProcessos

__all__ = [
    "AnoMixin",
    "InputBase",
    "InputCFM",
    "InputCamara",
    "InputCamaraProposicoes",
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
    "IntervaloDatasMixin",
    "OutputBase",
    "OutputCFM",
    "OutputCamaraProposicoes",
    "OutputCapes",
    "OutputDatalegis",
    "OutputFolha",
    "OutputIpea",
    "OutputNYT",
    "OutputPresidencia",
    "OutputReceita",
    "OutputSaudeLegis",
    "OutputSenadoProcessos",
    "PaginasMixin",
    "PesquisaNavegadorMixin",
    "PesquisaObrigatoriaMixin",
    "PesquisaOpcionalMixin",
    "conferir_saida",
    "descrever_tipo",
    "validar_entrada",
]
