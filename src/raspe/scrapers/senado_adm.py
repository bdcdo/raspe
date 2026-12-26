"""Gastos, benefícios e gabinetes dos senadores na API de Dados Abertos Administrativos do Senado.

Seis tabelas:

- ``raspe.senado_ceaps()``: as despesas da cota parlamentar (CEAPS) de um ano, uma por linha.
- ``raspe.senado_recursos_utilizados()``: o resumo anual dos recursos de um senador em
  exercício (cota, gastos fora dela, benefícios e pessoal).
- ``raspe.senado_auxilio_moradia()``: quem recebe auxílio-moradia e quem ocupa imóvel funcional.
- ``raspe.senado_escritorios_apoio()``: os escritórios de apoio dos senadores nos estados.
- ``raspe.senado_gabinetes()``: o gabinete de cada senador em exercício (contato e chefe de
  gabinete), com o mandato e a data de nascimento.
- ``raspe.senado_quantitativos_senadores()``: quantos senadores e ex-senadores constam da folha
  de pagamento, por data.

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
- Os gabinetes são os dos 81 senadores em exercício, os mesmos códigos de ``/senador/lista/atual``
  da API legislativa, sem filtro nem paginação e sem campo nulo (sem fax, vem ``-``). O
  ``/v2/senadores`` (``formato="hal"``) traz os mesmos 81 registros, iguais campo a campo, mais
  oito links por senador. O código de quem não está em exercício responde 404 sem corpo, como o
  código inexistente, e sai vazio (visto em 71 titulares e suplentes de ``/senador/afastados``).
  O CSV de ``/v1/senadores?formato=csv``, igual ao JSON (81 linhas, 13 campos), não é usado.
- Os quantitativos vêm inteiros: 13 datas, de quatro em quatro meses, de 2017-12-01 a
  2021-12-01, e nada depois. Contam a folha de pagamento, e não as cadeiras: os ocupados vão de
  81 a 90. O CSV traz as mesmas 13 linhas e os mesmos 9 campos, em outra ordem.
"""

from typing import Any

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..exceptions import APIError
from ..schemas.senado_adm import (
    InputSenadoAdmSemFiltro,
    InputSenadoAdmSoFormato,
    InputSenadoCeaps,
    InputSenadoGabinetes,
    InputSenadoRecursosUtilizados,
    OutputSenadoAuxilioMoradia,
    OutputSenadoCeaps,
    OutputSenadoEscritoriosApoio,
    OutputSenadoGabinetes,
    OutputSenadoQuantitativosSenadores,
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


class ScraperSenadoGabinetes(SenadoAdmAPIScraper):
    """Gabinete, contato e mandato dos senadores em exercício, em JSON ou em HAL (com os links de cada um)."""

    nome = "SENADO_GABINETES"
    schema_entrada = InputSenadoGabinetes
    schema_saida = OutputSenadoGabinetes
    rotas = {
        None: Rota("/v1/senadores", formatos={"hal": "/v2/senadores"}),
        "id_senador": Rota("/v1/senadores/{id}"),
    }

    # Coluna do schema -> nome do link no HAL: ``link_perfil_legis`` -> ``perfil-legis``.
    _LINKS = {
        coluna: coluna.removeprefix("link_").replace("_", "-")
        for coluna in OutputSenadoGabinetes.colunas() if coluna.startswith("link_")
    }

    def _registros_de(self, corpo: Any) -> tuple[str, ...]:
        """Os registros ficam em ``data``; no HAL, em ``_embedded``.

        Args:
            corpo: Resposta decodificada.

        Returns:
            tuple[str, ...]: As chaves até os senadores.
        """
        if self._formato == "hal" or (isinstance(corpo, dict) and "_embedded" in corpo):
            return ("_embedded", "senadorDtoList")
        return self.registros

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os senadores da resposta; no HAL, com o endereço de cada link na coluna dele.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por senador. O link que o schema não declara fica de fora.

        Raises:
            APIError: Se a resposta não trouxer os senadores, ou se faltar a um deles, no HAL, o endereço de um link
                declarado: a API mudou o formato, e a coluna sairia nula sem aviso.
        """
        itens = super()._itens(corpo)
        if self._registros_de(corpo) == self.registros:
            return itens
        try:
            return [
                {**item, **{coluna: item["_links"][nome]["href"] for coluna, nome in self._LINKS.items()}}
                for item in itens
            ]
        except (KeyError, TypeError) as erro:
            raise APIError(
                f"{self.nome_buscador}: um senador de {self._url} não traz em '_links' o endereço ('href') de cada um "
                f"de {list(self._LINKS.values())}, e a coleta parou ({erro!r})."
            ) from erro


class ScraperSenadoQuantitativosSenadores(SenadoAdmAPIScraper):
    """Senadores, ex-senadores aposentados e pensões na folha de pagamento do Senado, por data."""

    nome = "SENADO_QUANTITATIVOS_SENADORES"
    schema_entrada = InputSenadoAdmSoFormato
    schema_saida = OutputSenadoQuantitativosSenadores
    registros = ()
    rotas = {
        None: Rota(
            "/v1/senadores/quantitativos/senadores",
            formatos={"csv": "/v1/senadores/quantitativos/senadores/csv"},
        ),
    }
    colunas_csv = {coluna.upper(): coluna for coluna in OutputSenadoQuantitativosSenadores.colunas()}
