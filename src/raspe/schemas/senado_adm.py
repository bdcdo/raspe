"""Schemas dos gastos e benefícios dos senadores na API de Dados Abertos Administrativos do Senado.

Servem a ``raspe.senado_ceaps()`` (as despesas da cota parlamentar de um ano),
``raspe.senado_recursos_utilizados()`` (o resumo anual dos recursos de um senador),
``raspe.senado_auxilio_moradia()`` (quem usa auxílio-moradia e imóvel funcional) e
``raspe.senado_escritorios_apoio()`` (os escritórios de apoio nos estados).

A API é JSON nativo: os números vêm como número, e os demais valores como ela os escreve.
"""

from typing import Any

from pydantic import Field

from .base import AnoMixin, FormatoCsvMixin, InputBase, OutputRaiz, campo_de_ids

# ---------------------------------------------------------------- entradas


class InputSenadoCeaps(AnoMixin, FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoCeaps.raspar()``: o ano, obrigatório, e o formato."""

    ano: int | None = Field(
        default=None,
        description=(
            "Ano das despesas, um por vez. A série começa em 2008; o ano sem despesas (anterior a ela, futuro) sai "
            "vazio."
        ),
        examples=[2025],
    )


class InputSenadoRecursosUtilizados(AnoMixin):
    """Parâmetros de ``ScraperSenadoRecursosUtilizados.raspar()``: o senador e, se quiser, o ano."""

    id_senador: int | list[int] = campo_de_ids(
        "Código do senador em exercício, como o `codigo_parlamentar` das listas de senadores. O que não está em "
        "exercício levanta `APIError`; numa lista, fica de fora, com um aviso.",
        5012,
        obrigatorio=True,
    )
    ano: int | None = Field(default=None, description="Ano dos recursos; sem ele, o ano corrente.", examples=[2024])


class InputSenadoAdmSemFiltro(InputBase):
    """Parâmetros de ``raspar()`` no auxílio-moradia e nos escritórios de apoio: nenhum, a lista é a completa."""


# ---------------------------------------------------------------- saídas


class OutputSenadoCeaps(OutputRaiz):
    """Despesas da Cota para o Exercício da Atividade Parlamentar dos Senadores (``/senadores/despesas_ceaps/{ano}``).

    Uma despesa reembolsada por linha.
    """

    ano: int = Field(description="Ano pedido em `ano`, o das despesas.", examples=[2025])
    id: int = Field(description="Código da despesa.", examples=[2008060348802])
    mes: int = Field(description="Mês da despesa.", examples=[6])
    cod_senador: int = Field(
        description="Código do senador, o `codigo_parlamentar` da API legislativa.", examples=[3433]
    )
    nome_senador: str = Field(description="Nome parlamentar do senador.", examples=["ALMEIDA LIMA"])
    tipo_despesa: str = Field(
        description="Tipo de despesa da cota.",
        examples=["Locomoção, hospedagem, alimentação, combustíveis e lubrificantes"],
    )
    tipo_documento: str | None = Field(
        default=None, description="Tipo do comprovante (nulo antes de 2009).", examples=["Fatura"]
    )
    cpf_cnpj: str | None = Field(
        default=None,
        description="CNPJ do fornecedor, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`).",
        examples=["05.120.923/0001-09"],
    )
    fornecedor: str | None = Field(default=None, description="Nome do fornecedor.", examples=["Aerotur Serviços"])
    documento: str | None = Field(default=None, description="Número do comprovante.", examples=["8800006688"])
    data: str | None = Field(default=None, description="Dia da despesa (AAAA-MM-DD).", examples=["2025-06-24"])
    detalhamento: str | None = Field(
        default=None,
        description="Detalhe da despesa, como o trecho e os passageiros da passagem.",
        examples=[
            (
                "Companhia Aérea: Aerotur Serviços, Localizador: SVEBEI. Passageiros: ANTONIO HAMILTON MARTINS MOURÃO "
                "(Matrícula 396397, PARLAMENTAR), Voo: 3432 - BSB/POA - 09/03/25"
            )
        ],
    )
    valor_reembolsado: float = Field(description="Valor reembolsado, em reais.", examples=[686.66])


class OutputSenadoRecursosUtilizados(OutputRaiz):
    """Recursos usados por um senador num ano (``/senadores/{codigo}/recursos-utilizados``), um por linha."""

    id_senador: int = Field(description="Senador pedido em `id_senador`.", examples=[5012])
    ano: int = Field(description="Ano dos recursos.", examples=[2026])
    parlamentar_nome: str = Field(description="Nome do senador.", examples=["Randolfe Rodrigues"])
    parlamentar_partido: str | None = Field(default=None, description="Partido.", examples=["PT"])
    parlamentar_estado: str | None = Field(default=None, description="UF.", examples=["AP"])
    cotas_despesas: list[dict[str, Any]] = Field(
        description="Gasto da cota parlamentar por tipo de despesa (`recurso`, `valor` em reais).",
        examples=[[{"recurso": "Aluguel de imóveis para escritório político", "valor": 67874.99}]],
    )
    cotas_total_valor: float = Field(description="Total da cota parlamentar, em reais.", examples=[572548.1])
    gastos_nao_inclusos_despesas: list[dict[str, Any]] = Field(
        description=(
            "Gastos fora da cota (diárias, correios, material, impulsionamento em mídias sociais), por recurso "
            "(`recurso`, `valor` em reais)."
        ),
        examples=[[{"recurso": "Viagens Oficiais - Diárias", "valor": 0}]],
    )
    gastos_nao_inclusos_total_valor: float = Field(description="Total dos gastos fora da cota.", examples=[41908.8])
    beneficios: list[dict[str, Any]] = Field(
        description="Uso do auxílio-moradia e do imóvel funcional (`beneficio`, `utilizacao`).",
        examples=[[{"beneficio": "Auxílio-Moradia", "utilizacao": "Não utilizou"}]],
    )
    pessoal: list[dict[str, Any]] = Field(
        description="Pessoal do gabinete e dos escritórios de apoio, com a quantidade por vínculo.",
        examples=[
            [
                {
                    "local": "Gabinete",
                    "quantidade": 24,
                    "vinculos": [
                        {"vinculo": "Comissionado", "quantidade": 21},
                        {"vinculo": "Efetivo", "quantidade": 3},
                    ],
                    "quantidadeTotalEscritorio": 24,
                }
            ]
        ],
    )


class OutputSenadoAuxilioMoradia(OutputRaiz):
    """Auxílio-moradia e imóveis funcionais dos senadores (``/senadores/auxilio-moradia-imoveis-funcionais``)."""

    nome_parlamentar: str = Field(description="Nome do senador.", examples=["ALAN RICK"])
    estado_eleito: str | None = Field(default=None, description="UF pela qual foi eleito.", examples=["AC"])
    partido_eleito: str | None = Field(
        default=None, description="Partido pelo qual foi eleito.", examples=["REPUBLICANOS"]
    )
    auxilio_moradia: str = Field(description="Se recebe auxílio-moradia (S ou N).", examples=["N"])
    imovel_funcional: str = Field(description="Se ocupa imóvel funcional (S ou N).", examples=["S"])


class OutputSenadoEscritoriosApoio(OutputRaiz):
    """Escritórios de apoio dos senadores nos estados (``/senadores/escritorios-apoio``), um por linha."""

    parlamentar_nome: str = Field(description="Nome do senador.", examples=["ALAN RICK"])
    parlamentar_estado: str | None = Field(default=None, description="UF do senador.", examples=["AC"])
    setor_nome: str = Field(
        description="Nome do escritório.", examples=["Escritório de Apoio nº 1 do Senador Alan Rick"]
    )
    setor_endereco: str | None = Field(default=None, description="Endereço do escritório.", examples=["RIO BRANCO."])
    setor_telefone: str | None = Field(default=None, description="Telefone do escritório.", examples=["(79) 3303-4349"])
