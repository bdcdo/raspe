"""Schemas das reuniões de comissão na API de Dados Abertos do Senado.

Servem a ``raspe.senado_reunioes()``, que traz o mesmo registro por período e por
código, e a ``raspe.senado_reunioes_documentos()``, o endereço de um documento da última
reunião de uma comissão. A primeira cruza com as comissões pelo código do colegiado
(``colegiado_criador_codigo``, o ``codigo`` de ``raspe.senado_comissoes()``).

As rotas são XML convertido: a API manda os números como texto (``"12437"``), e o
raspador os converte nas colunas declaradas ``int``. Os demais valores vêm como a API
os escreve, inclusive ``"true"``/``"false"`` e as datas, com a hora
(``2024-11-28T09:00:00.000``) ou em DD/MM/AAAA, conforme o campo.
"""

from typing import Any, Literal

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, TextoAparado, campo_de_ids
from .senado_comissoes import CODIGO_NA_CAMARA, CODIGO_PARLAMENTAR_SENADO

_SIM_NAO = "true ou false."

# ---------------------------------------------------------------- entradas


class InputSenadoReunioes(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoReunioes.raspar()``: um período ou ``id_reuniao``.

    Sem ``id_reuniao``, ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje) e
    filtra pelo dia em que a reunião começa. O período sai em janelas de um mês, que
    cabem no corte da API. A agenda começa em 2011 (a primeira reunião vista é de
    05/04/2011).
    """

    id_reuniao: int | list[int] | None = campo_de_ids(
        "Código da reunião, como a coluna `codigo`; não se combina com o período.",
        12437,
    )


class InputSenadoReunioesDocumentos(InputBase):
    """Parâmetros de ``ScraperSenadoReunioesDocumentos.raspar()``."""

    sigla_comissao: TextoAparado | list[TextoAparado] = campo_de_ids(
        "Sigla da comissão, escrita como a `sigla` de `raspe.senado_comissoes()` (`CEsp`; a API diferencia "
        "maiúsculas).",
        "CCJ",
        obrigatorio=True,
    )
    tipo_documento: Literal["pauta", "pautacheia", "resultado"] = Field(
        description="Documento da última reunião: a pauta, a pauta cheia (com os textos) ou o resultado.",
        examples=["pauta"],
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoReunioes(OutputRaiz):
    """Saída de ``ScraperSenadoReunioes.raspar()``: uma reunião de comissão por linha."""

    codigo: int = Field(description="Código da reunião.", examples=[12258])
    versao: str | None = Field(
        default=None, description="Última alteração do registro.", examples=["2026-10-29T18:30:37.133"]
    )
    descricao: str | None = Field(
        default=None, description="Descrição curta da reunião.", examples=["35ª, Extraordinária - Semipresencial"]
    )
    titulo: str = Field(description="Título da reunião.", examples=["35ª Reunião Extraordinária Semipresencial"])
    colegiado_criador_codigo: int = Field(
        description="Colegiado que convocou a reunião, o `codigo` de `raspe.senado_comissoes()`.", examples=[1363],
    )
    colegiado_criador_sigla: str = Field(description="Sigla do colegiado.", examples=["CCT"])
    colegiado_criador_nome: str | None = Field(
        default=None,
        description="Nome do colegiado.",
        examples=["Comissão de Ciência, Tecnologia, Inovação e Informática"],
    )
    colegiado_criador_sigla_casa: str | None = Field(
        default=None,
        description="Casa do colegiado: SF ou CN.",
        examples=["SF"],
    )
    colegiado_criador_codigo_tipo: int | None = Field(
        default=None, description="Código do tipo de colegiado.", examples=[21],
    )
    colegiado_criador_descricao_tipo: str | None = Field(
        default=None,
        description="Tipo de colegiado.",
        examples=["Comissão Permanente"],
    )
    colegiado_criador_codigo_colegiado_pai: int | None = Field(
        default=None, description="Colegiado de que o criador é subcomissão.", examples=[2507],
    )
    colegiado_criador_materias_originadoras: list[dict[str, Any]] = Field(
        description="Matérias que criaram o colegiado (o requerimento da CPI, a MPV da comissão mista); vazia sem.",
        examples=[
            [
                {
                    "nomeFormatado": "OFN 4/2019",
                    "sigla": "OFN",
                    "numero": "00004",
                    "ano": "2019",
                    "idProcesso": "7848381",
                    "codMateriaLegado": "140044",
                }
            ]
        ],
    )
    data_inicio: str = Field(
        description="Início marcado da reunião (AAAA-MM-DDTHH:MM:SS.sss).", examples=["2023-12-20T14:00:00.000"]
    )
    data_inicio_formatada_com_obs_horario: str | None = Field(
        default=None,
        description="Início, como o portal o escreve.",
        examples=["20/12/2023 às 14h"],
    )
    is_exibir_no_portal: str | None = Field(default=None, description=_SIM_NAO, examples=["true"])
    confirmada: str | None = Field(default=None, description=_SIM_NAO, examples=["false"])
    realizada: str | None = Field(default=None, description=_SIM_NAO, examples=["true"])
    foi_agendada_apos_ter_sido_suspensa: str | None = Field(default=None, description=_SIM_NAO, examples=["false"])
    codigo_situacao: int | None = Field(default=None, description="Código da situação.", examples=[6])
    situacao: str = Field(
        description="Situação: Realizada, Não Realizada, Suspensa ou Agendada.", examples=["Realizada"],
    )
    status: str | None = Field(
        default=None,
        description="Situação detalhada (Cancelada, Adiada, \"Continua em ...\" na suspensa).",
        examples=["Realizada"],
    )
    secreta: str | None = Field(default=None, description=_SIM_NAO, examples=["false"])
    local: str | None = Field(
        default=None,
        description="Local da reunião.",
        examples=["Anexo II, Ala Senador Alexandre Costa, Plenário nº 7"],
    )
    num_reuniao: int | None = Field(default=None, description="Número da reunião no colegiado.", examples=[35])
    url_ultima_pauta_simples_publicada: str | None = Field(
        default=None,
        description="Última pauta publicada, simples.",
        examples=["https://legis.senado.leg.br/sdleg-getter/documento/download/7cd3c43d-4fdf-4db7-90aa-5eafe4c3c7d7"],
    )
    url_ultima_pauta_cheia_publicada: str | None = Field(
        default=None,
        description="Última pauta publicada, com os documentos.",
        examples=["https://legis.senado.leg.br/sdleg-getter/documento/download/9b97fcd9-9221-413c-b66a-5b4a9f71efd7"],
    )
    url_ultimo_resultado_publicado: str | None = Field(
        default=None,
        description="Último resultado publicado.",
        examples=["https://legis.senado.leg.br/sdleg-getter/documento/download/6cae105e-8345-46f5-aab9-932d9a3b0c19"],
    )
    url_ultima_ata_publicada: str | None = Field(
        default=None,
        description="Última ata publicada.",
        examples=[
            "https://legis.senado.leg.br/sdleg-getter/documento/download/7210f1bf-f6bc-4041-a15d-bf330a663cec"
        ],
    )
    id_ultima_publicacao_pauta_simples: str | None = Field(
        default=None,
        description="Identificador da última pauta simples.",
        examples=["7cd3c43d-4fdf-4db7-90aa-5eafe4c3c7d7"],
    )
    id_ultima_publicacao_resultado: str | None = Field(
        default=None,
        description="Identificador do último resultado.",
        examples=["6cae105e-8345-46f5-aab9-932d9a3b0c19"],
    )
    id_ultima_publicacao_ata: str | None = Field(
        default=None, description="Identificador da última ata.", examples=["7210f1bf-f6bc-4041-a15d-bf330a663cec"],
    )
    tipo_presenca: str | None = Field(
        default=None,
        description="Presencial, Semipresencial ou Remota.",
        examples=["Semipresencial"],
    )
    continuacao_cancelada: str | None = Field(default=None, description=_SIM_NAO, examples=["false"])
    tipo_codigo: int | None = Field(default=None, description="Código do tipo de reunião.", examples=[2])
    tipo_descricao: str | None = Field(
        default=None,
        description="Tipo de reunião (Extraordinária, Ordinária, Conjunta...).",
        examples=["Extraordinária"],
    )
    tipo_sigla: str | None = Field(default=None, description="Sigla do tipo de reunião.", examples=["EXT"])
    sessao_legislativa_codigo: int | None = Field(
        default=None, description="Código da sessão legislativa.", examples=[868],
    )
    sessao_legislativa_numero_legislatura: int | None = Field(
        default=None,
        description="Legislatura.",
        examples=[57],
    )
    sessao_legislativa_numero: int | None = Field(
        default=None, description="Número da sessão legislativa na legislatura.", examples=[1],
    )
    sessao_legislativa_descricao: str | None = Field(
        default=None,
        description="Descrição da sessão legislativa.",
        examples=["57a. Legislatura (2023) - 1a. Sessão Legislativa Ordinária"],
    )
    sessao_legislativa_inicio: str | None = Field(
        default=None, description="Início da sessão legislativa (AAAA-MM-DD).", examples=["2023-02-02"],
    )
    sessao_legislativa_fim: str | None = Field(
        default=None,
        description="Fim da sessão legislativa (AAAA-MM-DD).",
        examples=["2023-12-22"],
    )
    permite_presenca_app: str | None = Field(default=None, description=_SIM_NAO, examples=["true"])
    permite_votacao_sem_presenca_fisica: str | None = Field(default=None, description=_SIM_NAO, examples=["true"])
    possui_votacao_secreta: str | None = Field(default=None, description=_SIM_NAO, examples=["false"])
    presidente_codigo: int | None = Field(
        default=None, description=f"Quem presidiu a reunião. {CODIGO_PARLAMENTAR_SENADO}", examples=[5990],
    )
    presidente_nome: str | None = Field(
        default=None, description="Nome civil de quem presidiu.", examples=["Carlos Alberto Dias Viana"]
    )
    presidente_nome_parlamentar: str | None = Field(
        default=None, description="Nome parlamentar de quem presidiu.", examples=["Carlos Viana"],
    )
    presidente_sexo: str | None = Field(default=None, description="M ou F.", examples=["M"])
    presidente_cargo: str | None = Field(
        default=None, description="Senador, Senadora, Deputado ou Deputada.", examples=["Senador"],
    )
    presidente_nome_com_cargo: str | None = Field(
        default=None,
        description="Nome parlamentar com o cargo.",
        examples=["Senador Carlos Viana"],
    )
    presidente_nome_com_cargo_resumido: str | None = Field(
        default=None, description="Nome parlamentar com o cargo abreviado.", examples=["Sen. Carlos Viana"],
    )
    presidente_casa: str | None = Field(default=None, description="Casa de quem presidiu: SF ou CD.", examples=["SF"])
    presidente_uf_partido: str | None = Field(default=None, description="UF de quem presidiu.", examples=["MG"])
    presidente_sigla_partido: str | None = Field(
        default=None, description="Sigla do partido de quem presidiu.", examples=["PODEMOS"],
    )
    presidente_partido: str | None = Field(
        default=None,
        description="Nome do partido de quem presidiu.",
        examples=["Podemos"],
    )
    presidente_codigo_deputado: int | None = Field(
        default=None, description=f"Quem presidiu. {CODIGO_NA_CAMARA}", examples=[162],
    )
    presidente_url_foto: str | None = Field(
        default=None,
        description="Foto de quem presidiu.",
        examples=["https://www.senado.gov.br/senadores/img/fotos-oficiais/senador5990.jpg"],
    )
    presidente_url_pagina: str | None = Field(
        default=None,
        description="Página de quem presidiu.",
        examples=["https://www25.senado.leg.br/web/senadores/senador/-/perfil/5990"],
    )
    presidente_is_senador: str | None = Field(default=None, description=_SIM_NAO, examples=["true"])
    presidente_is_deputado: str | None = Field(default=None, description=_SIM_NAO, examples=["false"])
    presidente_data: str | None = Field(
        default=None,
        description="Dia a que se referem os dados de quem presidiu.",
        examples=["2023-12-20T00:00:00.000"],
    )
    presidente_liderancas: list[dict[str, Any]] | None = Field(
        default=None,
        description="Lideranças de quem presidiu, no dia; vazia sem nenhuma, nula sem presidente.",
        examples=[[{"titulo": "Vice-líder do Senado Federal"}]],
    )
    data_reuniao: list[dict[str, Any]] = Field(
        description="Datas da reunião, com a hora e a situação de cada uma (a adiada traz a antiga e a nova).",
        examples=[
            [
                {
                    "codigo": "61368",
                    "dataEvento": "2023-12-20T14:27:00.000",
                    "codigoSituacao": "3",
                    "descricaoSituacao": "Aberta",
                    "realizada": "false",
                }
            ]
        ],
    )
    colegiados: list[dict[str, Any]] = Field(
        description="Colegiados da reunião (mais de um na conjunta), com o número da reunião em cada um.",
        examples=[
            [
                {
                    "codigo": "767",
                    "nome": "Conselho de Comunicação Social",
                    "sigla": "CCS",
                    "siglaCasa": "CN",
                    "codigoTipoColegiado": "107",
                    "nomeTipoColegiado": "Conselho",
                    "numeroReuniao": "1",
                    "isSubcomissao": "false",
                    "composicaoPublica": "true",
                    "publicoPortal": "true",
                }
            ]
        ],
    )
    partes: list[dict[str, Any]] = Field(
        description=(
            "Partes da reunião (deliberativa, audiência pública...), com os itens de pauta, os convidados e os "
            "eventos, como a API os aninha (objeto, e não lista, quando há um só); vazia sem pauta."
        ),
        examples=[
            [
                {
                    "codigo": "16947",
                    "nome": "Reunião de Trabalho",
                    "codigoTipo": "4",
                    "descricaoTipo": "Reunião de Trabalho",
                    "sequencial": "1",
                    "sequencialFormatado": "1ª PARTE",
                    "isDeliberativa": "false",
                    "evento": {
                        "codigo": "9142",
                        "finalidade": (
                            "Apresentar o resultado das diligências realizadas; tratar do lançamento do "
                            "Documentário, do Website e da Exposição feitos em comemoração aos 200 anos da "
                            "Confederação do Equador, bem como informar sobre a prorrogação do prazo para "
                            "conclusão dos trabalhos da Comissão."
                        ),
                        "isPublicado": "true",
                        "isRealizado": "false",
                        "resultadoTexto": "Apresentações e discussões realizadas",
                    },
                }
            ]
        ],
    )
    local_reuniao_codigo: int | None = Field(default=None, description="Código do local.", examples=[4])
    local_reuniao_descricao: str | None = Field(
        default=None,
        description="Local (sala ou plenário).",
        examples=["Anexo II, Ala Senador Alexandre Costa, Plenário nº 7"],
    )
    local_reuniao_ordem: int | None = Field(
        default=None, description="Ordem do local na lista do Senado.", examples=[7]
    )
    local_reuniao_suporta_sve: str | None = Field(
        default=None, description=f"Se o local tem votação eletrônica: {_SIM_NAO}", examples=["true"],
    )
    videos: list[dict[str, Any]] = Field(
        description="Vídeos da reunião; vazia sem.",
        examples=[
            [
                {
                    "codigo": "6397",
                    "ordem": "1",
                    "url": "https://www.youtube.com/watch?v=Y4_665GG3lI",
                    "dataHoraReuniao": "2024-11-28T14:00:00.000",
                }
            ]
        ],
    )
    descricao_de_nao_realizacao: str | None = Field(
        default=None,
        description="Por que não se realizou: Cancelada, Não realizada ou Adiada.",
        examples=["Cancelada"],
    )
    url_sumario_dos_pareceres: str | None = Field(
        default=None,
        description="Sumário dos pareceres aprovados.",
        examples=["https://sac.senado.leg.br/sac/servlet/RecuperaQuadroSinteseComissaoServlet?codigo=12258"],
    )
    link_ecidadania: str | None = Field(
        default=None,
        description="Página da audiência no e-Cidadania.",
        examples=["https://www12.senado.leg.br/ecidadania/visualizacaoaudiencia?id=27140"],
    )
    url_ultima_ata_publicada_diario: str | None = Field(
        default=None,
        description="Diário em que saiu a última ata.",
        examples=[
            "http://legis.senado.leg.br/diarios/BuscaDiario?tipDiario=1&datDiario=03/06/2025&paginaDireta=15"
        ],
    )
    observacao_horario: str | None = Field(
        default=None, description="Observação sobre o horário.", examples=["Após a 46ª reunião deliberativa da CMA"],
    )
    informacao: str | None = Field(
        default=None,
        description="Informação sobre a reunião.",
        examples=["1ª reunião de 2024 do Conselho de Comunicação Social do Congresso Nacional"],
    )
    data_secreta: str | None = Field(
        default=None, description="Data da parte secreta.", examples=["2026-06-10T14:30:00.000"]
    )
    observacao_secreta: str | None = Field(
        default=None,
        description="Observação sobre a parte secreta.",
        examples=["Nos termos do art. 22 da Resolução nº 2/2013-CN, a reunião será secreta."],
    )
    url_sumario_executivo_mpv: str | None = Field(
        default=None,
        description="Sumário executivo da medida provisória, na comissão mista.",
        examples=[
            "https://www12.senado.leg.br/publicacoes/estudos-legislativos/tipos-de-estudos/"
            "sumarios-de-proposicoes/mpv873/at_download/file"
        ],
    )
    codigo_reuniao_anterior_suspensa: int | None = Field(
        default=None,
        description="Reunião suspensa de que esta é a continuação.",
        examples=[8508],
    )
    reuniao_de_continuacao_codigo: int | None = Field(
        default=None, description="Reunião em que a suspensa continua.", examples=[8524],
    )
    reuniao_de_continuacao_tipo: str | None = Field(
        default=None,
        description="Tipo da reunião de continuação.",
        examples=["Reunião"],
    )
    reuniao_de_continuacao_data: str | None = Field(
        default=None, description="Dia da reunião de continuação (DD/MM/AAAA).", examples=["14/05/2019"],
    )
    reuniao_de_continuacao_hora: str | None = Field(
        default=None,
        description="Hora da reunião de continuação.",
        examples=["15:00"],
    )
    reuniao_de_continuacao_local: str | None = Field(
        default=None,
        description="Local da reunião de continuação.",
        examples=["Anexo II, Ala Senador Alexandre Costa, Plenário nº 7"],
    )
    motivo_ultima_data_reuniao: str | None = Field(
        default=None,
        description="Motivo da última mudança de data.",
        examples=["."],
    )
    num_reuniao_conjunta: int | None = Field(default=None, description="Número da reunião conjunta.", examples=[16])
    id_reuniao: int | None = Field(
        default=None,
        description="Reunião pedida em `id_reuniao`, igual a `codigo`; nula na busca por período.",
        examples=[12437],
    )


class OutputSenadoReunioesDocumentos(OutputRaiz):
    """Saída de ``ScraperSenadoReunioesDocumentos.raspar()``: um documento da última reunião por linha."""

    sigla_comissao: str = Field(description="Comissão pedida em `sigla_comissao`.", examples=["CCJ"])
    tipo_documento: str = Field(description="Documento pedido em `tipo_documento`.", examples=["pauta"])
    url: str = Field(
        description="Endereço do documento (PDF).",
        examples=["https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/"],
    )
