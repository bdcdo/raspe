"""Schemas das notas taquigráficas e dos vídeos das sessões e reuniões na API de Dados Abertos do Senado.

Servem a ``raspe.senado_notas_taquigraficas()`` (o texto das notas, um quarto por linha), a
``raspe.senado_videos()`` (os trechos de vídeo, um por fala) e a ``raspe.senado_reunioes_notas()``
(se a reunião tem notas). As duas primeiras vão pela sessão
plenária (``id_sessao``, o ``codigo_sessao`` de ``raspe.senado_sessoes()``) ou pela reunião de
comissão (``id_reuniao``, o ``codigo`` de ``raspe.senado_reunioes()``).

As notas mandam os números como texto (``"139"``), e os vídeos, as durações como texto: o
raspador os converte nas colunas declaradas ``int``. Os demais valores vêm como a API os escreve.
"""

from typing import Any

from pydantic import Field

from .base import InputBase, OutputRaiz, campo_de_ids

# ---------------------------------------------------------------- entradas


class InputSenadoTaquigrafia(InputBase):
    """Parâmetros de ``raspar()`` das notas taquigráficas e dos vídeos: ``id_sessao`` ou ``id_reuniao``."""

    id_sessao: int | list[int] | None = campo_de_ids(
        "Código da sessão plenária, como `codigo_sessao` de `raspe.senado_sessoes()`.", 597365
    )
    id_reuniao: int | list[int] | None = campo_de_ids(
        "Código da reunião de comissão, como `codigo` de `raspe.senado_reunioes()`.", 15066
    )


class InputSenadoReunioesNotas(InputBase):
    """Parâmetros de ``ScraperSenadoReunioesNotas.raspar()``: a reunião, obrigatória."""

    id_reuniao: int | list[int] = campo_de_ids(
        "Código da reunião de comissão, como `codigo` de `raspe.senado_reunioes()`. A reunião inexistente sai sem "
        "linhas.",
        15061,
        obrigatorio=True,
    )


# ---------------------------------------------------------------- saídas

_SESSAO = "Na sessão plenária (nula na reunião): "
_REUNIAO = "Na reunião de comissão (nula na sessão): "


class OutputSenadoNotasTaquigraficas(OutputRaiz):
    """Notas taquigráficas (``/taquigrafia/notas/{sessao|reuniao}/{id}``), um quarto por linha.

    O quarto é o trecho de cerca de 4 minutos em que os taquígrafos dividem o encontro. Os
    campos do encontro (data, número e os dados da sessão ou da reunião) repetem em cada quarto.
    """

    id_sessao: int | None = Field(description="Sessão pedida em `id_sessao`, ou nula.", examples=[597365])
    id_reuniao: int | None = Field(description="Reunião pedida em `id_reuniao`, ou nula.", examples=[15066])
    data: str = Field(description="Data e hora do encontro (ISO 8601).", examples=["2026-11-04T14:30:00-03:00"])
    encontro_historico: str | None = Field(
        default=None, description="Se é encontro histórico (true ou false).", examples=["false"]
    )
    numero: int | None = Field(default=None, description="Número do encontro.", examples=[1])
    dados_sessao_casa: str | None = Field(
        default=None, description=_SESSAO + "nome da casa.", examples=["SENADO FEDERAL"]
    )
    dados_sessao_codigo: int | None = Field(
        default=None, description=_SESSAO + "código, o `id_sessao`.", examples=[597365]
    )
    dados_sessao_codigo_encontro_anterior: int | None = Field(
        default=None, description=_SESSAO + "código da sessão que esta continua (0 se nenhuma).", examples=[594175]
    )
    dados_sessao_codigo_encontro_continuacao: int | None = Field(
        default=None, description=_SESSAO + "código da sessão que continua esta (0 se nenhuma).", examples=[0]
    )
    dados_sessao_data_encontro_anterior: str | None = Field(
        default=None, description=_SESSAO + "data da sessão que esta continua.", examples=["2026-11-11T14:00:00-03:00"]
    )
    dados_sessao_codigo_situacao: int | None = Field(
        default=None, description=_SESSAO + "código da situação.", examples=[40]
    )
    dados_sessao_data_extenso: str | None = Field(
        default=None, description=_SESSAO + "data por extenso.", examples=["12 de novembro de 2026"]
    )
    dados_sessao_descricao: str | None = Field(
        default=None, description=_SESSAO + "tipo da sessão.", examples=["Sessão Deliberativa Ordinária"]
    )
    dados_sessao_dia_semana: str | None = Field(
        default=None, description=_SESSAO + "dia da semana.", examples=["quinta-feira"]
    )
    dados_sessao_hora_extenso: str | None = Field(
        default=None, description=_SESSAO + "hora por extenso.", examples=["16 horas"]
    )
    dados_sessao_legislatura: str | None = Field(
        default=None, description=_SESSAO + "legislatura.", examples=["57ª LEGISLATURA"]
    )
    dados_sessao_numero_plenario: int | None = Field(
        default=None, description=_SESSAO + "número da sessão no plenário.", examples=[162]
    )
    dados_sessao_sessao_legislativa: str | None = Field(
        default=None, description=_SESSAO + "sessão legislativa.", examples=["4ª SESSÃO LEGISLATIVA ORDINÁRIA"]
    )
    dados_sessao_sigla_casa: str | None = Field(default=None, description=_SESSAO + "SF ou CN.", examples=["SF"])
    dados_sessao_sigla_tipo: str | None = Field(
        default=None, description=_SESSAO + "sigla do tipo da sessão.", examples=["DOR"]
    )
    dados_reuniao_nomes_comissoes: str | None = Field(
        default=None,
        description=_REUNIAO + "nome das comissões.",
        examples=["Comissão Mista da Medida Provisória n° 1379, de 2026"],
    )
    dados_reuniao_numero_com: int | None = Field(
        default=None, description=_REUNIAO + "número da reunião no sistema dos taquígrafos.", examples=[503]
    )
    dados_reuniao_siglas_comissoes: str | None = Field(
        default=None, description=_REUNIAO + "sigla das comissões.", examples=["CMMPV 1379/2026"]
    )
    codigo: int = Field(description="Código do quarto.", examples=[3813373])
    data_inicio: str | None = Field(
        default=None, description="Início do quarto (ISO 8601).", examples=["2026-11-04T14:54:00-03:00"]
    )
    data_fim: str | None = Field(
        default=None, description="Fim do quarto (ISO 8601).", examples=["2026-11-04T14:58:00-03:00"]
    )
    sequencia: int | None = Field(default=None, description="Ordem do quarto no encontro.", examples=[7])
    etapa: int | None = Field(default=None, description="Código da etapa da revisão do quarto.", examples=[3])
    cod_status_grupo_item: int | None = Field(default=None, description="Código da situação do quarto.", examples=[3])
    texto: str | None = Field(
        default=None,
        description="Texto do quarto, com a identificação de quem fala; falta em poucos.",
        examples=[
            (
                "O SR. PRESIDENTE (Randolfe Rodrigues. Bloco/PT - AP. Fala da Presidência.) – Havendo número "
                "regimental, declaro aberta a 1ª Reunião da Comissão Mista da Medida Provisória 1.379, de 2026."
            )
        ],
    )
    link_audio: str | None = Field(
        default=None,
        description="Endereço do áudio do quarto.",
        examples=[
            "https://legis.senado.leg.br/escriba-servicosweb/sessao/audio?d=12&np=162&sc=SF&dt=20261112&hiq=174000"
        ],
    )
    itens: list[dict[str, Any]] = Field(
        description=(
            "Falas e marcações do quarto, em ordem: tipo, orador (código, nome, papel e, na sessão, partido e UF), "
            "como a API as escreve."
        ),
        examples=[
            [
                {
                    "codigo": "15386790",
                    "sequencia": "1",
                    "tipo": "Palavra",
                    "codigoOrador": "1146810",
                    "nomeOrador": "Randolfe Rodrigues",
                    "papelPalavra": "Presidente",
                    "inicioEncontro": "false",
                    "removerParagrafoInicial": "false",
                    "isParagrafoAdicionadoFim": "true",
                    "codigoReuniaoComiss": "15014",
                    "orador": None,
                }
            ]
        ],
    )


