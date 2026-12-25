"""Schemas do suprimento de fundos na API de Dados Abertos Administrativos do Senado.

Servem a ``raspe.senado_supridos()``, ``raspe.senado_supridos_atos()``, ``raspe.senado_supridos_empenhos()``,
``raspe.senado_supridos_transacoes()`` e ``raspe.senado_supridos_movimentacoes()``, todas por ano do ato de
concessão. As regras da API estão em :mod:`raspe.scrapers.senado_supridos`.
"""

from typing import Any

from pydantic import Field

from .base import AnoMixin, FormatoCsvMixin, OutputRaiz

# ---------------------------------------------------------------- entrada


class InputSenadoSupridos(AnoMixin, FormatoCsvMixin):
    """Parâmetros de ``raspar()`` nas tabelas do suprimento de fundos: o ano, obrigatório, e o formato."""

    ano: int | None = Field(
        default=None,
        description=(
            "Ano dos atos de concessão, um por vez. A série começa em 2013; as transações, em 2020, e as "
            "movimentações acabam em 2019. O ano sem registros sai vazio."
        ),
        examples=[2025],
    )


# ---------------------------------------------------------------- saídas

_DIA_DO_PROCESSAMENTO = "Dia em que a API processou o dado (AAAA-MM-DD)."


class _PorAno(OutputRaiz):
    """A coluna com o ano pedido, das cinco tabelas."""

    ano: int = Field(description="Ano pedido em `ano`, o dos atos de concessão.", examples=[2025])


class OutputSenadoSupridos(_PorAno):
    """Supridos de um ano (``/supridos/{ano}``), um por ato de concessão: quem recebeu vários atos se repete."""

    codigo: str = Field(
        description="Código do suprido, o `codigo_suprido` dos atos de concessão.", examples=["23927"]
    )
    nome: str = Field(description="Nome do suprido.", examples=["Dacio Rogerio Rodrigues de Freitas"])
    orgao_codigo: int = Field(description="Código do órgão do suprido.", examples=[5043])
    orgao_nome: str = Field(description="Nome do órgão.", examples=["SECRETARIA DE PATRIMÔNIO"])
    orgao_sigla: str = Field(description="Sigla do órgão.", examples=["SPATR"])
    orgao_arvore: str | None = Field(
        default=None, description="Árvore do órgão. A API a manda sempre nula.", examples=[None]
    )
    atos_concessao: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "O ato de concessão, numa lista de um, com os campos de `raspe.senado_supridos_atos()` como a API os "
            "escreve. Nulo no CSV."
        ),
        examples=[
            [
                {
                    "codigo_suprido": "19436",
                    "data": "2013-06-13",
                    "codigoAtoConcessao": "00052013",
                    "matriculaSolicitante": "34682",
                    "numeroProcesso": 141431305,
                    "ano": 2013,
                    "dataPublicacaoBASF": None,
                    "valorTotalElementosDespesa": 4000,
                    "valorTotalEmpenhos": 4000,
                    "valorTotalTransacoes": 0,
                    "valorTotalMovimentacoes": 1287.48,
                    "dataProcessamento": "2026-12-23 10:00:03",
                    "elementoDespesa": [],
                    "empenhos": [
                        {
                            "codigoAtoConcessao": "00052013",
                            "numero": "002733",
                            "rubrica": "339030",
                            "descricao": "Material de Consumo",
                            "valorConcedido": 4000,
                            "valorExecutado": 1287.48,
                            "data": "2013-06-13",
                            "dataProcessamento": "2026-12-23 10:00:03",
                        },
                    ],
                    "transacoes": None,
                    "movimentacoes": [
                        {
                            "id": 18,
                            "codigoAtoConcessao": "00052013",
                            "tipoInscricao": "Pessoa física",
                            "inscricao": "24907602000195",
                            "fornecedor": "Primeira Linha Coml. Rolamentos Ltda.",
                            "valor": 697.48,
                            "numero": "166357",
                            "rubricas": "33903025",
                            "tipo": "Nota fiscal",
                            "data": "2013-06-28",
                            "dataProcessamento": "2026-12-23",
                            "subTipos": [
                                {
                                    "id": 362,
                                    "descricaoTipoDespesa": "Material de Consumo",
                                    "descricaoSubtipoDespesa": "Material para manutenção de bens móveis",
                                    "valor": 697.48,
                                    "rubrica": "33903025",
                                },
                            ],
                        },
                    ],
                    "prazoAplicacao": 90,
                    "prazoComprovacao": 15,
                    "dataAplicacao": "2013-09-11",
                    "dataComprovacao": "2013-09-26",
                    "regimeEspecial": False,
                },
            ],
        ],
    )


