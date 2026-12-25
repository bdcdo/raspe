"""O que cada contratação do Senado traz por id, na API de Dados Abertos Administrativos.

Dez tabelas:

- ``raspe.senado_contratacoes_itens()``, ``raspe.senado_contratacoes_garantias()`` e
  ``raspe.senado_contratacoes_pagamentos()``: por contratação (``id_contratacao``), que é um
  contrato, uma ata de registro de preços ou uma nota de empenho.
- ``raspe.senado_contratacoes_pagamentos_documentos()`` e
  ``raspe.senado_contratacoes_pagamentos_empenhos()``: por pagamento (``id_pagamento``).
- ``raspe.senado_contratos_aditivos()``, ``raspe.senado_atas_acionamentos()`` e
  ``raspe.senado_licitacoes_detalhamentos()``: por contrato, ata e licitação.
- ``raspe.senado_terceirizados()`` e ``raspe.senado_menores_aprendizes()``: as listas de pessoal
  terceirizado, inteiras (a primeira também por contrato).

Regras da API, vistas em 2026-12-24 nos 2.421 contratos, nas 713 atas e nas 4.129 notas de
empenho das listas (os itens e as garantias das notas, numa amostra de 689):

- Os três tipos repetem números entre si (71 atas têm o id de um contrato, que é outro), e por
  isso o id leva o tipo: ``contratos/9373``, ``atas_registro_preco/423``, ``notas_empenho/7593``.
- A contratação sem registros responde 404 sem corpo, como o id inexistente, ou a lista vazia:
  as duas saem sem linhas, e a API não as distingue.
- A lista de contratos inclui 114 atas com o id somado a 10.000.000. Com esse id, nenhuma rota
  daqui acha nada: o raspe o recusa e aponta o id da ata.
- Itens: 508 contratos, todas as atas e 666 das 689 notas. A ``data_atualizacao`` é o dia da consulta.
- Garantias: 377, em 159 contratos; nenhuma ata nem nota da amostra tem. Aditivos: 1.143, em 363
  contratos. Acionamentos: 3.034, em 624 atas.
- Em sete contratos (6244, 6245, 6246, 6446, 6447, 6448 e 7251), parte dos aditivos sai em duas linhas
  iguais. Em seis deles, a API tem dois registros do mesmo aditivo, com ``id`` e valor próprios, e
  repete um só, que muda de um dia para o outro: o aditivo 2 do 6245 veio com 57.240,00 em 24/12/2026
  e sem valor em 25/12/2026. As linhas saem como a API as manda, com um aviso.
- Pagamentos: só seis contratos têm (2412, 3729, 3734, 3740, 3842 e 3931), 741 ao todo; nenhuma
  ata nem nota. O campo ``documentos_fiscais`` de cada pagamento traz os documentos da contratação
  inteira, iguais em todos (220 em cada um dos 119 pagamentos do 3931); os do pagamento estão na
  rota própria. Parte dos pagamentos não tem empenho (404) ou documento.
- O detalhamento avulso (``/detalhamentos/{id_detalhamento}``) é igual ao da lista da licitação, e
  só responde sob a licitação dele. Dos 2.786 processos de licitação, 429 não têm nenhum.
- Terceirizados: 3.278, em 42 contratos, a soma exata dos contratos um a um. Todos ``Ativo``: com
  ``SUBSTITUTO``, a lista vem vazia, e com ``TODOS`` ou sem o filtro, igual à de ``ATIVO``. A lista
  completa ignora o filtro. O ``id`` é o do item do contrato (316 distintos), e não o da pessoa.
- Menores aprendizes: 89. A API oculta os dígitos do meio do CPF nas duas listas.
- Os valores em reais vêm como texto com vírgula decimal (``"1.915,00"``), no JSON e no CSV.

O CSV (``formato="csv"``) traz as mesmas linhas do JSON, na mesma ordem (comparados nas duas
listas de pessoal inteiras e em 176 contratações). Ele não traz a ``data_atualizacao`` dos itens nem
os dados da licitação nos detalhamentos (só o número). O dos aditivos traz a data de atualização
sem o nome dela no cabeçalho. O dos pagamentos só traz o cabeçalho, mesmo nos seis contratos que
os têm e com qualquer parâmetro testado (ano, período, página, id do pagamento; visto em
2026-12-25): ``senado_contratacoes_pagamentos()`` avisa quando ele vem sem linhas.

Exemplo:
    >>> import raspe
    >>> itens = raspe.senado_contratacoes_itens().raspar(id_contratacao=["contratos/9373", "notas_empenho/7593"])
"""

