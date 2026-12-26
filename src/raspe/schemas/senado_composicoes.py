"""Schemas das listas de comissões por tipo e das composições na API de Dados Abertos do Senado.

Servem às sete tabelas de :mod:`raspe.scrapers.senado_composicoes`. O código do colegiado é o
``codigo`` de ``raspe.senado_comissoes()``, e o do parlamentar, dentro das listas, o
``codigo_parlamentar`` das tabelas de senadores (``Http`` nas composições das comissões do Senado).

As rotas são XML convertido: a API manda os números como texto, e o raspador os converte nas
colunas declaradas ``int``. Os valores de dentro das listas ficam como a API os manda.
"""

from typing import Any, Literal

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids
from .senado_comissoes import _DetalhesDoColegiado

#: Tipos de ``/comissao/lista/{tipo}``.
TipoDeComissao = Literal["permanente", "cpi", "temporaria", "orgaos"]
#: Tipos de ``/composicao/lista/{tipo}`` que vêm no formato das comissões do Senado.
TipoDeComposicao = Literal["permanente", "cpi", "temporaria"]
#: Tipos de ``/composicao/lista/{tipo}`` que vêm no formato dos colegiados do Congresso.
TipoGeralDoCongresso = Literal["orgaos", "cpmi"]
#: Tipos de ``/composicao/lista/cn/{tipo}``.
TipoDoCongresso = Literal[
    "permanente", "mpv", "mesa", "cpmi", "veto", "mistaEspecial", "trabalhoCCS", "representativa"
]

# ---------------------------------------------------------------- entradas


class InputSenadoComissoesTipo(InputBase):
    """Parâmetros de ``ScraperSenadoComissoesTipo.raspar()``."""

    tipo: TipoDeComissao | list[TipoDeComissao] = campo_de_ids(
        "Tipo de comissão. `orgaos` veio vazio em 26/12/2026.", "permanente", obrigatorio=True
    )


class InputSenadoComissoesMistas(InputBase):
    """Parâmetros de ``ScraperSenadoComissoesMistas.raspar()``: nenhum, a API lista as mistas permanentes."""


class InputSenadoComissoesMistasComposicao(InputBase):
    """Parâmetros de ``ScraperSenadoComissoesMistasComposicao.raspar()``."""

    id_colegiado: int | list[int] = campo_de_ids(
        "Código da comissão mista, como o `codigo_colegiado` de `raspe.senado_comissoes_mistas()` (1664 é a CMO).",
        1664, obrigatorio=True,
    )


class InputSenadoComposicoes(InputBase):
    """Parâmetros de ``ScraperSenadoComposicoes.raspar()``."""

    tipo: TipoDeComposicao | list[TipoDeComposicao] = campo_de_ids(
        "Tipo de comissão do Senado. Os conselhos e as CPMIs estão em `raspe.senado_composicoes_congresso()`.",
        "permanente", obrigatorio=True,
    )


class InputSenadoComposicoesCongresso(InputBase):
    """Parâmetros de ``ScraperSenadoComposicoesCongresso.raspar()``: ``tipo`` ou ``tipo_geral``, um por vez."""

    tipo: TipoDoCongresso | list[TipoDoCongresso] | None = campo_de_ids(
        "Tipo de colegiado do Congresso (`mpv` são as comissões de medida provisória). Só `permanente`, `mpv` e "
        "`mesa` tinham colegiados em 26/12/2026.",
        "permanente",
    )
    tipo_geral: TipoGeralDoCongresso | list[TipoGeralDoCongresso] | None = campo_de_ids(
        "Tipo da rota geral de composições: `orgaos` (conselhos e representações, que `tipo` não tem) ou `cpmi`.",
        "orgaos",
    )


class InputSenadoMesaSenado(InputBase):
    """Parâmetros de ``ScraperSenadoMesaSenado.raspar()``: nenhum, a API só tem a mesa atual."""


class InputSenadoMesaCongresso(InputBase):
    """Parâmetros de ``ScraperSenadoMesaCongresso.raspar()``: nenhum, a API só tem a mesa atual."""


# ---------------------------------------------------------------- saídas


class _PorTipo(OutputRaiz):
    """Coluna do tipo pedido, primeira das tabelas por tipo."""

    tipo: str = Field(description="Tipo pedido em `tipo`.", examples=["permanente"])


