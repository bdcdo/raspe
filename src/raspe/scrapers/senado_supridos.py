"""Suprimento de fundos na API de Dados Abertos Administrativos do Senado.

O suprimento de fundos é o adiantamento a um servidor (o suprido), por ato de concessão, para
despesas que não esperam a contratação normal. Cinco tabelas, todas por ano do ato:

- ``raspe.senado_supridos()``: os supridos, um por ato de concessão, com o órgão e o ato.
- ``raspe.senado_supridos_atos()``: os atos de concessão, com os totais, os prazos e as listas.
- ``raspe.senado_supridos_empenhos()``: os empenhos dos atos.
- ``raspe.senado_supridos_transacoes()``: as compras (desde 2020), um objeto comprado por linha.
- ``raspe.senado_supridos_movimentacoes()``: as compras (até 2019), um subtipo de despesa por linha.

Regras da API, vistas em 2026-12-24, com todos os anos de 2005 a 2027 em JSON e em CSV:

- A série vai de 2013 (15 atos) a 2026 (274 até a consulta), com 1.609 atos e 3.801 empenhos. O
  ano fora dela responde 404 sem corpo e sai vazio.
- As compras mudaram de rota em 2020. Até 2019 estão nas movimentações (3.230), e as transações
  respondem 404; de 2020 em diante estão nas transações (8.400), e as movimentações respondem uma
  lista vazia (no CSV, só o cabeçalho).
- Cada item de ``/supridos/{ano}`` traz um ato só (1.609 de 1.609): o suprido de vários atos se
  repete (198 linhas e 60 pessoas em 2025). O ato é o mesmo de ``/supridos/atosConcessao/{ano}``, e
  as listas dele são as das outras três rotas (conferido em 2013, 2020 e 2025).
- 141 atos (140 de 2026 e um de 2022) têm ``empenhos`` nulo com o total de empenhos maior que zero,
  e também faltam em ``/supridos/empenhos/{ano}``: a API não publica o detalhe deles. A lista muda de um
  dia para o outro: entre 23 e 24/12, três atos de 2026 ganharam os empenhos e outros três os perderam.
- O código da movimentação se repete em 532 pares, sempre com uma de 2018 (a outra é de 2014 a 2017 ou,
  em três pares, também de 2018), e a API junta os subtipos pelo código: cada
  movimentação do par (1.064 das 3.230) sai com os subtipos das duas. Nas demais, a soma dos subtipos
  bate com o valor, salvo em duas. O código da transação não se repete.
- Nos três pares só de 2018, a API traz a mesma movimentação duas vezes e deixa a outra de fora, e qual
  delas vem varia (o código 1863 foi de 840 reais num dia e de 489 no outro). Faltam assim três compras,
  que contam no total de movimentações do ato.
- A ordem dos atos, dos supridos e dos empenhos muda a cada processamento diário da API.
- O CSV traz as mesmas linhas do JSON em todos os anos. O das transações e o das movimentações já vêm
  com uma linha por objeto ou subtipo (1.660 linhas nas 1.428 transações de 2025), e a transação sem
  objetos (três na série) fica com uma linha, sem os campos do objeto: o JSON sai na mesma forma. Os
  números vêm com ponto decimal. O CSV deixa de fora o ato e a árvore do órgão (supridos), as listas e
  a publicação no boletim (atos) e as datas (empenhos).
- A hora do processamento dos atos difere: ``2026-12-23 10:00:03`` no JSON e ``2026-12-23T22:00:03``
  no CSV, o que sugere que o JSON a escreve em 12 horas. Sai como a API a manda.
"""

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..schemas.senado_supridos import (
    InputSenadoSupridos,
    OutputSenadoSupridos,
    OutputSenadoSupridosAtos,
    OutputSenadoSupridosEmpenhos,
    OutputSenadoSupridosMovimentacoes,
    OutputSenadoSupridosTransacoes,
)


class ScraperSenadoSupridos(SenadoAdmAPIScraper):
    """Supridos de um ano, um por ato de concessão."""

    nome = "SENADO_SUPRIDOS"
    schema_entrada = InputSenadoSupridos
    schema_saida = OutputSenadoSupridos
    registros = ()
    rotas = {"ano": Rota("/v1/supridos/{id}", formatos={"csv": "/v1/supridos/{id}/csv"})}
    colunas_csv = {
        "CODIGO": "codigo",
        "NOME": "nome",
        "CODIGO_ORGAO": "orgao_codigo",
        "ORGAO": "orgao_nome",
        "ORGAO_SIGLA": "orgao_sigla",
    }


