"""Schemas das sessões plenárias e das legislaturas na API de Dados Abertos do Senado.

Servem a ``raspe.senado_sessoes()`` (a agenda do plenário), a
``raspe.senado_sessoes_pauta()``, a ``raspe.senado_sessoes_detalhes()``, a
``raspe.senado_sessoes_resumo()``, a ``raspe.senado_sessoes_realizadas()``, a
``raspe.senado_sessoes_resultados()``, a ``raspe.senado_sessoes_congresso()`` (a agenda do
Congresso) e a ``raspe.senado_sessoes_resultados_congresso()``, que cruzam pelo código da sessão:
``codigo_sessao`` nas agendas e nos resultados, ``id_sessao`` (o ``codigo`` do detalhe e do resumo,
o ``codigo_encontro_legislativo`` da pauta e da realizada) nas tabelas por sessão e ``uid`` na
``raspe.senado_sessoes_proximas()``. Também a ``raspe.senado_legislaturas()``.

As agendas, os resultados e a legislatura são XML convertido, e a pauta, o detalhe, o
resumo e a realizada, JSON do sistema do plenário: todas mandam os números como texto
(``"448189"``), e o raspador os converte nas colunas declaradas ``int``. Os demais valores
vêm como a API os escreve, inclusive ``"S"``/``"N"`` e as datas (AAAA-MM-DD na agenda,
AAAA-MM-DD HH:MM:SS no detalhe e na realizada, DD/MM/AAAA HH:MM:SS no resumo e, nos
resultados, AAAA-MM-DD até 2018 e DD/MM/AAAA depois). As próximas sessões vêm de um calendário
iCal, com as datas em AAAAMMDDTHHMMSS.
"""

from typing import Any

from pydantic import Field

from .base import Dia, InputBase, IntervaloDatasMixin, OutputRaiz, campo_de_ids

_SIM_NAO = "S ou N."
_VERDADEIRO_FALSO = "true ou false."
_SESSAO = "Código da sessão, como `codigo_sessao` de `raspe.senado_sessoes()`."

# ---------------------------------------------------------------- entradas


class InputSenadoSessoes(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoSessoes.raspar()``: o período da agenda.

    ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje) e filtra pelo dia da
    sessão. O período sai numa consulta por mês do calendário. A agenda começa em
    dezembro de 2014.
    """


class InputSenadoSessoesResultados(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoSessoesResultados.raspar()``: o período dos resultados.

    ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje) e filtra pelo dia da
    sessão. O período sai numa consulta por mês do calendário. Os resultados começam em
    fevereiro de 2004, mas só trazem a deliberação desde novembro de 2022: até 2018, o
    item vem sem ela, e de abril de 2017 a outubro de 2022 a API não traz nada. A sessão de
    mais de um dia repete os itens em cada dia.
    """