class OutputSenadoComissoesTipo(_PorTipo):
    """Saída de ``ScraperSenadoComissoesTipo.raspar()``: uma comissão do Senado por linha."""

    codigo_colegiado: int = Field(
        description="Código do colegiado, o `id_colegiado` das tabelas por colegiado.",
        examples=[38],
    )
    sigla_colegiado: str = Field(description="Sigla do colegiado.", examples=["CTEBOLÍVIA"])
    nome_colegiado: str = Field(
        description="Nome do colegiado.",
        examples=["Comissão de Direitos Humanos e Legislação Participativa"],
    )
    descricao_subtitulo: str | None = Field(
        default=None,
        description="Subtítulo (o ato de criação).",
        examples=["Requerimentos nºs 618 e 619, de 2025 - CPIPED"],
    )
    texto_finalidade: str | None = Field(
        default=None,
        description="Finalidade da comissão.",
        examples=["Investigar, no prazo de 120 dias, a situação dos brasileiros na Bolívia,"],
    )
    data_inicio: str = Field(description="Início da comissão (YYYY-MM-DD).", examples=["1900-01-01"])
    ordem: int | None = Field(default=None, description="Ordem da comissão na lista do tipo.", examples=[1])
    indicador_distr_partidaria: str = Field(
        description="Se as vagas seguem a proporção partidária (S ou N).",
        examples=["S"],
    )
    codigo_tipo_colegiado: int = Field(description="Código do tipo de comissão.", examples=[21])
    tipocolegiado_sigla_tipo_colegiado: str = Field(description="Sigla do tipo de comissão.", examples=["PERMANENTE"])
    tipocolegiado_descricao_tipo_colegiado: str = Field(
        description="Tipo de comissão, por extenso.",
        examples=["Comissão Parlamentar de Inquérito"],
    )
    tipocolegiado_sigla_casa: str = Field(description="Casa da comissão (SF).", examples=["SF"])
    tipocolegiado_indicador_ativo: str = Field(
        description="Se o tipo de comissão ainda é usado (S ou N).",
        examples=["S"],
    )
    tipocolegiado_codigo_natureza_colegiado: int = Field(
        description="Código da natureza do tipo de comissão.",
        examples=[1],
    )