class OutputSenadoVideos(OutputRaiz):
    """Trechos de vídeo (``/taquigrafia/videos/{sessao|reuniao}/{id}``), um por fala."""

    id_sessao: int | None = Field(description="Sessão pedida em `id_sessao`, ou nula.", examples=[594169])
    id_reuniao: int | None = Field(description="Reunião pedida em `id_reuniao`, ou nula.", examples=[15014])
    codigo: int = Field(description="Código do trecho.", examples=[3916415])
    data_unidade: str | None = Field(
        default=None, description="Início do trecho (ISO 8601).", examples=["2026-11-04T14:54:14-03:00"]
    )
    hora_exibicao: str | None = Field(
        default=None, description="Hora do início do trecho (HH:MM:SS).", examples=["14:54:14"]
    )
    descricao: str | None = Field(
        default=None, description="Assunto do trecho (Abertura, Discurso...).", examples=["Abertura"]
    )
    nome_orador: str | None = Field(
        default=None,
        description="Quem fala, com cargo e partido.",
        examples=["Randolfe Rodrigues (Presidente Senador PT-AP)"],
    )
    descricao_orador: str | None = Field(
        default=None,
        description="Quem fala, como a API o descreve.",
        examples=["Randolfe Rodrigues (Presidente Senador PT-AP)"],
    )
    duracao_audio: int | None = Field(default=None, description="Duração do áudio, em segundos.", examples=[81])
    duracao_video: int | None = Field(default=None, description="Duração do vídeo, em segundos.", examples=[81])
    endereco_audio: str | None = Field(
        default=None,
        description="Endereço do áudio (MP3).",
        examples=["https://www12.senado.leg.br/portalcedoc/pcedoc/2026/20261104/20261104150601_2090232.MP3"],
    )
    endereco_video: str | None = Field(
        default=None,
        description="Endereço do vídeo (MP4).",
        examples=["https://www12.senado.leg.br/portalcedoc/pcedoc/2026/20261104/20261104150601_2090234.MP4"],
    )
    endereco_thumbnail: str | None = Field(
        default=None,
        description="Endereço da miniatura.",
        examples=["https://www12.senado.leg.br/portalcedoc/pcedoc/ThumbDb/000003/916/3916415u.jpg"],
    )


class OutputSenadoReunioesNotas(OutputRaiz):
    """Indicador de notas taquigráficas da reunião (``/comissao/reuniao/notas/{id}``), uma linha por reunião."""

    id_reuniao: int = Field(description="Reunião pedida em `id_reuniao`.", examples=[15061])
    indicador_notas_taquigraficas: str = Field(
        description="Se a reunião tem notas taquigráficas: S ou N.", examples=["S"]
    )
    url_notas_taquigraficas: str | None = Field(
        default=None,
        description="Endereço da página das notas no portal do Senado; nulo sem notas.",
        examples=["https://www25.senado.leg.br/web/atividade/notas-taquigraficas/-/notas/r/15061"],
    )