class InputSenadoSessoesCongresso(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoSessoesCongresso.raspar()``: o período da agenda do Congresso.

    ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje) e filtra pelo dia da
    sessão. O período sai numa consulta só. A agenda do Congresso começa em maio de 2012.
    """


class InputSenadoSessoesResultadosCongresso(InputBase):
    """Parâmetros de ``ScraperSenadoSessoesResultadosCongresso.raspar()``: os dias das sessões."""

    data_sessao: Dia | list[Dia] = campo_de_ids(
        "Dia das sessões do Congresso, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD, como `data` de "
        "`raspe.senado_sessoes_congresso()`.",
        "2024-12-19",
        obrigatorio=True,
    )


class InputSenadoLegislaturas(InputBase):
    """Parâmetros de ``ScraperSenadoLegislaturas.raspar()``: os dias cuja legislatura se quer."""

    data: Dia | list[Dia] = campo_de_ids(
        "Dia cuja legislatura se quer, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.", "2024-12-19", obrigatorio=True
    )


class InputSenadoSessoesProximas(InputBase):
    """Parâmetros de ``ScraperSenadoSessoesProximas.raspar()``: nenhum, a API dá os próximos 30 dias."""


class InputSenadoPorSessao(InputBase):
    """Parâmetros das tabelas por sessão (pauta, detalhes, resumo, realizadas): as sessões, por código."""

    id_sessao: int | list[int] = campo_de_ids(_SESSAO, 273718, obrigatorio=True)


# ---------------------------------------------------------------- saídas


class _AgendaPlenario(OutputRaiz):
    """Campos das duas agendas do plenário: a do mês, do Senado e do Congresso, e a do Congresso."""

    dia_util: int | None = Field(default=None, description="Dia do mês da sessão.", examples=[19])
    data: str = Field(description="Dia da sessão (AAAA-MM-DD).", examples=["2024-12-19"])
    dia_semana: str | None = Field(default=None, description="Dia da semana.", examples=["quinta-feira"])
    mes: str | None = Field(default=None, description="Mês, por extenso.", examples=["Dezembro"])
    horario: str | None = Field(default=None, description="Horário, como a agenda o escreve.", examples=["10 horas "])
    hora: str | None = Field(default=None, description="Horário (H:MM).", examples=["10:00"])
    tipo_sessao: str | None = Field(
        default=None,
        description="Tipo da sessão (deliberativa, não deliberativa, especial, solene, conjunta...).",
        examples=["SESSÃO CONJUNTA"],
    )
    codigo_sessao: int = Field(
        description="Código da sessão, o `id_sessao` da pauta e do detalhe; repete na sessão de mais de um dia.",
        examples=[444467],
    )
    casa: str | None = Field(default=None, description="SF (Senado) ou CN (Congresso).", examples=["CN"])
    sessao_legislativa: int | None = Field(
        default=None, description="Sessão legislativa (o ano da legislatura).", examples=[2]
    )
    legislatura: int | None = Field(default=None, description="Número da legislatura.", examples=[57])
    codigo_situacao_sessao: int | None = Field(default=None, description="Código da situação.", examples=[40])
    situacao_sessao: str | None = Field(
        default=None, description="Situação da sessão (Encerrada, Cancelada, Agendada...).", examples=["Encerrada"]
    )
    realizada_status: str | None = Field(default=None, description="Sim ou Não.", examples=["Sim"])
    oradores: list[dict[str, Any]] = Field(
        description="Oradores, por tipo (inscritos, comunicações...), com os de cada tipo em `OradorSessao` "
        "(sempre lista); vazia sem.",
        examples=[
            [
                {
                    "DescricaoTipoOrador": "Oradores Inscritos",
                    "CodigoTipoOrador": "13",
                    "OradorSessao": [
                        {"Ordem": "4", "Parlamentar": "Deputado Lindbergh Farias", "IndicadorCancelado": "N"}
                    ],
                }
            ]
        ],
    )
    materias: list[dict[str, Any]] = Field(
        description="Matérias da pauta; vazia sem.",
        examples=[
            [
                {
                    "CodigoMateria": "165205",
                    "Identificacao": "PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n",
                    "SiglaMateria": "PLN",
                    "NumeroMateria": "00026",
                    "AnoMateria": "2024",
                    "DescricaoIdentificacaoMateria": "PLN 26/2024",
                    "SiglaCasaIniciadora": "CN",
                    "Origem": "nº 982 de 2024, na Casa de origem",
                    "Ementa": "Estima a receita e fixa a despesa da União para o exercício financeiro de 2025.",
                    "Apreciacao": "Discussão, em turno único",
                    "ApreciacaoPapeleta": (
                        "Discussão, em turno único, do Projeto de Lei do Congresso Nacional nº 26, de 2024, do(a) , "
                        "que "
                    ),
                    "EmentaPapeleta": "estima a receita e fixa a despesa da União para o exercício financeiro de 2025.",
                    "Cabecalho": "PLOA 2025",
                    "TipoPauta": "O",
                    "DescricaoTipoPauta": "Pauta",
                    "SequenciaOrdem": "1",
                }
            ]
        ],
    )
    numero_sessao: str | None = Field(
        default=None, description="Número da sessão, por extenso.", examples=["36ª SESSÃO "]
    )
    local_sessao: str | None = Field(
        default=None, description="Local da sessão.", examples=["Plenário do Senado Federal"]
    )
    evento_descricao_tipo_evento: str | None = Field(
        default=None,
        description="Tipo do evento (sessão especial, sessão do Congresso).",
        examples=["Sessão do Congresso Nacional"],
    )
    evento_data: str | None = Field(
        default=None, description="Dia do evento, por extenso.", examples=["19 de dezembro de 2024"]
    )
    evento_dia_semana: str | None = Field(
        default=None, description="Dia da semana do evento.", examples=["quinta-feira"]
    )
    evento_horario: str | None = Field(default=None, description="Horário do evento.", examples=["às 10 horas"])
    evento_tipo_sessao: str | None = Field(
        default=None, description="Tipo de sessão do evento.", examples=["(SESSÃO CONJUNTA ) "]
    )
    evento_descricao_evento: str | None = Field(
        default=None,
        description="Finalidade do evento.",
        examples=["Destinada à deliberação do Projeto de Lei do Congresso Nacional n° 26 de 2024 (PLOA 2025)."],
    )
    evento_origem_autor_requerimento: list[dict[str, Any]] | None = Field(
        default=None,
        description="Requerimentos que pediram a sessão, com o autor; nula sem evento ou sem requerimento.",
        examples=[
            [{"Origem": "REQUERIMENTO nº 566, de 2016", "DataAprovacao": "2016-09-08", "IndicadorTextoNegrito": "0"}]
        ],
    )
    evento_fim_inscricao: str | None = Field(
        default=None, description="Prazo de inscrição dos oradores.", examples=["(Até as 13h50min de 19.12.2024)"]
    )
    evento_indicador_publica_orador: str | None = Field(
        default=None, description="Se a agenda publica os oradores: 0 ou 1.", examples=["0"]
    )


class OutputSenadoSessoes(_AgendaPlenario):
    """Saída de ``ScraperSenadoSessoes.raspar()``: uma sessão por linha, em cada dia em que acontece."""

    comunicado: str | None = Field(
        default=None,
        description="Aviso da agenda sobre a sessão.",
        examples=["TODAS AS DELIBERAÇÕES LEGISLATIVAS ESTÃO SOBRESTADAS"],
    )
    pauta_confirmada: str | None = Field(default=None, description="Sim ou Não.", examples=["Sim"])
    tipo_presenca: str | None = Field(
        default=None, description="P (presencial), R (remota) ou S (semipresencial).", examples=["P"]
    )
    descricao_tipo_presenca: str | None = Field(default=None, description="Tipo de presença.", examples=["Presencial"])


class OutputSenadoSessoesCongresso(_AgendaPlenario):
    """Saída de ``ScraperSenadoSessoesCongresso.raspar()``: uma sessão do Congresso por linha, em cada dia."""

    oradores: list[dict[str, Any]] = Field(
        description="Oradores, por tipo (inscritos, comunicações...), com os de cada tipo em `OradorSessao` "
        "(sempre lista); vazia sem.",
        examples=[[{
            "DescricaoTipoOrador": "Oradores Inscritos",
            "CodigoTipoOrador": "13",
            "OradorSessao": [
                {"Ordem": "1", "Parlamentar": "Senador Telmário Mota"},
                {"Ordem": "2", "Parlamentar": "Deputado Paes Landim"},
                {"Ordem": "3", "Parlamentar": "Deputado Elmano Férrer"},
            ],
        }]],
    )
    materias: list[dict[str, Any]] = Field(
        description="Matérias da pauta, com o número sem zeros à esquerda; vazia sem.",
        examples=[[{
            "CodigoMateria": "165205",
            "Identificacao": "PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n",
            "SiglaMateria": "PLN",
            "NumeroMateria": "26",
            "AnoMateria": "2024",
            "DescricaoIdentificacaoMateria": "PLN 26/2024",
            "SiglaCasaIniciadora": "CN",
            "Origem": "nº 982 de 2024, na Casa de origem",
            "Ementa": "Estima a receita e fixa a despesa da União para o exercício financeiro de 2025.",
            "Apreciacao": "Discussão, em turno único",
            "ApreciacaoPapeleta": (
                "Discussão, em turno único, do Projeto de Lei do Congresso Nacional nº 26, de 2024, do(a) , que "
            ),
            "EmentaPapeleta": "estima a receita e fixa a despesa da União para o exercício financeiro de 2025.",
            "Cabecalho": "PLOA 2025",
            "TipoPauta": "O",
            "DescricaoTipoPauta": "Pauta",
            "SequenciaOrdem": "1",
        }]],
    )
    numero_sessao: str | None = Field(
        default=None, description="Número da sessão no ano, por extenso.", examples=["16ª Sessão"]
    )
    evento_tipo_sessao: str | None = Field(
        default=None, description="Tipo de sessão do evento.", examples=["(SESSÃO CONJUNTA) "]
    )
    evento_origem_autor_requerimento: list[dict[str, Any]] | None = Field(
        default=None,
        description="Requerimentos que pediram a sessão, com o autor; nula sem evento ou sem requerimento.",
        examples=[[{
            "Origem": "Veto nº 51, de 2025", "NomeAutor": "Presidência da República", "DataAprovacao": "2026-05-19",
            "TextoRequerimento": "(dispositivos 4, 5, 23 e 25)", "IndicadorTextoNegrito": "0",
        }]],
    )
    codigo_tipo_sessao: int | None = Field(default=None, description="Código do tipo de sessão.", examples=[45])
    sigla_tipo_sessao: str | None = Field(
        default=None, description="SOL (solene), CNJ (conjunta) ou SDR (deliberativa remota).", examples=["CNJ"]
    )
    feriado: str | None = Field(
        default=None, description="Feriado ou recesso no dia da sessão.", examples=["Recesso Parlamentar"]
    )


class OutputSenadoSessoesPauta(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesPauta.raspar()``: um item da pauta de uma sessão por linha."""

    codigo: int = Field(
        description="Código do item da pauta; negativo em parte das sessões antigas.", examples=[151306]
    )
    codigo_encontro_legislativo: int = Field(description="Sessão do item, o `id_sessao`.", examples=[151303])
    cod_materia: int | None = Field(
        default=None, description="Código da matéria (o legado, de `raspe.senado_processos()`).", examples=[138177]
    )
    codigo_ordia: int | None = Field(default=None, description="Código do item na Ordem do Dia.", examples=[63000])
    id_identificacao: int | None = Field(
        default=None, description="Identificação da matéria no processo.", examples=[7790211]
    )
    sequencial: int | None = Field(default=None, description="Ordem do item na pauta.", examples=[1])
    codigo_tipo_apreciacao: int | None = Field(default=None, description="Código do tipo de apreciação.", examples=[1])
    identificacao: str | None = Field(
        default=None, description="Matéria, por extenso.", examples=["Projeto de Lei de Conversão nº 27, de 2019"]
    )
    cabecalho: str | None = Field(
        default=None,
        description="Nota antes do item (a origem da matéria, o recurso).",
        examples=["(Proveniente da Medida Provisória nº 893, de 2019)"],
    )
    apreciacao: str | None = Field(
        default=None,
        description="O que o plenário aprecia.",
        examples=["Discussão, em turno único, do Projeto de Lei de Conversão nº 27, de 2019, que"],
    )
    ementa: str | None = Field(
        default=None,
        description="Ementa da matéria.",
        examples=["estima a receita e fixa a despesa da União para o exercício financeiro de 2022."],
    )
    rodape: str | None = Field(
        default=None, description="Pareceres e notas do item.", examples=["Pendente de parecer da CCJ."]
    )
    pauta: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    temporario: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    retirado: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    codigo_tipo_item_anterior: int | None = Field(
        default=None, description="Tipo do item antes de mudar de parte da sessão.", examples=[12077]
    )
    adiado: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    tipo_item_pauta_codigo: int | None = Field(default=None, description="Código do tipo de item.", examples=[12077])
    tipo_item_pauta_descricao: str | None = Field(
        default=None, description="Tipo de item (Expediente, Pauta...).", examples=["Retirado de Pauta"]
    )
    tipo_item_pauta_iri: str | None = Field(
        default=None,
        description="IRI do tipo de item.",
        examples=["http://www.senado.leg.br/eplenario#tipo-item_pauta-pauta"],
    )
    tipo_item_pauta_ativo: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    tipo_item_pauta_iri_tipo_parte: str | None = Field(
        default=None,
        description="IRI da parte da sessão.",
        examples=["http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia"],
    )
    tipo_item_pauta_tipo_pauta_ordia: str | None = Field(
        default=None, description="P (pauta) ou O (Ordem do Dia).", examples=["O"]
    )
    tipo_item_pauta_seq_tipo_item_pauta: int | None = Field(
        default=None, description="Ordem do tipo de item.", examples=[2]
    )
    tipo_item_pauta_temporario: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    materia_legislativa_codigo: int | None = Field(
        default=None, description="Código da matéria no processo.", examples=[7790211]
    )
    materia_legislativa_cod_materia: int | None = Field(
        default=None, description="Código legado da matéria.", examples=[138177]
    )
    materia_legislativa_id_documento_manifestacao: int | None = Field(
        default=None, description="Documento da matéria.", examples=[7992902]
    )
    materia_legislativa_id_ci: int | None = Field(default=None, description="Classe da matéria.", examples=[7387984])
    materia_legislativa_id_tipo_ci: int | None = Field(default=None, description="Tipo da classe.", examples=[11])
    materia_legislativa_codigo_natureza: int | None = Field(
        default=None, description="Código da natureza.", examples=[11]
    )
    materia_legislativa_sigla_tipo_ci: str | None = Field(
        default=None, description="Natureza da matéria.", examples=["NORMA_GERAL"]
    )
    materia_legislativa_identificacao: str | None = Field(
        default=None, description="Matéria (sigla número/ano).", examples=["MPV 893/2019"]
    )
    materia_legislativa_sigla_identificacao: str | None = Field(
        default=None, description="Sigla da matéria.", examples=["PL"]
    )
    materia_legislativa_descricao_sigla_identificacao: str | None = Field(
        default=None, description="Sigla, por extenso.", examples=["Medida Provisória"]
    )
    materia_legislativa_numero_identificacao: str | None = Field(
        default=None, description="Número, com zeros à esquerda.", examples=["00893"]
    )
    materia_legislativa_ano_identificacao: int | None = Field(default=None, description="Ano.", examples=[2019])
    materia_legislativa_apelido_documento: str | None = Field(
        default=None,
        description="Apelido do documento.",
        examples=["Transforma o COAF na Unidade de Inteligência Financeira"],
    )
    materia_legislativa_apelido: str | None = Field(
        default=None,
        description="Apelido da matéria.",
        examples=["Transforma o COAF na Unidade de Inteligência Financeira"],
    )
    materia_legislativa_id_tipo_documento_manifestacao: int | None = Field(
        default=None, description="Código do tipo de documento.", examples=[65]
    )
    materia_legislativa_sigla_tipo_documento_manifestacao: str | None = Field(
        default=None, description="Tipo de documento.", examples=["MEDIDA_PROVISORIA"]
    )
    materia_legislativa_descricao_tipo_documento_manifestacao: str | None = Field(
        default=None, description="Tipo de documento, por extenso.", examples=["Medida Provisória"]
    )
    materia_legislativa_descricao_documento_manifestacao: str | None = Field(
        default=None,
        description="Descrição do documento.",
        examples=["Estima a receita e fixa a despesa da União para o exercício financeiro de 2022."],
    )
    materia_legislativa_ementa: str | None = Field(
        default=None,
        description="Ementa.",
        examples=["Estima a receita e fixa a despesa da União para o exercício financeiro de 2022."],
    )
    materia_legislativa_explicacao_ementa: str | None = Field(
        default=None,
        description="Explicação da ementa.",
        examples=["Suspende o recolhimento de tributos pelos empregadores, durante a pandemia de Covid-19."],
    )
    materia_legislativa_qualidade_autografo: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    materia_legislativa_descricao_tipo_papel_processo: str | None = Field(
        default=None,
        description="Papel do documento no processo.",
        examples=["Texto oficial remetido ao Senado Federal"],
    )
    materia_legislativa_identificacao_ente_juridico: int | None = Field(
        default=None, description="Código do órgão onde está a matéria.", examples=[55296]
    )
    materia_legislativa_nome_ente_juridico: str | None = Field(
        default=None,
        description="Órgão onde está a matéria.",
        examples=["Secretaria Legislativa do Congresso Nacional"],
    )
    materia_legislativa_codigo_colegiado: int | None = Field(
        default=None, description="Colegiado, o `codigo` de `raspe.senado_comissoes()`.", examples=[1616]
    )
    materia_legislativa_identificacao_processo: int | None = Field(
        default=None, description="Identificação do processo.", examples=[7790211]
    )
    materia_legislativa_descricao_identificacao_processo: str | None = Field(
        default=None, description="Processo (sigla número/ano).", examples=["MPV 893/2019"]
    )
    materia_legislativa_descricao_objetivo_processo: str | None = Field(
        default=None, description="Papel da Casa (Iniciadora, Revisora).", examples=["Revisora"]
    )
    materia_legislativa_id_processo: int | None = Field(
        default=None, description="Processo, o `id_processo` de `raspe.senado_processos()`.", examples=[7790208]
    )
    materia_legislativa_sigla_identificacao_processo: str | None = Field(
        default=None, description="Sigla do processo.", examples=["PL"]
    )
    materia_legislativa_numero_identificacao_processo: str | None = Field(
        default=None, description="Número do processo, com zeros à esquerda.", examples=["00893"]
    )
    materia_legislativa_ano_identificacao_processo: int | None = Field(
        default=None, description="Ano do processo.", examples=[2019]
    )
    materia_legislativa_sigla_mate_basica: str | None = Field(
        default=None, description="Sigla da matéria básica.", examples=["PL"]
    )
    materia_legislativa_numero_ident_basica: str | None = Field(
        default=None, description="Número da matéria básica.", examples=["00893"]
    )
    materia_legislativa_ano_ident_basica: int | None = Field(
        default=None, description="Ano da matéria básica.", examples=[2019]
    )
    materia_legislativa_codigo_tramitacao: int | None = Field(
        default=None, description="Código da tramitação.", examples=[2504070]
    )
    materia_legislativa_numero_sedol: str | None = Field(
        default=None, description="Número do documento no sistema do Senado.", examples=["SF196176280201"]
    )
    materia_legislativa_tipo_ente_juridico: int | None = Field(
        default=None, description="Tipo do órgão.", examples=[13594]
    )
    materia_legislativa_sigla_casa_leitrura: str | None = Field(
        default=None, description="Casa da leitura (o nome do campo é o da API).", examples=["SF"]
    )
    materia_legislativa_sigla_casa_identificacao: str | None = Field(
        default=None, description="Casa da matéria.", examples=["CN"]
    )
    materia_legislativa_sigl_casa_iniciadora: str | None = Field(
        default=None, description="Casa iniciadora (o nome do campo é o da API).", examples=["CN"]
    )
    materia_legislativa_sigla_casa_ident_basica: str | None = Field(
        default=None, description="Casa da matéria básica.", examples=["CN"]
    )
    materia_legislativa_identificacao_externa: int | None = Field(
        default=None, description="Matéria de origem, na outra Casa ou no Executivo.", examples=[7790212]
    )
    materia_legislativa_descricao_identificacao_externa: str | None = Field(
        default=None, description="Matéria de origem (sigla número/ano).", examples=["MSG 359/2019"]
    )
    materia_legislativa_sigla_identificacao_externa: str | None = Field(
        default=None, description="Sigla da matéria de origem.", examples=["MSG"]
    )
    materia_legislativa_sigla_mate_origem: str | None = Field(
        default=None, description="Repete `materia_legislativa_sigla_identificacao_externa`.", examples=["MSG"]
    )
    materia_legislativa_numero_identificacao_externa: str | None = Field(
        default=None, description="Número da matéria de origem.", examples=["00359"]
    )
    materia_legislativa_numero_origem_externa: str | None = Field(
        default=None, description="Repete `materia_legislativa_numero_identificacao_externa`.", examples=["00359"]
    )
    materia_legislativa_ano_identificacao_externa: int | None = Field(
        default=None, description="Ano da matéria de origem.", examples=[2019]
    )
    materia_legislativa_ano_origem_externa: int | None = Field(
        default=None, description="Repete `materia_legislativa_ano_identificacao_externa`.", examples=[2019]
    )
    materia_legislativa_consolidacao: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    materia_legislativa_eh_codigo: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    materia_legislativa_orcamentaria: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    materia_legislativa_complementar: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    materia_legislativa_codigo_processado: int | None = Field(
        default=None, description="Código de processamento.", examples=[0]
    )
    itens_resultado: list[dict[str, Any]] = Field(
        description="Resultados do item (a votação, o encaminhamento); vazia sem.",
        examples=[
            [
                {
                    "codItemResultado": "162293",
                    "codItemPauta": "162026",
                    "seqItemDeliberado": "2",
                    "txtTituloResultado": "-",
                    "desItemResultado": "Projeto de Decreto Legislativo nº 88, de 2020, da Câmara dos Deputados, que",
                    "indNominal": "S",
                    "qtdSim": "75",
                    "qtdNao": "0",
                    "qtdAbstencao": "0",
                    "qtdQuorum": "75",
                    "txtResultado": None,
                    "txtEncaminhamento": None,
                    "txtDecisao": (
                        "Aprovado. A Presidência assina e promulga e encaminha à publicação. Será feita a comunicação "
                        "à Câmara dos Deputados."
                    ),
                    "txtDestino": None,
                    "indItemPrincipal": "S",
                }
            ]
        ],
    )
    id_sessao: int | None = Field(
        default=None,
        description="Sessão pedida em `id_sessao`, igual a `codigo_encontro_legislativo`.",
        examples=[273718],
    )