class OutputSenadoComissoesMistas(OutputRaiz):
    """Saída de ``ScraperSenadoComissoesMistas.raspar()``: uma comissão mista permanente por linha."""

    codigo_colegiado: int = Field(
        description="Código da comissão mista, como o `codigo` de `raspe.senado_comissoes()`.",
        examples=[449],
    )
    nome_colegiado: str = Field(
        description="Nome da comissão mista.",
        examples=["Comissão Mista Permanente sobre Migrações Internacionais e Refugiados"],
    )
    sigla_colegiado: str = Field(description="Sigla da comissão mista.", examples=["CMCVM"])
    subtitulo: str | None = Field(
        default=None,
        description="Subtítulo (o ato de criação).",
        examples=["(Resolução nº 2, de 2013-CN - Art. 6º da Lei nº 9.883/1999)"],
    )
    finalidade: str | None = Field(
        default=None,
        description="Finalidade da comissão mista.",
        examples=["Apreciação das matérias orçamentárias e acompanhamento e fiscalização das"],
    )
    quantidades_membros_titulares: int | None = Field(
        default=None,
        description="Número de titulares da comissão mista.",
        examples=[12],
    )
    quantidades_membros_suplentes: int | None = Field(
        default=None,
        description="Número de suplentes da comissão mista.",
        examples=[42],
    )
    quantidades_membros_senadores: int | None = Field(
        default=None,
        description="Número de vagas de senadores na comissão mista.",
        examples=[22],
    )
    quantidades_membros_senadores_titulares: int | None = Field(
        default=None,
        description="Número de senadores titulares na comissão mista.",
        examples=[6],
    )
    quantidades_membros_senadores_suplentes: int | None = Field(
        default=None,
        description="Número de senadores suplentes na comissão mista.",
        examples=[11],
    )
    quantidades_membros_deputados: int | None = Field(
        default=None,
        description="Número de vagas de deputados na comissão mista.",
        examples=[62],
    )
    quantidades_membros_deputados_titulares: int | None = Field(
        default=None,
        description="Número de deputados titulares na comissão mista.",
        examples=[6],
    )
    quantidades_membros_deputados_suplentes: int | None = Field(
        default=None,
        description="Número de deputados suplentes na comissão mista.",
        examples=[31],
    )
    tipo_colegiado_codigo_tipo: int = Field(description="Código do tipo da comissão mista.", examples=[41])
    tipo_colegiado_sigla_casa: str = Field(description="Casa da comissão mista (CN).", examples=["CN"])
    tipo_colegiado_tipo_colegiado: str = Field(
        description="Tipo da comissão mista, por extenso.",
        examples=["Comissão Permanente"],
    )
    informacoes_secretaria_secretaria: str | None = Field(
        default=None,
        description="Secretaria, ou o telefone dela, como a API o manda.",
        examples=["Ala Nilo Coelho, Sala 6 (Subsolo)"],
    )
    informacoes_secretaria_secretario: str | None = Field(
        default=None,
        description="Secretário da comissão mista.",
        examples=["Paula de Araújo Pinto Teixeira"],
    )
    informacoes_secretaria_telefone_secretaria: str | None = Field(
        default=None,
        description="Telefone da secretaria da comissão mista.",
        examples=["61 3303-3504"],
    )
    informacoes_secretaria_e_mail: str | None = Field(
        default=None,
        description="E-mail da secretaria da comissão mista.",
        examples=["cmo.decom@camara.leg.br"],
    )
    informacoes_secretaria_local_reuniao: str | None = Field(
        default=None,
        description="Local das reuniões da comissão mista.",
        examples=["Anexo II  (Anexo Luís Magalhães) - Ala C Sala 12 - Térreo - Câmara dos"],
    )
    cargos: list[dict[str, Any]] = Field(
        description="Cargos da comissão mista, com o parlamentar de cada um.",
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
        description="Eventos da comissão mista (instalação, designação, eleição...).",
        examples=[[{"TipoEvento": "Instalação", "DataEvento": "2025-03-19", "OrdemImpressao": "2"}]],
    )
    eventos_prorrogacao: list[dict[str, Any]] = Field(
        description="Leituras e prorrogações, com os eventos de cada uma em `Eventos`.",
        examples=[[
            {
                "Leitura": "1999-12-07",
                "Eventos": [{"TipoEvento": "Instalação", "DataEvento": "2025-03-19", "COD_COLEGIADO": "449"}],
            },
        ]],
    )
    observacoes_vaga: list[dict[str, Any]] = Field(
        description="Observações sobre as vagas da comissão mista.",
        examples=[[
            {
                "Linha": "1",
                "ObservacaoParlamentar": "Rodízio nos termos do art. 10-A do Regimento Comum do Congresso Nacional.",
            },
        ]],
    )
    sub_comissao: list[dict[str, Any]] = Field(
        description="Subcomissões e comitês (só na CMO), com as mesmas coleções da comissão, sempre listas.",
        examples=[[
            {
                "CodigoColegiado": "1664",
                "NomeColegiado": "Relatores Setoriais do Projeto de Lei Orçamentária",
                "SiglaColegiado": "RELSETCMO",
                "Membros_bloco_sf": [],
                "Membros_bloco_cd": [],
                "EventosProrrogacao": [{"Leitura": "2006-12-26", "Eventos": []}],
                "TipoColegiado": {"TipoColegiado": "Comissão Permanente", "Sigla_casa": "CN", "CodigoTipo": "41"},
                "Cargos": [],
                "Eventos": [],
                "ObservacoesVaga": [],
            },
        ]],
    )
    membros_bloco_sf: list[dict[str, Any]] = Field(
        description=(
            "Senadores membros, por bloco ou partido, com os membros de cada um em `Membros_sf` e os partidos"
            " do bloco em `PartidosBloco`, em listas."
        ),
        examples=[[{"UnidadePartidaria": "PSDB", "Membros_sf": [], "PartidosBloco": []}]],
    )
    membros_bloco_cd: list[dict[str, Any]] = Field(
        description="Deputados membros, por bloco ou partido, com os membros de cada um em `Membros_cd`.",
        examples=[[{"UnidadePartidaria": "PL", "Membros_cd": []}]],
    )


