"""Sessões plenárias do Senado e do Congresso pela API oficial de Dados Abertos.

Quatro tabelas, que cruzam pelo código da sessão (``codigo_sessao`` na agenda e nos
resultados, ``id_sessao`` na pauta e no detalhe):

- ``raspe.senado_sessoes()``: a agenda do plenário num período (``data_inicio``,
  ``data_fim``), uma sessão por dia em que ela acontece, do Senado (SF) e do Congresso (CN);
- ``raspe.senado_sessoes_pauta()``: os itens da pauta de sessões dadas (``id_sessao``),
  um por linha;
- ``raspe.senado_sessoes_detalhes()``: o registro de sessões dadas (``id_sessao``), com
  o tipo, a situação, a pauta, os oradores e, na realizada, os usos da palavra;
- ``raspe.senado_sessoes_resultados()``: o resultado dos itens apreciados nas sessões de um
  período, um item por linha, com os campos da sessão.

Regras da API, vistas ao vivo em 2026-12-24:

- ``/plenario/agenda/mes/{data}`` (AAAAMMDD) traz as sessões de ``data`` até o fim do
  mês, do Senado e do Congresso: o período sai numa consulta por mês do calendário, e a
  base corta o último dia em ``data_fim``. A agenda começa em dezembro de 2014. A sessão
  que passa da meia-noite vem uma vez em cada dia, com o mesmo código (a 448189, em 19 e
  20/12/2024): a linha é a sessão num dia, e a coluna ``data`` diz qual.
- ``/plenario/resultado/mes/{data}`` (AAAAMMDD) segue a regra da agenda: do dia ao fim
  do mês, a sessão de mais de um dia uma vez em cada dia. Começa em fevereiro de 2004 e
  não traz nada de abril de 2017 a outubro de 2022, salvo uma sessão de julho de 2018 (ali,
  o resultado está em ``itens_resultado`` da pauta). Até 2018, o item vem sem a
  deliberação (``indicador_deliberacao`` sempre 0, sem ``texto_resultado``: 44.630 itens
  vistos). A data da sessão vem em AAAA-MM-DD
  até 2018 e em DD/MM/AAAA desde novembro de 2022 (a base corta o período nos dois). A
  sessão sem item apreciado (711 de 2.754, todas depois de 2010) não dá linha.
- ``/plenario/encontro/{codigo}/pauta`` responde 200 sem corpo na sessão sem pauta (as
  solenes, as não deliberativas: 17 de 30 sessões vistas), e a busca sai sem linhas.
- Código de sessão inexistente responde 404 nas duas rotas por código: sozinho, levanta
  ``APIError``; numa lista, fica de fora do resultado, com um aviso.
- A agenda de um dia (``/plenario/agenda/dia/{data}``) e o resultado de um dia
  (``/plenario/resultado/{data}``) são recortes dos do mês, com os mesmos campos: a
  consulta de um dia só (``data_inicio`` igual a ``data_fim``) vai a eles.
- As agendas do Congresso (``/plenario/agenda/cn/...``) são recortes da do mês, e o
  resumo da sessão (``/plenario/encontro/{codigo}/resumo``) repete o detalhe com o login
  dos operadores do painel; ficam de fora (ver ``EXCLUIDOS`` no teste de cobertura).
  Também o resultado do Congresso (``/plenario/resultado/cn/{data}``), as mesmas
  sessões em outro formato, e o de uma sessão (``/plenario/encontro/{codigo}/resultado``),
  igual ao ``encontroRealizado`` do detalhe.
- Os campos nulos em todas as sessões vistas ficam fora das colunas, como, no detalhe, a Mesa
  (``mesaSessao``), a sessão transformada, as quantidades de parlamentares, o período de
  eleição e preparo da sessão legislativa; na pauta, o histórico e os itens relacionados.

Exemplo:
    >>> import raspe
    >>> sessoes = raspe.senado_sessoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    >>> raspe.senado_sessoes_pauta().raspar(id_sessao=sessoes["codigo_sessao"].tolist())
    >>> raspe.senado_sessoes_detalhes().raspar(id_sessao=448189)
    >>> raspe.senado_sessoes_resultados().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
"""

import warnings
from typing import Any

from ..api_scraper import AAAAMMDD, Rota, SenadoAPIScraper
from ..schemas.senado_sessoes import (
    InputSenadoPorSessao,
    InputSenadoSessoes,
    InputSenadoSessoesResultados,
    OutputSenadoSessoes,
    OutputSenadoSessoesDetalhes,
    OutputSenadoSessoesPauta,
    OutputSenadoSessoesResultados,
)
from ..utils import nivel_de_pilha_fora_do_pacote

# Meses sem resultados em /plenario/resultado/mes (vistos em 2026-12-24).
_INICIO_DA_LACUNA = "2017-04-01"
_FIM_DA_LACUNA = "2022-10-31"


