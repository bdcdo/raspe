"""Schemas de ``raspe.camara().raspar()``: legislação federal na busca da Câmara."""

import difflib
from typing import Annotated, Literal, get_args

from pydantic import BeforeValidator, Field

from .base import AnoMixin, OutputBase, PaginasMixin, PesquisaOpcionalMixin, sem_caixa_nem_acento

# Os tipos de norma do filtro de legislação federal do formulário da busca (https://www.camara.leg.br/legislacao),
# na ordem e na grafia dele, levantados em 2026-12-25. O portal diferencia a caixa e não avisa do tipo que não
# conhece: tipo=lei ordinária e tipo=PL voltam a busca vazia. Aceita vários, separados por vírgula.
OpcoesTipoNorma = Literal[
    "Decreto",
    "Decreto Legislativo",
    "Decreto-Lei",
    "Emenda Constitucional",
    "Lei Complementar",
    "Lei Ordinária",
    "Medida Provisória",
    "Resolução da Câmara dos Deputados",
    "Alvará",
    "Ata Sem Número",
    "Ato Complementar",
    "Ato Conjunto",
    "Ato Conjunto Sem Número",
    "Ato Declaratório",
    "Ato Declaratório Sem Número",
    "Ato Declaratório do Presidente da Mesa",
    "Ato Institucional",
    "Ato Sem Número",
    "Ato da Mesa Sem Número",
    "Ato do Comando Supremo da Revolução",
    "Ato do Presidente da Mesa",
    "Ato do Presidente da Mesa Sem Número",
    "Ato do Primeiro-Vice-Presidente Sem Número",
    "Carta Imperial",
    "Carta Patente Sem Número",
    "Carta Régia Sem Número",
    "Carta Sem Número",
    "Carta de Lei",
    "Carta de Lei Sem Número",
    "Carta de Ratificação",
    "Constituição",
    "Constituição. ADCT",
    "Decisão do Presidente Sem Número",
    "Decreto Legislativo do Congresso Nacional",
    "Decreto Reservado",
    "Decreto Sem Número",
    "Decreto do Conselho de Ministros",
    "Emenda Constitucional Sem Número",
    "Emenda Constitucional de Revisão",
    "Exposição de Motivos",
    "Lei",
    "Lei Constitucional",
    "Lei Delegada",
    "Lei Sem Número",
    "Manifesto sem número",
    "Mensagem",
    "Mensagem Sem Número",
    "Pacto",
    "Pacto Republicano",
    "Portaria",
    "Portaria Conjunta",
    "Portaria Sem Número",
    "Proclamação Sem Número",
    "Protocolo Sem Número",
    "Regulamento",
    "Resolução da Assembléia Nacional Constituinte",
    "Resolução da Mesa Sem Número",
    "Resolução do Congresso Nacional",
    "Resolução do Senado Federal",
]
_TIPOS_DE_NORMA: tuple[str, ...] = get_args(OpcoesTipoNorma)
_TIPO_POR_GRAFIA = {sem_caixa_nem_acento(tipo): tipo for tipo in _TIPOS_DE_NORMA}


def _tipos_na_grafia_do_portal(valor: object) -> object:
    """Passa cada tipo da lista separada por vírgula à grafia do portal e recusa o tipo que ele não conhece.

    Args:
        valor: O ``tipo_materia`` recebido.

    Returns:
        object: Os tipos na grafia do portal, separados por vírgula; vazio se não veio tipo. O que não é
        texto passa como veio, para o ``str`` do campo recusá-lo.

    Raises:
        ValueError: Se algum tipo não está entre as opções do filtro, ou se só vieram vírgulas.
    """
    if not isinstance(valor, str):
        return valor
    partes = [parte for parte in valor.split(",") if parte.strip()]
    if valor.strip() and not partes:
        raise ValueError(f"nenhum tipo de norma em {valor!r}; vazio não filtra.")
    tipos = []
    for parte in partes:
        grafia = sem_caixa_nem_acento(parte)
        if grafia not in _TIPO_POR_GRAFIA:
            parecidos = difflib.get_close_matches(grafia, _TIPO_POR_GRAFIA, n=1)
            dica = f" Você quis dizer {_TIPO_POR_GRAFIA[parecidos[0]]!r}?" if parecidos else ""
            raise ValueError(
                f"tipo de norma {parte.strip()!r} fora das opções do filtro da Câmara.{dica} "
                f"Opções: {'; '.join(_TIPOS_DE_NORMA)}."
            )
        tipos.append(_TIPO_POR_GRAFIA[grafia])
    return ",".join(tipos)


TipoNormaNoPortal = Annotated[str, BeforeValidator(_tipos_na_grafia_do_portal)]


class InputCamara(PaginasMixin, AnoMixin, PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperCamaraDeputados.raspar()``."""

    ano: int | None = Field(default=None, description="Ano da norma, com quatro dígitos.", examples=[2023])
    tipo_materia: TipoNormaNoPortal = Field(
        default="",
        description=(
            "Tipo de norma, como no filtro da busca da Câmara, em qualquer caixa e com ou sem acentos; vários vão "
            "separados por vírgula, e vazio não filtra. Tipo fora das opções do filtro levanta `ValidationError`."
        ),
        examples=["Lei Ordinária"],
    )


class OutputCamara(OutputBase):
    """Normas na busca de legislação da Câmara dos Deputados."""

    link: str = Field(
        description="Endereço da norma no portal da Câmara.",
        examples=[
            "https://www2.camara.leg.br/legin/fed/decret/1910-1919/"
            "decreto-8332-3-novembro-1910-498462-norma-pe.html"
        ],
    )
    titulo: str = Field(
        description="Tipo, número e data da norma.",
        examples=["Decreto nº 8.332, de 3 de Novembro de 1910"],
    )
    ementa: str | None = Field(
        description="Ementa da norma, ou nulo quando o portal não a traz.",
        examples=["Approva o Codigo do Processo Civil e Commercial do Distrito Federal"],
    )
    situacao: str | None = Field(
        description="Situação da norma, ou nulo quando o portal não a preenche.",
        examples=["Revogada"],
    )