class OutputSenadoMesaCongresso(OutputRaiz):
    """Saída de ``ScraperSenadoMesaCongresso.raspar()``: a mesa do Congresso, numa linha."""

    codigo_colegiado: int = Field(
        description="Código da mesa do Congresso, como o `codigo` de `raspe.senado_comissoes()`.",
        examples=[1616],
    )
    nome_colegiado: str = Field(
        description="Nome da mesa do Congresso.",
        examples=["Mesa Diretora do Congresso Nacional"],
    )
    sigla_colegiado: str = Field(description="Sigla da mesa do Congresso.", examples=["Mesa"])
    quantidades_membros_titulares: int = Field(description="Número de membros da mesa do Congresso.", examples=[7])
    quantidades_membros_senadores_titulares: int = Field(
        description="Número de senadores na mesa do Congresso.",
        examples=[4],
    )
    quantidades_membros_deputados_titulares: int = Field(
        description="Número de deputados na mesa do Congresso.",
        examples=[3],
    )
    tipo_colegiado_codigo_tipo: int = Field(
        description="Código do tipo de colegiado da mesa do Congresso.",
        examples=[111],
    )
    tipo_colegiado_sigla_casa: str = Field(description="Casa da mesa do Congresso (CN).", examples=["CN"])
    tipo_colegiado_tipo_colegiado: str = Field(
        description="Tipo de colegiado da mesa do Congresso, por extenso.",
        examples=["Mesa"],
    )
    cargos: list[dict[str, Any]] = Field(
        description="Cargos da mesa do Congresso, com o parlamentar de cada um.",
        examples=[[
            {
                "TipoCargo": "2º SECRETÁRIO",
                "CodigoCargo": "7",
                "NomeParlamentar": "Senador Confúcio Moura",
                "CodigoParlamentar": "475",
                "Bancada": "(MDB-RO)",
            },
        ]],
    )
    membros_bloco_sf: list[dict[str, Any]] = Field(
        description="Senadores da mesa do Congresso: um item por vaga, com o membro em `Membros_sf`.",
        examples=[[
            {
                "NumeroMembros": "1",
                "Membros_sf": [
                    {
                        "ProprietarioVaga": "2º Secretário",
                        "NomeParlamentar": "Senador Confúcio Moura",
                        "CodigoParlamentar": "475",
                        "SiglaUf": "RO",
                        "Partido": "MDB",
                        "Ramais": "2470 / 2163",
                        "TipoVaga": "Titular",
                        "NumeroOrdem": "1",
                        "OrigemParlamentar": "Senado",
                    },
                ],
            },
        ]],
    )
    membros_bloco_cd: list[dict[str, Any]] = Field(
        description="Deputados da mesa do Congresso: um item por vaga, com o membro em `Membros_cd`.",
        examples=[[
            {
                "NumeroMembros": "1",
                "Membros_cd": [
                    {
                        "ProprietarioVaga": "1º Secretário",
                        "NomeParlamentar": "Deputado Carlos Veras",
                        "CodigoParlamentar": "6131",
                        "CodigoDeputadoNaCamara": "204426",
                        "SiglaUf": "PE",
                        "Partido": "PT",
                        "Ramais": "5870",
                        "TipoVaga": "Titular",
                        "NumeroOrdem": "1",
                        "OrigemParlamentar": "Câmara",
                    },
                ],
            },
        ]],
    )