class OutputSenadoSessoesDetalhes(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesDetalhes.raspar()``: uma sessão por linha."""

    codigo: int = Field(description="Código da sessão, o `codigo_sessao` da agenda.", examples=[273718])
    data_prevista: str = Field(description="Início previsto (AAAA-MM-DD HH:MM:SS).", examples=["2021-12-20 14:00:00"])
    tipo_publicidade: str | None = Field(default=None, description="P (pública) ou outra.", examples=["P"])
    sessao_legislativa_codigo: int | None = Field(
        default=None, description="Código da sessão legislativa.", examples=[865]
    )
    sessao_legislativa_numeroegislatura: int | None = Field(
        default=None, description="Número da legislatura (o nome do campo é o da API).", examples=[56]
    )
    sessao_legislativa_numero_sessao: int | None = Field(
        default=None, description="Número da sessão legislativa na legislatura.", examples=[3]
    )
    sessao_legislativa_tipo_sessao: str | None = Field(
        default=None, description="O (ordinária) ou E (extraordinária).", examples=["O"]
    )
    sessao_legislativa_descricao: str | None = Field(
        default=None, description="Tipo da sessão legislativa.", examples=["Ordinária"]
    )
    sessao_legislativa_data_inicio: str | None = Field(
        default=None, description="Início da sessão legislativa.", examples=["2021-02-02 00:00:00"]
    )
    sessao_legislativa_data_fim: str | None = Field(
        default=None, description="Fim da sessão legislativa.", examples=["2021-12-22 00:00:00"]
    )
    sessao_legislativa_data_inicio_intervalo: str | None = Field(
        default=None, description="Início do recesso de meio de ano.", examples=["2021-07-20 00:00:00"]
    )
    sessao_legislativa_data_fim_intervalo: str | None = Field(
        default=None, description="Fim do recesso de meio de ano.", examples=["2021-08-01 00:00:00"]
    )
    cod_sessao_ordia: int | None = Field(
        default=None, description="Código da sessão na Ordem do Dia.", examples=[24906]
    )
    tipo_sessao_codigo: int | None = Field(default=None, description="Código do tipo de sessão.", examples=[71])
    tipo_sessao_sigla_casa: str | None = Field(default=None, description="Casa do tipo de sessão.", examples=["CN"])
    tipo_sessao_sigla: str | None = Field(default=None, description="Sigla do tipo de sessão.", examples=["SDR"])
    tipo_sessao_nome: str | None = Field(
        default=None, description="Tipo de sessão.", examples=["Sessão Deliberativa Remota (CN)"]
    )
    tipo_sessao_ativo: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    tipo_sessao_tipo_deliberativa: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    tipo_sessao_iri: str | None = Field(
        default=None,
        description="IRI do tipo de sessão.",
        examples=["http://www.senado.leg.br/eplenario#tipo-sessao-cn-sessao-deliberativa-remota"],
    )
    tipo_sessao_codigo_legis: int | None = Field(
        default=None, description="Código do tipo no sistema legislativo.", examples=[205]
    )
    tipo_sessao_iri_tipo_sessao_geral: str | None = Field(
        default=None,
        description="IRI do tipo geral de sessão.",
        examples=["http://www.senado.leg.br/eplenario#tipo-sessao-sf-sessao-especial"],
    )
    tipo_situacao_codigo: int | None = Field(default=None, description="Código da situação.", examples=[32])
    tipo_situacao_nome: str | None = Field(
        default=None, description="Situação (Encerrada, Cancelada...).", examples=["Cancelada"]
    )
    tipo_situacao_realizada: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    tipo_situacao_ativo: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    tipo_situacao_definitiva: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    tipo_situacao_iri: str | None = Field(
        default=None,
        description="IRI da situação.",
        examples=["http://www.senado.leg.br/eplenario#tipo-situacao-sessao-cancelada"],
    )
    tipo_situacao_codigo_legis: int | None = Field(
        default=None, description="Código da situação no sistema legislativo.", examples=[9]
    )
    horario_determinado: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    finalidade: str | None = Field(
        default=None,
        description="Finalidade da sessão.",
        examples=["Destinada à deliberação do Projeto de Lei do Congresso Nacional nº 19 de 2021 (PLOA)."],
    )
    informacao: str | None = Field(
        default=None,
        description=(
            "Notas da sessão, em geral a finalidade; às vezes o histórico das mudanças de situação, com o "
            "usuário que as fez."
        ),
        examples=["Conselho do Prêmio Trânsito Seguro - Gesto Redobrado para o Futuro."],
    )
    local: str | None = Field(
        default=None, description="Local da sessão.", examples=["Plenário da Câmara dos Deputados"]
    )
    sigla_casa: str | None = Field(default=None, description="SF ou CN.", examples=["CN"])
    deliberativo: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    revisado: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    origem: str | None = Field(default=None, description="Origem do registro.", examples=["O"])
    dth_inclusao: str | None = Field(
        default=None, description="Inclusão do registro.", examples=["2021-12-20 18:29:03"]
    )
    tipo_presenca: str | None = Field(
        default=None, description="P (presencial), R (remota) ou S (semipresencial).", examples=["R"]
    )
    link_remoto: str | None = Field(
        default=None, description="Link da sessão remota.", examples=["https://senado-leg-br.zoom.us/j/97209390699"]
    )
    link_video: str | None = Field(
        default=None, description="Vídeo da sessão.", examples=["https://www.youtube.com/watch?v=2GWL1KWIVWc"]
    )
    info_acesso_remoto: str | None = Field(
        default=None, description="Acesso à sessão remota.", examples=["ID da reunião: 972 0939 0699"]
    )
    publica_link_remoto: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    permite_presenca: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    permite_voto: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    contem_votacao_secreta: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    publica_pauta: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    comunicado: str | None = Field(
        default=None,
        description="Aviso sobre a sessão.",
        examples=["TODAS AS DELIBERAÇÕES LEGISLATIVAS ESTÃO SOBRESTADAS."],
    )
    leituras_materia: list[dict[str, Any]] = Field(
        description="Matérias lidas na sessão; vazia sem.",
        examples=[
            [
                {
                    "codLeituraMateria": "70994",
                    "sglTipoMateria": "RQS",
                    "numMateria": "394",
                    "anoMateria": "2018",
                    "txtAutor": "Senadora Vanessa Grazziotin",
                    "txtEmenta": "Voto de pesar pelo falecimento do Sr. Waldir Pires ",
                    "txtDespacho": "À publicação. Encaminhe-se",
                    "txtObservacao": None,
                    "codProtocolo": "SF189455541639",
                    "indLeitura": "E",
                    "codParteSessao": "70981",
                    "codLeituraLegis": "7751031",
                    "codItemPauta": None,
                    "idProcessoReferencia": None,
                    "txtIdentificacao": None,
                    "codEvento": "70993",
                    "evento": {
                        "codEvento": "70993",
                        "dthEvento": "2018-06-28 11:28:44",
                        "dthRegistro": "2018-06-28 12:52:08",
                        "codOperador": "33352",
                        "indRevisado": None,
                        "indVerificado": None,
                    },
                }
            ]
        ],
    )
    oradores: list[dict[str, Any]] = Field(
        description="Oradores inscritos; vazia sem.",
        examples=[
            [
                {
                    "codigo": "70966",
                    "codigoEncontroLegislativo": "70961",
                    "sequencial": "3",
                    "status": "0",
                    "oradorOrdia": "S",
                    "sequencialInscricao": "3",
                    "codTipoOrador": "13",
                    "codUsoPalavra": None,
                    "dthInclusao": "2019-06-18 10:42:58",
                    "codItemPauta": None,
                    "itemPauta": None,
                    "codParlamentarInscricao": None,
                    "parlamentarInscricao": None,
                    "cancelado": "N",
                    "permuta": None,
                    "txtTokenAutenticacao": None,
                    "agente": {
                        "codigo": "13063",
                        "codigoParlamentar": "558",
                        "parlamentar": None,
                        "codigoConvidado": None,
                        "convidado": None,
                    },
                    "codEvento": None,
                    "evento": None,
                    "codTipoUsoPalavra": "4819",
                    "tipoUsoPalavra": {
                        "codigo": "4819",
                        "ativo": "S",
                        "sequencial": "2",
                        "iri": "http://www.senado.leg.br/eplenario#tipo-uso-palavra-discurso",
                        "codigoEscriba": "2",
                        "descricao": "Discurso",
                        "apreciacao": "N",
                        "mnemonico": "DIS",
                        "palavraAta": "S",
                        "fundamentacao": (
                            "Discurso, como orador inscrito, durante o período do expediente (art. 14, I)\nDiscurso "
                            "como orador inscrito, após Ordem do Dia (art. 14, XI e art. 176)"
                        ),
                        "descricaoTipoUsoPalavra": "Para discursar",
                    },
                }
            ]
        ],
    )
    segmentos: list[dict[str, Any]] = Field(
        description="Partes da sessão de mais de um dia, uma por dia; vazia sem.",
        examples=[
            [
                {
                    "codigo": "102",
                    "codigoEncontroLegislativo": "70643",
                    "dthInicioPrevista": "2018-06-26 11:00:00",
                    "dthTerminoPrevista": "2018-06-26 11:59:59",
                    "indHorarioDeterminado": "S",
                    "txtInformacao": None,
                    "obsHorario": None,
                    "txtLocal": "Plenário da Câmara dos Deputados",
                    "codSessaoOrdia": "70643",
                    "codigoEventoInicio": "70677",
                    "eventoInicio": {
                        "codEvento": "70677",
                        "dthEvento": "2018-06-26 11:52:59",
                        "dthRegistro": "2018-06-26 11:54:20",
                        "codOperador": "16433",
                        "indRevisado": None,
                        "indVerificado": "N",
                    },
                    "codEventoCriacao": "70791",
                    "eventoCriacao": {
                        "codEvento": "70791",
                        "dthEvento": "2018-06-26 15:07:59",
                        "dthRegistro": "2018-06-26 15:28:26",
                        "codOperador": "33352",
                        "indRevisado": None,
                        "indVerificado": "S",
                    },
                    "codigoEventoTermino": "70791",
                    "eventoTermino": {
                        "codEvento": "70791",
                        "dthEvento": "2018-06-26 15:07:59",
                        "dthRegistro": "2018-06-26 15:28:26",
                        "codOperador": "33352",
                        "indRevisado": None,
                        "indVerificado": "S",
                    },
                    "tipoSegmento": {"codigo": "1", "nome": "Primeira Parte"},
                    "motivoTermino": {
                        "codigo": "38",
                        "nome": "Suspensa",
                        "realizada": "S",
                        "ativo": "S",
                        "definitiva": "N",
                        "iri": "http://www.senado.leg.br/eplenario#tipo-situacao-sessao-suspensa",
                        "codigoLegis": "4",
                    },
                }
            ]
        ],
    )
    itens_pauta: list[dict[str, Any]] = Field(
        description="Itens da pauta, os de `raspe.senado_sessoes_pauta()`, com `itensResultado` em lista; vazia sem.",
        examples=[
            [
                {
                    "codigo": "39188",
                    "codigoEncontroLegislativo": "39183",
                    "codMateria": "128877",
                    "codigoOrdia": "56805",
                    "idIdentificacao": "5237763",
                    "sequencial": "2",
                    "codigoTipoApreciacao": "1",
                    "identificacao": "Projeto de Resolução nº 12, de 2017\n\n",
                    "cabecalho": None,
                    "apreciacao": (
                        "Discussão, em turno único, do Projeto de Resolução nº 12, de 2017, da Comissão Diretora, que"
                    ),
                    "ementa": (
                        "consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016."
                    ),
                    "rodape": None,
                    "historico": None,
                    "pauta": "S",
                    "temporario": "N",
                    "retirado": "N",
                    "codigoTipoItemAnterior": None,
                    "adiado": "N",
                    "itensRelacionado": None,
                    "tipoItemPauta": {
                        "codigo": "12077",
                        "descricao": "Pauta",
                        "iri": "http://www.senado.leg.br/eplenario#tipo-item_pauta-pauta",
                        "ativo": "S",
                        "iriTipoParte": "http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia",
                        "tipoPautaOrdia": "O",
                        "seqTipoItemPauta": "2",
                        "temporario": "N",
                    },
                    "materiaLegislativa": {
                        "codigo": "5237763",
                        "codMateria": "128877",
                        "idDocumentoManifestacao": "5237748",
                        "idCI": "5237755",
                        "idTipoCI": "361",
                        "codigoNatureza": "361",
                        "siglaTipoCI": "FUNCIONAMENTO_SF",
                        "identificacao": "PRS 12/2017",
                        "siglaIdentificacao": "PRS",
                        "descricaoSiglaIdentificacao": "Projeto de Resolução do Senado",
                        "numeroIdentificacao": "00012",
                        "anoIdentificacao": "2017",
                        "numRepublicacao": None,
                        "apelidoDocumento": None,
                        "apelido": None,
                        "idTipoDocumentoManifestacao": "78",
                        "siglaTipoDocumentoManifestacao": "PROJETO_RESOLUCAO",
                        "descricaoTipoDocumentoManifestacao": "Projeto de Resolução",
                        "descricaoDocumentoManifestacao": (
                            "Consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016."
                        ),
                        "ementa": (
                            "Consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016."
                        ),
                        "explicacaoEmenta": None,
                        "qualidadeAutografo": "N",
                        "descricaoTipoPapelProcesso": None,
                        "identificacaoEnteJuridico": "13594",
                        "nomeEnteJuridico": "Secretaria de Atas e Diários",
                        "codigoColegiado": "1998",
                        "identificacaoProcesso": "5237763",
                        "descricaoIdentificacaoProcesso": "PRS 12/2017",
                        "descricaoObjetivoProcesso": None,
                        "idProcesso": "5237773",
                        "siglaIdentificacaoProcesso": "PRS",
                        "numeroIdentificacaoProcesso": "00012",
                        "anoIdentificacaoProcesso": "2017",
                        "siglaMateBasica": "PRS",
                        "numeroIdentBasica": "00012",
                        "anoIdentBasica": "2017",
                        "numeroRepublicacaoProcesso": None,
                        "numeroRepublicacaoMPV": None,
                        "codigoTramitacao": None,
                        "numeroSedol": "SF173588147846",
                        "tipoEnteJuridico": "13588",
                        "siglaCasaLeitrura": "SF",
                        "siglaCasaIdentificacao": "SF",
                        "siglCasaIniciadora": "SF",
                        "siglaCasaIdentBasica": "SF",
                        "identificacaoExterna": None,
                        "descricaoIdentificacaoExterna": None,
                        "siglaIdentificacaoExterna": None,
                        "siglaMateOrigem": None,
                        "numeroIdentificacaoExterna": None,
                        "numeroOrigemExterna": None,
                        "anoIdentificacaoExterna": None,
                        "anoOrigemExterna": None,
                        "consolidacao": "N",
                        "ehCodigo": "N",
                        "orcamentaria": "N",
                        "complementar": "N",
                        "codigoProcessado": "0",
                    },
                    "itensResultado": [],
                }
            ]
        ],
    )
    numeracoes_iniciais: list[dict[str, Any]] = Field(
        description="Matérias numeradas na sessão; vazia sem.",
        examples=[
            [
                {
                    "codNumeracao": "70995",
                    "codProtocolo": "SF189455541639",
                    "sglTipoMateria": "RQS",
                    "numMateria": "394",
                    "anoMateria": "2018",
                    "idDoma": "7750987",
                    "txtAutor": "Senadora Vanessa Grazziotin",
                    "idLegis": None,
                    "indNaoUsado": None,
                    "codigoEncontroLegislativo": "70961",
                    "codEvento": "70993",
                    "evento": {
                        "codEvento": "70993",
                        "dthEvento": "2018-06-28 11:28:44",
                        "dthRegistro": "2018-06-28 12:52:08",
                        "codOperador": "33352",
                        "indRevisado": None,
                        "indVerificado": None,
                    },
                }
            ]
        ],
    )
    encontro_realizado_codigo_encontro_legislativo: int | None = Field(
        default=None, description="Sessão realizada, igual a `codigo`; nula na não realizada.", examples=[39183]
    )
    encontro_realizado_num_encontro: int | None = Field(
        default=None, description="Número da sessão realizada.", examples=[52]
    )
    encontro_realizado_dth_termino_prevista: str | None = Field(
        default=None, description="Término previsto.", examples=["2017-04-27 16:11:00"]
    )
    encontro_realizado_codigo_evento_inicio: int | None = Field(
        default=None, description="Evento de abertura.", examples=[39229]
    )
    encontro_realizado_evento_inicio_cod_evento: int | None = Field(
        default=None, description="Evento de abertura.", examples=[39229]
    )
    encontro_realizado_evento_inicio_dth_evento: str | None = Field(
        default=None, description="Abertura da sessão.", examples=["2017-04-27 11:45:00"]
    )
    encontro_realizado_evento_inicio_dth_registro: str | None = Field(
        default=None, description="Registro da abertura.", examples=["2017-04-27 11:45:20"]
    )
    encontro_realizado_evento_inicio_cod_operador: int | None = Field(
        default=None, description="Código interno de quem registrou a abertura.", examples=[33355]
    )
    encontro_realizado_evento_inicio_ind_verificado: str | None = Field(
        default=None, description=_SIM_NAO, examples=["N"]
    )
    encontro_realizado_codigo_evento_termino: int | None = Field(
        default=None, description="Evento de encerramento.", examples=[39266]
    )
    encontro_realizado_evento_termino_cod_evento: int | None = Field(
        default=None, description="Evento de encerramento.", examples=[39266]
    )
    encontro_realizado_evento_termino_dth_evento: str | None = Field(
        default=None, description="Encerramento da sessão.", examples=["2017-04-27 14:38:00"]
    )
    encontro_realizado_evento_termino_dth_registro: str | None = Field(
        default=None, description="Registro do encerramento.", examples=["2017-04-27 14:38:30"]
    )
    encontro_realizado_evento_termino_cod_operador: int | None = Field(
        default=None, description="Código interno de quem registrou o encerramento.", examples=[33354]
    )
    encontro_realizado_evento_termino_ind_verificado: str | None = Field(
        default=None, description=_SIM_NAO, examples=["S"]
    )
    encontro_realizado_usos_palavra: list[dict[str, Any]] | None = Field(
        default=None,
        description="Usos da palavra na sessão; nula na não realizada.",
        examples=[
            [
                {
                    "codigo": "70748",
                    "resumo": None,
                    "idIdentificacao": None,
                    "txtMateria": None,
                    "codMateria": None,
                    "indApareceAta": None,
                    "codAgente": None,
                    "agente": None,
                    "codigoEncontroLegislativo": "70643",
                    "codEvento": "70747",
                    "evento": {
                        "codEvento": "70747",
                        "dthEvento": "2018-06-26 13:16:52",
                        "dthRegistro": "2018-06-26 13:17:01",
                        "codOperador": "26298",
                        "indRevisado": None,
                        "indVerificado": "N",
                    },
                    "codItemPauta": None,
                    "codParteSessao": "70704",
                    "parte": {
                        "codigo": "70704",
                        "codigoEncontroLegislativo": "70643",
                        "codEventoInicio": {
                            "codEvento": "70703",
                            "dthEvento": "2018-06-26 12:22:53",
                            "dthRegistro": "2018-06-26 12:22:56",
                            "codOperador": "16433",
                            "indRevisado": None,
                            "indVerificado": "S",
                        },
                        "codEventoTermino": {
                            "codEvento": "70790",
                            "dthEvento": "2018-06-26 15:07:59",
                            "dthRegistro": "2018-06-26 15:28:26",
                            "codOperador": "33352",
                            "indRevisado": None,
                            "indVerificado": None,
                        },
                        "codTipoParte": "7",
                        "tipoParte": {
                            "codigo": "7",
                            "descricao": "Ordem do Dia",
                            "ativo": "S",
                            "sequencial": "2",
                            "iri": "http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia",
                        },
                    },
                    "codTipoUsoPalavra": "11336",
                    "tipoUsoPalavra": {
                        "codigo": "11336",
                        "ativo": "S",
                        "sequencial": "10",
                        "iri": "http://www.senado.leg.br/eplenario#tipo-uso-palavra-para-discutir",
                        "codigoEscriba": "4",
                        "descricao": "Discussão",
                        "apreciacao": "S",
                        "mnemonico": "PDI",
                        "palavraAta": "S",
                        "fundamentacao": (
                            "Discussão de qualquer proposição (art. 14,III); de proposição em regime de urgência (art. "
                            "14, IV) e de redação final (art. 14,V)"
                        ),
                        "descricaoTipoUsoPalavra": "Para discutir",
                    },
                }
            ]
        ],
    )
    encontro_realizado_itens_pauta: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Itens apreciados na sessão, com `itensResultado`, `usosPalavra` e `itensDiscussao` sempre listas; nula na "
            "não realizada."
        ),
        examples=[
            [
                {
                    "codigo": "39188",
                    "codigoEncontroLegislativo": "39183",
                    "codigoOrdia": "56805",
                    "idIdentificacao": "5237763",
                    "seqOrdem": "2",
                    "codTipoApreciacao": "1",
                    "txtIdentificacao": "Projeto de Resolução nº 12, de 2017\n\n",
                    "txtCabecalho": None,
                    "txtApreciacao": (
                        "Discussão, em turno único, do Projeto de Resolução nº 12, de 2017, da Comissão Diretora, que"
                    ),
                    "txtEmenta": (
                        "consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016."
                    ),
                    "txtRodape": None,
                    "txtHistorico": None,
                    "codMateria": "128877",
                    "indPauta": "S",
                    "indTemporario": "N",
                    "indRetirado": "N",
                    "codTipoItemAnterior": None,
                    "indAdiado": "N",
                    "itensRelacionado": None,
                    "itensDiscussao": [],
                    "tipoItemPauta": {
                        "codigo": "12077",
                        "descricao": "Pauta",
                        "iri": "http://www.senado.leg.br/eplenario#tipo-item_pauta-pauta",
                        "ativo": "S",
                        "iriTipoParte": "http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia",
                        "tipoPautaOrdia": "O",
                        "seqTipoItemPauta": "2",
                        "temporario": "N",
                    },
                    "usosPalavra": [],
                    "itensResultado": [],
                }
            ]
        ],
    )
    sessao_nao_realizada_codigo_encontro_legislativo: int | None = Field(
        default=None, description="Sessão não realizada, igual a `codigo`.", examples=[550528]
    )
    sessao_nao_realizada_ind_termo_reuniao: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    sessao_nao_realizada_cod_responsavel_sgm: int | None = Field(
        default=None, description="Código interno do responsável na Secretaria-Geral da Mesa.", examples=[3519]
    )
    id_sessao: int | None = Field(
        default=None,
        description="Sessão pedida em `id_sessao`, igual a `codigo`.",
        examples=[273718],
    )


class OutputSenadoSessoesResultados(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesResultados.raspar()``: um item apreciado numa sessão por linha."""

    codigo_sessao: int = Field(description=_SESSAO, examples=[2085])
    numero_sessao: int | None = Field(default=None, description="Número da sessão.", examples=[59])
    data_sessao: str = Field(
        description="Dia da sessão: AAAA-MM-DD até 2018, DD/MM/AAAA desde novembro de 2022, como a API o manda.",
        examples=["2011-04-28"],
    )
    hora_sessao: str | None = Field(default=None, description="Hora da sessão (HH:MM).", examples=["14:00"])
    dia_sessao: str | None = Field(default=None, description="Dia da semana.", examples=["quinta-feira"])
    tipo_sessao: str | None = Field(default=None, description="Sigla do tipo de sessão.", examples=["DOR"])
    descricao_tipo_sessao: str | None = Field(
        default=None, description="Tipo de sessão.", examples=["Sessão Deliberativa Ordinária"]
    )
    sigla_casa: str | None = Field(default=None, description="SF (Senado) ou CN (Congresso).", examples=["SF"])
    codigo_item: int = Field(
        description="Código do item, o `codigo` de `raspe.senado_sessoes_pauta()` nas sessões novas.", examples=[38163]
    )
    codigo_materia: int | None = Field(
        default=None, description="Código da matéria (o legado, de `raspe.senado_processos()`).", examples=[84955]
    )
    id_identificacao: int | None = Field(
        default=None, description="Identificação da matéria no processo (nas sessões novas).", examples=[8717820]
    )
    identificacao: str | None = Field(
        default=None, description="Matéria, por extenso.", examples=["PROPOSTA DE EMENDA À CONSTITUIÇÃO Nº 54, DE 2024"]
    )
    parecer: str | None = Field(
        default=None,
        description="Pareceres e notas do item.",
        examples=["Parecer nº 264, de 2024, de Plenário, Relator: Senador Eduardo Braga, favorável ao projeto."],
    )
    cabecalho: str | None = Field(
        default=None,
        description="Nota antes do item (a origem da matéria, o sobrestamento da pauta).",
        examples=["(Adiada para esta data em virtude da aprovação do RQS nº 236, de 2011)"],
    )
    apreciacao_papeleta: str | None = Field(
        default=None,
        description="O que o plenário aprecia.",
        examples=["Projeto de Lei nº 4.614, de 2024, do Deputado José Guimarães, que"],
    )
    ementa_papeleta: str | None = Field(
        default=None,
        description="Ementa da matéria.",
        examples=["estima a receita e fixa a despesa da União para o exercício financeiro de 2025."],
    )
    sigla_casa_materia: str | None = Field(default=None, description="Casa da matéria.", examples=["CD"])
    sigla_materia: str | None = Field(default=None, description="Sigla da matéria.", examples=["PL"])
    numero_materia: str | None = Field(
        default=None, description="Número da matéria, com zeros à esquerda.", examples=["00052"]
    )
    ano_materia: int | None = Field(default=None, description="Ano da matéria.", examples=[2008])
    descricao_objetivo_processo: str | None = Field(
        default=None, description="Papel da Casa (Iniciadora, Revisora).", examples=["Revisora"]
    )
    descricao_identificacao_materia: str | None = Field(
        default=None, description="Matéria (sigla número/ano).", examples=["PLC 52/2008"]
    )
    origem_materia: str | None = Field(
        default=None,
        description="Número da matéria na Casa de origem.",
        examples=["nº 2374 de 2003, na Casa de origem"],
    )
    texto_resultado: str | None = Field(
        default=None,
        description=(
            "Resultado, com o placar da votação nominal; nulo até março de 2017 e na única sessão de 2018. De abril de "
            "2017 a outubro de 2022 a API não traz resultados (use `itens_resultado` de "
            "`raspe.senado_sessoes_pauta()`)."
        ),
        examples=["Resultado da matéria: Aprovado o Projeto. \nA matéria vai à promulgação. \n\n"],
    )
    indicador_deliberacao: str | None = Field(
        default=None,
        description=(
            "Código da deliberação: S (apreciado), N (não apreciado), R (retirado), A (adiado), C (apreciação não "
            "concluída) ou P (prejudicado); sempre 0 até março de 2017 e na única sessão de 2018, sem o resultado."
        ),
        examples=["0"],
    )
    descricao_deliberacao: str | None = Field(
        default=None,
        description="Deliberação, por extenso; sempre \"Não\" até março de 2017 e na única sessão de 2018.",
        examples=["Não apreciado"],
    )
    sequencial_item: int | None = Field(default=None, description="Ordem do item na pauta.", examples=[2])
    tipo_pauta: str | None = Field(default=None, description="O (Ordem do Dia) ou outra parte.", examples=["O"])
    descricao_tipo_pauta: str | None = Field(default=None, description="Parte da sessão.", examples=["ORDEM DO DIA"])
    codigo_tipo_apreciacao: int | None = Field(default=None, description="Código do tipo de apreciação.", examples=[1])
    descricao_tipo_apreciacao: str | None = Field(
        default=None,
        description="Tipo de apreciação (discussão em turno único...).",
        examples=["Discussão, em turno único"],
    )
    autor_materia: str | None = Field(default=None, description="Autor da matéria.", examples=["Deputado Sandro Mabel"])
    indicador_revisado: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])