class ScraperSenadoSupridosAtos(SenadoAdmAPIScraper):
    """Atos de concessão de suprimento de fundos de um ano."""

    nome = "SENADO_SUPRIDOS_ATOS"
    schema_entrada = InputSenadoSupridos
    schema_saida = OutputSenadoSupridosAtos
    registros = ()
    rotas = {
        "ano": Rota("/v1/supridos/atosConcessao/{id}", formatos={"csv": "/v1/supridos/atosConcessao/{id}/csv"}),
    }
    # O CSV escreve "PRAZO APLICACAI".
    colunas_csv = {
        "CODIGO SUPRIDO": "codigo_suprido",
        "DATA": "data",
        "CODIGO": "codigo_ato_concessao",
        "MATRICULA_SOLICITANTE": "matricula_solicitante",
        "NUMERO_PROCESSO": "numero_processo",
        "VALOR_TOTAL_ELEMENTO_DESPESA": "valor_total_elementos_despesa",
        "VALOR_TOTAL_EMPENHOS": "valor_total_empenhos",
        "VALOR_TOTAL_TRANSACOES": "valor_total_transacoes",
        "VALOR_TOTAL_MOVIMENTACOES": "valor_total_movimentacoes",
        "DATA PROCESSAMENTO": "data_processamento",
        "PRAZO APLICACAI": "prazo_aplicacao",
        "PRAZO COMPROVACAO": "prazo_comprovacao",
        "DATA APLICACAO": "data_aplicacao",
        "DATA COMPROVACAO": "data_comprovacao",
        "REGIME_ESPECIAL": "regime_especial",
    }


class ScraperSenadoSupridosEmpenhos(SenadoAdmAPIScraper):
    """Empenhos dos atos de concessão de um ano."""

    nome = "SENADO_SUPRIDOS_EMPENHOS"
    schema_entrada = InputSenadoSupridos
    schema_saida = OutputSenadoSupridosEmpenhos
    registros = ()
    rotas = {"ano": Rota("/v1/supridos/empenhos/{id}", formatos={"csv": "/v1/supridos/empenhos/{id}/csv"})}
    colunas_csv = {
        "CODIGO ATO CONCESSAO": "codigo_ato_concessao",
        "NUMERO": "numero",
        "RUBRICA": "rubrica",
        "DESCRICAO": "descricao",
        "VALOR CONCEDIDO": "valor_concedido",
        "VALOR EXECUTADO": "valor_executado",
    }


# As colunas do CSV comuns às transações e às movimentações.
_COMPRA_CSV = {
    "ATO_CONCESSAO": "codigo_ato_concessao",
    "ID": "id",
    "TIPO_INSCRICAO": "tipo_inscricao",
    "INSCRICAO": "inscricao",
    "FORNECEDOR": "fornecedor",
    "VALOR": "valor",
    "NUMERO": "numero",
    "TIPO": "tipo",
    "RUBRICAS": "rubricas",
    "DATA": "data",
    "DATA_PROCESSAMENTO": "data_processamento",
}


class ScraperSenadoSupridosTransacoes(SenadoAdmAPIScraper):
    """Transações dos atos de concessão de um ano, um objeto comprado por linha."""

    nome = "SENADO_SUPRIDOS_TRANSACOES"
    schema_entrada = InputSenadoSupridos
    schema_saida = OutputSenadoSupridosTransacoes
    registros = ()
    explodir = ("objetos", None)
    prefixo_do_item = "objeto"
    rotas = {"ano": Rota("/v1/supridos/transacoes/{id}", formatos={"csv": "/v1/supridos/transacoes/{id}/csv"})}
    colunas_csv = {
        **_COMPRA_CSV,
        "TIPO_INSCRICAO_TEMP": "tipo_inscricao_temp",
        "ID_OBJ_TRANSACAO": "objeto_id",
        "DESCRICAO_OBJETO": "objeto_descricao_objeto",
        "DESCRICAO_TIPO_DESPESA": "objeto_descricao_tipo_despesa",
        "DESCRICAO_SUB_TIPO": "objeto_descricao_subtipo_despesa",
        "QUANTIDADE": "objeto_quantidade",
        "VALOR_UNITARIO": "objeto_valor_unitario",
        "VALOR_TOTAL": "objeto_valor_total",
        "RUBRICA": "objeto_rubrica",
    }


class ScraperSenadoSupridosMovimentacoes(SenadoAdmAPIScraper):
    """Movimentações dos atos de concessão de um ano (até 2019), um subtipo de despesa por linha."""

    nome = "SENADO_SUPRIDOS_MOVIMENTACOES"
    schema_entrada = InputSenadoSupridos
    schema_saida = OutputSenadoSupridosMovimentacoes
    registros = ()
    explodir = ("subTipos", None)
    prefixo_do_item = "subtipo"
    rotas = {
        "ano": Rota("/v1/supridos/movimentacoes/{id}", formatos={"csv": "/v1/supridos/movimentacoes/{id}/csv"}),
    }
    colunas_csv = {
        **_COMPRA_CSV,
        "ID_SUBTIPO": "subtipo_id",
        "DESCRICAO_TIPO_DESPESA": "subtipo_descricao_tipo_despesa",
        "DESCRICAO_SUB_TIPO": "subtipo_descricao_subtipo_despesa",
        "VALOR_SUBTIPO": "subtipo_valor",
        "RUBRICA_SUBTIPO": "subtipo_rubrica",
    }