class OutputSenadoComissoesMistasComposicao(OutputRaiz):
    """Saída de ``ScraperSenadoComissoesMistasComposicao.raspar()``: uma comissão mista por linha."""

    id_colegiado: int = Field(description="Comissão pedida em `id_colegiado`.", examples=[1664])
    codigo_comissao: int = Field(description="Código da comissão.", examples=[1664])
    sigla_comissao: str = Field(description="Sigla da comissão.", examples=["CCAI"])
    nome_comissao: str = Field(
        description="Nome da comissão.",
        examples=["Comissão Mista de Planos, Orçamentos Públicos e Fiscalização"],
    )
    sigla_casa_comissao: str = Field(description="Casa da comissão (CN).", examples=["CN"])
    nome_casa_comissao: str = Field(description="Casa da comissão, por extenso.", examples=["Congresso Nacional"])
    subtitulo_comissao: str | None = Field(
        default=None,
        description="Subtítulo da comissão (o ato de criação).",
        examples=["(Resolução nº 2, de 2013-CN - Art. 6º da Lei nº 9.883/1999)"],
    )
    finalidade_comissao: str | None = Field(
        default=None,
        description="Finalidade da comissão.",
        examples=["Apreciação das matérias orçamentárias e acompanhamento e fiscalização das"],
    )
    quantidade_membros_senadores: int | None = Field(
        default=None,
        description="Número de senadores titulares na composição atual.",
        examples=[11],
    )
    quantidade_membros_deputados: int | None = Field(
        default=None,
        description="Número de deputados titulares na composição atual.",
        examples=[31],
    )
    informacoes_secretaria_secretario: str | None = Field(
        default=None,
        description="Secretário da comissão.",
        examples=["Walbinson Tavares de Araújo"],
    )
    informacoes_secretaria_telefone_secretaria: str | None = Field(
        default=None,
        description="Telefone da secretaria da comissão.",
        examples=["3216-6893"],
    )
    informacoes_secretaria_email_secretaria: str | None = Field(
        default=None,
        description="E-mail da secretaria da comissão.",
        examples=["cmo.decom@camara.leg.br"],
    )
    eventos: list[dict[str, Any]] = Field(
        description="Eventos da composição atual (instalação, encerramento...).",
        examples=[[{"TipoEvento": "Encerramento", "DataEvento": "2026-03-31", "OrdemImpressao": "1"}]],
    )
    cargos: list[dict[str, Any]] = Field(
        description="Cargos na composição atual, com o parlamentar e o início de cada um.",
        examples=[[
            {
                "TipoCargo": "1º VICE-PRESIDENTE",
                "CodigoTipoCargo": "4",
                "NomeParlamentar": "VAGO",
                "CodigoDeputadoNaCamara": "178829",
                "DataInicioMembroCargo": "2025-06-12",
            },
        ]],
    )
    membros_senadores: list[dict[str, Any]] = Field(
        description=(
            "Senadores, por dono da vaga (partido, bloco ou liderança), com o parlamentar e a vaga de cada um"
            " em `Membros`."
        ),
        examples=[[
            {
                "CodigoProprietario": "409",
                "NomeProprietario": "Presidente da Comissão de Relações Exteriores e Defesa Nacional",
                "TipoProprietario": "Outros",
                "DataInicioProprietario": "1900-01-01",
                "DataFimProprietario": "2027-04-05",
                "ObservacoesProprietario": {},
                "Membros": [
                    {
                        "Parlamentar": {
                            "NomeParlamentar": "Nelsinho Trad",
                            "CodigoParlamentar": "5985",
                            "Indicado": "INDICADO",
                            "TratamentoParlamentar": "Senador",
                            "SiglaPartidoParlamentar": "PSD",
                            "SiglaUfParlamentar": "MS",
                            "RamaisParlamentar": "6767 / 6768",
                            "DataInicioMembroVaga": "2025-02-19",
                        },
                        "Vaga": {
                            "CodigoTipoVaga": "1",
                            "TipoVaga": "Titular",
                            "CodigoVaga": "62821",
                            "NumeroOrdemVaga": "1",
                            "DataInicioVaga": "2025-02-19",
                            "ObservacoesVaga": [
                                {
                                    "TextoObservacao": (
                                        "19/02/2025: Senador Nelsinho Trad eleito Presidente da Comissão de "
                                        "Relações Exteriores e Defesa Nacional."
                                    ),
                                    "DataInicioObservacao": "2025-02-19",
                                },
                            ],
                        },
                    },
                ],
            },
        ]],
    )
    membros_deputados: list[dict[str, Any]] = Field(
        description=(
            "Deputados, por dono da vaga (partido, bloco ou liderança), com o parlamentar e a vaga de cada um"
            " em `Membros`."
        ),
        examples=[[
            {
                "CodigoProprietario": "486",
                "NomeProprietario": "Deputado indicado pela Liderança da Maioria",
                "TipoProprietario": "Outros",
                "DataInicioProprietario": "1900-01-01",
                "DataFimProprietario": "2027-04-05",
                "ObservacoesProprietario": {},
                "Membros": [
                    {
                        "Parlamentar": {
                            "NomeParlamentar": "Mário Negromonte Jr.",
                            "CodigoParlamentar": "5693",
                            "CodigoDeputadoNaCamara": "178858",
                            "Indicado": "INDICADO",
                            "TratamentoParlamentar": "Deputado",
                            "SiglaPartidoParlamentar": "PSB",
                            "SiglaUfParlamentar": "BA",
                            "RamaisParlamentar": "5424",
                            "DataInicioMembroVaga": "2023-09-12",
                        },
                        "Vaga": {
                            "CodigoTipoVaga": "1",
                            "TipoVaga": "Titular",
                            "CodigoVaga": "54061",
                            "NumeroOrdemVaga": "5",
                            "DataInicioVaga": "2023-02-02",
                            "ObservacoesVaga": [
                                {
                                    "TextoObservacao": (
                                        "12/09/2023: Designado o Deputado Mário Negromonte Jr. conforme "
                                        "Ofício n° 7/2023 da Liderança da Maioria na Câmara dos Deputados."
                                    ),
                                    "DataInicioObservacao": "2023-09-12",
                                },
                            ],
                        },
                    },
                ],
            },
        ]],
    )


