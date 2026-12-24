"""Comissões e demais colegiados do Senado e do Congresso pela API oficial de Dados Abertos.

Quatro tabelas, que se cruzam pelo código do colegiado (``codigo`` na lista,
``id_colegiado`` nas demais):

- ``raspe.senado_comissoes()``: os colegiados em atividade, do Senado e do Congresso;
- ``raspe.senado_comissoes_detalhes()``: cada colegiado, com cargos, eventos e a
  composição por bloco em listas;
- ``raspe.senado_comissoes_membros()``: a composição atual de uma comissão do Senado;
- ``raspe.senado_comissoes_mistas_membros()``: quem foi membro de uma comissão do
  Congresso num período, com o início e o fim de cada vaga.

Regras da API, vistas ao vivo em 2026-12-24:

- ``/comissao/lista/colegiados`` traz os 219 colegiados em atividade (77 do Senado, 142
  do Congresso), de todos os tipos: comissões, subcomissões, conselhos, frentes e
  grupos parlamentares, comissões de medida provisória. ``/comissao/lista/{tipo}``
  traz um subconjunto deles e fica de fora (ver ``EXCLUIDOS`` no teste de cobertura).
- ``/comissao/{codigo}`` não tem os detalhes de 23 desses colegiados (subcomissões
  da CMO, Plenários e outros): devolve 200 só com os metadados, como o código
  inexistente, e a tabela sai vazia. ``Requerimentos`` veio vazio em todos e fica de fora.
- ``/composicao/comissao/{codigo}`` só traz a composição atual das comissões do
  Senado, com ``ativas=S`` (sem o parâmetro, 400; com ``N``, os mesmos membros). A vaga
  sem ninguém vem como membro ``VAGO``, sem código (17 das 808 vagas).
- ``/composicao/comissao/resumida/mista/{codigo}/{dataInicio}/{dataFim}`` traz os
  membros das comissões do Congresso com vaga no período, sem limite de período
  (de 2020 a 2026 passa); a comissão do Senado sai vazia. A composição de hoje é a
  do período de hoje (12 membros na CCAI, os mesmos de
  ``/composicao/comissao/atual/mista/{codigo}``, que fica de fora).

Exemplo:
    >>> import raspe
    >>> comissoes = raspe.senado_comissoes().raspar()
    >>> membros = raspe.senado_comissoes_membros().raspar(id_colegiado=[34, 38])
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_comissoes import (
    InputSenadoComissoes,
    InputSenadoComissoesMistasMembros,
    InputSenadoPorColegiado,
    OutputSenadoComissoes,
    OutputSenadoComissoesDetalhes,
    OutputSenadoComissoesMembros,
    OutputSenadoComissoesMistasMembros,
)

_COLEGIADOS = ("*", "Colegiados", "Colegiado")


class ScraperSenadoComissoes(SenadoAPIScraper):
    """Colegiados em atividade no Senado e no Congresso (``/comissao/lista/colegiados``)."""

    nome = "SENADO_COMISSOES"
    schema_entrada = InputSenadoComissoes
    schema_saida = OutputSenadoComissoes
    registros = _COLEGIADOS
    rotas = {None: Rota("/comissao/lista/colegiados")}


class ScraperSenadoComissoesDetalhes(SenadoAPIScraper):
    """Detalhes de colegiados (``/comissao/{codigo}``), uma linha por colegiado.

    Cargos, eventos, prorrogações, observações, subcomissões e a composição por bloco
    (``membros_bloco_sf``, ``membros_bloco_cd``) ficam em listas, como a API as aninha.
    """

    nome = "SENADO_COMISSOES_DETALHES"
    schema_entrada = InputSenadoPorColegiado
    schema_saida = OutputSenadoComissoesDetalhes
    registros = _COLEGIADOS
    listas = {
        "Cargos": "Cargo", "Eventos": "Evento", "EventosProrrogacao": "Prorrogacao",
        "ObservacoesVaga": "ObservacaoVaga", "ObservacoesComissao": "ObservacaoComissao",
        "SubComissao": "Colegiado", "MembrosBlocoSF": "PartidoBloco", "MembrosBlocoCD": "Membro",
    }
    rotas = {'id_colegiado': Rota("/comissao/{id}")}


class ScraperSenadoComissoesMembros(SenadoAPIScraper):
    """Composição atual de comissões do Senado (``/composicao/comissao/{codigo}``), um membro por linha."""

    nome = "SENADO_COMISSOES_MEMBROS"
    schema_entrada = InputSenadoPorColegiado
    schema_saida = OutputSenadoComissoesMembros
    registros = ("*", "ComposicaoComissao", "Membros", "Membro")
    rotas = {'id_colegiado': Rota("/composicao/comissao/{id}", fixos={'ativas': 'S'})}


class ScraperSenadoComissoesMistasMembros(SenadoAPIScraper):
    """Membros de comissões do Congresso num período (``/composicao/comissao/resumida/mista``), uma vaga por linha."""

    nome = "SENADO_COMISSOES_MISTAS_MEMBROS"
    schema_entrada = InputSenadoComissoesMistasMembros
    schema_saida = OutputSenadoComissoesMistasMembros
    # A raiz interna tem cedilha na API: "ComposiçãoComissaoMista".
    registros = ("*", "ComposiçãoComissaoMista", "Membros", "Membro")
    rotas = {
        'id_colegiado': Rota(
            "/composicao/comissao/resumida/mista/{id}/{data_inicio}/{data_fim}", formato_data="%Y%m%d"
        ),
    }
