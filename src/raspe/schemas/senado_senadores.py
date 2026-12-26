"""Schemas dos senadores na API de Dados Abertos do Senado.

Servem a ``raspe.senado_senadores()``, ``raspe.senado_senadores_afastados()``,
``raspe.senado_senadores_legislatura()`` e às tabelas por senador (detalhes,
profissões, mandatos, licenças, histórico acadêmico, filiações, comissões e
cargos). As tabelas se cruzam pelo código do senador: ``codigo_parlamentar`` nas
listas e ``id_senador`` nas tabelas por senador.

A API manda os números como texto (``"5672"``); o raspador os converte nas
colunas declaradas ``int``. Os demais valores vêm como a API os escreve, inclusive
``"Sim"``/``"Não"`` e o espaço no fim de ``forma_tratamento`` (``"Senador "``) em
parte das rotas.
"""

from typing import Any, Literal

from pydantic import Field, model_validator

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, TextoMaiusculo, campo_de_ids

_FOTO = "http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5672.jpg"
_PAGINA = "http://www25.senado.leg.br/web/senadores/senador/-/perfil/5672"
_MANDATO_SUPLENTE = {
    "CodigoMandato": "570", "UfParlamentar": "SP",
    "PrimeiraLegislaturaDoMandato": {"NumeroLegislatura": "56", "DataInicio": "2019-02-01", "DataFim": "2023-01-31"},
    "SegundaLegislaturaDoMandato": {"NumeroLegislatura": "57", "DataInicio": "2023-02-01", "DataFim": "2027-01-31"},
    "DescricaoParticipacao": "1º Suplente",
    "Titular": {"DescricaoParticipacao": "Titular", "CodigoParlamentar": "5666", "NomeParlamentar": "Major Olimpio"},
    "Exercicios": [{"CodigoExercicio": "2966", "DataInicio": "2021-03-31"}],
    "Suplentes": [],
}
_TELEFONE = {"NumeroTelefone": "33036333", "OrdemPublicacao": "1", "IndicadorFax": "Não"}


# ---------------------------------------------------------------- entradas


class InputSenadoSenadores(InputBase):
    """Parâmetros de ``ScraperSenadoSenadores.raspar()``: os senadores em exercício hoje."""

    uf: TextoMaiusculo | None = Field(default=None, description="Sigla da UF do mandato.", examples=["SP"])
    participacao: Literal["T", "S"] | None = Field(
        default=None, description="Participação no mandato: T para titular, S para suplente.", examples=["S"]
    )


class InputSenadoSenadoresAfastados(InputBase):
    """Parâmetros de ``ScraperSenadoSenadoresAfastados.raspar()``: nenhum, a API lista os afastados hoje."""


class InputSenadoSenadoresLegislatura(InputSenadoSenadores):
    """Parâmetros de ``ScraperSenadoSenadoresLegislatura.raspar()``: ``legislatura``, ou o intervalo.

    Vêm os senadores com mandato na legislatura, titulares e suplentes, em exercício
    ou não. Com uma lista de legislaturas, o senador de mandato que atravessa duas
    aparece uma vez em cada, e a coluna ``legislatura`` diz de qual veio. Com o
    intervalo (``legislatura_inicio`` e ``legislatura_fim``), a consulta é uma só, e cada
    senador vem uma vez, com os mandatos de todo o intervalo.
    """

    legislatura: int | list[int] | None = campo_de_ids("Número da legislatura (57 é a de 2023 a 2027).", 57)
    legislatura_inicio: int | None = Field(
        default=None, ge=1, description="Primeira legislatura do intervalo, com `legislatura_fim`.", examples=[55]
    )
    legislatura_fim: int | None = Field(
        default=None, ge=1, description="Última legislatura do intervalo, inclusive.", examples=[57]
    )
    exercicio: Literal["S", "N"] | None = Field(
        default=None,
        description="S para só os que entraram em exercício na legislatura, N para só os que não entraram.",
        examples=["S"],
    )

    @model_validator(mode="after")
    def _legislatura_ou_intervalo(self) -> "InputSenadoSenadoresLegislatura":
        """Exige ``legislatura`` ou o intervalo inteiro, um dos dois, e recusa o intervalo invertido.

        O intervalo invertido a API responde com outra lista, sem avisar.
        """
        inicio, fim = self.legislatura_inicio, self.legislatura_fim
        intervalo = inicio is not None or fim is not None
        if self.legislatura is not None and intervalo:
            raise ValueError(
                "use 'legislatura' ou o intervalo ('legislatura_inicio' e 'legislatura_fim'), não os dois."
            )
        if self.legislatura is None and (inicio is None or fim is None):
            raise ValueError("informe 'legislatura' ou o intervalo inteiro ('legislatura_inicio' e 'legislatura_fim').")
        if inicio is not None and fim is not None and inicio > fim:
            raise ValueError(f"'legislatura_inicio' ({inicio}) não pode ser posterior a 'legislatura_fim' ({fim}).")
        return self