class OutputSenadoSupridosAtos(_PorAno):
    """Atos de concessão de suprimento de fundos de um ano (``/supridos/atosConcessao/{ano}``), um por linha."""

    codigo_suprido: str = Field(
        description="Código do suprido, o `codigo` de `raspe.senado_supridos()`.", examples=["14361"]
    )
    data: str = Field(description="Dia do ato (AAAA-MM-DD).", examples=["2025-01-03"])
    codigo_ato_concessao: str = Field(
        description="Código do ato: quatro dígitos e o ano. Liga as tabelas do suprimento de fundos.",
        examples=["00042025"],
    )
    matricula_solicitante: str = Field(description="Matrícula de quem pediu o suprimento.", examples=["38043"])
    numero_processo: int = Field(
        description="Número do processo, sem pontuação nem os zeros da esquerda.", examples=[200000084202591]
    )
    data_publicacao_basf: str | None = Field(
        default=None,
        description=(
            "Dia da publicação no boletim administrativo do Senado (AAAA-MM-DD). Nulo em quase todo ato até 2017, em "
            "alguns depois e no CSV."
        ),
        examples=["2025-01-09"],
    )
    valor_total_elementos_despesa: float = Field(
        description="Total concedido, somados os elementos de despesa, em reais.", examples=[16000.0]
    )
    valor_total_empenhos: float = Field(description="Total dos empenhos, em reais.", examples=[16000.0])
    valor_total_transacoes: float = Field(
        description="Total das transações, em reais (0 até 2019).", examples=[4012.43]
    )
    valor_total_movimentacoes: float = Field(
        description="Total das movimentações, em reais (0 desde 2020).", examples=[0.0]
    )
    data_processamento: str = Field(
        description=(
            "Dia e hora em que a API processou o dado. A hora difere entre o JSON (`10:00:03`) e o CSV (`22:00:03`)."
        ),
        examples=["2026-12-23 10:00:03"],
    )
    elemento_despesa: list[dict[str, Any]] | None = Field(
        default=None, description="Elementos de despesa. A API manda a lista sempre vazia. Nulo no CSV.", examples=[[]]
    )
    empenhos: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Empenhos do ato, como em `raspe.senado_supridos_empenhos()`. Nulo no CSV e nos atos de que a API não "
            "publica os empenhos, mesmo com `valor_total_empenhos` maior que zero (140 em 2026; quais são varia)."
        ),
        examples=[
            [
                {
                    "codigoAtoConcessao": "00612025",
                    "numero": "2025NE000048",
                    "rubrica": "449052",
                    "descricao": "Equipamento e Material Permanente",
                    "valorConcedido": 4000,
                    "valorExecutado": 0,
                    "data": "2025-03-10",
                    "dataProcessamento": "2026-12-23 10:00:03",
                },
            ],
        ],
    )
    transacoes: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Transações do ato, com os objetos comprados, como em `raspe.senado_supridos_transacoes()`. Nulo no ato "
            "sem transações e no CSV."
        ),
        examples=[
            [
                {
                    "id": 44392,
                    "codigoAtoConcessao": "00872025",
                    "tipoInscricaoTemp": "PESSOA_JURIDICA",
                    "tipoInscricao": "Pessoa jurídica",
                    "inscricao": "03100826000110",
                    "fornecedor": "S.C.F Produtos Gráficos LTDA - ME",
                    "rubricas": "33903025",
                    "tipo": "NOTA_FISCAL",
                    "data": "2025-06-11",
                    "valor": 1035,
                    "numero": "5632",
                    "objetos": [
                        {
                            "id": 42698,
                            "descricaoObjeto": "Blanqueta",
                            "descricaoTipoDespesa": "Material de Consumo",
                            "descricaoSubtipoDespesa": "Material para manutenção de bens móveis",
                            "quantidade": 3,
                            "valorUnitario": 345,
                            "valorTotal": 1035,
                            "rubrica": "33903025",
                        },
                    ],
                    "dataProcessamento": "2026-12-23",
                },
            ],
        ],
    )
    movimentacoes: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Movimentações do ato, com os subtipos de despesa, como em `raspe.senado_supridos_movimentacoes()`. Nulo "
            "no ato sem movimentações e no CSV."
        ),
        examples=[
            [
                {
                    "id": 21,
                    "codigoAtoConcessao": "00022013",
                    "tipoInscricao": "Pessoa física",
                    "inscricao": "09641828000101",
                    "fornecedor": "Novamed Mat. Medico Hospitalar  e Representações",
                    "valor": 189,
                    "numero": "12107",
                    "rubricas": "33903009",
                    "tipo": "Nota fiscal",
                    "data": "2013-05-08",
                    "dataProcessamento": "2026-12-23",
                    "subTipos": [
                        {
                            "id": 262,
                            "descricaoTipoDespesa": "Material de Consumo",
                            "descricaoSubtipoDespesa": "Material farmacológico",
                            "valor": 189,
                            "rubrica": "33903009",
                        },
                    ],
                },
            ],
        ],
    )
    prazo_aplicacao: int = Field(description="Prazo para aplicar o dinheiro, em dias.", examples=[90])
    prazo_comprovacao: int = Field(description="Prazo para comprovar as despesas, em dias.", examples=[15])
    data_aplicacao: str = Field(description="Fim do prazo de aplicação (AAAA-MM-DD).", examples=["2025-04-03"])
    data_comprovacao: str = Field(description="Fim do prazo de comprovação (AAAA-MM-DD).", examples=["2025-04-18"])
    regime_especial: bool = Field(description="Se o suprimento é em regime especial.", examples=[False])


