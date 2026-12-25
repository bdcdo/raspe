"""Gastos e benefícios dos senadores na API de Dados Abertos Administrativos do Senado.

Quatro tabelas:

- ``raspe.senado_ceaps()``: as despesas da cota parlamentar (CEAPS) de um ano, uma por linha.
- ``raspe.senado_recursos_utilizados()``: o resumo anual dos recursos de um senador em
  exercício (cota, gastos fora dela, benefícios e pessoal).
- ``raspe.senado_auxilio_moradia()``: quem recebe auxílio-moradia e quem ocupa imóvel funcional.
- ``raspe.senado_escritorios_apoio()``: os escritórios de apoio dos senadores nos estados.

Regras da API, vistas em 2026-12-24:

- A CEAPS vem por ano, inteira (cerca de 10 MB e 24 mil despesas por ano recente). A série
  começa em 2008, que traz só o tipo de despesa e o valor; o ano sem despesas responde 404
  sem corpo e sai vazio. Com ``formato="csv"``, vem do CSV da API (``/csv``), com as mesmas
  despesas e os mesmos campos (as 23.937 de 2025) em 6,5 MB, e o valor com vírgula decimal.
- O CPF do fornecedor pessoa física vem com os dígitos do meio ocultos (``123.***.***-45``).
- Os recursos utilizados só valem para senador em exercício: o código de outro senador
  responde 404 com a explicação, e a tabela levanta ``APIError``. Sem ``ano``, vem o ano corrente.
- O auxílio-moradia e os escritórios de apoio vêm inteiros, sem filtro, e sem o código do
  senador: cruzam com as demais tabelas pelo nome.
"""

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..schemas.senado_adm import (
    InputSenadoAdmSemFiltro,
    InputSenadoCeaps,
    InputSenadoRecursosUtilizados,
    OutputSenadoAuxilioMoradia,
    OutputSenadoCeaps,
    OutputSenadoEscritoriosApoio,
    OutputSenadoRecursosUtilizados,
)


class ScraperSenadoCeaps(SenadoAdmAPIScraper):
    """Despesas da cota parlamentar dos senadores num ano."""

    nome = "SENADO_CEAPS"
    schema_entrada = InputSenadoCeaps
    schema_saida = OutputSenadoCeaps
    registros = ()
    rotas = {
        "ano": Rota("/v1/senadores/despesas_ceaps/{id}", formatos={"csv": "/v1/senadores/despesas_ceaps/{id}/csv"}),
    }
    colunas_csv = {
        "ID": "id",
        "MÊS": "mes",
        "COD_SENADOR": "cod_senador",
        "NOME_SENADOR": "nome_senador",
        "TIPO_DESPESA": "tipo_despesa",
        "TIPO_DOCUMENTO": "tipo_documento",
        "CPF_CNPJ_FORNECEDOR": "cpf_cnpj",
        "NOME_FORNECEDOR": "fornecedor",
        "DOCUMENTO": "documento",
        "DATA": "data",
        "DETALHAMENTO": "detalhamento",
        "VALOR_REEMBOLSADO": "valor_reembolsado",
    }


class ScraperSenadoRecursosUtilizados(SenadoAdmAPIScraper):
    """Resumo anual dos recursos usados por um senador em exercício."""

    nome = "SENADO_RECURSOS_UTILIZADOS"
    schema_entrada = InputSenadoRecursosUtilizados
    schema_saida = OutputSenadoRecursosUtilizados
    rotas = {"id_senador": Rota("/v1/senadores/{id}/recursos-utilizados", filtros={"ano": "ano"})}


class ScraperSenadoAuxilioMoradia(SenadoAdmAPIScraper):
    """Auxílio-moradia e imóveis funcionais dos senadores."""

    nome = "SENADO_AUXILIO_MORADIA"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoAuxilioMoradia
    rotas = {None: Rota("/v1/senadores/auxilio-moradia-imoveis-funcionais")}


class ScraperSenadoEscritoriosApoio(SenadoAdmAPIScraper):
    """Escritórios de apoio dos senadores nos estados."""

    nome = "SENADO_ESCRITORIOS_APOIO"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoEscritoriosApoio
    rotas = {None: Rota("/v1/senadores/escritorios-apoio")}