class OutputSenadoSessoesResultadosCongresso(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesResultadosCongresso.raspar()``: uma sessão do Congresso por linha.

    Os itens vêm em ``itens`` em 2014 e desde 2020, e em 2015 e 2016, por parte da sessão
    (``pautas``).
    """

    codigo_sessao: int | None = Field(
        default=None,
        description="Código da sessão: desde 15/08/2024, o `codigo_sessao` de `raspe.senado_sessoes_congresso()`; "
        "antes, o do sistema do Congresso, que não cruza com a agenda; nulo até 2017, salvo em duas sessões.",
        examples=[25283],
    )
    num_sessao: str | None = Field(
        default=None, description="Número da sessão no ano, como o texto o escreve.", examples=["28ª"]
    )
    numero_sessao: int | None = Field(default=None, description="Número da sessão no ano.", examples=[28])
    tipo_sessao: str | None = Field(default=None, description="Tipo da sessão.", examples=["Sessão Solene"])
    sigla_tipo_sessao: str | None = Field(
        default=None,
        description="SOL (solene), CNJ (conjunta), SDR (deliberativa remota) ou EIS (evento independente de sessão).",
        examples=["SOL"],
    )
    casa: str | None = Field(default=None, description="Sempre CN (Congresso).", examples=["CN"])
    dia_semana: str | None = Field(default=None, description="Dia da semana.", examples=["segunda-feira"])
    data: str | None = Field(
        default=None, description="Dia da sessão, por extenso.", examples=["28 de novembro  de 2022"]
    )
    horario: str | None = Field(default=None, description="Horário marcado.", examples=["às 09:00 horas"])
    duracao: str | None = Field(
        default=None, description="Horário ou duração da sessão.", examples=["das 09:00 às 09:12 horas"]
    )
    ordem_do_dia: str | None = Field(default=None, description="Número da sessão na Ordem do Dia.", examples=["28ª"])
    legislatura_codigo: int | None = Field(default=None, description="Código da sessão legislativa.", examples=[866])
    legislatura_numero_legislatura: int | None = Field(
        default=None, description="Número da legislatura.", examples=[56]
    )
    legislatura_numero_sessao: int | None = Field(
        default=None, description="Sessão legislativa (o ano da legislatura).", examples=[4]
    )
    legislatura_tipo_sessao: str | None = Field(
        default=None, description="Tipo da sessão legislativa: O (ordinária) ou outro.", examples=["O"]
    )
    legislatura_descricao: str | None = Field(
        default=None, description="Tipo da sessão legislativa, por extenso.", examples=["Ordinária"]
    )
    legislatura_data_inicio: str | None = Field(
        default=None, description="Início da sessão legislativa (DD/MM/AAAA).", examples=["02/02/2022"]
    )
    legislatura_data_fim: str | None = Field(
        default=None, description="Fim da sessão legislativa (DD/MM/AAAA).", examples=["22/12/2022"]
    )
    legislatura_data_inicio_intervalo: str | None = Field(
        default=None, description="Início do recesso do meio do ano (DD/MM/AAAA).", examples=["19/07/2022"]
    )
    legislatura_data_fim_intervalo: str | None = Field(
        default=None, description="Fim do recesso do meio do ano (DD/MM/AAAA).", examples=["31/07/2022"]
    )
    itens: list[dict[str, Any]] = Field(
        description="Itens da sessão, com a matéria, a apreciação e o resultado, os avulsos (`Avulsos`), o veto "
        "(`DetalheVeto`, com os dispositivos em `Dispositivos`) e as votações (`ItensResultado`), estes sempre "
        "listas; vazia sem.",
        examples=[[{
            "num": "1", "Codigo": "8717820", "CodigoItem": "8717820", "idProcesso": "8717815", "CodMateria": "165205",
            "CodigoMateria": "165205", "Identificacao": "PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n",
            "TextoIdentificacao": "PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n",
            "IdentificacaoMateria": "CN PLN 26/2024", "SiglaMateria": "PLN", "Cabecalho": "PLOA 2025",
            "Origem": ["nº 982 de 2024, na Casa de origem", "MSG 00982/2024"],
            "Apreciacao": (
                "Discussão, em turno único, do Projeto de Lei do Congresso Nacional nº 26, de 2024, do(a) , que "
            ),
            "Ementa": "estima a receita e fixa a despesa da União para o exercício financeiro de 2025.",
            "TipPauta": "Pauta", "TipoPauta": "O", "DescricaoTipoPauta": "Pauta", "OrdemTipoPauta": "2",
            "IndApreciado": "0", "Apreciado": "Não", "IndRevisado": "S", "Revisado": "Revisado",
            "StatusApreciacao": "N", "ResultadoApreciacao": "Não apreciado", "TextoResultado": None,
            "OrdemSequencia": "1", "NaOrigem": "MSG 00982/2024", "Avulsos": [], "DetalheVeto": [],
            "ItensResultado": [],
        }]],
    )
    pautas: list[dict[str, Any]] = Field(
        description="Partes da sessão (2015 e 2016), cada uma com os itens em `Itens` (sempre lista) e os avulsos "
        "de cada item em `Avulsos` (sempre lista); vazia sem.",
        examples=[[{
            "num": "1",
            "TipoPauta": "ORDEM_DIA",
            "Itens": [{
                "num": "1", "CodMateria": "120101", "Identificacao": "VETO PARCIAL Nº 5, DE 2015\n\n",
                "SiglaMateria": "VET", "Apreciacao": "Discussão, em turno único, do",
                "Ementa": (
                    "Veto parcial aposto ao Projeto de Lei do Senado nº 166, de 2010 (nº 8.046/2010, na Câmara dos "
                    "Deputados), que institui o \"Código de Processo Civil\"."
                ),
                "TipoRelator": " ", "Autor": "Presidente da República", "Processado": "SCD 00166, de 2010-SF",
                "TipPauta": "O", "Apreciado": "0", "Resultado": None, "SeqOrdem": "1",
                "Avulsos": [{
                    "num": "1",
                    "CaminhoTexto": (
                        "https://legis.senado.leg.br/sdleg-getter/documento?mime=application/pdf&disposition=inline"
                        "&dm=3706095"
                    ),
                    "DesSubtipoTexto": "Avulso inicial da matéria", "SglParecer": "VET", "NumParecer": "5",
                    "AnoParecer": "2015", "CodTextoIntegral": "162201", "CodMateria": "120101",
                    "TipTexto": "Avulso inicial da matéria", "DataTexto": "20/03/2015",
                    "IdentificacaoMateria": "VET nº 5/2015", "IdentificacaoDocumento": "3706095",
                    "IdentificacaoProcesso": "3350124",
                }],
                "URLRelatorioVeto": "https://legis.senado.gov.br/siscon/api/portalcn/pdfResultadoNominal",
                "RelatorioVeto": "/291/8860",
            }],
        }]],
    )
    cedulas: list[dict[str, Any]] = Field(
        description="Cédulas de votação da sessão; vazia sem.",
        examples=[[{"Codigo": "446", "CodigoSessao": "25465", "Titulo": "Sessão 26-04-2023"}]],
    )
    lista_presenca: list[dict[str, Any]] = Field(
        description="Endereço da lista de presença no sistema do Congresso; vazia sem.",
        examples=[[{
            "CodigoSessao": "25465", "urlServico": "http://legis.senado.leg.br/siscon/api/portalcn/listaPresenca/25465"
        }]],
    )
    continuacao_datas: list[dict[str, Any]] | None = Field(
        default=None,
        description="Dias da sessão em mais de uma parte; nula na sessão de uma parte.",
        examples=[[{"Data": "Realizada em 28 de maio de 2024 - 6ª Sessão Conjunta (Primeira parte)"}]],
    )
    data_sessao: str | None = Field(
        default=None, description="Dia pedido em `data_sessao` (AAAA-MM-DD).", examples=["2022-11-28"]
    )


class OutputSenadoLegislaturas(OutputRaiz):
    """Saída de ``ScraperSenadoLegislaturas.raspar()``: a legislatura de cada dia pedido."""

    numero_legislatura: int = Field(description="Número da legislatura.", examples=[57])
    data_inicio: str | None = Field(default=None, description="Início da legislatura (AAAA-MM-DD).",
                                    examples=["2023-02-01"])
    data_fim: str | None = Field(default=None, description="Fim da legislatura (AAAA-MM-DD).", examples=["2027-01-31"])
    data_eleicao: str | None = Field(default=None, description="Dia da eleição (AAAA-MM-DD).", examples=["2022-10-02"])
    sessoes_legislativas: list[dict[str, Any]] = Field(
        description="Sessões legislativas (preparatórias, ordinárias, extraordinárias), com o início e o fim.",
        examples=[[{
            "NumeroSessaoLegislativa": "1", "TipoSessaoLegislativa": "Ordinária", "DataInicio": "2023-02-02",
            "DataFim": "2023-12-22",
        }]],
    )
    data: str | None = Field(default=None, description="Dia pedido em `data` (AAAA-MM-DD).", examples=["2024-12-19"])


class OutputSenadoSessoesProximas(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesProximas.raspar()``: uma sessão (evento do iCal) por linha.

    As colunas são as propriedades do evento, em minúsculas, com os valores como o calendário os escreve.
    """

    dtstamp: str | None = Field(
        default=None,
        description="Hora em que a API gerou o calendário (AAAAMMDDTHHMMSSZ, em UTC): a da consulta, não a da sessão.",
        examples=["20261225T223440Z"],
    )
    dtstart: str = Field(
        description="Início previsto (AAAAMMDDTHHMMSS, sem fuso, na hora de Brasília).", examples=["20270105T093000"]
    )
    dtend: str | None = Field(
        default=None, description="Fim previsto (AAAAMMDDTHHMMSS, sem fuso).", examples=["20270105T133000"]
    )
    summary: str | None = Field(
        default=None, description="Título: o tipo da sessão e a hora.", examples=["Sessão solene  às 9:30h."]
    )
    location: str | None = Field(default=None, description="Local.", examples=["Plenário da Câmara dos Deputados"])
    uid: int = Field(
        description="Código da sessão, como `codigo_sessao` de `raspe.senado_sessoes()` e `id_sessao` das tabelas "
        "por sessão.",
        examples=[607290],
    )
    organizer: str | None = Field(default=None, description="Casa: SF (Senado) ou CN (Congresso).", examples=["CN"])
    description: str | None = Field(
        default=None,
        description="Dia, horário, local, tipo de presença, situação e finalidade, em linhas.",
        examples=["Tipo de presença: Presencial\n\nSituação: Convocada"],
    )


class OutputSenadoSessoesResumo(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesResumo.raspar()``: uma sessão por linha."""

    codigo: int = Field(description="Código da sessão, o `id_sessao` pedido.", examples=[449578])
    data_prevista: str = Field(description="Início previsto (DD/MM/AAAA HH:MM:SS).", examples=["20/12/2024 12:00:00"])
    local: str | None = Field(default=None, description="Local da sessão.", examples=["Plenário do Senado Federal"])
    sessao_legislativa_codigo: int | None = Field(
        default=None, description="Código da sessão legislativa.", examples=[871]
    )
    sessao_legislativa_numero_legislatura: int | None = Field(
        default=None, description="Número da legislatura.", examples=[57]
    )
    sessao_legislativa_numero_sessao: int | None = Field(
        default=None, description="Sessão legislativa (o ano da legislatura).", examples=[2]
    )
    sessao_legislativa_tipo_sessao: str | None = Field(
        default=None, description="Tipo da sessão legislativa: O (ordinária) ou outro.", examples=["O"]
    )
    sessao_legislativa_descricao: str | None = Field(
        default=None, description="Tipo da sessão legislativa, por extenso.", examples=["Ordinária"]
    )
    sessao_legislativa_data_inicio: str | None = Field(
        default=None,
        description="Início da sessão legislativa (DD/MM/AAAA HH:MM:SS).",
        examples=["02/02/2024 00:00:00"],
    )
    sessao_legislativa_data_fim: str | None = Field(
        default=None, description="Fim da sessão legislativa (DD/MM/AAAA HH:MM:SS).", examples=["23/12/2024 00:00:00"]
    )
    sessao_legislativa_data_inicio_intervalo: str | None = Field(
        default=None, description="Início do recesso do meio do ano; nulo sem.", examples=["18/07/2018 00:00:00"]
    )
    sessao_legislativa_data_fim_intervalo: str | None = Field(
        default=None, description="Fim do recesso do meio do ano; nulo sem.", examples=["31/07/2018 00:00:00"]
    )
    tipo_sessao_codigo: int | None = Field(default=None, description="Código do tipo de sessão.", examples=[44])
    tipo_sessao_descricao: str | None = Field(default=None, description="Tipo de sessão.", examples=["Sessão Solene"])
    tipo_sessao_ativo: str | None = Field(default=None, description=_VERDADEIRO_FALSO, examples=["true"])
    tipo_sessao_iri: str | None = Field(
        default=None,
        description="Identificador do tipo de sessão na ontologia do plenário.",
        examples=["http://www.senado.leg.br/eplenario#tipo-sessao-cn-sessao-solene"],
    )
    tipo_sessao_tipo_deliberativa: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    tipo_sessao_sigla: str | None = Field(default=None, description="Sigla do tipo de sessão.", examples=["SOL"])
    tipo_sessao_casa_legislativa_sigla: str | None = Field(
        default=None, description="Casa do tipo de sessão.", examples=["CN"]
    )
    tipo_sessao_casa_legislativa_nome: str | None = Field(
        default=None, description="Casa do tipo de sessão, por extenso.", examples=["Congresso Nacional"]
    )
    tipo_sessao_nome: str | None = Field(
        default=None, description="Nome do tipo de sessão.", examples=["Sessão Solene"]
    )
    tipo_situacao_codigo: int | None = Field(default=None, description="Código da situação.", examples=[40])
    tipo_situacao_descricao: str | None = Field(default=None, description="Situação da sessão.", examples=["Encerrada"])
    tipo_situacao_ativo: str | None = Field(default=None, description=_VERDADEIRO_FALSO, examples=["true"])
    tipo_situacao_realizada: str | None = Field(
        default=None, description="Se a situação é de sessão realizada: true ou false.", examples=["true"]
    )
    tipo_situacao_definitiva: str | None = Field(
        default=None, description="Se a situação é definitiva: true ou false.", examples=["true"]
    )
    tipo_situacao_iri: str | None = Field(
        default=None,
        description="Identificador da situação na ontologia do plenário.",
        examples=["http://www.senado.leg.br/eplenario#tipo-situacao-sessao-encerrada"],
    )
    casa_legislativa_sigla: str | None = Field(
        default=None, description="SF (Senado) ou CN (Congresso).", examples=["CN"]
    )
    casa_legislativa_nome: str | None = Field(
        default=None, description="Casa, por extenso.", examples=["Congresso Nacional"]
    )
    encontro_realizado_codigo: int | None = Field(
        default=None, description="Sessão realizada, igual a `codigo`; nula na não realizada.", examples=[449578]
    )
    encontro_realizado_numero_encontro: int | None = Field(
        default=None, description="Número da sessão realizada.", examples=[17]
    )
    encontro_realizado_evento_inicio_codigo: int | None = Field(
        default=None, description="Evento de abertura.", examples=[449902]
    )
    encontro_realizado_evento_inicio_codigo_operador: int | None = Field(
        default=None, description="Código interno de quem registrou a abertura.", examples=[22482]
    )
    encontro_realizado_evento_inicio_data_evento: str | None = Field(
        default=None, description="Hora da abertura (DD/MM/AAAA HH:MM:SS).", examples=["20/12/2024 13:43:42"]
    )
    encontro_realizado_evento_inicio_data_registro: str | None = Field(
        default=None, description="Hora em que a abertura foi registrada.", examples=["20/12/2024 13:58:17"]
    )
    encontro_realizado_evento_inicio_tipo_evento_codigo: int | None = Field(
        default=None, description="Código do tipo de evento.", examples=[23]
    )
    encontro_realizado_evento_inicio_tipo_evento_ativo: str | None = Field(
        default=None, description=_VERDADEIRO_FALSO, examples=["true"]
    )
    encontro_realizado_evento_inicio_tipo_evento_nome: str | None = Field(
        default=None, description="Tipo de evento.", examples=["Início da Sessão"]
    )
    encontro_realizado_evento_inicio_tipo_evento_iri: str | None = Field(
        default=None,
        description="Identificador do tipo de evento na ontologia do plenário.",
        examples=["http://www.senado.leg.br/eplenario#tipo-evento-inicio-da-sessao"],
    )
    encontro_realizado_evento_inicio_login_operador: str | None = Field(
        default=None,
        description="Login de quem registrou a abertura no painel, como a API o manda (em parte, o CPF).",
        examples=["claracva"],
    )
    encontro_realizado_evento_inicio_nome_operador: str | None = Field(
        default=None, description="Nome de quem registrou a abertura.", examples=["Clara Caroline Vieira de Araújo"]
    )
    encontro_realizado_evento_termino_codigo: int | None = Field(
        default=None, description="Evento de encerramento.", examples=[449936]
    )
    encontro_realizado_evento_termino_codigo_operador: int | None = Field(
        default=None, description="Código interno de quem registrou o encerramento.", examples=[22482]
    )
    encontro_realizado_evento_termino_data_evento: str | None = Field(
        default=None, description="Hora do encerramento (DD/MM/AAAA HH:MM:SS).", examples=["20/12/2024 13:54:01"]
    )
    encontro_realizado_evento_termino_data_registro: str | None = Field(
        default=None, description="Hora em que o encerramento foi registrado.", examples=["20/12/2024 14:04:09"]
    )
    encontro_realizado_evento_termino_tipo_evento_codigo: int | None = Field(
        default=None, description="Código do tipo de evento.", examples=[3199]
    )
    encontro_realizado_evento_termino_tipo_evento_ativo: str | None = Field(
        default=None, description=_VERDADEIRO_FALSO, examples=["true"]
    )
    encontro_realizado_evento_termino_tipo_evento_nome: str | None = Field(
        default=None, description="Tipo de evento.", examples=["Término da Sessão"]
    )
    encontro_realizado_evento_termino_tipo_evento_iri: str | None = Field(
        default=None,
        description="Identificador do tipo de evento na ontologia do plenário.",
        examples=["http://www.senado.leg.br/eplenario#tipo-evento-termino-da-sessao"],
    )
    encontro_realizado_evento_termino_login_operador: str | None = Field(
        default=None,
        description="Login de quem registrou o encerramento no painel, como a API o manda (em parte, o CPF).",
        examples=["claracva"],
    )
    encontro_realizado_evento_termino_nome_operador: str | None = Field(
        default=None, description="Nome de quem registrou o encerramento.", examples=["Clara Caroline Vieira de Araújo"]
    )
    encontro_realizado_partes: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Partes da sessão realizada (expediente, ordem do dia...), com a abertura e o encerramento de cada uma "
            "e quem os registrou; nula na não realizada, vazia sem."
        ),
        examples=[[
            {
                "codigo": "562807",
                "tipoParte": {
                    "codigo": "6",
                    "descricao": "Período do Expediente",
                    "ativo": "true",
                    "sequencial": "1",
                    "iri": "http://www.senado.leg.br/eplenario#tipo-parte-periodo-do-expediente",
                    "nome": "Período do Expediente",
                },
                "eventoInicio": {
                    "codigo": "562806",
                    "codigoOperador": "53669",
                    "dataEvento": "17/04/2026 10:11:28",
                    "dataRegistro": "17/04/2026 10:11:34",
                    "tipoEvento": {
                        "codigo": "24",
                        "ativo": "true",
                        "nome": "Início do Período do Expediente",
                        "iri": (
                            "http://www.senado.leg.br/eplenario#tipo-evento-inicio-do-periodo-do-expediente"
                        ),
                    },
                    "loginOperador": "00000000000",
                    "nomeOperador": "Luana Santos de Oliveira",
                    "instancias": None,
                },
                "eventoTermino": {
                    "codigo": "562823",
                    "codigoOperador": "53669",
                    "dataEvento": "17/04/2026 11:49:40",
                    "dataRegistro": "17/04/2026 11:49:41",
                    "tipoEvento": {
                        "codigo": "3199",
                        "ativo": "true",
                        "nome": "Término da Sessão",
                        "iri": "http://www.senado.leg.br/eplenario#tipo-evento-termino-da-sessao",
                    },
                    "loginOperador": "00000000000",
                    "nomeOperador": "Luana Santos de Oliveira",
                    "instancias": None,
                },
            },
        ]],
    )
    encontro_realizado_membros_mesa: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Membros da Mesa na sessão realizada, com o cargo e o evento que os registrou; nula na não realizada, "
            "vazia sem."
        ),
        examples=[[
            {
                "codigo": "449905",
                "encontroRealizado": None,
                "agente": {
                    "codigo": "75612",
                    "parlamentar": {
                        "codigo": "5732",
                        "nome": "Rodrigo Pacheco",
                        "siglaCasa": None,
                        "siglaUf": None,
                        "siglaPartido": None,
                        "sexo": "M",
                        "ramal": None,
                        "mnemonico": "RPA",
                        "urlFoto": None,
                        "nomeCompleto": "Senador Rodrigo Pacheco",
                    },
                },
                "tipoCargo": {
                    "codigo": "1",
                    "descricao": "PRESIDENTE",
                    "ativo": "true",
                },
                "evento": {
                    "codigo": "449904",
                    "codigoOperador": "22482",
                    "dataEvento": "20/12/2024 13:43:42",
                    "dataRegistro": "20/12/2024 13:58:18",
                    "tipoEvento": {
                        "codigo": "4114",
                        "ativo": "true",
                        "nome": "Composição inicial da Mesa",
                        "iri": (
                            "http://www.senado.leg.br/eplenario#tipo-evento-composicao-inicial-da-mesa"
                        ),
                    },
                    "loginOperador": "claracva",
                    "nomeOperador": "Clara Caroline Vieira de Araújo",
                    "instancias": None,
                },
                "sequencial": "1",
                "descricaoAgente": "Senador Rodrigo Pacheco",
            },
        ]],
    )
    numero_encontro: int | None = Field(
        default=None, description="Número da sessão; nulo na não realizada.", examples=[17]
    )
    realizado: str | None = Field(
        default=None, description="Se a sessão foi realizada: true ou false.", examples=["true"]
    )
    codigo_sessao_ordia: int | None = Field(
        default=None, description="Código da sessão na Ordem do Dia.", examples=[449578]
    )
    finalidade: str | None = Field(
        default=None,
        description="Finalidade da sessão; nula na maioria das deliberativas.",
        examples=[(
            "Sessão Solene destinada a promulgação da Emenda Constitucional nº 135, de 2024, referente à Proposta "
            "de Emenda à Constituição nº 54, de 2024."
        )],
    )
    tipo_presenca: str | None = Field(
        default=None, description="P (presencial), R (remota) ou S (semipresencial).", examples=["S"]
    )
    descricao_tipo_presenca: str | None = Field(
        default=None, description="Tipo de presença.", examples=["Semipresencial"]
    )
    permite_presenca: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    permite_voto: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    contem_votacao_secreta: str | None = Field(default=None, description=_SIM_NAO, examples=["N"])
    numero_encontro_reuniao: int | None = Field(
        default=None,
        description="Número da sessão (o mesmo de `numero_encontro` nas vistas); nulo na não realizada.",
        examples=[17],
    )
    id_sessao: int | None = Field(
        default=None, description="Sessão pedida em `id_sessao`, igual a `codigo`.", examples=[449578]
    )


class OutputSenadoSessoesRealizadas(OutputRaiz):
    """Saída de ``ScraperSenadoSessoesRealizadas.raspar()``: uma sessão realizada por linha."""

    codigo_encontro_legislativo: int = Field(description="Sessão realizada, o `id_sessao` pedido.", examples=[449578])
    num_encontro: int | None = Field(default=None, description="Número da sessão realizada.", examples=[17])
    dth_termino_prevista: str | None = Field(
        default=None, description="Término previsto (AAAA-MM-DD HH:MM:SS).", examples=["2024-12-20 13:57:42"]
    )
    codigo_evento_inicio: int | None = Field(default=None, description="Evento de abertura.", examples=[449902])
    evento_inicio_cod_evento: int | None = Field(default=None, description="Evento de abertura.", examples=[449902])
    evento_inicio_dth_evento: str | None = Field(
        default=None, description="Abertura da sessão (AAAA-MM-DD HH:MM:SS).", examples=["2024-12-20 13:43:42"]
    )
    evento_inicio_dth_registro: str | None = Field(
        default=None, description="Registro da abertura.", examples=["2024-12-20 13:58:17"]
    )
    evento_inicio_cod_operador: int | None = Field(
        default=None, description="Código interno de quem registrou a abertura.", examples=[22482]
    )
    evento_inicio_ind_verificado: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    codigo_evento_termino: int | None = Field(default=None, description="Evento de encerramento.", examples=[449936])
    evento_termino_cod_evento: int | None = Field(
        default=None, description="Evento de encerramento.", examples=[449936]
    )
    evento_termino_dth_evento: str | None = Field(
        default=None, description="Encerramento da sessão (AAAA-MM-DD HH:MM:SS).", examples=["2024-12-20 13:54:01"]
    )
    evento_termino_dth_registro: str | None = Field(
        default=None, description="Registro do encerramento.", examples=["2024-12-20 14:04:09"]
    )
    evento_termino_cod_operador: int | None = Field(
        default=None, description="Código interno de quem registrou o encerramento.", examples=[22482]
    )
    evento_termino_ind_verificado: str | None = Field(default=None, description=_SIM_NAO, examples=["S"])
    usos_palavra: list[dict[str, Any]] = Field(
        description="Usos da palavra na sessão; vazia sem.",
        examples=[[
            {
                "codigo": "449907",
                "resumo": None,
                "idIdentificacao": None,
                "txtMateria": None,
                "codMateria": None,
                "indApareceAta": None,
                "codAgente": "75612",
                "agente": {
                    "codigo": "75612",
                    "codigoParlamentar": "5732",
                    "parlamentar": None,
                    "codigoConvidado": None,
                    "convidado": None,
                },
                "codigoEncontroLegislativo": "449578",
                "codEvento": "449906",
                "evento": {
                    "codEvento": "449906",
                    "dthEvento": "2024-12-20 13:43:42",
                    "dthRegistro": "2024-12-20 13:58:18",
                    "codOperador": "22482",
                    "indRevisado": None,
                    "indVerificado": None,
                },
                "codItemPauta": None,
                "codParteSessao": None,
                "parte": None,
                "codTipoUsoPalavra": "4824",
                "tipoUsoPalavra": {
                    "codigo": "4824",
                    "ativo": "S",
                    "sequencial": "8",
                    "iri": "http://www.senado.leg.br/eplenario#tipo-uso-palavra-fala-presidencia",
                    "codigoEscriba": "16",
                    "descricao": "Fala da Presidência",
                    "apreciacao": "N",
                    "mnemonico": "FP",
                    "palavraAta": "S",
                    "fundamentacao": (
                        "Presidente comunica ao Plenário, a qualquer tempo, assunto de interesse do Senado e do "
                        "País. (art. 48, VII)"
                    ),
                    "descricaoTipoUsoPalavra": "Fala da Presidência",
                },
            },
        ]],
    )
    itens_pauta: list[dict[str, Any]] = Field(
        description=(
            "Itens apreciados na sessão, com os resultados (`itensResultado`), os usos da palavra (`usosPalavra`) e "
            "as discussões (`itensDiscussao`), estes sempre listas; vazia sem."
        ),
        examples=[[
            {
                "codigo": "448458",
                "codigoEncontroLegislativo": "448189",
                "codigoOrdia": "69017",
                "idIdentificacao": "8780978",
                "seqOrdem": "1",
                "codTipoApreciacao": "38",
                "txtIdentificacao": "PROPOSTA DE EMENDA À CONSTITUIÇÃO Nº 54, DE 2024",
                "txtCabecalho": None,
                "txtApreciacao": (
                    "Proposta de Emenda à Constituição nº 54, de 2024 (nº 31, de 2007, na Casa de origem), do "
                    "Deputado Virgílio Guimarães e outros Deputados, que"
                ),
                "txtEmenta": (
                    "altera os arts. 37, 163, 165, 212, 212-A e 239 da Constituição Federal e o Ato das Disposições "
                    "Constitucionais Transitórias (ADCT)."
                ),
                "txtRodape": (
                    "Parecer nº 260, de 2024, de Plenário, Relator: Senador Marcelo Castro, favorável à proposta.\n"
                ),
                "txtHistorico": None,
                "codMateria": "166889",
                "indPauta": "S",
                "indTemporario": "N",
                "indRetirado": "N",
                "codTipoItemAnterior": "12081",
                "indAdiado": "N",
                "itensRelacionado": None,
                "itensDiscussao": [
                    {
                        "codItemPauta": "448458",
                        "codEventoInicio": "449015",
                        "seqItemDiscussao": "1",
                        "codEventoTermino": "449150",
                    },
                    {
                        "codItemPauta": "448458",
                        "codEventoInicio": "449015",
                        "seqItemDiscussao": "1",
                        "codEventoTermino": "449150",
                    },
                ],
                "tipoItemPauta": {
                    "codigo": "12078",
                    "descricao": "Extrapauta",
                    "iri": "http://www.senado.leg.br/eplenario#tipo-item_pauta-extra-pauta",
                    "ativo": "S",
                    "iriTipoParte": "http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia",
                    "tipoPautaOrdia": "E",
                    "seqTipoItemPauta": "2",
                    "temporario": "N",
                },
                "usosPalavra": [
                    {
                        "codigo": "449008",
                        "resumo": None,
                        "idIdentificacao": None,
                        "txtMateria": None,
                        "codMateria": None,
                        "indApareceAta": None,
                        "codAgente": "3705",
                        "agente": {
                            "codigo": "3705",
                            "codigoParlamentar": "742",
                            "parlamentar": {
                                "codigo": "742",
                                "siglaCasa": "SF",
                                "nome": "Marcelo Castro",
                                "siglaUf": "PI",
                                "siglaPartido": "MDB",
                                "sexo": "M",
                                "ramais": "6130 / 4078",
                                "mnemonico": None,
                            },
                            "codigoConvidado": None,
                            "convidado": None,
                        },
                        "codigoEncontroLegislativo": "448189",
                        "codEvento": "449006",
                        "evento": {
                            "codEvento": "449006",
                            "dthEvento": "2024-12-19 21:03:58",
                            "dthRegistro": "2024-12-19 21:04:14",
                            "codOperador": "57730",
                            "indRevisado": None,
                            "indVerificado": None,
                        },
                        "codItemPauta": "448458",
                        "codParteSessao": "448293",
                        "parte": {
                            "codigo": "448293",
                            "codigoEncontroLegislativo": "448189",
                            "codEventoInicio": {
                                "codEvento": "448292",
                                "dthEvento": "2024-12-19 18:27:09",
                                "dthRegistro": "2024-12-19 18:27:11",
                                "codOperador": "57730",
                                "indRevisado": None,
                                "indVerificado": None,
                            },
                            "codEventoTermino": {
                                "codEvento": "449528",
                                "dthEvento": "2024-12-19 23:54:24",
                                "dthRegistro": "2024-12-20 00:04:03",
                                "codOperador": "26453",
                                "indRevisado": None,
                                "indVerificado": None,
                            },
                            "codTipoParte": "7",
                            "tipoParte": {
                                "codigo": "7",
                                "descricao": "Ordem do Dia",
                                "ativo": "S",
                                "sequencial": "2",
                                "iri": (
                                    "http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia"
                                ),
                            },
                        },
                        "codTipoUsoPalavra": "11339",
                        "tipoUsoPalavra": {
                            "codigo": "11339",
                            "ativo": "S",
                            "sequencial": "40",
                            "iri": (
                                "http://www.senado.leg.br/eplenario#tipo-uso-palavra-para-proferir-parecer"
                            ),
                            "codigoEscriba": "3",
                            "descricao": "Como Relator - Para proferir parecer",
                            "apreciacao": "S",
                            "mnemonico": "PPP",
                            "palavraAta": "S",
                            "fundamentacao": "Para proferir parecer em Plenário (art. 140)",
                            "descricaoTipoUsoPalavra": "Para proferir parecer",
                        },
                    },
                    {
                        "codigo": "449020",
                        "resumo": None,
                        "idIdentificacao": None,
                        "txtMateria": None,
                        "codMateria": None,
                        "indApareceAta": None,
                        "codAgente": "3328",
                        "agente": {
                            "codigo": "3328",
                            "codigoParlamentar": "5386",
                            "parlamentar": {
                                "codigo": "5386",
                                "siglaCasa": "SF",
                                "nome": "Professora Dorinha Seabra",
                                "siglaUf": "TO",
                                "siglaPartido": "UNIÃO",
                                "sexo": "F",
                                "ramais": "5990 / 5900",
                                "mnemonico": None,
                            },
                            "codigoConvidado": None,
                            "convidado": None,
                        },
                        "codigoEncontroLegislativo": "448189",
                        "codEvento": "449018",
                        "evento": {
                            "codEvento": "449018",
                            "dthEvento": "2024-12-19 21:14:14",
                            "dthRegistro": "2024-12-19 21:14:23",
                            "codOperador": "53669",
                            "indRevisado": None,
                            "indVerificado": None,
                        },
                        "codItemPauta": "448458",
                        "codParteSessao": "448293",
                        "parte": {
                            "codigo": "448293",
                            "codigoEncontroLegislativo": "448189",
                            "codEventoInicio": {
                                "codEvento": "448292",
                                "dthEvento": "2024-12-19 18:27:09",
                                "dthRegistro": "2024-12-19 18:27:11",
                                "codOperador": "57730",
                                "indRevisado": None,
                                "indVerificado": None,
                            },
                            "codEventoTermino": {
                                "codEvento": "449528",
                                "dthEvento": "2024-12-19 23:54:24",
                                "dthRegistro": "2024-12-20 00:04:03",
                                "codOperador": "26453",
                                "indRevisado": None,
                                "indVerificado": None,
                            },
                            "codTipoParte": "7",
                            "tipoParte": {
                                "codigo": "7",
                                "descricao": "Ordem do Dia",
                                "ativo": "S",
                                "sequencial": "2",
                                "iri": (
                                    "http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia"
                                ),
                            },
                        },
                        "codTipoUsoPalavra": "11336",
                        "tipoUsoPalavra": {
                            "codigo": "11336",
                            "ativo": "S",
                            "sequencial": "10",
                            "iri": (
                                "http://www.senado.leg.br/eplenario#tipo-uso-palavra-para-discutir"
                            ),
                            "codigoEscriba": "4",
                            "descricao": "Discussão",
                            "apreciacao": "S",
                            "mnemonico": "PDI",
                            "palavraAta": "S",
                            "fundamentacao": (
                                "Discussão de qualquer proposição (art. 14,III); de proposição em regime de "
                                "urgência (art. 14, IV) e de redação final (art. 14,V)"
                            ),
                            "descricaoTipoUsoPalavra": "Para discutir",
                        },
                    },
                ],
                "itensResultado": [
                    {
                        "codItemResultado": "449004",
                        "codItemPauta": "448458",
                        "seqItemDeliberado": "10",
                        "txtTituloResultado": "-",
                        "desItemResultado": "PEC 54/2024",
                        "indNominal": "N",
                        "qtdSim": "0",
                        "qtdNao": "0",
                        "qtdAbstencao": "0",
                        "qtdQuorum": "0",
                        "txtResultado": (
                            "Requerimento nº 975, de 2024, de autoria de Líderes, que solicita calendário especial "
                            "para a Proposta."
                        ),
                        "txtEncaminhamento": None,
                        "txtDecisao": "Aprovado o requerimento. \n",
                        "txtDestino": None,
                        "indItemPrincipal": "N",
                    },
                    {
                        "codItemResultado": "449318",
                        "codItemPauta": "448458",
                        "seqItemDeliberado": "11",
                        "txtTituloResultado": "-",
                        "desItemResultado": "PEC 54/2024",
                        "indNominal": "S",
                        "qtdSim": "53",
                        "qtdNao": "21",
                        "qtdAbstencao": "0",
                        "qtdQuorum": "75",
                        "txtResultado": None,
                        "txtEncaminhamento": None,
                        "txtDecisao": (
                            "Aprovada a proposta, em primeiro turno, com a supressão do § 4º do art. 212 e do § 4º "
                            "do art. 212-A da Constituição, constantes do art. 1º da proposta, ressalvado o "
                            "destaque."
                        ),
                        "txtDestino": None,
                        "indItemPrincipal": "S",
                    },
                ],
            },
        ]],
    )
    id_sessao: int | None = Field(
        default=None,
        description="Sessão pedida em `id_sessao`, igual a `codigo_encontro_legislativo`.",
        examples=[449578],
    )
