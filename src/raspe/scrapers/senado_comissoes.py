"""Comissões e demais colegiados do Senado e do Congresso pela API oficial de Dados Abertos.

Quatro tabelas, que se cruzam pelo código do colegiado (``codigo`` na lista,
``id_colegiado`` nas demais):

- ``raspe.senado_comissoes()``: os colegiados em atividade, do Senado e do Congresso;
- ``raspe.senado_comissoes_detalhes()``: cada colegiado, com cargos, eventos e a
  composição por bloco em listas;
- ``raspe.senado_comissoes_membros()``: a composição atual de um colegiado, do Senado ou do
  Congresso;
- ``raspe.senado_comissoes_mistas_membros()``: quem foi membro de uma comissão do
  Congresso num período, com o início e o fim de cada vaga.

Regras da API, vistas ao vivo em 2026-12-24:

- ``/comissao/lista/colegiados`` traz os 219 colegiados em atividade (77 do Senado, 142
  do Congresso), de todos os tipos: comissões, subcomissões, conselhos, frentes e
  grupos parlamentares, comissões de medida provisória. As listas por tipo e as
  composições prontas estão em :mod:`raspe.scrapers.senado_composicoes`.
- ``/comissao/{codigo}`` não tem os detalhes de 23 desses colegiados (subcomissões
  da CMO, Plenários e outros): devolve 200 só com os metadados, como o código
  inexistente, e a tabela sai vazia. ``Requerimentos`` veio vazio em todos e fica de fora.
- ``/composicao/comissao/{codigo}`` traz a composição atual, com ``ativas=S`` (sem o
  parâmetro, 400; com ``N``, os mesmos membros). Vale para colegiados das duas Casas:
  131 dos 219 têm membros (as comissões de MP, a CMO, frentes e grupos do Congresso
  entre eles); os outros, como os Plenários, saem vazios. A comissão encerrada traz a
  última composição (18 membros na CPI da Pandemia, 2441). A vaga sem ninguém vem como
  membro ``VAGO``, sem código (43 das 3.689 vagas), mas nem sempre: na CAE, a
  ``/composicao/lista/permanente`` mostra duas vagas vazias que aqui não vêm.
- ``/composicao/comissao/resumida/mista/{codigo}/{dataInicio}/{dataFim}`` traz quem teve
  vaga no período, com início e fim, só das comissões mistas permanentes (CCAI, CMO e
  afins; 786 vagas de 2023 a 2026, todas com código) e só da legislatura atual: na CCAI,
  o período de 2019-02-01 a 2023-01-31 sai vazio, e o de 2022 a 2023 traz os mesmos 14
  membros que o de 2023-02-01 em diante. Não há limite de tamanho de período. A
  composição de hoje é a do período de hoje.

Exemplo:
    >>> import raspe
    >>> comissoes = raspe.senado_comissoes().raspar()
    >>> membros = raspe.senado_comissoes_membros().raspar(id_colegiado=[34, 38])
"""

from ..api_scraper import AAAAMMDD, Rota, SenadoAPIScraper
from ..schemas.senado_comissoes import (
    InputSenadoComissoes,
    InputSenadoComissoesMistasMembros,
    InputSenadoPorColegiado,
    OutputSenadoComissoes,
    OutputSenadoComissoesDetalhes,
    OutputSenadoComissoesMembros,
    OutputSenadoComissoesMistasMembros,
)

#: O caminho até os colegiados, comum às rotas de comissão e às de composição.
COLEGIADOS = ("*", "Colegiados", "Colegiado")


def com_subcolegiados(campo: str, item: str, listas: dict[str, str]) -> dict[str, str]:
    """As ``listas`` de um colegiado e as mesmas dentro de cada subcolegiado, que vem em ``campo`` > ``item``."""
    return {campo: item, **listas, **{f"{campo}.{caminho}": chave for caminho, chave in listas.items()}}


class ScraperSenadoComissoes(SenadoAPIScraper):
    """Colegiados em atividade no Senado e no Congresso (``/comissao/lista/colegiados``)."""

    nome = "SENADO_COMISSOES"
    schema_entrada = InputSenadoComissoes
    schema_saida = OutputSenadoComissoes
    registros = COLEGIADOS
    rotas = {None: Rota("/comissao/lista/colegiados")}


# As coleções de um colegiado no detalhe, com as de dentro dos blocos e das prorrogações.
LISTAS_DO_COLEGIADO = {
    "Cargos": "Cargo", "Eventos": "Evento", "EventosProrrogacao": "Prorrogacao",
    "EventosProrrogacao.Eventos": "Evento", "ObservacoesVaga": "ObservacaoVaga",
    "ObservacoesComissao": "ObservacaoComissao", "MembrosBlocoSF": "PartidoBloco",
    "MembrosBlocoSF.MembrosSF": "Membro", "MembrosBlocoSF.PartidosBloco": "Partidos", "MembrosBlocoCD": "Membro",
    "MembrosBlocoCD.MembrosCD": "Membro",
}


class ScraperSenadoComissoesDetalhes(SenadoAPIScraper):
    """Detalhes de colegiados (``/comissao/{codigo}``), uma linha por colegiado.

    Cargos, eventos, prorrogações, observações, subcomissões e a composição por bloco
    (``membros_bloco_sf``, ``membros_bloco_cd``) ficam em listas, sempre listas, também as de
    dentro delas (os membros e os partidos de cada bloco, as coleções de cada subcomissão).
    """

    nome = "SENADO_COMISSOES_DETALHES"
    schema_entrada = InputSenadoPorColegiado
    schema_saida = OutputSenadoComissoesDetalhes
    registros = COLEGIADOS
    listas = com_subcolegiados("SubComissao", "Colegiado", LISTAS_DO_COLEGIADO)
    rotas = {'id_colegiado': Rota("/comissao/{id}")}


class ScraperSenadoComissoesMembros(SenadoAPIScraper):
    """Composição atual de colegiados (``/composicao/comissao/{codigo}``), uma vaga por linha."""

    nome = "SENADO_COMISSOES_MEMBROS"
    schema_entrada = InputSenadoPorColegiado
    schema_saida = OutputSenadoComissoesMembros
    registros = ("*", "ComposicaoComissao", "Membros", "Membro")
    rotas = {'id_colegiado': Rota("/composicao/comissao/{id}", fixos={'ativas': 'S'})}


class ScraperSenadoComissoesMistasMembros(SenadoAPIScraper):
    """Membros de comissões mistas num período da legislatura atual (``/composicao/comissao/resumida/mista``)."""

    nome = "SENADO_COMISSOES_MISTAS_MEMBROS"
    schema_entrada = InputSenadoComissoesMistasMembros
    schema_saida = OutputSenadoComissoesMistasMembros
    # A raiz interna tem cedilha na API: "ComposiçãoComissaoMista".
    registros = ("*", "ComposiçãoComissaoMista", "Membros", "Membro")
    rotas = {
        'id_colegiado': Rota(
            "/composicao/comissao/resumida/mista/{id}/{data_inicio}/{data_fim}", formato_data=AAAAMMDD
        ),
    }