class OutputSenadoComposicoes(_PorTipo):
    """Saída de ``ScraperSenadoComposicoes.raspar()``: uma comissão do Senado por linha, com a composição."""

    codigo_colegiado: int = Field(description="Código do colegiado.", examples=[38])
    nome_colegiado: str = Field(
        description="Nome do colegiado.",
        examples=["COMISSÃO DE CONSTITUIÇÃO, JUSTIÇA E CIDADANIA"],
    )
    sigla_colegiado: str = Field(description="Sigla do colegiado.", examples=["CTEBOLÍVIA"])
    descricao_subtitulo: str | None = Field(
        default=None,
        description="Subtítulo da comissão (o ato de criação).",
        examples=["ATO DO PRESIDENTE DO SENADO FEDERAL N° 1, DE 2025 - GTMTI"],
    )
    finalidade: str | None = Field(
        default=None,
        description="Finalidade (só nas CPIs e nas temporárias).",
        examples=["elaborar, no prazo de 180 (cento e oitenta) dias, projeto de lei para"],
    )
    data_inicio: str = Field(
        description="Início da comissão, como a API o escreve (DD/MM/AAAA).",
        examples=["01/01/1900"],
    )
    titulares: int | None = Field(default=None, description="Número de titulares da comissão.", examples=[27])
    suplentes: int | None = Field(default=None, description="Número de suplentes da comissão.", examples=[27])
    distribuicao_senadores: int | None = Field(
        default=None,
        description="Número de vagas (só nas temporárias).",
        examples=[10],
    )
    distribuicao_senadores_titulares: int | None = Field(
        default=None,
        description="Número de titulares (só nas temporárias).",
        examples=[5],
    )
    distribuicao_senadores_suplentes: int | None = Field(
        default=None,
        description="Número de suplentes (só nas temporárias).",
        examples=[5],
    )
    sigla_casa: str = Field(description="Casa da comissão (SF).", examples=["SF"])
    codigo_tipo_colegiado: int = Field(description="Código do tipo da comissão.", examples=[21])
    descricao_tipo_colegiado: str = Field(
        description="Tipo da comissão, por extenso.",
        examples=["Comissão Parlamentar de Inquérito"],
    )
    nome_secretario: str | None = Field(
        default=None,
        description="Secretário da comissão, com o adjunto.",
        examples=["Lenita Cunha e Silva | Adjuntos: Henrique Evangelista e Keny Martins"],
    )
    nome_secretaria: str | None = Field(
        default=None,
        description="Endereço ou nome da secretaria, como a API o manda.",
        examples=["Ala Sen. Alexandre Costa, 19, subsolo"],
    )
    endereco_sub_secretaria: str | None = Field(
        default=None,
        description="Endereço da secretaria.",
        examples=["Ala Sen. Alexandre Costa, S. 19, Subsolo"],
    )
    numero_telefone_secretaria: str | None = Field(
        default=None,
        description="Telefone da secretaria da comissão.",
        examples=["(61) 3303-2315"],
    )
    numero_fax: str | None = Field(default=None, description="Fax da secretaria da comissão.", examples=["3303-4315"])
    endereco_mail: str | None = Field(
        default=None,
        description="E-mail da secretaria da comissão.",
        examples=["ctcivil@senado.leg.br"],
    )
    local_reuniao: str | None = Field(
        default=None,
        description="Local das reuniões da comissão.",
        examples=["Ala Senador Alexandre Costa Plenário 15"],
    )
    descricao_agenda_reuniao: str | None = Field(
        default=None,
        description="Dia e hora das reuniões da comissão.",
        examples=["Quartas-Feiras 10:00 horas"],
    )
    requerimentos: list[dict[str, Any]] = Field(
        description="Requerimentos que criaram a comissão (CPIs e temporárias).",
        examples=[[{"IdentificacaoRequerimento": "Requerimento 157, de 2024"}]],
    )
    cargos: list[dict[str, Any]] = Field(
        description=(
            "Cargos da comissão: o nome do cargo em `Cargo` (uma lista de textos) e o código do parlamentar "
            "em `Http`."
        ),
        examples=[[
            {
                "Cargo": ["VICE-PRESIDENTE"],
                "NomeParlamentar": "VAGO",
                "NumeroOrdemImpressao": "2",
                "ObservacaoCargo": "2",
                "Origem": "O",
            },
        ]],
    )
    eventos: list[dict[str, Any]] = Field(
        description="Eventos da comissão (só nas temporárias).",
        examples=[[{"DescricaoTipoEvento": "Leitura", "DataEvento": "22/04/2025", "NumeroOrdemImpressao": "1"}]],
    )
    observacoes: list[dict[str, Any]] = Field(
        description="Observações sobre os membros, com as publicações de cada uma em `Publicacoes`.",
        examples=[[
            {
                "Linha": "24",
                "ObservacaoCargoParlamentar": "Vago em 31.03.2026, em razão do retorno do titular.",
                "Publicacoes": [],
            },
        ]],
    )
    observacoes_colegiado: list[dict[str, Any]] = Field(
        description="Observações sobre a comissão.",
        examples=[[
            {
                "Linha": "***",
                "ObservacaoColegiado": (
                    "Prazo final prorrogado para 22.12.2026, nos termos do Ato do Presidente do Senado "
                    "Federal nº 15, de 2026."
                ),
            },
        ]],
    )
    sub_colegiados: list[dict[str, Any]] = Field(
        description="Subcomissões das permanentes, com as mesmas coleções da comissão, sempre listas.",
        examples=[[
            {
                "CodigoColegiado": "2636",
                "NomeColegiado": "SUBCOMISSÃO PERMANENTE MUNICIPALISTA",
                "DescricaoSubtitulo": "Requerimento nº 160, de 2023/CAE - CAESM",
                "SiglaColegiado": "CAESM",
                "Requerimentos": [{"IdentificacaoRequerimento": "Requerimento 160, de 2023 - CAE"}],
                "Finalidade": (
                    "opinar sobre questões municipalistas, tais como: (a) desenvolvimento econômico-social; "
                    "(b) políticas de financiamento das ações de competência municipal, inclusive mediante "
                    "transferências constitucionais; (c) endividamento público; (d) política tributária; (e) "
                    "viabilidade econômica e fiscal para criação, incorporação, fusão e desmembramento de "
                    "municípios; (f) cooperação técnica e financeira com a União; (g) políticas de geração de"
                    " emprego e renda; e (h) políticas de ordenamento territorial."
                ),
                "DataInicio": "2023-09-19",
                "Titulares": "9",
                "Suplentes": "9",
                "MembrosBloco": [],
                "SiglaCasa": "SF",
                "DescricaoTipoColegiado": "Subcomissão Permanente",
                "CodigoTipoColegiado": "66",
                "Cargos": [],
                "Eventos": [],
                "Observacoes": [],
                "ObservacoesColegiado": [],
            },
        ]],
    )
    membros_bloco: list[dict[str, Any]] = Field(
        description=(
            "Membros, por bloco ou partido, com os partidos em `PartidosBloco` e os senadores em `Membros` "
            "(código em `Http`; na vaga vazia, sem código)."
        ),
        examples=[[
            {
                "UnidadePartidaria": "Bloco Parlamentar Vanguarda",
                "NumeroMembros": "2",
                "Membros": [
                    {
                        "NomeParlamentar": "    ",
                        "TipoVaga": "Titular",
                        "Ordem": "1",
                        "CodigoPartidoBloco": "0",
                        "Url": "http://www25.senado.leg.br/web/senadores/senador/-/perfil/",
                        "Foto": "http://www.senado.leg.br/senadores/img/fotos-oficiais/senador.jpg",
                    },
                    {
                        "NomeParlamentar": "    ",
                        "TipoVaga": "Suplente",
                        "Ordem": "1",
                        "CodigoPartidoBloco": "0",
                        "Url": "http://www25.senado.leg.br/web/senadores/senador/-/perfil/",
                        "Foto": "http://www.senado.leg.br/senadores/img/fotos-oficiais/senador.jpg",
                    },
                ],
                "PartidosBloco": [],
            },
        ]],
    )