class ScraperSenadoSessoes(SenadoAPIScraper):
    """Agenda do plenário (``/plenario/agenda/mes``): uma sessão por linha, em cada dia em que acontece.

    O evento da sessão especial e da do Congresso (a convocação) vira colunas com prefixo
    ``evento_``; os oradores (por tipo), as matérias e os requerimentos que pediram a
    sessão ficam em listas, sempre listas, também os oradores de cada tipo (``OradorSessao``).
    """

    nome = "SENADO_SESSOES"
    schema_entrada = InputSenadoSessoes
    schema_saida = OutputSenadoSessoes
    # A sessão que passa da meia-noite vem uma vez por dia: só a mesma sessão no mesmo dia é repetida.
    coluna_id = ("codigo_sessao", "data")
    registros = ("*", "Sessoes", "Sessao")
    listas = {
        "Oradores": "TipoOrador", "Oradores.OradorSessao": "Orador", "Materias": "Materia",
        "Evento.OrigemAutor.Requerimento": None,
    }
    rotas = {
        None: Rota(
            "/plenario/agenda/mes/{data_inicio}", calendario="mes", coluna_data="data", exige_periodo=True,
            formato_data=AAAAMMDD, caminho_do_dia="/plenario/agenda/dia/{data_inicio}",
        ),
    }


class ScraperSenadoSessoesPauta(SenadoAPIScraper):
    """Pauta de sessões dadas (``/plenario/encontro/{codigo}/pauta``): um item por linha.

    O tipo do item e a matéria legislativa viram colunas com prefixo
    (``tipo_item_pauta_``, ``materia_legislativa_``); os resultados do item ficam em lista.
    """

    nome = "SENADO_SESSOES_PAUTA"
    schema_entrada = InputSenadoPorSessao
    schema_saida = OutputSenadoSessoesPauta
    registros = ("*", "itensPauta", "itemPauta")
    listas = {"itensResultado": "itemResultado"}
    rotas = {'id_sessao': Rota("/plenario/encontro/{id}/pauta", corpo_vazio_sem_registros=True)}


class ScraperSenadoSessoesDetalhes(SenadoAPIScraper):
    """Registro de sessões dadas (``/plenario/encontro/{codigo}``): uma sessão por linha.

    A sessão legislativa, o tipo, a situação e o registro da sessão realizada
    (``encontro_realizado_``) viram colunas com prefixo; as coleções (a pauta, os
    oradores, as leituras, os usos da palavra) ficam em listas, sempre listas. As
    coleções de dentro delas vêm como a API as manda.
    """

    nome = "SENADO_SESSOES_DETALHES"
    schema_entrada = InputSenadoPorSessao
    schema_saida = OutputSenadoSessoesDetalhes
    registros = ("*", "encontros", "encontro")
    listas = {
        "itensPauta": "itemPauta", "oradores": "orador", "leiturasMateria": "leituraMateria",
        "numeracoesIniciais": "numeracaoInicial", "segmentos": "segmento",
        "encontroRealizado.usosPalavra": "usoPalavra", "encontroRealizado.itensPauta": "itemPauta",
    }
    rotas = {'id_sessao': Rota("/plenario/encontro/{id}")}


class ScraperSenadoSessoesResultados(SenadoAPIScraper):
    """Resultado dos itens das sessões de um período (``/plenario/resultado/mes``): um item por linha.

    Cada linha traz os campos da sessão (``codigo_sessao``, ``data_sessao``...) e os do
    item: a matéria, a apreciação e a deliberação. A sessão de mais de um dia repete os
    itens em cada dia: para contar deliberações, tire as repetidas por ``codigo_sessao`` e
    ``codigo_item``. A consulta que toca abril de 2017 a outubro de 2022, meses que a API
    não traz, avisa com ``UserWarning``.
    """

    nome = "SENADO_SESSOES_RESULTADOS"
    schema_entrada = InputSenadoSessoesResultados
    schema_saida = OutputSenadoSessoesResultados
    # A sessão de mais de um dia vem uma vez por dia, com os mesmos itens; o item não repete na sessão do dia
    # (48.596 itens vistos).
    coluna_id = ("codigo_sessao", "data_sessao", "codigo_item")
    registros = ("*", "Sessoes", "Sessao")
    explodir = ("Itens", "Item")
    rotas = {
        None: Rota(
            "/plenario/resultado/mes/{data_inicio}", calendario="mes", coluna_data="data_sessao", exige_periodo=True,
            formato_data=AAAAMMDD, caminho_do_dia="/plenario/resultado/{data_inicio}",
        ),
    }

    def _validar_parametros(self, **kwargs: Any) -> dict[str, Any]:
        """Valida como a base e avisa quando o período toca a lacuna da API.

        Warns:
            UserWarning: Se o período pedido toca abril de 2017 a outubro de 2022, que a
                rota não traz (salvo uma sessão de julho de 2018).
        """
        kwargs = super()._validar_parametros(**kwargs)
        # A rota exige data_inicio, e a base preenche data_fim com hoje quando falta.
        if kwargs["data_inicio"] <= _FIM_DA_LACUNA and kwargs["data_fim"] >= _INICIO_DA_LACUNA:
            warnings.warn(
                f"{self.nome_buscador}: a API não traz resultados de abril de 2017 a outubro de 2022 (salvo uma "
                "sessão de julho de 2018), e o período pedido toca essa lacuna. Para ela, pegue os códigos das "
                "sessões em senado_sessoes() no mesmo período e o resultado em itens_resultado de "
                "senado_sessoes_pauta(id_sessao=...).",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return kwargs