class OutputSenadoSupridosEmpenhos(_PorAno):
    """Empenhos dos atos de concessão de um ano (``/supridos/empenhos/{ano}``), um por linha."""

    codigo_ato_concessao: str = Field(description="Código do ato de concessão.", examples=["00012025"])
    numero: str = Field(description="Número do empenho.", examples=["2025NE000008"])
    rubrica: str = Field(description="Código da natureza da despesa.", examples=["339039"])
    descricao: str = Field(
        description="Nome da natureza da despesa.", examples=["Serviços de Terceiros de Pessoa Jurídica"]
    )
    valor_concedido: float = Field(description="Valor concedido, em reais.", examples=[10000.0])
    valor_executado: float = Field(description="Valor gasto, em reais.", examples=[500.0])
    data: str | None = Field(
        default=None, description="Dia do empenho (AAAA-MM-DD). Nulo no CSV.", examples=["2025-01-06"]
    )
    data_processamento: str | None = Field(
        default=None,
        description="Dia e hora em que a API processou o dado. Nulo no CSV.",
        examples=["2026-12-23 10:00:03"],
    )


class OutputSenadoSupridosTransacoes(_PorAno):
    """Transações dos atos de concessão de um ano, desde 2020 (``/supridos/transacoes/{ano}``).

    Um objeto comprado por linha, no JSON e no CSV: os campos da transação, inclusive o ``valor``, se
    repetem em cada objeto dela. A transação sem objetos tem uma linha, com as colunas ``objeto_*`` nulas.
    """

    id: int = Field(
        description="Código da transação, que se repete em cada objeto dela. Sem repetição entre os anos.",
        examples=[42411],
    )
    codigo_ato_concessao: str = Field(description="Código do ato de concessão.", examples=["00012025"])
    tipo_inscricao_temp: str = Field(
        description="Tipo do fornecedor em código. A API escreve `NULL` onde falta.", examples=["PESSOA_JURIDICA"]
    )
    tipo_inscricao: str | None = Field(
        default=None, description="Tipo do fornecedor por extenso.", examples=["Pessoa jurídica"]
    )
    inscricao: str | None = Field(
        default=None,
        description="CNPJ do fornecedor, ou o CPF da pessoa física, sem pontuação.",
        examples=["32252620000104"],
    )
    fornecedor: str | None = Field(
        default=None,
        description="Nome do fornecedor.",
        examples=["AMBRAC - SERVIÇOS DE MEDICINA DO TRABALHO LTDA"],
    )
    rubricas: str | None = Field(
        default=None,
        description="Códigos das despesas da transação, separados por vírgula. Vazio (nulo no CSV) sem objetos.",
        examples=["33903905"],
    )
    tipo: str = Field(
        description="Tipo do comprovante (`NOTA_FISCAL`, `RECIBO`). A API escreve `NULL` onde falta.",
        examples=["NOTA_FISCAL"],
    )
    data: str | None = Field(default=None, description="Dia da transação (AAAA-MM-DD).", examples=["2025-01-21"])
    valor: float | None = Field(
        default=None,
        description="Valor da transação, em reais. Repete-se em cada objeto: some uma vez por `id`.",
        examples=[500.0],
    )
    numero: str | None = Field(default=None, description="Número do comprovante.", examples=["16146"])
    data_processamento: str = Field(description=_DIA_DO_PROCESSAMENTO, examples=["2026-12-23"])
    objeto_id: int | None = Field(default=None, description="Código do objeto comprado.", examples=[40667])
    objeto_descricao_objeto: str | None = Field(
        default=None, description="O que foi comprado.", examples=["DOSIMETRIA DE RUIDOS"]
    )
    objeto_descricao_tipo_despesa: str | None = Field(
        default=None, description="Natureza da despesa.", examples=["Serviços de Terceiros de Pessoa Jurídica"]
    )
    objeto_descricao_subtipo_despesa: str | None = Field(
        default=None, description="Subtipo da despesa.", examples=["Serviços técnicos profissionais"]
    )
    objeto_quantidade: int | None = Field(default=None, description="Quantidade comprada.", examples=[1])
    objeto_valor_unitario: float | None = Field(default=None, description="Valor unitário, em reais.", examples=[500.0])
    objeto_valor_total: float | None = Field(
        default=None, description="Valor do objeto, em reais.", examples=[500.0]
    )
    objeto_rubrica: str | None = Field(default=None, description="Código da despesa do objeto.", examples=["33903905"])


