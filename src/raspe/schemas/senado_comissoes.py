"""Schemas das comissões e demais colegiados na API de Dados Abertos do Senado.

Servem a ``raspe.senado_comissoes()``, ``raspe.senado_comissoes_detalhes()``,
``raspe.senado_comissoes_membros()`` e ``raspe.senado_comissoes_mistas_membros()``. As
tabelas se cruzam pelo código do colegiado: ``codigo`` na lista, ``codigo_colegiado``
nos detalhes e ``id_colegiado`` nas tabelas por colegiado. O código do membro é o
``codigo_parlamentar`` das tabelas de senadores.

As rotas são XML convertido: a API manda os números como texto (``"34"``), e o
raspador os converte nas colunas declaradas ``int``. Os demais valores vêm como a API
os escreve, inclusive as datas, em AAAA-MM-DD numas rotas e DD/MM/AAAA noutras.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids

#: Descrições das colunas de código de parlamentar, comuns às tabelas do Senado que trazem deputados.
CODIGO_PARLAMENTAR_SENADO = (
    "Código do parlamentar na base do Senado, também para deputados (nos senadores, o `codigo_parlamentar`)."
)
CODIGO_NA_CAMARA = "Código do parlamentar na Câmara (o `id` das tabelas de deputados), se tiver."

# ---------------------------------------------------------------- entradas


class InputSenadoComissoes(InputBase):
    """Parâmetros de ``ScraperSenadoComissoes.raspar()``: nenhum, a API lista os colegiados em atividade."""


class InputSenadoPorColegiado(InputBase):
    """Parâmetros de ``raspar()`` nos detalhes e na composição atual de colegiados."""

    id_colegiado: int | list[int] = campo_de_ids(
        "Código do colegiado, como o `codigo` de `raspe.senado_comissoes()` (34 é a CCJ).", 34, obrigatorio=True
    )


class InputSenadoComissoesMistasMembros(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoComissoesMistasMembros.raspar()``.

    ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje): vêm os membros com
    vaga em algum dia do período. A API só tem a legislatura atual: o período anterior sai vazio.
    """

    id_colegiado: int | list[int] = campo_de_ids(
        "Código da comissão mista, como o `codigo` de `raspe.senado_comissoes()` (449 é a CCAI).", 449,
        obrigatorio=True,
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoComissoes(OutputRaiz):
    """Saída de ``ScraperSenadoComissoes.raspar()``: um colegiado em atividade por linha."""

    codigo: int = Field(description="Código do colegiado, o `id_colegiado` das demais tabelas.", examples=[38])
    sigla: str = Field(description="Sigla do colegiado.", examples=["CASRARAS"])
    nome: str = Field(description="Nome do colegiado.", examples=["Comissão de Assuntos Econômicos"])
    data_inicio: str = Field(description="Início do colegiado (YYYY-MM-DD).", examples=["1900-01-01"])
    finalidade: str | None = Field(
        default=None, description="Finalidade do colegiado.", examples=["Art. 25 da Resolução nº 1 de 2006-CN."],
    )
    publica: str = Field(description="Se o colegiado é público (S ou N).", examples=["S"])
    codigo_tipo_colegiado: int = Field(description="Código do tipo de colegiado.", examples=[21])
    sigla_tipo_colegiado: str = Field(description="Sigla do tipo de colegiado.", examples=["PERMANENTE"])
    descricao_tipo_colegiado: str = Field(
        description="Tipo de colegiado, por extenso.", examples=["Comissão Permanente"],
    )
    sigla_casa: str = Field(description="Casa do colegiado: SF (Senado) ou CN (Congresso).", examples=["SF"])


class _PorColegiado(OutputRaiz):
    """Coluna do colegiado pedido, primeira das tabelas por colegiado."""

    id_colegiado: int = Field(description="Colegiado pedido em `id_colegiado`.", examples=[34])


class OutputSenadoComissoesDetalhes(_PorColegiado):
    """Saída de ``ScraperSenadoComissoesDetalhes.raspar()``: um colegiado por linha."""

    codigo_colegiado: int = Field(description="Código do colegiado.", examples=[1664])
    sigla_colegiado: str = Field(description="Sigla do colegiado.", examples=["CMO"])
    nome_colegiado: str = Field(
        description="Nome do colegiado.", examples=["Comissão Mista de Planos, Orçamentos Públicos e Fiscalização"],
    )
    descricao_subtitulo: str | None = Field(
        default=None, description="Subtítulo (o ato de criação).", examples=["(Resolução nº 1, de 2006-CN)"],
    )
    finalidade: str | None = Field(
        default=None,
        description="Finalidade do colegiado.",
        examples=["Instituído pela Resolução do Senado Federal nº25, de 2017."],
    )
    data_inicio: str = Field(description="Início do colegiado, como a API o escreve.", examples=["13/03/2024"])
    tipo_colegiado_codigo_tipo: int = Field(description="Código do tipo de colegiado.", examples=[41])
    tipo_colegiado_sigla_casa: str = Field(description="Casa do colegiado: SF ou CN.", examples=["CN"])
    tipo_colegiado_tipo_colegiado: str = Field(
        description="Tipo de colegiado, por extenso.", examples=["Comissão Permanente"],
    )
    quantidades_membros_titulares: int | None = Field(default=None, description="Número de titulares.", examples=[42])
    quantidades_membros_suplentes: int | None = Field(default=None, description="Número de suplentes.", examples=[42])
    quantidades_membros_distribuicao_senadores: int | None = Field(
        default=None, description="Número de vagas de senadores.", examples=[22],
    )
    quantidades_membros_distribuicao_senadores_titulares: int | None = Field(
        default=None, description="Número de senadores titulares.", examples=[11],
    )
    quantidades_membros_distribuicao_senadores_suplentes: int | None = Field(
        default=None, description="Número de senadores suplentes.", examples=[11],
    )
    quantidades_membros_distribuicao_deputados: int | None = Field(
        default=None, description="Número de vagas de deputados.", examples=[62],
    )
    quantidades_membros_distribuicao_deputados_titulares: int | None = Field(
        default=None, description="Número de deputados titulares.", examples=[31],
    )
    quantidades_membros_distribuicao_deputados_suplentes: int | None = Field(
        default=None, description="Número de deputados suplentes.", examples=[31],
    )
    informacoes_secretaria_secretaria: str | None = Field(
        default=None, description="Secretaria.", examples=["Secretaria-Geral da Mesa"],
    )
    informacoes_secretaria_sub_secretaria: str | None = Field(
        default=None, description="Subsecretaria.", examples=["NPFG"],
    )
    informacoes_secretaria_secretario: str | None = Field(
        default=None, description="Secretário.", examples=["Walbinson Tavares de Araújo"],
    )
    informacoes_secretaria_telefone_secretaria: str | None = Field(
        default=None, description="Telefone da secretaria.", examples=["3216-6893"],
    )
    informacoes_secretaria_e_mail: str | None = Field(
        default=None, description="E-mail da secretaria.", examples=["cmo.decom@camara.leg.br"],
    )
    informacoes_secretaria_numero_fax: str | None = Field(
        default=None, description="Fax da secretaria.", examples=["3303-4315"],
    )
    informacoes_secretaria_agenda_reuniao: str | None = Field(
        default=None, description="Dia e hora das reuniões.", examples=["Quartas-Feiras 10:00 horas"],
    )
    informacoes_secretaria_local_reuniao: str | None = Field(
        default=None,
        description="Local das reuniões.",
        examples=["Anexo II  (Anexo Luís Magalhães) - Ala C Sala 12 - Térreo - Câmara dos Deputados"],
    )
    cargos: list[dict[str, Any]] = Field(
        description="Presidente, vice e demais cargos.",
        examples=[[
            {
                "TipoCargo": "PRESIDENTE",
                "CodigoCargo": "1",
                "NomeParlamentar": "Senador Nelsinho Trad",
                "CodigoParlamentar": "5985",
                "Bancada": "(PSD-MS)",
            },
        ]],
    )
    eventos: list[dict[str, Any]] = Field(
        description="Eventos (instalação, encerramento...).",
        examples=[[{"TipoEvento": "Designação", "DataEvento": "01/07/2021", "OrdemImpressao": "1"}]],
    )
    eventos_prorrogacao: list[dict[str, Any]] = Field(
        description="Prorrogações do prazo.", examples=[[{"Leitura": "11/12/2017"}]],
    )
    observacoes_vaga: list[dict[str, Any]] = Field(
        description="Observações sobre as vagas.",
        examples=[[{"Linha": "45", "ObservacaoParlamentar": "Vago em 1º.04.2026, em razão do retorno do titular."}]],
    )
    observacoes_comissao: list[dict[str, Any]] = Field(
        description="Observações sobre o colegiado.",
        examples=[[
            {
                # A API manda uma linha de 448 asteriscos.
                "Linha": "*" * 448,
                "ObservacaoColegiado": (
                    "1 (uma) vaga compartilhada entre os Blocos Parlamentares Democracia, Pelo Brasil e Aliança, de "
                    "acordo com o cálculo de proporcionalidade de 18/02/2025."
                ),
            },
        ]],
    )
    sub_comissao: list[dict[str, Any]] = Field(
        description="Subcomissões.",
        examples=[[
            {
                "CodigoColegiado": "1664",
                "NomeColegiado": "Relatores Setoriais do Projeto de Lei Orçamentária",
                "SiglaColegiado": "RELSETCMO",
                "Requerimentos": {},
                "Cargos": {},
                "Eventos": {},
                "MembrosBlocoSF": {
                    "PartidoBloco": [
                        {"PartidosBloco": {}, "MembrosSF": {}},
                        {"PartidosBloco": {}, "MembrosSF": {}},
                        {"PartidosBloco": {}, "MembrosSF": {}},
                        {"PartidosBloco": {}, "MembrosSF": {}},
                        {"PartidosBloco": {}, "MembrosSF": {}},
                    ],
                },
                "MembrosBlocoCD": {
                    "Membro": [
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                        {"MembrosCD": {}},
                    ],
                },
                "EventosProrrogacao": {"Prorrogacao": [{"Leitura": "26/12/2006"}]},
                "ObservacoesVaga": {},
                "ObservacoesComissao": {},
                "TipoColegiado": {
                    "TipoColegiado": "Relatores Setoriais do PLOA",
                    "SiglaCasa": "CN",
                    "CodigoTipo": "125",
                },
            },
        ]],
    )
    membros_bloco_sf: list[dict[str, Any]] = Field(
        description="Senadores membros, agrupados por bloco ou partido, como a API os aninha.",
        examples=[[{"PartidosBloco": {}, "MembrosSF": {}}]],
    )
    membros_bloco_cd: list[dict[str, Any]] = Field(
        description="Deputados membros (comissões do Congresso), agrupados por partido.",
        examples=[[{"MembrosCD": {}}]],
    )


class _Vaga(_PorColegiado):
    """Colunas comuns às tabelas de composição: o colegiado pedido e o nome do membro."""

    nome_membro: str = Field(description="Nome do membro (VAGO na vaga sem ninguém).", examples=["Alan Rick"])


class OutputSenadoComissoesMembros(_Vaga):
    """Saída de ``ScraperSenadoComissoesMembros.raspar()``: uma vaga da composição atual por linha."""

    codigo_membro: int | None = Field(
        default=None, description=CODIGO_PARLAMENTAR_SENADO + " Nulo na vaga sem ninguém.", examples=[5672],
    )
    tipo_vaga: str = Field(description="Titular ou Suplente.", examples=["Suplente"])
    indicador_vaga_ativa: str = Field(description="Se a vaga está ativa (Sim ou Não).", examples=["Sim"])
    data_inicio_membro_vaga: str | None = Field(
        default=None, description="Início do membro na vaga (YYYY-MM-DD).", examples=["2026-04-07"],
    )
    data_fim_membro_vaga: str | None = Field(
        default=None, description="Fim do membro na vaga (YYYY-MM-DD).", examples=["2025-02-19"],
    )


class OutputSenadoComissoesMistasMembros(_Vaga):
    """Saída de ``ScraperSenadoComissoesMistasMembros.raspar()``: uma vaga ocupada no período por linha."""

    # Os exemplos têm de estar nas amostras da tabela, e a CCJ (34) não é comissão mista.
    id_colegiado: int = Field(description="Comissão pedida em `id_colegiado`.", examples=[449])
    codigo_membro: int = Field(description=CODIGO_PARLAMENTAR_SENADO, examples=[6250])
    codigo_deputado_na_camara: int | None = Field(
        default=None,
        description=CODIGO_NA_CAMARA,
        examples=[204549],
    )
    tipo_vaga: str = Field(description="Titular ou Suplente.", examples=["Suplente"])
    sigla_casa_membro: str = Field(description="Casa do membro: SF ou CD.", examples=["CD"])
    tipo_membro: str = Field(description="Tipo de membro.", examples=["Parlamentar"])
    data_inicio_membro_vaga: str = Field(description="Início do membro na vaga (YYYY-MM-DD).", examples=["2024-04-17"])
    data_fim_membro_vaga: str | None = Field(
        default=None, description="Fim do membro na vaga (YYYY-MM-DD); nulo se continua.", examples=["2024-04-18"],
    )