class OutputSenadoMesaSenado(OutputRaiz):
    """Saída de ``ScraperSenadoMesaSenado.raspar()``: a mesa do Senado, numa linha."""

    codigo_colegiado: int = Field(
        description="Código da mesa do Senado, como o `codigo` de `raspe.senado_comissoes()`.",
        examples=[2015],
    )
    nome_colegiado: str = Field(description="Nome da mesa do Senado.", examples=["COMISSÃO DIRETORA DO SENADO FEDERAL"])
    sigla_colegiado: str = Field(description="Sigla da mesa do Senado.", examples=["CDIR"])
    data_inicio: str = Field(description="Início da mesa do Senado (YYYY-MM-DD).", examples=["1900-01-01"])
    titulares: int = Field(description="Número de titulares da mesa do Senado.", examples=[7])
    suplentes: int = Field(description="Número de suplentes da mesa do Senado.", examples=[4])
    sigla_casa: str = Field(description="Casa da mesa (SF).", examples=["SF"])
    codigo_tipo_colegiado: int = Field(description="Código do tipo de colegiado da mesa do Senado.", examples=[109])
    descricao_tipo_colegiado: str = Field(
        description="Tipo de colegiado da mesa do Senado, por extenso.",
        examples=["Mesa"],
    )
    cargos: list[dict[str, Any]] = Field(
        description=(
            "Cargos da mesa do Senado: o nome do cargo em `Cargo` (uma lista de textos) e o código do senador"
            " em `Http`."
        ),
        examples=[[
            {
                "Cargo": ["1º SUPLENTE"],
                "NomeParlamentar": "Senador Chico Rodrigues",
                "Bancada": "(PSB-RR)",
                "Http": "470",
                "NumeroOrdemImpressao": "8",
                "Origem": "P",
            },
        ]],
    )