class OutputSenadoSupridosMovimentacoes(_PorAno):
    """Movimentações dos atos de concessão de um ano, até 2019 (``/supridos/movimentacoes/{ano}``).

    Um subtipo de despesa por linha, no JSON e no CSV: os campos da movimentação, inclusive o ``valor``,
    se repetem em cada subtipo dela. Os subtipos podem ser também de outra movimentação: ver a coluna ``id``.
    """

    ano: int = Field(
        description="Ano pedido em `ano`, o dos atos de concessão. De 2020 em diante a tabela sai vazia.",
        examples=[2014],
    )
    id: int = Field(
        description=(
            "Código da movimentação, que se repete em cada subtipo dela. Não identifica a movimentação na série: 532 "
            "códigos de 2014 a 2018 são de duas movimentações (uma delas de 2018) e trazem os subtipos de ambas."
        ),
        examples=[1],
    )
    codigo_ato_concessao: str = Field(description="Código do ato de concessão.", examples=["00012013"])
    tipo_inscricao: str | None = Field(
        default=None,
        description="Tipo do fornecedor. Metade das linhas com CNPJ traz `Pessoa física`: confira pela `inscricao`.",
        examples=["Pessoa física"],
    )
    inscricao: str | None = Field(
        default=None,
        description="CNPJ do fornecedor, ou o CPF da pessoa física, sem pontuação.",
        examples=["72627771000114"],
    )
    fornecedor: str | None = Field(default=None, description="Nome do fornecedor.", examples=["ELETRO-SHOCK LTDA."])
    valor: float | None = Field(
        default=None,
        description="Valor da movimentação, em reais. Repete-se em cada subtipo: some uma vez por `ano` e `id`.",
        examples=[58.0],
    )
    numero: str | None = Field(default=None, description="Número do comprovante.", examples=["1934"])
    rubricas: str | None = Field(
        default=None, description="Códigos das despesas, separados por vírgula.", examples=["33903026"]
    )
    tipo: str = Field(description="Tipo do comprovante (`Nota fiscal`, `Recibo`).", examples=["Nota fiscal"])
    data: str | None = Field(default=None, description="Dia da movimentação (AAAA-MM-DD).", examples=["2013-03-27"])
    data_processamento: str = Field(description=_DIA_DO_PROCESSAMENTO, examples=["2026-12-23"])
    subtipo_id: int | None = Field(default=None, description="Código do subtipo na movimentação.", examples=[204])
    subtipo_descricao_tipo_despesa: str | None = Field(
        default=None, description="Natureza da despesa.", examples=["Material de Consumo"]
    )
    subtipo_descricao_subtipo_despesa: str | None = Field(
        default=None, description="Subtipo da despesa.", examples=["Material elétrico e eletrônico"]
    )
    subtipo_valor: float | None = Field(default=None, description="Valor gasto no subtipo, em reais.", examples=[58.0])
    subtipo_rubrica: str | None = Field(
        default=None, description="Código da despesa do subtipo.", examples=["33903026"]
    )
