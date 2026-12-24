"""Schemas das legislaturas da Câmara, dos líderes e da Mesa na API de Dados Abertos.

Servem a ``raspe.camara_legislaturas()``, ``camara_lideres()`` e ``camara_mesa()``.
O ``id`` de ``camara_legislaturas()`` é o ``id_legislatura`` das demais (57 é a de
2023 a 2027).
"""

from datetime import date
from typing import Any

from pydantic import Field, field_validator

from raspe.exceptions import ValidationError as ScraperValidationError
from raspe.utils import validar_data

from .base import InputBase, OutputRaiz, campo_de_ids

_API = "https://dadosabertos.camara.leg.br/api/v2"


def _id_legislatura(exemplo: int) -> Any:
    """Campo obrigatório ``id_legislatura``, que aceita valor ou lista."""
    return campo_de_ids(
        "Legislatura, como o `id` de `raspe.camara_legislaturas()` (57 é a de 2023 a 2027).", exemplo,
        obrigatorio=True,
    )


class InputCamaraLegislaturas(InputBase):
    """Parâmetros de ``ScraperCamaraLegislaturas.raspar()``: sem filtro, todas."""

    id_legislatura: int | list[int] | None = campo_de_ids("Legislatura (57 é a de 2023 a 2027).", 57)
    data: str | date | None = Field(
        default=None,
        description="Dia, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD: a legislatura em curso nele. Sem id.",
        examples=["2010-05-05"],
    )

    @field_validator("data")
    @classmethod
    def _normalizar_data(cls, data: str | date | None) -> str | None:
        """Normaliza o dia para ``YYYY-MM-DD``, como as datas das demais tabelas, e recusa dia impossível."""
        try:
            return validar_data(str(data) if isinstance(data, date) else data, "data")
        except ScraperValidationError as erro:
            raise ValueError(str(erro)) from erro


class InputCamaraPorLegislatura(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de uma legislatura (líderes, Mesa)."""

    id_legislatura: int | list[int] = _id_legislatura(57)


class OutputCamaraLegislaturas(OutputRaiz):
    """Legislaturas da Câmara (``/legislaturas``, ``/legislaturas/{id}``)."""

    id_legislatura: int | None = Field(description="Legislatura pedida em `id_legislatura`, ou nulo.", examples=[57])
    id: int = Field(description="Número da legislatura.", examples=[57])
    uri: str = Field(description="Endereço da legislatura na API.", examples=[f"{_API}/legislaturas/57"])
    data_inicio: str = Field(description="Início, AAAA-MM-DD.", examples=["2023-02-01"])
    data_fim: str = Field(description="Fim, AAAA-MM-DD.", examples=["2027-01-31"])


class _PorLegislatura(OutputRaiz):
    """Coluna ``id_legislatura``; vem antes das demais nas tabelas que a põem à direita na lista de bases."""

    id_legislatura: int = Field(description="Legislatura pedida em `id_legislatura`.", examples=[53])


class OutputCamaraLideres(_PorLegislatura):
    """Líderes, vice-líderes e representantes numa legislatura (``/legislaturas/{id}/lideres``)."""

    parlamentar_id: int = Field(
        description="Deputado, o `id` de `raspe.camara_deputados()`.", examples=[73801]
    )
    parlamentar_uri: str = Field(description="Endereço do deputado na API.", examples=[f"{_API}/deputados/73801"])
    parlamentar_nome: str = Field(description="Nome parlamentar.", examples=["RENILDO CALHEIROS"])
    parlamentar_sigla_partido: str | None = Field(description="Partido do deputado.", examples=["PT"])
    parlamentar_uri_partido: str | None = Field(description="Partido na API.", examples=[f"{_API}/partidos/36844"])
    parlamentar_sigla_uf: str | None = Field(description="Unidade da federação.", examples=["SP"])
    parlamentar_id_legislatura: int | None = Field(description="Legislatura do deputado.", examples=[53])
    parlamentar_email: str | None = Field(
        description="E-mail do gabinete, ou nulo.", examples=["dep.renildocalheiros@camara.leg.br"]
    )
    parlamentar_url_foto: str | None = Field(
        description="Endereço da foto.",
        examples=["https://www.camara.leg.br/internet/deputado/bandep/73801.jpgmaior.jpg"],
    )
    titulo: str = Field(description="Cargo na liderança.", examples=["Líder", "Vice-Líder"])
    bancada_tipo: str = Field(description="Tipo de bancada.", examples=["Partido Político", "Bloco Parlamentar"])
    bancada_nome: str = Field(description="Bancada.", examples=["PT"])
    bancada_uri: str | None = Field(description="Bancada na API, ou nulo.", examples=[f"{_API}/partidos/36844"])
    data_inicio: str = Field(description="Início no cargo, AAAA-MM-DD.", examples=["2007-02-01"])
    data_fim: str | None = Field(description="Fim no cargo, ou nulo.", examples=["2007-03-07"])


class OutputCamaraMesa(_PorLegislatura):
    """Membros da Mesa Diretora numa legislatura (``/legislaturas/{id}/mesa``), um por cargo e período."""

    id: int = Field(description="Deputado, o `id` de `raspe.camara_deputados()`.", examples=[178947])
    uri: str = Field(description="Endereço do deputado na API.", examples=[f"{_API}/deputados/178947"])
    nome: str = Field(description="Nome parlamentar.", examples=["Sóstenes Cavalcante"])
    sigla_partido: str | None = Field(description="Sigla do partido.", examples=["PL"])
    uri_partido: str | None = Field(description="Partido na API.", examples=[f"{_API}/partidos/37906"])
    sigla_uf: str | None = Field(description="Unidade da federação.", examples=["RJ"])
    url_foto: str | None = Field(
        description="Endereço da foto.", examples=["https://www.camara.leg.br/internet/deputado/bandep/178947.jpg"]
    )
    email: str | None = Field(description="E-mail do gabinete (a API manda nulo).", examples=[None])
    data_inicio: str = Field(description="Início no cargo, AAAA-MM-DD.", examples=["2023-02-01"])
    data_fim: str | None = Field(description="Fim no cargo, ou nulo se segue nele.", examples=["2025-02-01"])
    titulo: str = Field(description="Cargo na Mesa.", examples=["2º Vice-Presidente"])
    cod_titulo: int = Field(description="Código do cargo.", examples=[3])
