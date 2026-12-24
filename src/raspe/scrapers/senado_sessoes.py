"""Sessões plenárias do Senado e do Congresso pela API oficial de Dados Abertos.

Três tabelas, que cruzam pelo código da sessão (``codigo_sessao`` na agenda, ``id_sessao``
nas outras duas):

- ``raspe.senado_sessoes()``: a agenda do plenário num período (``data_inicio``,
  ``data_fim``), uma sessão por dia em que ela acontece, do Senado (SF) e do Congresso (CN);
- ``raspe.senado_sessoes_pauta()``: os itens da pauta de sessões dadas (``id_sessao``),
  um por linha;
- ``raspe.senado_sessoes_detalhes()``: o registro de sessões dadas (``id_sessao``), com
  o tipo, a situação, a pauta, os oradores e, na realizada, os usos da palavra.

Regras da API, vistas ao vivo em 2026-12-24:

- ``/plenario/agenda/mes/{data}`` (AAAAMMDD) traz as sessões de ``data`` até o fim do
  mês, do Senado e do Congresso: o período sai numa consulta por mês do calendário, e a
  base corta o último dia em ``data_fim``. A agenda começa em dezembro de 2014. A sessão
  que passa da meia-noite vem uma vez em cada dia, com o mesmo código (a 448189, em 19 e
  20/12/2024): a linha é a sessão num dia, e a coluna ``data`` diz qual.
- ``/plenario/encontro/{codigo}/pauta`` responde 200 sem corpo na sessão sem pauta (as
  solenes, as não deliberativas: 17 de 30 sessões vistas), e a busca sai sem linhas.
- Código de sessão inexistente responde 404 nas duas rotas por código: sozinho, levanta
  ``APIError``; numa lista, fica de fora do resultado, com um aviso.
- A agenda de um dia (``/plenario/agenda/dia/{data}``) e as do Congresso
  (``/plenario/agenda/cn/...``) são recortes da do mês, e o resumo da sessão
  (``/plenario/encontro/{codigo}/resumo``) repete o detalhe com o login dos operadores
  do painel; ficam de fora (ver ``EXCLUIDOS`` no teste de cobertura).
- Os campos nulos em todas as sessões vistas ficam fora das colunas, como, no detalhe, a Mesa
  (``mesaSessao``), a sessão transformada, as quantidades de parlamentares, o período de
  eleição e preparo da sessão legislativa; na pauta, o histórico e os itens relacionados.

Exemplo:
    >>> import raspe
    >>> sessoes = raspe.senado_sessoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    >>> raspe.senado_sessoes_pauta().raspar(id_sessao=sessoes["codigo_sessao"].tolist())
    >>> raspe.senado_sessoes_detalhes().raspar(id_sessao=448189)
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_sessoes import (
    InputSenadoPorSessao,
    InputSenadoSessoes,
    OutputSenadoSessoes,
    OutputSenadoSessoesDetalhes,
    OutputSenadoSessoesPauta,
)


class ScraperSenadoSessoes(SenadoAPIScraper):
    """Agenda do plenário (``/plenario/agenda/mes``): uma sessão por linha, em cada dia em que acontece.

    O evento da sessão especial e da do Congresso (a convocação) vira colunas com prefixo
    ``evento_``; os oradores (por tipo), as matérias e os requerimentos que pediram a
    sessão ficam em listas. As coleções de dentro delas (os oradores de cada tipo) vêm como
    a API as manda: objeto quando há um só.
    """

    nome = "SENADO_SESSOES"
    schema_entrada = InputSenadoSessoes
    schema_saida = OutputSenadoSessoes
    # A sessão que passa da meia-noite vem uma vez por dia: só a mesma sessão no mesmo dia é repetida.
    coluna_id = ("codigo_sessao", "data")
    registros = ("*", "Sessoes", "Sessao")
    listas = {"Oradores": "TipoOrador", "Materias": "Materia", "Evento.OrigemAutor.Requerimento": None}
    rotas = {
        None: Rota(
            "/plenario/agenda/mes/{data_inicio}", mesmo_mes=True, coluna_data="data", exige_periodo=True,
            formato_data="%Y%m%d",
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