class _PorTipoDoCongresso(OutputRaiz):
    """Colunas do tipo pedido, as primeiras da composição dos colegiados do Congresso."""

    tipo: str | None = Field(
        default=None, description="Tipo pedido em `tipo`; nulo com `tipo_geral`.", examples=["permanente"]
    )
    tipo_geral: str | None = Field(
        default=None, description="Tipo pedido em `tipo_geral`; nulo com `tipo`.", examples=["orgaos"]
    )


class OutputSenadoComposicoesCongresso(_DetalhesDoColegiado, _PorTipoDoCongresso):
    """Saída de ``ScraperSenadoComposicoesCongresso.raspar()``: um colegiado do Congresso por linha."""

    observacoes_vaga: list[dict[str, Any]] = Field(
        description="Observações sobre as vagas, com as publicações de cada uma em `Publicacoes`.",
        examples=[[
            {
                "Linha": "104",
                "ObservacaoParlamentar": "09/04/2025: Desligado o Deputado David Soares, conforme Ofício 14 do União.",
                "Publicacoes": [
                    {
                        "SiglaVeiculo": "DCN",
                        "DataPublicacao": "10/04/2025",
                        "NumeroPaginaInicial": "73",
                        "NumeroPaginaFinal": "73",
                    },
                ],
            },
        ]],
    )
    # A API manda a lista vazia em todos os colegiados vistos, e o exemplo dos detalhes não está nas amostras.
    observacoes_comissao: list[dict[str, Any]] = Field(
        description="Observações sobre o colegiado (vazias em todos os vistos).", examples=[[]]
    )
