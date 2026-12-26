"""Schemas dos ex-senadores aposentados e dos pensionistas na API de Dados Abertos Administrativos do Senado.

Servem a ``raspe.senado_senadores_aposentados()`` (os aposentados, com a remuneração),
``raspe.senado_senadores_aposentados_regime()`` (os aposentados de um regime, IPC ou PSSC) e
``raspe.senado_senadores_pensionistas()`` (os pensionistas de ex-senadores, pelo IPC).

A entrada dos pensionistas, sem filtro, é a ``InputSenadoAdmSemFiltro`` das demais listas da API.
As datas saem no texto da API, que muda de formato de uma rota para a outra. A remuneração sai como número.
"""

from typing import Literal

from pydantic import Field

from .base import FormatoCsvMixin, InputBase, OutputRaiz, campo_de_ids

#: Regimes de aposentadoria com rota própria (``/senadores/aposentados-<regime>``).
RegimeDeAposentadoria = Literal["ipc", "pssc"]

# ---------------------------------------------------------------- entradas


class InputSenadoSenadoresAposentados(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoSenadoresAposentados.raspar()``: só o formato, a lista é a completa."""


class InputSenadoSenadoresAposentadosRegime(InputBase):
    """Parâmetros de ``ScraperSenadoSenadoresAposentadosRegime.raspar()``: o regime, obrigatório."""

    regime: RegimeDeAposentadoria | list[RegimeDeAposentadoria] = campo_de_ids(
        "Regime da aposentadoria: `ipc` (Instituto de Previdência dos Congressistas) ou `pssc` (Plano de Seguridade "
        "Social dos Congressistas).",
        "ipc",
        obrigatorio=True,
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoSenadoresAposentados(OutputRaiz):
    """Ex-senadores aposentados, com a remuneração (``/senadores/aposentados``), um por linha."""

    sequencial: int = Field(description="Número que a API dá ao aposentado.", examples=[2411601])
    nome: str = Field(description="Nome do ex-senador.", examples=["NABOR TELES DA ROCHA JÚNIOR"])
    tipo: str = Field(
        description="Regime da aposentadoria: `EX-SENADOR IPC` ou `EX-SENADOR PSSC`.", examples=["EX-SENADOR IPC"]
    )
    data_inicial: str = Field(description="Início da aposentadoria (AAAA-MM-DD).", examples=["1983-02-01"])
    remuneracao: float | None = Field(
        default=None,
        description="Remuneração, em reais. A API não diz o mês nem se o valor é bruto.",
        examples=[30416.22],
    )


class OutputSenadoSenadoresAposentadosRegime(OutputRaiz):
    """Ex-senadores aposentados de um regime (``/senadores/aposentados-ipc`` e ``-pssc``), um por linha."""

    regime: str = Field(description="Regime pedido em `regime`.", examples=["ipc"])
    nome: str = Field(description="Nome do ex-senador.", examples=["ADEMIR GALVÃO ANDRADE"])
    tipo: str = Field(description="O regime, como a API o escreve.", examples=["EX-SENADOR IPC"])
    data_aposentadoria: str = Field(description="Dia da aposentadoria (DD/MM/AAAA).", examples=["01/02/2003"])


class OutputSenadoSenadoresPensionistas(OutputRaiz):
    """Pensionistas de ex-senadores, pelo IPC (``/senadores/pensionistas-ipc``), um por linha."""

    nome: str = Field(description="Nome do pensionista.", examples=["PENSIONISTA 1"])
    tipo: str = Field(description="Tipo de pensionista, igual em toda a lista.", examples=["PENSIONISTA-SENADOR"])
    data_inicio: str = Field(description="Início da pensão (DD/MM/AAAA).", examples=["25/12/2010"])
    data_fim: str = Field(
        description="Fim da pensão (DD/MM/AAAA), ou `---` na pensão sem data para acabar.", examples=["---"]
    )
