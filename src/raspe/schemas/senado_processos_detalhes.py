"""Schemas dos detalhes, documentos, emendas, relatorias e prazos dos processos do Senado.

Servem a ``raspe.senado_processos_detalhes()``, ``raspe.senado_documentos()``,
``raspe.senado_emendas()``, ``raspe.senado_relatorias()`` e ``raspe.senado_prazos()``.
As tabelas se cruzam pelo processo: ``id`` em ``raspe.senado_processos()`` e nos
detalhes, ``id_processo`` nas demais. As rotas são as novas da API, em JSON com
tipos: os valores vêm como a API os escreve, inclusive ``"Sim"``/``"Não"``.
"""

from datetime import date
from typing import Any

from pydantic import Field, ValidationInfo, field_validator

from ..utils import validar_data
from .base import InputBase, IntervaloDatasMixin, OutputRaiz, TextoAparado, campo_de_ids

_PROCESSO = "Processo (o `id` de `raspe.senado_processos()`)."
_AUTOR = "Código do senador autor (`codigo_parlamentar` nas listas de senadores)."
_MATERIA = "Código da matéria no sistema anterior do Senado (MATE)."
_COLEGIADO = "Código do colegiado (comissão ou Plenário; 34 é a CCJ)."
_REFERENCIA = (
    "Dia de referência, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD: vêm os registros em curso nesse dia, em vez dos "
    "de hoje."
)


# ---------------------------------------------------------------- entradas


class InputSenadoProcessosDetalhes(InputBase):
    """Parâmetros de ``ScraperSenadoProcessosDetalhes.raspar()``."""

    id_processo: int | list[int] = campo_de_ids(_PROCESSO, 8503515, obrigatorio=True)


class InputSenadoDocumentos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoDocumentos.raspar()``.

    ``data_inicio`` e ``data_fim`` filtram pelo dia de recebimento. Sem ``id_processo``,
    ``id_documento``, ``codigo_materia``, ``id_autor`` ou ``id_ente_autor``, a busca precisa
    de ``data_inicio`` (sem ``data_fim``, vai até hoje) e sai em janelas de 6 meses.
    """

    id_processo: int | list[int] | None = campo_de_ids(_PROCESSO, 8503515)
    id_documento: int | list[int] | None = campo_de_ids("Documento (o `id` desta tabela).", 9478464)
    codigo_materia: int | None = Field(default=None, description=_MATERIA, examples=[136886])
    id_autor: int | list[int] | None = campo_de_ids(_AUTOR, 5672)
    id_ente_autor: int | None = Field(
        default=None,
        description="Ente autor (comissão, órgão, a Câmara...), pelo código do Senado.",
        examples=[3947535],
    )
    codigo_colegiado: int | None = Field(default=None, description=_COLEGIADO, examples=[34])
    sigla_colegiado: TextoAparado | None = Field(
        default=None, description="Sigla do colegiado (CCJ, CAE, PLEN...).", examples=["CCJ"],
    )
    sigla: TextoAparado | None = Field(
        default=None, description="Sigla do tipo do processo em que o documento foi apresentado.", examples=["PEC"],
    )
    sigla_tipo: TextoAparado | None = Field(
        default=None,
        description="Sigla do tipo do documento (PARECER, EMENDA, REQUERIMENTO...).",
        examples=["PARECER"],
    )


class InputSenadoEmendas(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoEmendas.raspar()``.

    ``data_inicio`` e ``data_fim`` filtram pelo dia de apresentação. Sem nenhum dos outros
    filtros, a busca precisa de ``data_inicio`` (sem ``data_fim``, vai até hoje) e sai em
    janelas de 12 meses.
    """

    id_processo: int | list[int] | None = campo_de_ids(_PROCESSO, 8503515)
    id_emenda: int | list[int] | None = campo_de_ids("Emenda (o `id` desta tabela).", 9478466)
    id_documento: int | list[int] | None = campo_de_ids(
        "Documento da emenda (`id_documento_emenda`, o `id` de `raspe.senado_documentos()`).", 9478464
    )
    codigo_materia: int | None = Field(default=None, description=_MATERIA, examples=[136886])
    id_autor: int | list[int] | None = campo_de_ids(_AUTOR, 5672)
    codigo_colegiado: int | None = Field(default=None, description=_COLEGIADO, examples=[34])


class _DataReferencia(InputBase):
    """``data_referencia``, das relatorias e dos prazos, normalizada para YYYY-MM-DD."""

    data_referencia: str | date | None = Field(default=None, description=_REFERENCIA, examples=["2024-11-12"])

    @field_validator("data_referencia")
    @classmethod
    def _normalizar(cls, data: str | date | None) -> str | None:
        """Passa a data para YYYY-MM-DD, o formato da API (aceita também DD/MM/YYYY e YYYYMMDD)."""
        return validar_data(str(data) if data is not None else None, "data_referencia")