import warnings
from typing import Any

import pandas as pd

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..schemas.senado_adm import InputSenadoAdmSoFormato
from ..schemas.senado_contratacoes_detalhes import (
    InputSenadoAtasAcionamentos,
    InputSenadoContratacoesPagamentos,
    InputSenadoContratosAditivos,
    InputSenadoLicitacoesDetalhamentos,
    InputSenadoPorContratacao,
    InputSenadoPorPagamento,
    InputSenadoTerceirizados,
    OutputSenadoAtasAcionamentos,
    OutputSenadoContratacoesGarantias,
    OutputSenadoContratacoesItens,
    OutputSenadoContratacoesPagamentos,
    OutputSenadoContratacoesPagamentosDocumentos,
    OutputSenadoContratacoesPagamentosEmpenhos,
    OutputSenadoContratosAditivos,
    OutputSenadoLicitacoesDetalhamentos,
    OutputSenadoMenoresAprendizes,
    OutputSenadoTerceirizados,
)
from ..utils import nivel_de_pilha_fora_do_pacote

_CONTRATACAO = r"(?P<tipo>contratos|atas_registro_preco|notas_empenho)/(?P<numero>[1-9][0-9]*)"
_PAGAMENTO = _CONTRATACAO + r"/(?P<pagamento>[1-9][0-9]*)"


def _rota(caminho: str, padrao_id: str | None = None, filtros: dict[str, str] | None = None) -> Rota:
    """Rota de ``/v1/contratacoes`` com a gêmea em CSV, que é o mesmo caminho com ``/csv`` no fim."""
    caminho = f"/v1/contratacoes{caminho}"
    return Rota(caminho, padrao_id=padrao_id, filtros=filtros or {}, formatos={"csv": f"{caminho}/csv"})


class ScraperSenadoContratacoesItens(SenadoAdmAPIScraper):
    """Itens de uma contratação."""

    nome = "SENADO_CONTRATACOES_ITENS"
    schema_entrada = InputSenadoPorContratacao
    schema_saida = OutputSenadoContratacoesItens
    registros = ()
    rotas = {"id_contratacao": _rota("/{tipo}/{numero}/itens", _CONTRATACAO)}
    colunas_csv = {"CODIGO": "id", "NUMERO": "numero", "DESCRICAO": "descricao", "QUANTIDADE": "quantidade"}


class ScraperSenadoContratacoesGarantias(SenadoAdmAPIScraper):
    """Garantias de uma contratação."""

    nome = "SENADO_CONTRATACOES_GARANTIAS"
    schema_entrada = InputSenadoPorContratacao
    schema_saida = OutputSenadoContratacoesGarantias
    registros = ()
    rotas = {"id_contratacao": _rota("/{tipo}/{numero}/garantias", _CONTRATACAO)}
    colunas_csv = {"CODIGO": "id", "TIPO": "tipo", "VALOR": "valor", "DATA_VENCIMENTO": "data_vencimento"}