class InputSenadoPorSenador(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de um senador sem filtro (detalhes, profissões, mandatos...)."""

    id_senador: int | list[int] = campo_de_ids(
        "Código do senador, como o `codigo_parlamentar` das listas de senadores.", 5672, obrigatorio=True
    )


class InputSenadoSenadoresLicencas(IntervaloDatasMixin, InputSenadoPorSenador):
    """Parâmetros de ``ScraperSenadoSenadoresLicencas.raspar()``.

    ``data_inicio`` e ``data_fim`` filtram pelo início da licença, com as duas pontas
    incluídas. Sem elas, vêm todas as licenças do senador.
    """


class InputSenadoSenadoresComissoes(InputSenadoPorSenador):
    """Parâmetros de ``raspar()`` nas comissões e nos cargos de um senador."""

    ativo: Literal["S", "N"] | None = Field(
        default=None, description="S para só os atuais, N para só os já encerrados.", examples=["S"]
    )
    sigla_comissao: TextoMaiusculo | None = Field(
        default=None,
        description="Sigla da comissão, para só as linhas dela (a API não diferencia maiúsculas).",
        examples=["CCJ"],
    )


# ---------------------------------------------------------------- saídas


class _PorSenador(OutputRaiz):
    """Coluna do senador pedido, primeira das tabelas por senador."""

    id_senador: int = Field(description="Senador pedido em `id_senador`.", examples=[5672])


class _Legislatura(OutputRaiz):
    """Coluna da legislatura pedida."""

    legislatura: int | None = Field(
        default=None, description="Legislatura pedida em `legislatura`; nula na consulta por intervalo.", examples=[57]
    )


class _Identificacao(OutputRaiz):
    """Campos de ``IdentificacaoParlamentar``, comuns às listas e aos detalhes."""

    codigo_parlamentar: int = Field(description="Código do senador, o `id_senador` das tabelas por senador.",
                                    examples=[5672])
    codigo_publico_na_leg_atual: int | None = Field(
        default=None, description="Código público do senador na legislatura atual, se tiver mandato nela.",
        examples=[800],
    )
    nome_parlamentar: str = Field(description="Nome parlamentar.", examples=["Alan Rick"])
    nome_completo_parlamentar: str = Field(description="Nome civil completo.", examples=["Alan Rick Miranda"])
    sexo_parlamentar: str = Field(description="Sexo, por extenso.", examples=["Masculino"])


class _Contato(OutputRaiz):
    """Foto, página, e-mail, partido e UF, que faltam para parte dos senadores antigos."""

    url_foto_parlamentar: str | None = Field(default=None, description="Foto oficial.", examples=[_FOTO])
    url_pagina_parlamentar: str | None = Field(
        default=None, description="Página do senador no site do Senado.", examples=[_PAGINA]
    )
    url_pagina_particular: str | None = Field(
        default=None, description="Página pessoal informada pelo senador.", examples=["http://www.petecao.com.br/"]
    )
    email_parlamentar: str | None = Field(
        default=None, description="E-mail institucional.", examples=["sen.alanrick@senado.leg.br"]
    )
    sigla_partido_parlamentar: str | None = Field(
        default=None, description="Partido atual, ou o último.", examples=["REPUBLICANOS"]
    )
    uf_parlamentar: str | None = Field(default=None, description="UF do mandato atual, ou do último.",
                                       examples=["AC"])


class OutputSenadoSenadores(_Contato, _Identificacao):
    """Uma linha por senador em exercício hoje (``/senador/lista/atual``) ou afastado (``/senador/afastados``).

    Os suplentes e os exercícios do mandato estão em ``raspe.senado_senadores_mandatos()``.
    """

    forma_tratamento: str = Field(description="Forma de tratamento, como a API escreve.", examples=["Senador"])
    telefones: list[dict[str, Any]] = Field(description="Telefones do gabinete.", examples=[[_TELEFONE]])
    bloco_codigo_bloco: int | None = Field(default=None, description="Bloco parlamentar do senador.",
                                           examples=[346])
    bloco_nome_bloco: str | None = Field(default=None, description="Nome do bloco.",
                                         examples=["Bloco Parlamentar Aliança"])
    bloco_nome_apelido: str | None = Field(default=None, description="Apelido do bloco.", examples=["BLALIANÇA"])
    bloco_data_criacao: str | None = Field(default=None, description="Criação do bloco.", examples=["2023-03-20"])
    membro_mesa: str | None = Field(default=None, description="Se é da Mesa (Sim ou Não).", examples=["Não"])
    membro_lideranca: str | None = Field(default=None, description="Se tem cargo de liderança (Sim ou Não).",
                                         examples=["Sim"])
    mandato_codigo_mandato: int = Field(description="Código do mandato.", examples=[596])
    mandato_uf_parlamentar: str = Field(description="UF do mandato.", examples=["AC"])
    mandato_primeira_legislatura_do_mandato_numero_legislatura: int = Field(
        description="Primeira legislatura do mandato.", examples=[57]
    )
    mandato_primeira_legislatura_do_mandato_data_inicio: str = Field(
        description="Início da primeira legislatura do mandato.", examples=["2023-02-01"]
    )
    mandato_primeira_legislatura_do_mandato_data_fim: str = Field(
        description="Fim da primeira legislatura do mandato.", examples=["2027-01-31"]
    )
    mandato_segunda_legislatura_do_mandato_numero_legislatura: int = Field(
        description="Segunda legislatura do mandato.", examples=[58]
    )
    mandato_segunda_legislatura_do_mandato_data_inicio: str = Field(
        description="Início da segunda legislatura do mandato.", examples=["2027-02-01"]
    )
    mandato_segunda_legislatura_do_mandato_data_fim: str = Field(
        description="Fim da segunda legislatura do mandato.", examples=["2031-01-31"]
    )
    mandato_descricao_participacao: str = Field(
        description="Titular ou suplente (1º Suplente, 2º Suplente).", examples=["Titular"]
    )
    mandato_titular_codigo_parlamentar: int | None = Field(
        default=None, description="Código do titular, quando o senador é suplente.", examples=[4605]
    )
    mandato_titular_nome_parlamentar: str | None = Field(
        default=None, description="Nome do titular, quando o senador é suplente.", examples=["Flávio Dino"]
    )
    mandato_titular_descricao_participacao: str | None = Field(
        default=None, description="Participação do titular.", examples=["Titular"]
    )


class OutputSenadoSenadoresLegislatura(_Contato, _Identificacao, _Legislatura):
    """Uma linha por senador e legislatura pedida (``/senador/lista/legislatura/{legislatura}``), ou por senador no
    intervalo (``/senador/lista/legislatura/{inicio}/{fim}``)."""

    forma_tratamento: str = Field(description="Forma de tratamento, como a API escreve.", examples=["Senador"])
    mandatos: list[dict[str, Any]] = Field(
        description=(
            "Mandatos do senador na legislatura (quase sempre um) ou no intervalo, com os campos como a API os "
            "escreve; `Suplentes` e `Exercicios` são sempre listas. Os mesmos dados, em colunas, estão em "
            "`raspe.senado_senadores_mandatos()`."
        ),
        examples=[[_MANDATO_SUPLENTE]],
    )


class OutputSenadoSenadoresDetalhes(_Contato, _Identificacao, _PorSenador):
    """Uma linha por senador pedido (``/senador/{codigo}``); código inexistente não traz linha."""

    url_pagina_particular: str | None = Field(
        default=None, description="Página pessoal informada pelo senador.", examples=["https://acirgurgacz.com.br/"]
    )
    data_nascimento: str | None = Field(default=None, description="Data de nascimento.", examples=["1976-10-23"])
    data_falecimento: str | None = Field(
        default=None, description="Data de falecimento, se o senador morreu.", examples=["2021-03-19"]
    )
    naturalidade: str | None = Field(default=None, description="Cidade de nascimento.", examples=["Rio Branco"])
    uf_naturalidade: str | None = Field(default=None, description="UF de nascimento.", examples=["AC"])
    endereco_parlamentar: str | None = Field(
        default=None, description="Endereço do gabinete.", examples=["Ala Teotônio Vilela Gabinete 05"]
    )
    telefones: list[dict[str, Any]] = Field(description="Telefones do gabinete.", examples=[[_TELEFONE]])


class OutputSenadoSenadoresProfissoes(_PorSenador):
    """Uma linha por profissão declarada (``/senador/{codigo}/profissao``)."""

    nome_profissao: str = Field(description="Profissão.", examples=["Empresário"])
    indicador_atividade_principal: str = Field(
        description="Se é a atividade principal (Sim ou Não).", examples=["Não"]
    )


class OutputSenadoSenadoresMandatos(_PorSenador):
    """Uma linha por mandato de senador (``/senador/{codigo}/mandatos``), o atual e os anteriores.

    Os mandatos antigos (vistos em 2026-12-23 para 1363 e 1569, do Império aos anos 1970)
    não trazem código nem participação. A API também pode mandar, ao lado do mandato de
    suplente, um registro avulso só com UF e legislaturas (visto para 6358, Ana Paula
    Lobato). O raspador mantém os dois, como a API os manda.
    """

    codigo_mandato: int | None = Field(
        default=None, description="Código do mandato; falta nos mandatos antigos e no registro avulso.", examples=[596]
    )
    uf_parlamentar: str = Field(description="UF do mandato.", examples=["AC"])
    primeira_legislatura_do_mandato_numero_legislatura: int = Field(
        description="Primeira legislatura do mandato.", examples=[57]
    )
    primeira_legislatura_do_mandato_data_inicio: str = Field(
        description="Início da primeira legislatura.", examples=["2023-02-01"]
    )
    primeira_legislatura_do_mandato_data_fim: str = Field(
        description="Fim da primeira legislatura.", examples=["2027-01-31"]
    )
    segunda_legislatura_do_mandato_numero_legislatura: int = Field(
        description="Segunda legislatura do mandato.", examples=[58]
    )
    segunda_legislatura_do_mandato_data_inicio: str = Field(
        description="Início da segunda legislatura.", examples=["2027-02-01"]
    )
    segunda_legislatura_do_mandato_data_fim: str = Field(
        description="Fim da segunda legislatura.", examples=["2031-01-31"]
    )
    descricao_participacao: str | None = Field(
        default=None, description="Titular ou suplente; falta nos mandatos antigos e no registro avulso.",
        examples=["Titular"],
    )
    titular_codigo_parlamentar: int | None = Field(
        default=None, description="Código do titular, quando o mandato é de suplente.", examples=[4605]
    )
    titular_nome_parlamentar: str | None = Field(
        default=None, description="Nome do titular, quando o mandato é de suplente.", examples=["Flávio Dino"]
    )
    titular_descricao_participacao: str | None = Field(
        default=None, description="Participação do titular.", examples=["Titular"]
    )
    suplentes: list[dict[str, Any]] = Field(
        description="Suplentes do mandato.",
        examples=[[
            {"DescricaoParticipacao": "1º Suplente", "CodigoParlamentar": "5615", "NomeParlamentar": "Gilberto Piselo"}
        ]],
    )
    exercicios: list[dict[str, Any]] = Field(
        description="Períodos de exercício do mandato, com a causa do afastamento ao fim de cada um.",
        examples=[[{
            "CodigoExercicio": "2810", "DataInicio": "2017-01-14", "DataFim": "2023-01-31",
            "SiglaCausaAfastamento": "TER", "DescricaoCausaAfastamento": "Término do mandato",
        }]],
    )
    partidos: list[dict[str, Any]] = Field(
        description="Partidos do senador durante o mandato.",
        examples=[[{
            "CodigoPartido": "20", "Sigla": "PDT", "Nome": "Partido Democrático Trabalhista",
            "DataFiliacao": "2009-11-05",
        }]],
    )


class OutputSenadoSenadoresLicencas(_PorSenador):
    """Uma linha por licença ou afastamento (``/senador/{codigo}/licencas``)."""

    codigo: int = Field(description="Código da licença.", examples=[27845])
    data_inicio: str = Field(description="Início da licença.", examples=["2026-10-08"])
    data_inicio_prevista: str | None = Field(default=None, description="Início previsto.", examples=["2026-10-08"])
    data_fim: str | None = Field(default=None, description="Fim da licença.", examples=["2026-10-08"])
    data_fim_prevista: str | None = Field(default=None, description="Fim previsto.", examples=["2026-10-08"])
    sigla_tipo_afastamento: str = Field(
        description="Tipo do afastamento.", examples=["LICENCA_ATIVIDADE_PARLAMENTAR"]
    )
    descricao_tipo_afastamento: str = Field(
        description="Descrição do tipo.", examples=["Missão política ou cultural de interesse parlamentar"]
    )


class OutputSenadoSenadoresHistoricoAcademico(_PorSenador):
    """Uma linha por curso (``/senador/{codigo}/historicoAcademico``)."""

    nome_curso: str = Field(description="Curso.", examples=["licenciatura e bacharelado em Historia"])
    grau_instrucao: str | None = Field(default=None, description="Grau de instrução.", examples=["Superior"])
    estabelecimento: str | None = Field(
        default=None, description="Instituição.", examples=["Universidade Federal do Amapá, UNIFAP"]
    )
    local: str | None = Field(default=None, description="Cidade da instituição.", examples=["Macapá"])


class OutputSenadoSenadoresFiliacoes(_PorSenador):
    """Uma linha por filiação partidária (``/senador/{codigo}/filiacoes``)."""

    partido_codigo_partido: int | None = Field(
        default=None, description="Código do partido; falta em parte das filiações antigas.", examples=[521]
    )
    partido_sigla_partido: str | None = Field(default=None, description="Sigla do partido.",
                                              examples=["REPUBLICANOS"])
    partido_nome_partido: str = Field(description="Nome do partido.", examples=["Republicanos"])
    data_filiacao: str | None = Field(
        default=None, description="Filiação; nas antigas, às vezes só o ano, em `ano_filiacao`.",
        examples=["2025-11-12"],
    )
    data_desfiliacao: str | None = Field(default=None, description="Desfiliação, se houve.", examples=["2025-11-10"])
    ano_filiacao: int | None = Field(default=None, description="Ano da filiação, nas antigas sem data.",
                                     examples=[1988])
    ano_desfiliacao: int | None = Field(default=None, description="Ano da desfiliação, nas antigas sem data.",
                                        examples=[1945])


class _Comissao(_PorSenador):
    """Campos de ``IdentificacaoComissao``."""

    codigo_comissao: int = Field(description="Código da comissão.", examples=[2583])
    sigla_comissao: str = Field(description="Sigla da comissão.", examples=["FPE"])
    nome_comissao: str = Field(description="Nome da comissão.", examples=["Frente Parlamentar Evangélica"])
    sigla_casa_comissao: str = Field(description="Casa da comissão: SF, CN ou CD.", examples=["CN"])


class OutputSenadoSenadoresComissoes(_Comissao):
    """Uma linha por participação em comissão (``/senador/{codigo}/comissoes``)."""

    descricao_participacao: str = Field(description="Titular ou suplente.", examples=["Titular"])
    data_inicio: str = Field(description="Início da participação.", examples=["2026-03-17"])
    data_fim: str | None = Field(default=None, description="Fim da participação, se encerrada.",
                                 examples=["2023-12-06"])


class OutputSenadoSenadoresCargos(_Comissao):
    """Uma linha por cargo em comissão (``/senador/{codigo}/cargos``): presidente, relator, secretário..."""

    codigo_cargo: int = Field(description="Código do cargo.", examples=[248])
    descricao_cargo: str = Field(description="Cargo.", examples=["Secretário"])
    data_inicio: str = Field(description="Início no cargo.", examples=["2023-03-15"])
    data_fim: str | None = Field(default=None, description="Fim no cargo, se encerrado.", examples=["2025-02-01"])