class InputSenadoRelatorias(_DataReferencia):
    """Parâmetros de ``ScraperSenadoRelatorias.raspar()``.

    Com ``id_processo``, ``codigo_materia`` ou ``id_senador``, vem o histórico inteiro; com
    ``data_referencia``, só as relatorias em curso naquele dia; sem nenhum dos quatro, as em
    curso hoje. ``codigo_colegiado`` e ``sigla_tipo`` recortam esses resultados. Não há
    filtro por período: o da API traz só as relatorias designadas e encerradas nele.
    """

    id_processo: int | list[int] | None = campo_de_ids(_PROCESSO, 8503515)
    codigo_materia: int | None = Field(default=None, description=_MATERIA, examples=[136886])
    id_senador: int | list[int] | None = campo_de_ids(
        "Código do senador relator (`codigo_parlamentar` nas listas de senadores).", 5672
    )
    codigo_colegiado: int | None = Field(default=None, description=_COLEGIADO, examples=[34])
    sigla_tipo: TextoAparado | None = Field(
        default=None, description="Sigla do tipo do processo relatado (PL, PEC...).", examples=["PEC"],
    )


class InputSenadoPrazos(_DataReferencia, IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoPrazos.raspar()``.

    ``data_inicio`` e ``data_fim`` filtram pelo início do prazo. Sem ``id_processo``,
    ``codigo_materia`` ou ``data_referencia``, a busca precisa de ``data_inicio`` (sem
    ``data_fim``, vai até hoje) e sai em janelas de 12 meses; com ``id_processo`` ou
    ``codigo_materia``, o período não tem limite. ``data_referencia`` não se combina com o
    período: a API ora ignora as datas, ora as cruza com o dia.
    """

    id_processo: int | list[int] | None = campo_de_ids(_PROCESSO, 8503515)
    codigo_materia: int | None = Field(default=None, description=_MATERIA, examples=[136886])
    id_tipo_prazo: int | None = Field(default=None, description="Tipo do prazo (`id_tipo_prazo`).", examples=[41969861])
    codigo_colegiado: int | None = Field(default=None, description=_COLEGIADO, examples=[34])
    sigla_tipo: TextoAparado | None = Field(
        default=None, description="Sigla do tipo do processo (PL, PEC, MPV...).", examples=["MPV"],
    )

    @field_validator("data_referencia")
    @classmethod
    def _referencia_sem_periodo(cls, data: str | None, info: ValidationInfo) -> str | None:
        """Recusa ``data_referencia`` com ``data_inicio`` ou ``data_fim``, que a API trata de modo incoerente.

        As datas vêm antes no schema (de ``IntervaloDatasMixin``) e já estão em ``info.data``.
        """
        if data is not None and (info.data.get("data_inicio") is not None or info.data.get("data_fim") is not None):
            raise ValueError("não se combina com 'data_inicio' nem com 'data_fim'.")
        return data


# ---------------------------------------------------------------- saídas


class OutputSenadoProcessosDetalhes(OutputRaiz):
    """Uma linha por processo pedido (``/processo/{id}``)."""

    id_processo: int = Field(description="Processo pedido em `id_processo`.", examples=[8294609])
    id: int = Field(description="Processo, o mesmo de `id_processo`.", examples=[1392559])
    codigo_materia: int = Field(description="Código da matéria no sistema anterior do Senado (MATE).", examples=[1751])
    identificacao: str = Field(description="Sigla, número e ano.", examples=["PRS 5/1999"])
    sigla: str = Field(description="Sigla do tipo do processo.", examples=["PL"])
    descricao_sigla: str = Field(
        description="Tipo do processo, por extenso.", examples=["Projeto de Resolução do Senado"],
    )
    numero: str = Field(description="Número, como texto.", examples=["5"])
    ano: int = Field(description="Ano.", examples=[1999])
    apelido: str | None = Field(
        default=None,
        description="Apelido do processo.",
        examples=["Crédito Extraordinário - Enfrentamento do Coronavírus"],
    )
    objetivo: str | None = Field(
        default=None, description="Objetivo do processo na Casa (Iniciadora, Revisora...).", examples=["Iniciadora"],
    )
    observacao: str | None = Field(default=None, description="Observação.", examples=["(GOVERNO DILMA)"])
    casa_identificadora: str = Field(description="Casa que identifica o processo: SF ou CN.", examples=["SF"])
    sigla_ente_identificador: str = Field(description="Ente que identifica o processo.", examples=["SF"])
    tramitando: str = Field(description="Se ainda tramita (Sim ou Não).", examples=["Não"])
    comissao_mpv: str = Field(
        description="Comissão mista da medida provisória, em texto JSON, como a API manda ('{}' se não há).",
        examples=[(
            "{\"codigo\":1664,\"casa\":\"CN\",\"sigla\":\"CMO\",\"nome\":\"Comissão Mista de Planos, Orçamentos "
            "Públicos e Fiscalização\"}"
        )],
    )
    data_inicio_efetivo: str = Field(description="Início da tramitação.", examples=["1999-02-25"])
    data_documento_inicial: str | None = Field(
        default=None, description="Data do documento inicial.", examples=["2017-02-03T00:00:00"],
    )
    situacao_atual: str | None = Field(
        default=None, description="Situação atual.", examples=["ARQUIVADA AO FINAL DA LEGISLATURA"],
    )
    sigla_situacao_atual: str | None = Field(
        default=None, description="Sigla da situação atual.", examples=["CONHECIDA"],
    )
    data_situacao_atual: str | None = Field(
        default=None, description="Data da situação atual.", examples=["2007-01-22"],
    )
    id_processo_casa_inicial: int | None = Field(
        default=None, description="Processo na Casa iniciadora.", examples=[1433284],
    )
    identificacao_processo_inicial: str | None = Field(
        default=None, description="Identificação do processo na Casa iniciadora.", examples=["PEC 14/1999"],
    )
    sigla_casa_iniciadora: str | None = Field(default=None, description="Casa iniciadora.", examples=["SF"])
    ultima_informacao_atualizada: str | None = Field(
        default=None, description="Última informação atualizada.", examples=["EVENTO_LEGISLATIVO"],
    )
    dth_ultima_atualizacao: str | None = Field(
        default=None, description="Data e hora da última atualização.", examples=["2026-12-10T16:18:25.777000"],
    )
    identificacao_externa_identificacao: str | None = Field(
        default=None, description="Identificação em outra Casa (a Câmara, o Congresso).", examples=["MSG 297/2020"],
    )
    identificacao_externa_sigla: str | None = Field(default=None, description="Sigla na outra Casa.", examples=["MSG"])
    identificacao_externa_numero: str | None = Field(
        default=None, description="Número na outra Casa.", examples=["297"],
    )
    identificacao_externa_ano: int | None = Field(default=None, description="Ano na outra Casa.", examples=[2020])
    identificacao_externa_sigla_ente: str | None = Field(
        default=None, description="Sigla do ente da outra Casa.", examples=["PR"],
    )
    identificacao_externa_nome_ente: str | None = Field(
        default=None, description="Nome do ente da outra Casa.", examples=["Presidência da República"],
    )
    conteudo_id: int = Field(description="Conteúdo do processo.", examples=[1392564])
    conteudo_id_tipo: int = Field(description="Tipo do conteúdo.", examples=[162])
    conteudo_sigla_tipo: str = Field(description="Sigla do tipo do conteúdo.", examples=["NORMA_GERAL"])
    conteudo_tipo: str = Field(
        description="Tipo do conteúdo.", examples=["Regimento Interno do Senado Federal e Normas Conexas"],
    )
    conteudo_ementa: str = Field(
        description="Ementa.", examples=["Dispõe sobre a Política Nacional de Gestão de Riscos Agropecuários"],
    )
    conteudo_explicacao_ementa: str | None = Field(
        default=None,
        description="Explicação da ementa.",
        examples=[(
            "Dispõe sobre a Política Nacional de Gestão de Riscos Agropecuários. Estabelece que a lei entra em vigor "
            "180 dias após a publicação oficial."
        )],
    )
    conteudo_tipo_norma_indicada: str | None = Field(
        default=None, description="Tipo de norma indicada.", examples=["RSF"],
    )
    conteudo_codigo_assunto_geral: int | None = Field(
        default=None, description="Código do assunto geral.", examples=[81],
    )
    conteudo_assunto_geral: str | None = Field(default=None, description="Assunto geral.", examples=["Administrativo"])
    conteudo_codigo_assunto_especifico: int | None = Field(
        default=None, description="Código do assunto específico.", examples=[104],
    )
    conteudo_assunto_especifico: str | None = Field(
        default=None, description="Assunto específico.", examples=["Organização político-administrativa do Estado"],
    )
    documento_id: int = Field(
        description="Documento inicial (o `id` de `raspe.senado_documentos()`).", examples=[1392565],
    )
    documento_sigla_tipo: str = Field(description="Sigla do tipo do documento inicial.", examples=["PROJETO_RESOLUCAO"])
    documento_tipo: str = Field(description="Tipo do documento inicial.", examples=["Projeto de Resolução"])
    documento_data_apresentacao: str = Field(description="Apresentação do documento inicial.", examples=["1999-02-25"])
    documento_data: str | None = Field(default=None, description="Data do documento inicial.", examples=["2017-02-03"])
    documento_data_leitura: str | None = Field(
        default=None, description="Leitura do documento inicial.", examples=["1999-02-25"],
    )
    documento_casa_leitura: str | None = Field(default=None, description="Casa da leitura.", examples=["SF"])
    documento_data_publicacao: str | None = Field(
        default=None, description="Publicação do documento inicial.", examples=["2020-05-26"],
    )
    documento_resumo_autoria: str = Field(
        description="Autoria, resumida.", examples=["Senador Eduardo Suplicy (PT/SP)"],
    )
    documento_autoria: list[dict[str, Any]] = Field(
        description="Autores do documento inicial.",
        examples=[[
            {
                "autor": "Senado Federal",
                "siglaTipo": "SENADO",
                "descricaoTipo": "SENADO",
                "outrosAutoresNaoInformados": "Não",
            },
        ]],
    )
    documento_indexacao: str | None = Field(
        default=None,
        description="Indexação (termos do assunto).",
        examples=["CRIAÇÃO, LEI FEDERAL, DEFINIÇÃO, POLITICA NACIONAL, GESTÃO, RISCOS, AGROPECUARIA."],
    )
    documento_url: str | None = Field(
        default=None,
        description="Documento inicial, em PDF.",
        examples=[(
            "https://legis.senado.gov.br/sdleg-getter/dadosabertos/documento/a6c53b93-7d4b-4c9e-8b7e-b17c448cc040"
        )],
    )
    deliberacao_data: str | None = Field(default=None, description="Data da deliberação.", examples=["2006-12-22"])
    deliberacao_sigla_tipo: str | None = Field(
        default=None, description="Sigla do tipo da deliberação.", examples=["ARQUIVADO_FIM_LEGISLATURA"],
    )
    deliberacao_tipo_deliberacao: str | None = Field(
        default=None,
        description="Tipo da deliberação.",
        examples=["Arquivada ao final da Legislatura (art. 332 do RISF)"],
    )
    deliberacao_id_destino: int | None = Field(default=None, description="Destino depois da deliberação.", examples=[4])
    deliberacao_sigla_destino: str | None = Field(
        default=None, description="Sigla do destino.", examples=["PROMULGACAO"],
    )
    deliberacao_destino: str | None = Field(default=None, description="Destino.", examples=["Ao arquivo"])
    norma_gerada_codigo: int | None = Field(default=None, description="Norma gerada.", examples=[585010])
    norma_gerada_sigla_tipo: str | None = Field(default=None, description="Sigla do tipo da norma.", examples=["LEI-n"])
    norma_gerada_tipo: str | None = Field(default=None, description="Tipo da norma.", examples=["Lei Numerada"])
    norma_gerada_numero: int | None = Field(default=None, description="Número da norma.", examples=[13198])
    norma_gerada_ano_assinatura: str | None = Field(
        default=None, description="Ano de assinatura da norma, como texto.", examples=["2015"],
    )
    norma_gerada_data_assinatura: str | None = Field(
        default=None, description="Assinatura da norma.", examples=["2015-12-02"],
    )
    norma_gerada_data_publicacao: str | None = Field(
        default=None, description="Publicação da norma.", examples=["2015-12-03"],
    )
    norma_gerada_descricao: str | None = Field(
        default=None, description="Norma, por extenso.", examples=["Lei nº 13.198 de 02/12/2015"],
    )
    norma_gerada_observacao: str | None = Field(
        default=None,
        description="Observação sobre a norma (veto, promulgação...).",
        examples=["ORIGEM: MPV 697/2015. AUTOR: PRESIDENTE DA REPÚBLICA"],
    )
    norma_gerada_sigla_veiculo_publicacao: str | None = Field(
        default=None, description="Sigla do veículo de publicação.", examples=["DOU"],
    )
    norma_gerada_veiculo_publicacao: str | None = Field(
        default=None,
        description="Veículo de publicação.",
        examples=["[Diário Oficial da União  de 03/12/2015] (p. 1, col. 1)"],
    )
    data_inicio_calendario: str | None = Field(
        default=None,
        description="Início do calendário de tramitação (medidas provisórias, vetos...).",
        examples=["2020-05-26"],
    )
    sigla_tipo_calendario: str | None = Field(
        default=None, description="Sigla do tipo do calendário.", examples=["TRAMITACAO_MPV"],
    )
    descricao_calendario: str | None = Field(
        default=None, description="Calendário.", examples=["Calendário de tramitação de MPV para MPV 970/2020"],
    )
    fundamento_legal_calendario: str | None = Field(
        default=None, description="Fundamento legal do calendário.", examples=["Res. 1/2002-CN"],
    )
    id_documento_calendario: int | None = Field(
        default=None, description="Documento que fixou o calendário.", examples=[8115175],
    )
    itens_calendario: list[dict[str, Any]] | None = Field(
        default=None,
        description="Etapas do calendário.",
        examples=[[
            {
                "papelItem": "EVENTO_NEGOCIO_OCORRIDO",
                "descricaoItem": "Editada a Medida Provisória",
                "eventoOcorrido": "2020-05-26",
            },
        ]],
    )
    autoria_iniciativa: list[dict[str, Any]] | None = Field(
        default=None,
        description="Autores da iniciativa.",
        examples=[[
            {
                "autor": "Presidência da República",
                "siglaTipo": "PRESIDENTE_REPUBLICA",
                "descricaoTipo": "PRESIDENTE_REPUBLICA",
                "ordem": 1,
                "outrosAutoresNaoInformados": "Não",
                "idEnte": 55126,
                "siglaEnte": "PR",
                "ente": "Presidência da República",
            },
        ]],
    )
    classificacoes: list[dict[str, Any]] | None = Field(
        default=None,
        description="Classificações temáticas.",
        examples=[[
            {
                "codigo": 33805422,
                "descricao": "Processo Penal",
                "descricaoHierarquia": "Jurídico / Processo / Processo Penal",
            },
        ]],
    )
    outros_numeros: list[dict[str, Any]] | None = Field(
        default=None,
        description="Outros números do processo.",
        examples=[[
            {
                "sigla": "MSG",
                "numero": "388",
                "ano": 2015,
                "tramitando": "Não",
                "siglaEnteIdentificador": "PR",
                "enteIdentificador": "Presidência da República",
            },
        ]],
    )
    autuacoes: list[dict[str, Any]] = Field(
        description="Autuações, com as situações e os locais por que o processo passou.",
        examples=[[
            {
                "numero": 1,
                "descricao": "Autuação Principal",
                "idEnteControleAtual": 55312,
                "siglaEnteControleAtual": "SLSF",
                "nomeEnteControleAtual": "Secretaria Legislativa do Senado Federal",
                "situacoes": [
                    {
                        "idTipo": 175,
                        "sigla": "AGDESP",
                        "descricao": "AGUARDANDO DESPACHO",
                        "inicio": "2026-12-16",
                        "colegiado": {
                            "codigo": 1998,
                            "casa": "SF",
                            "sigla": "PLEN",
                            "nome": "Plenário do Senado Federal",
                        },
                        "enteAdministrativo": {
                            "id": 55312,
                            "casa": "SF",
                            "sigla": "SLSF",
                            "nome": "Secretaria Legislativa do Senado Federal",
                        },
                    },
                ],
                "informesLegislativos": [
                    {
                        "id": 2342298,
                        "data": "2026-12-16 19:04:19",
                        "colegiado": {
                            "codigo": 1998,
                            "casa": "SF",
                            "sigla": "PLEN",
                            "nome": "Plenário do Senado Federal",
                        },
                        "enteAdministrativo": {
                            "id": 55312,
                            "casa": "SF",
                            "sigla": "SLSF",
                            "nome": "Secretaria Legislativa do Senado Federal",
                        },
                        "descricao": (
                            "Autuado e encaminhado à publicação o texto da Câmara que alterou o Projeto de Lei nº 203/"
                            "2005"
                        ),
                        "idSituacaoIniciada": 175,
                        "siglaSituacaoIniciada": "AGDESP",
                        "documentosAssociados": [
                            {
                                "id": 10403360,
                                "tipo": "Avulso inicial da matéria",
                                "siglaTipo": "AVULSO_INICIAL",
                                "identificacao": "Avulso inicial da matéria - SF264853152458",
                                "descricao": "-",
                                "data": "2026-12-16T00:00:00",
                                "autoria": "Senado Federal",
                                "url": (
                                    "https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/"
                                    "79ad1dc4-d492-498a-8c97-7cc82c22805c"
                                ),
                            },
                            {
                                "id": 10401335,
                                "tipo": "Emenda",
                                "siglaTipo": "EMENDA",
                                "identificacao": "PL 6357/2026 (Substitutivo-CD)",
                                "descricao": "Dispõe sobre o exercício da profissão de coletor de lixo.",
                                "data": "2026-12-16T13:13:19",
                                "autoria": "Câmara dos Deputados",
                                "url": (
                                    "https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/"
                                    "8efc5067-e307-424d-bf33-84cb6deee135"
                                ),
                            },
                        ],
                    },
                ],
            },
        ]],
    )
    despachos: list[dict[str, Any]] | None = Field(
        default=None,
        description="Despachos.",
        examples=[[
            {
                "id": 7767126,
                "data": "2008-11-06",
                "siglaTipoMotivacao": "NAO_CATEGORIZADO",
                "tipoMotivacao": "Motivação não categorizada",
                "cancelado": "Não",
                "encontroLegislativo": {"colegiado": {}},
                "providencias": [
                    {
                        "id": 7431613,
                        "tipo": "ANALISE",
                        "descricao": "Análise",
                        "ordem": 1,
                        "analiseTempo": "SUCESSIVA",
                        "analiseConteudo": None,
                        "reexame": "Não",
                        "unidadesDestinatarias": [
                            {
                                "ordem": 1,
                                "observacao": "Despacho Inicial",
                                "colegiado": {
                                    "codigo": 32,
                                    "sigla": "CCJ",
                                    "casa": "SF",
                                    "nome": "COMISSÃO CONSTITUIÇÃO E JUSTIÇA",
                                },
                            },
                        ],
                    },
                ],
            },
        ]],
    )
    ordens_do_dia: list[dict[str, Any]] | None = Field(
        default=None,
        description="Sessões em que o processo esteve na ordem do dia.",
        examples=[[
            {
                "codigoSessao": 22310,
                "dataSessao": "2015-11-25T14:00:00",
                "casaSessao": "SF",
                "codigoSessaoLegislativa": 850,
                "siglaTipoSessao": "DOR",
                "numeroSessao": "211 ",
                "tipoApreciacao": "Discussão, em turno único",
                "resultado": "Não houve deliberação.",
            },
        ]],
    )
    deliberacoes_mpv: list[dict[str, Any]] | None = Field(
        default=None,
        description="Deliberações da medida provisória.",
        examples=[[
            {
                "descricaoEvento": "Deliberar MPV na Câmara dos Deputados",
                "dataEvento": "12/12/2024",
                "descricaoResultado": "Aprovada a Medida Provisória",
            },
        ]],
    )
    processos_relacionados: list[dict[str, Any]] | None = Field(
        default=None,
        description="Processos relacionados.",
        examples=[[
            {
                "idOutroProcesso": 8646298,
                "tipoRelacao": "VETO",
                "sigla": "VET",
                "numero": "8",
                "ano": 2024,
                "tramitando": "Não",
                "casaIdentificadora": "CN",
                "siglaEnteIdentificador": "PLEN",
                "enteIdentificador": "Plenário do Congresso Nacional",
            },
        ]],
    )
    apensado_a: list[dict[str, Any]] | None = Field(
        default=None,
        description="Processos a que este foi apensado.",
        examples=[[
            {
                "id": 1354215,
                "identificacao": "PRS 81/1999",
                "tramitando": "Não",
                "tipoApensamento": "Tramitação conjunta",
                "dataApensamento": "2001-11-20",
                "dataDesapensamento": "2003-01-20",
            },
        ]],
    )
    processos_apensados: list[dict[str, Any]] | None = Field(
        default=None,
        description="Processos apensados a este.",
        examples=[[
            {
                "id": 1433218,
                "identificacao": "PEC 17/1999",
                "tramitando": "Não",
                "tipoApensamento": "Tramitação conjunta",
                "dataApensamento": "1999-06-22",
                "dataDesapensamento": "2019-01-07",
            },
        ]],
    )


class OutputSenadoDocumentos(OutputRaiz):
    """Uma linha por documento (``/processo/documento``)."""

    id_processo: int | None = Field(
        default=None, description="Processo pedido em `id_processo`; nulo na busca sem ele.", examples=[8294609],
    )
    id: int = Field(description="Documento.", examples=[9855760])
    identificacao: str | None = Field(
        default=None, description="Identificação do documento.", examples=["Ofício - SF243864240692"],
    )
    sigla_tipo: str = Field(description="Sigla do tipo do documento.", examples=["REQUERIMENTO"])
    descricao_tipo: str = Field(description="Tipo do documento.", examples=["Requerimento"])
    descricao: str | None = Field(default=None, description="Descrição.", examples=["Apoio a emenda parlamentar"])
    data_documento: str | None = Field(default=None, description="Data do documento.", examples=["2024-11-27"])
    data_recebimento: str = Field(description="Recebimento, que o período filtra.", examples=["2024-11-26"])
    autoria: str | None = Field(
        default=None, description="Autoria, resumida.", examples=["Senador Alan Rick (UNIÃO/AC)"],
    )
    autores: list[dict[str, Any]] | None = Field(
        default=None,
        description="Autores.",
        examples=[[
            {
                "autor": "Senado Federal",
                "cargo": None,
                "casaEnte": "SF",
                "codigoParlamentar": None,
                "descricaoTipo": "Senado Federal",
                "idEnte": 1,
                "nomeEnte": "Senado Federal",
                "ordem": 1,
                "outrosAutoresNaoInformados": "Não",
                "partido": None,
                "sexo": None,
                "siglaCargo": None,
                "siglaEnte": "SF",
                "siglaPartido": None,
                "siglaTipo": "SENADO",
                "uf": None,
            },
        ]],
    )
    apresentado_nos_processos: list[dict[str, Any]] | None = Field(
        default=None,
        description="Processos em que o documento foi apresentado.",
        examples=[[{"id": 8655193, "identificacao": "OFS 5/2024", "papelNoProcesso": None, "tramitando": "Não"}]],
    )
    id_ente_recebedor: int | None = Field(default=None, description="Ente que recebeu o documento.", examples=[55296])
    sigla_ente_recebedor: str | None = Field(default=None, description="Sigla do ente recebedor.", examples=["SLCN"])
    nome_ente_recebedor: str | None = Field(
        default=None, description="Ente recebedor.", examples=["Secretaria Legislativa do Congresso Nacional"],
    )
    casa_ente_recebedor: str | None = Field(default=None, description="Casa do ente recebedor.", examples=["SF"])
    casa_recebedora: str | None = Field(default=None, description="Casa recebedora.", examples=["CN"])
    codigo_colegiado_recebedor: int | None = Field(default=None, description="Colegiado recebedor.", examples=[1616])
    sigla_colegiado_recebedor: str | None = Field(
        default=None, description="Sigla do colegiado recebedor.", examples=["CCJ"],
    )
    nome_colegiado_recebedor: str | None = Field(
        default=None, description="Colegiado recebedor.", examples=["Mesa Diretora do Congresso Nacional"],
    )
    url_documento: str = Field(
        description="Documento, em PDF.",
        examples=[(
            "https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/c325ff8f-833d-4eb8-8d32-9ca7a7ed0554"
        )],
    )


class OutputSenadoEmendas(OutputRaiz):
    """Uma linha por emenda (``/processo/emenda``)."""

    id: int = Field(description="Emenda.", examples=[9838040])
    id_processo: int = Field(description="Processo emendado.", examples=[8617321])
    identificacao: str = Field(description="Identificação da emenda.", examples=["EMENDA 4 PLEN - PL 182/2024"])
    numero: str = Field(description="Número da emenda, como texto.", examples=["4"])
    tipo: str = Field(description="Tipo da emenda.", examples=["EMENDA_PARCIAL"])
    turno_apresentacao: str = Field(description="Turno de apresentação.", examples=["NORMAL"])
    data_apresentacao: str = Field(description="Apresentação, que o período filtra.", examples=["2024-11-04"])
    autoria: str = Field(description="Autoria.", examples=["Senador Alan Rick (UNIÃO/AC)"])
    casa: str = Field(description="Casa.", examples=["SF"])
    codigo_colegiado: int = Field(description="Colegiado em que a emenda foi apresentada.", examples=[1998])
    sigla_colegiado: str = Field(description="Sigla do colegiado.", examples=["CCJ"])
    nome_colegiado: str = Field(description="Colegiado.", examples=["Plenário do Senado Federal"])
    id_documento_emenda: int = Field(
        description="Documento da emenda (o `id` de `raspe.senado_documentos()`).", examples=[9838038],
    )
    descricao_documento_emenda: str | None = Field(
        default=None, description="Descrição do documento.", examples=["Emenda  ao PL 182/2024 - Setores Estratégicos"],
    )
    url_documento_emenda: str = Field(
        description="Documento da emenda, em PDF.",
        examples=[(
            "https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/c96657a0-9e1c-4513-aa78-0d254900a395"
        )],
    )
    id_ci_emenda: int = Field(description="Identificador interno da emenda.", examples=[7588221])
    id_ci_emendado: int = Field(description="Identificador interno do texto emendado.", examples=[7558203])
    decisoes: list[dict[str, Any]] | None = Field(
        default=None,
        description="Decisões sobre a emenda.",
        examples=[[
            {
                "casa": "SF",
                "codigoColegiado": 40,
                "data": "2025-10-29",
                "descricaoTipo": "Aprovada",
                "idTipo": 1,
                "nomeColegiado": "Comissão de Assuntos Sociais",
                "siglaColegiado": "CAS",
            },
        ]],
    )
    subemendas: list[dict[str, Any]] | None = Field(
        default=None,
        description="Subemendas.",
        examples=[[
            {
                "autoria": "Comissão de Assuntos Sociais, Senadora Leila Barros (PDT/DF)",
                "casa": "SF",
                "codigoColegiado": 40,
                "dataApresentacao": "2025-10-29",
                "decisoes": [
                    {
                        "casa": "SF",
                        "codigoColegiado": 40,
                        "data": "2025-10-29",
                        "descricaoTipo": "Aprovada",
                        "idTipo": 1,
                        "nomeColegiado": "Comissão de Assuntos Sociais",
                        "siglaColegiado": "CAS",
                    },
                ],
                "descricaoDocumentoEmenda": None,
                "id": 10088672,
                "idCiEmenda": 7633398,
                "idCiEmendado": 7587791,
                "idDocumentoEmenda": 10088507,
                "idProcesso": 8565454,
                "identificacao": "SUBEMENDA 1 / CAS - EMENDA 2 / CDH - PL 4974/2023",
                "nomeColegiado": "Comissão de Assuntos Sociais",
                "numero": "1",
                "siglaColegiado": "CAS",
                "subemendas": None,
                "tipo": "SUBEMENDA",
                "turnoApresentacao": "NORMAL",
                "urlDocumentoEmenda": None,
            },
        ]],
    )


class OutputSenadoRelatorias(OutputRaiz):
    """Uma linha por relatoria (``/processo/relatoria``)."""

    id: int = Field(description="Relatoria.", examples=[9369045])
    id_processo: int = Field(description="Processo relatado.", examples=[8294609])
    codigo_materia: int = Field(
        description="Código da matéria no sistema anterior do Senado (MATE).", examples=[154451],
    )
    identificacao_processo: str = Field(description="Identificação do processo.", examples=["PL 2253/2022"])
    ementa_processo: str = Field(
        description="Ementa do processo.", examples=["Dispõe sobre o regime jurídico aplicável ao Banco Central."],
    )
    autoria_processo: str = Field(description="Autoria do processo.", examples=["Câmara dos Deputados"])
    data_apresentacao_processo: str = Field(description="Apresentação do processo.", examples=["2022-08-04 15:28:28"])
    numero_autuacao: str = Field(description="Número da autuação.", examples=["1"])
    tramitando: str = Field(description="Se o processo ainda tramita (S ou N).", examples=["N"])
    codigo_parlamentar: int = Field(
        description="Senador relator (o `id_senador` das tabelas de senadores).", examples=[5894],
    )
    nome_parlamentar: str = Field(description="Nome parlamentar do relator.", examples=["Flávio Bolsonaro"])
    nome_completo: str = Field(description="Nome civil do relator.", examples=["Flávio Nantes Bolsonaro"])
    forma_tratamento_parlamentar: str = Field(description="Forma de tratamento.", examples=["Senador"])
    sexo_parlamentar: str = Field(description="Sexo do relator.", examples=["M"])
    sigla_partido_parlamentar: str = Field(description="Partido do relator.", examples=["REPUBLICANOS"])
    uf_parlamentar: str | None = Field(default=None, description="UF do relator.", examples=["RJ"])
    email_parlamentar: str | None = Field(
        default=None, description="E-mail do relator.", examples=["sen.flaviobolsonaro@senado.leg.br"],
    )
    url_foto_parlamentar: str | None = Field(
        default=None,
        description="Foto do relator.",
        examples=["http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5894.jpg"],
    )
    url_pagina_parlamentar: str | None = Field(
        default=None,
        description="Página do relator.",
        examples=["http://www25.senado.leg.br/web/senadores/senador/-/perfil/5894"],
    )
    casa_relator: str = Field(description="Casa do relator.", examples=["SF"])
    id_tipo_relator: int = Field(description="Tipo de relator.", examples=[1])
    descricao_tipo_relator: str = Field(
        description="Tipo de relator (Relator, Relator revisor...).", examples=["Relator"],
    )
    data_designacao: str = Field(description="Designação, com a hora.", examples=["2023-05-25 08:47:22"])
    data_destituicao: str | None = Field(
        default=None, description="Fim da relatoria, com a hora; nulo na em curso.", examples=["2024-02-07 11:31:56"],
    )
    descricao_tipo_encerramento: str | None = Field(
        default=None, description="Motivo do fim da relatoria; nulo na em curso.", examples=["Deliberação da matéria"],
    )
    codigo_colegiado: int = Field(description="Colegiado da relatoria.", examples=[2429])
    codigo_tipo_colegiado: int = Field(description="Tipo do colegiado.", examples=[21])
    sigla_colegiado: str = Field(description="Sigla do colegiado.", examples=["CSP"])
    nome_colegiado: str = Field(description="Colegiado.", examples=["Comissão de Segurança Pública"])
    sigla_casa: str = Field(description="Casa do colegiado.", examples=["SF"])
    data_fim_colegiado: str | None = Field(
        default=None, description="Fim do colegiado, se extinto.", examples=["2024-05-23 00:00:00"],
    )


class OutputSenadoPrazos(OutputRaiz):
    """Uma linha por prazo (``/processo/prazo``)."""

    id: int = Field(
        description="Prazo; o que vale para vários processos sai numa linha por processo.", examples=[7967509],
    )
    id_processo: int = Field(description="Processo.", examples=[7765027])
    id_tipo_prazo: int = Field(description="Tipo do prazo.", examples=[41969861])
    tipo_prazo: str = Field(
        description="Tipo do prazo.", examples=["Apresentação de Emendas a projeto terminativo em Comissão"],
    )
    sigla_tipo_fase: str = Field(description="Sigla da fase.", examples=["E"])
    descricao_tipo_fase: str = Field(description="Fase.", examples=["Encerrado"])
    inicio_prazo: str = Field(description="Início, que o período filtra.", examples=["2019-06-21"])
    fim_prazo: str = Field(description="Fim.", examples=["2019-06-27"])
    prorrogado: str = Field(description="Se foi prorrogado (Sim ou Não).", examples=["Não"])
    fundamento_legal: str = Field(description="Fundamento legal.", examples=["Art. 122, II, \"c\", do RISF"])
    casa: str | None = Field(default=None, description="Casa.", examples=["SF"])
    codigo_colegiado: int | None = Field(default=None, description="Colegiado.", examples=[834])
    sigla_colegiado: str | None = Field(default=None, description="Sigla do colegiado.", examples=["CE"])
    nome_colegiado: str | None = Field(
        default=None, description="Colegiado.", examples=["Comissão de Direitos Humanos e Legislação Participativa"],
    )
