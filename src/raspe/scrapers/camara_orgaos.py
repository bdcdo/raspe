"""Órgãos da Câmara dos Deputados (comissões, Mesa, Plenário...) pela API oficial de Dados Abertos.

Três tabelas:

- ``raspe.camara_orgaos()``: a lista de órgãos (``/orgaos``);
- ``raspe.camara_orgaos_detalhes()``: as datas, a sala e a página de cada órgão;
- ``raspe.camara_orgaos_membros()``: os deputados de cada órgão, um por cargo e período.

O ``id`` da lista é o ``id_orgao`` das demais e o de ``raspe.camara_votacoes(id_orgao=...)``.

Regras da API, vistas ao vivo em 2026-12-23:

- ``/orgaos`` sem data traz só os órgãos sem data de fim: 1.667, entre os ativos
  e os que não têm data nenhuma (1.413 comissões de medida provisória, unidades
  administrativas como a SGM). Com data, só os órgãos com data de criação
  (``dataInicio=1900-01-01`` dá 2.397, e só 163 estão nas duas listas).
- As datas de ``/orgaos`` filtram pela data de criação, e não pelo período de
  atividade, como diz a documentação. A CPI da Nike (de 04/10/2000 a 13/06/2001)
  vem de 04/10/2000 a 13/06/2001, não vem a partir de 05/10/2000 e não vem em
  janeiro de 2001; a CCJC, criada em 2011, não vem em 2016 nem em 2024.
- Com ``sigla``, a API ignora as datas (e traz também órgãos encerrados): o
  raspador recusa os dois juntos. ``codTipoOrgao`` combina com as datas (as CPIs,
  tipo 4, são 0 sem data e 142 desde 1900).
- ``/orgaos/{id}/membros`` sem data traz só os membros de hoje (130 na CCJC,
  contra 4.723 desde 1900). Com datas, as participações que tocam o período. O
  raspador exige ``data_inicio``; sem ``data_fim``, a API vai até hoje (em
  24/12/2026, a CCJC desde 2025-06-01 dava 394 com e sem ``dataFim`` de hoje).
  Com ``data_inicio`` futura, vêm os membros sem data de fim, que a API dá como
  ainda no órgão (134 na CCJC em março de 2027, com ou sem ``dataFim``): o
  raspador aceita, porque é a resposta do cadastro, e não uma janela cortada.
- ``/orgaos/{id}`` responde 400 a ``itens``; órgão inexistente responde 404.
- As duas listas paginam com ``itens`` e mandam ``X-Total-Count``. ``/orgaos``
  vai ordenada por ``id`` (os 2.397 desde 1900 vieram sem repetição). Os
  membros não têm ordenação nem chave única: os 195 da CCJC em 2023 vieram iguais
  com páginas de 100 e de 37. A conferência do total conta linhas e não pega uma
  troca de posição entre páginas, se a composição mudar durante a coleta.

Exemplo:
    >>> import raspe
    >>> comissoes = raspe.camara_orgaos().raspar(cod_tipo_orgao=2)
    >>> membros = raspe.camara_orgaos_membros().raspar(id_orgao=2003, data_inicio="2023-02-01")
"""

from typing import Any

from ..api_scraper import FILTROS_DE_DATA, ORDEM_POR_ID, CamaraAPIScraper, Rota
from ..exceptions import ValidationError
from ..schemas.camara_orgaos import (
    InputCamaraOrgaos,
    InputCamaraOrgaosMembros,
    InputCamaraPorOrgao,
    OutputCamaraOrgaos,
    OutputCamaraOrgaosDetalhes,
    OutputCamaraOrgaosMembros,
)


class ScraperCamaraOrgaos(CamaraAPIScraper):
    """Lista de órgãos da Câmara (``/orgaos``), por sigla, tipo ou data de criação."""

    nome = "CAMARA_ORGAOS"
    coluna_id = 'id'
    schema_entrada = InputCamaraOrgaos
    schema_saida = OutputCamaraOrgaos
    rotas = {
        None: Rota(
            "/orgaos",
            paginada=True,
            filtros={**FILTROS_DE_DATA, 'sigla': 'sigla', 'cod_tipo_orgao': 'codTipoOrgao'},
            fixos=ORDEM_POR_ID,
        ),
    }

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros e recusa ``sigla`` com datas.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados.

        Raises:
            ValidationError: Se algum parâmetro for inválido, ou se ``sigla`` vier com
                ``data_inicio`` ou ``data_fim`` (a API ignoraria as datas, sem avisar).
        """
        kwargs = super()._validar_parametros(**kwargs)
        if kwargs.get('sigla') and (kwargs.get('data_inicio') or kwargs.get('data_fim')):
            raise ValidationError(
                f"{type(self).__name__}.raspar(): passe 'sigla' ou as datas, não os dois: com 'sigla', a API "
                "ignora as datas sem avisar."
            )
        return kwargs


class ScraperCamaraOrgaosDetalhes(CamaraAPIScraper):
    """Detalhes de órgãos da Câmara (``/orgaos/{id}``), uma linha por órgão."""

    nome = "CAMARA_ORGAOS_DETALHES"
    schema_entrada = InputCamaraPorOrgao
    schema_saida = OutputCamaraOrgaosDetalhes
    rotas = {'id_orgao': Rota("/orgaos/{id}")}


class ScraperCamaraOrgaosMembros(CamaraAPIScraper):
    """Membros de órgãos da Câmara (``/orgaos/{id}/membros``) num período."""

    nome = "CAMARA_ORGAOS_MEMBROS"
    schema_entrada = InputCamaraOrgaosMembros
    schema_saida = OutputCamaraOrgaosMembros
    rotas = {'id_orgao': Rota("/orgaos/{id}/membros", paginada=True, filtros=FILTROS_DE_DATA, exige_periodo=True)}