class ScraperSenadoContratacoesPagamentos(SenadoAdmAPIScraper):
    """Pagamentos de uma contratação. O CSV da API só traz o cabeçalho, mesmo onde o JSON traz pagamentos."""

    nome = "SENADO_CONTRATACOES_PAGAMENTOS"
    schema_entrada = InputSenadoContratacoesPagamentos
    schema_saida = OutputSenadoContratacoesPagamentos
    registros = ()
    rotas = {"id_contratacao": _rota("/{tipo}/{numero}/pagamentos", _CONTRATACAO)}
    colunas_csv = {
        "CODIGO": "id",
        "DESCRICAO_DESPESA": "descricao_despesa",
        "OBSERVACAO": "observacao",
        "VALOR_COBRADO": "valor_cobrado",
        "MULTA": "multa",
        "GLOSA": "glosa",
    }

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa quando o CSV de alguma contratação pedida vem sem linhas.

        Warns:
            UserWarning: O CSV sem linhas não diz se a contratação tem pagamentos.
        """
        pedidos = parametros["id_contratacao"]
        pedidos = pedidos if isinstance(pedidos, list) else [pedidos]
        if parametros["formato"] == "csv" and set(pedidos) - set(resultado["id_contratacao"]):
            warnings.warn(
                f"{self.nome_buscador}: o CSV dos pagamentos veio sem linhas, e isso não quer dizer que a contratação "
                "não tenha pagamentos: a API só devolve o cabeçalho, mesmo onde o JSON os traz (visto em 25/12/2026). "
                "Use formato='json' para conferir.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )


class ScraperSenadoContratacoesPagamentosDocumentos(SenadoAdmAPIScraper):
    """Documentos fiscais de um pagamento."""

    nome = "SENADO_CONTRATACOES_PAGAMENTOS_DOCUMENTOS"
    schema_entrada = InputSenadoPorPagamento
    schema_saida = OutputSenadoContratacoesPagamentosDocumentos
    registros = ()
    rotas = {"id_pagamento": _rota("/{tipo}/{numero}/pagamentos/{pagamento}/documentos_fiscais", _PAGAMENTO)}
    colunas_csv = {
        "CODIGO": "id",
        "NUMERO": "numero",
        "DATA_EMISSAO": "data_emissao",
        "DATA_VENCIMENTO": "data_vencimento",
    }


class ScraperSenadoContratacoesPagamentosEmpenhos(SenadoAdmAPIScraper):
    """Empenhos de um pagamento."""

    nome = "SENADO_CONTRATACOES_PAGAMENTOS_EMPENHOS"
    schema_entrada = InputSenadoPorPagamento
    schema_saida = OutputSenadoContratacoesPagamentosEmpenhos
    registros = ()
    rotas = {"id_pagamento": _rota("/{tipo}/{numero}/pagamentos/{pagamento}/empenhos", _PAGAMENTO)}
    colunas_csv = {
        "ID": "id",
        "NATUREZA_DESPESA": "natureza_despesa",
        "VALOR_EMPENHADO": "valor_empenhado",
        "VALOR_LIQUIDADO": "valor_liquidado",
        "SALDO": "saldo",
    }


class ScraperSenadoContratosAditivos(SenadoAdmAPIScraper):
    """Termos aditivos de um contrato."""

    nome = "SENADO_CONTRATOS_ADITIVOS"
    schema_entrada = InputSenadoContratosAditivos
    schema_saida = OutputSenadoContratosAditivos
    registros = ()
    rotas = {"id_contrato": _rota("/contratos/{id}/aditivos")}
    colunas_csv = {
        "CODIGO": "id",
        "NUMERO": "numero",
        "VALOR": "valor",
        "DATA_ASSINATURA": "data_assinatura",
        "DATA_PUBLICACAO": "data_publicacao",
        # O último valor da linha não tem nome no cabeçalho.
        "": "data_atualizacao",
    }

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa quando a API traz mais de um registro do mesmo aditivo, pelo contrato e pelo número.

        Warns:
            UserWarning: As linhas saem como vieram, e a soma dos valores as contaria em dobro.
        """
        repetidos = resultado.loc[resultado.duplicated(["id_contrato", "numero"]), "id_contrato"]
        if not repetidos.empty:
            warnings.warn(
                f"{self.nome_buscador}: a API trouxe mais de um registro do mesmo aditivo nos contratos "
                f"{sorted(map(int, repetidos.unique()))}. As linhas saem como vieram: tire a repetição antes de somar "
                "os valores e confira esses contratos em outra fonte, porque o registro que a API mostra pode mudar "
                "de um dia para o outro (visto em 24 e 25/12/2026).",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )


class ScraperSenadoAtasAcionamentos(SenadoAdmAPIScraper):
    """Acionamentos de uma ata de registro de preços."""

    nome = "SENADO_ATAS_ACIONAMENTOS"
    schema_entrada = InputSenadoAtasAcionamentos
    schema_saida = OutputSenadoAtasAcionamentos
    registros = ()
    rotas = {"id_ata": _rota("/atas_registro_preco/{id}/acionamentos")}
    colunas_csv = {"CODIGO": "id", "NUMERO": "numero", "OBJETO": "objeto"}


class ScraperSenadoLicitacoesDetalhamentos(SenadoAdmAPIScraper):
    """Detalhamentos (comunicados, atas e esclarecimentos) de uma licitação.

    O campo ``detalhamentos`` da licitação aninhada fica de fora: vem sempre vazio (visto nos
    7.884 detalhamentos da lista de licitações).
    """

    nome = "SENADO_LICITACOES_DETALHAMENTOS"
    schema_entrada = InputSenadoLicitacoesDetalhamentos
    schema_saida = OutputSenadoLicitacoesDetalhamentos
    registros = ()
    rotas = {
        "id_licitacao": _rota("/licitacoes/{id}/detalhamentos"),
        "id_detalhamento": Rota(
            "/v1/contratacoes/licitacoes/{licitacao}/detalhamentos/{detalhamento}",
            padrao_id=r"(?P<licitacao>[1-9][0-9]*)/(?P<detalhamento>[1-9][0-9]*)",
        ),
    }
    colunas_csv = {
        "CODIGO": "id",
        "NUMERO_LICITACAO": "licitacao_numero",
        "TIPO": "tipo",
        "DESCRICAO": "descricao",
        "CRIACAO": "criacao",
        # O cabeçalho diz EDITAL, mas o valor é o endereço do documento (``link`` no JSON).
        "EDITAL": "link",
    }


class ScraperSenadoTerceirizados(SenadoAdmAPIScraper):
    """Terceirizados do Senado, todos ou os de um contrato."""

    nome = "SENADO_TERCEIRIZADOS"
    schema_entrada = InputSenadoTerceirizados
    schema_saida = OutputSenadoTerceirizados
    registros = ()
    rotas = {
        None: _rota("/terceirizados"),
        "id_contrato": _rota("/contratos/terceirizados/{id}", filtros={"situacao": "situacaoTerceirizadoParam"}),
    }
    colunas_csv = {
        "CODIGO": "id",
        "CPF": "cpf",
        "NOME": "nome",
        "SITUACAO": "situacao",
        "EMPRESA": "empresa",
        "SIGLA LOTAÇÃO": "lotacao_sigla",
        "NOME LOTAÇÃO": "lotacao_nome",
        "CODIGO CONTRATO": "cod_contrato",
        "NUMERO CONTRATO": "numero_contrato",
        "CODIGO ITEM CONTRATO": "cod_item",
    }


class ScraperSenadoMenoresAprendizes(SenadoAdmAPIScraper):
    """Menores aprendizes do Senado."""

    nome = "SENADO_MENORES_APRENDIZES"
    schema_entrada = InputSenadoAdmSoFormato
    schema_saida = OutputSenadoMenoresAprendizes
    registros = ()
    rotas = {None: _rota("/menores_aprendizes")}
    colunas_csv = {
        "NOME": "nome",
        "CPF": "cpf",
        "SITUACAO": "situacao",
        "EMPRESA": "fornecedor",
        "ORGAO_SIGLA": "orgao_sigla",
        "ORGAO_NOME": "orgao_nome",
    }
