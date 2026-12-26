"""Sessões plenárias do Senado e do Congresso e legislaturas pela API oficial de Dados Abertos.

Nove tabelas de sessões, que cruzam pelo código da sessão (``codigo_sessao`` nas agendas e nos
resultados, ``id_sessao`` nas tabelas por sessão), e a das legislaturas:

- ``raspe.senado_sessoes()``: a agenda do plenário num período (``data_inicio``,
  ``data_fim``), uma sessão por dia em que ela acontece, do Senado (SF) e do Congresso (CN);
- ``raspe.senado_sessoes_pauta()``: os itens da pauta de sessões dadas (``id_sessao``),
  um por linha;
- ``raspe.senado_sessoes_detalhes()``: o registro de sessões dadas (``id_sessao``), com
  o tipo, a situação, a pauta, os oradores e, na realizada, os usos da palavra;
- ``raspe.senado_sessoes_resumo()``: o resumo de sessões dadas (``id_sessao``), com quem
  abriu e encerrou a sessão no painel, as partes e a Mesa;
- ``raspe.senado_sessoes_realizadas()``: o registro de sessões realizadas dadas (``id_sessao``),
  com os usos da palavra e os itens apreciados;
- ``raspe.senado_sessoes_resultados()``: o resultado dos itens apreciados nas sessões de um
  período, um item por linha, com os campos da sessão;
- ``raspe.senado_sessoes_congresso()``: a agenda do Congresso num período, uma sessão por dia
  em que ela acontece, com o código e a sigla do tipo de sessão;
- ``raspe.senado_sessoes_resultados_congresso()``: o resultado das sessões do Congresso em dias
  dados (``data_sessao``), uma sessão por linha, com os itens em lista;
- ``raspe.senado_sessoes_proximas()``: a agenda do plenário dos 30 dias seguintes ao da consulta,
  em iCal, um evento do calendário por linha;
- ``raspe.senado_legislaturas()``: a legislatura de dias dados (``data``), com as sessões
  legislativas.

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
- A agenda do Congresso (``/plenario/agenda/cn/{inicio}/{fim}``, AAAAMMDD) traz os dois dias
  inclusive, numa consulta só (de 2012 a 2026, 423 sessões), e começa em maio de 2012, antes da
  do mês. São as sessões do Congresso da agenda do mês, com o código e a sigla do tipo de sessão
  e o feriado, sem o comunicado, a pauta confirmada e o tipo de presença, e com o texto em outra
  grafia (``16ª Sessão`` no lugar de ``16ª SESSÃO``, o número da matéria sem zeros à esquerda).
  O dia único vai a ``/plenario/agenda/cn/{data}``.
- O resultado do Congresso (``/plenario/resultado/cn/{data}``) é de um dia, num formato que
  mudou com os anos (248 sessões vistas, de 2012 a 2026): até 2017 a sessão vem sem código nem
  legislatura, em 2015 e 2016 os itens vêm por parte da sessão (``Pautas``), e a sessão sem item
  apreciado também vem. O código da sessão só cruza com o da agenda desde 15/08/2024; antes, é
  o do sistema do Congresso. De abril de 2017 a 2019 não traz nada, e de 2020 a 2022 falta parte
  dos dias de sessão (54 de 80).
- ``/plenario/agenda/atual/iCal`` é um calendário iCal (``text/calendar``), e responde 406 ao pedido só
  de JSON. O evento traz o início e o fim (AAAAMMDDTHHMMSS, sem fuso), o título, o local, a Casa e um
  texto com a situação e a finalidade; o ``UID`` é o código da sessão (visto em 2026-12-25).
- ``/plenario/legislatura/{data}`` traz a legislatura do dia, também a futura já marcada (a 58ª
  em 2030); antes da primeira, nada.
- O resumo da sessão (``/plenario/encontro/{codigo}/resumo``) traz, em outro formato e com
  as datas em DD/MM/AAAA HH:MM:SS, parte do detalhe e, a mais, o login e o nome de quem
  registrou a abertura, o encerramento, cada parte e cada membro da Mesa no painel, como a
  API os publica (o login, em parte, é o CPF: 13 de 81 vistos).
- O resultado de uma sessão (``/plenario/encontro/{codigo}/resultado``) é o
  ``encontroRealizado`` do detalhe (igual campo a campo nas sessões vistas, salvo os usos da
  palavra de um item, que só ele trouxe); a sessão não realizada responde 200 sem corpo.
- Os campos nulos em todas as sessões vistas ficam fora das colunas, como, no detalhe, a Mesa
  (``mesaSessao``), a sessão transformada, as quantidades de parlamentares, o período de
  eleição e preparo da sessão legislativa; na pauta, o histórico e os itens relacionados.

Exemplo:
    >>> import raspe
    >>> sessoes = raspe.senado_sessoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    >>> raspe.senado_sessoes_pauta().raspar(id_sessao=sessoes["codigo_sessao"].tolist())
    >>> raspe.senado_sessoes_detalhes().raspar(id_sessao=448189)
    >>> raspe.senado_sessoes_resumo().raspar(id_sessao=448189)
    >>> raspe.senado_sessoes_realizadas().raspar(id_sessao=448189)
    >>> raspe.senado_sessoes_resultados().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    >>> raspe.senado_sessoes_congresso().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    >>> raspe.senado_sessoes_resultados_congresso().raspar(data_sessao="2024-12-19")
    >>> raspe.senado_legislaturas().raspar(data="2024-12-19")
"""

import warnings
from typing import Any

from ..api_scraper import AAAAMMDD, Rota, SenadoAPIScraper, SenadoICalScraper
from ..schemas.senado_sessoes import (
    InputSenadoLegislaturas,
    InputSenadoPorSessao,
    InputSenadoSessoes,
    InputSenadoSessoesCongresso,
    InputSenadoSessoesProximas,
    InputSenadoSessoesResultados,
    InputSenadoSessoesResultadosCongresso,
    OutputSenadoLegislaturas,
    OutputSenadoSessoes,
    OutputSenadoSessoesCongresso,
    OutputSenadoSessoesDetalhes,
    OutputSenadoSessoesPauta,
    OutputSenadoSessoesProximas,
    OutputSenadoSessoesRealizadas,
    OutputSenadoSessoesResultados,
    OutputSenadoSessoesResultadosCongresso,
    OutputSenadoSessoesResumo,
)
from ..utils import nivel_de_pilha_fora_do_pacote

# Meses sem resultados em /plenario/resultado/mes (vistos em 2026-12-24).
_INICIO_DA_LACUNA = "2017-04-01"
_FIM_DA_LACUNA = "2022-10-31"
# Primeiro e último dia de sessão sem resultado em /plenario/resultado/cn (vistos em 2026-12-25).
_INICIO_DA_LACUNA_DO_CONGRESSO = "2017-04-17"
_FIM_DA_LACUNA_DO_CONGRESSO = "2022-10-18"


def _avisar_lacuna(raspador: SenadoAPIScraper, lacuna: str, agenda: str) -> None:
    """Avisa que a consulta toca a lacuna da API e indica o resultado na pauta.

    Args:
        raspador: A tabela de resultados.
        lacuna: O que falta e o que foi pedido nela.
        agenda: A tabela que dá os códigos das sessões do período.
    """
    warnings.warn(
        f"{raspador.nome_buscador}: {lacuna} Para ela, pegue os códigos das sessões em {agenda}() no mesmo período e "
        "o resultado em itens_resultado de senado_sessoes_pauta(id_sessao=...).",
        stacklevel=nivel_de_pilha_fora_do_pacote(),
    )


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
    oradores, as leituras, os usos da palavra) ficam em listas, sempre listas. Nos itens
    da pauta, os resultados, os usos da palavra e as discussões também, como em
    ``senado_sessoes_pauta()`` e ``senado_sessoes_realizadas()``; as demais coleções de
    dentro delas vêm como a API as manda.
    """

    nome = "SENADO_SESSOES_DETALHES"
    schema_entrada = InputSenadoPorSessao
    schema_saida = OutputSenadoSessoesDetalhes
    registros = ("*", "encontros", "encontro")
    listas = {
        "itensPauta": "itemPauta", "oradores": "orador", "leiturasMateria": "leituraMateria",
        "numeracoesIniciais": "numeracaoInicial", "segmentos": "segmento",
        "encontroRealizado.usosPalavra": "usoPalavra", "encontroRealizado.itensPauta": "itemPauta",
        "itensPauta.itensResultado": "itemResultado",
        "encontroRealizado.itensPauta.itensResultado": "itemResultado",
        "encontroRealizado.itensPauta.usosPalavra": "usoPalavra",
        "encontroRealizado.itensPauta.itensDiscussao": "itemDiscussao",
    }
    rotas = {'id_sessao': Rota("/plenario/encontro/{id}")}


class ScraperSenadoSessoesResumo(SenadoAPIScraper):
    """Resumo de sessões dadas (``/plenario/encontro/{codigo}/resumo``): uma sessão por linha.

    A sessão legislativa, o tipo, a situação, a Casa e a abertura e o encerramento da
    sessão realizada viram colunas com prefixo, com o login e o nome de quem os registrou
    no painel; as partes e a Mesa da sessão realizada ficam em listas.
    """

    nome = "SENADO_SESSOES_RESUMO"
    schema_entrada = InputSenadoPorSessao
    schema_saida = OutputSenadoSessoesResumo
    registros = ("*", "encontros", "encontro")
    listas = {"encontroRealizado.partes": "parte", "encontroRealizado.membrosMesa": "membroMesa"}
    rotas = {'id_sessao': Rota("/plenario/encontro/{id}/resumo")}


class ScraperSenadoSessoesRealizadas(SenadoAPIScraper):
    """Registro de sessões realizadas (``/plenario/encontro/{codigo}/resultado``): uma sessão por linha.

    O ``encontro_realizado_*`` de ``senado_sessoes_detalhes()`` sem o prefixo: a abertura e o
    encerramento viram colunas com prefixo; os usos da palavra e os itens apreciados ficam em
    listas, e dentro dos itens também os resultados, os usos da palavra e as discussões.
    """

    nome = "SENADO_SESSOES_REALIZADAS"
    schema_entrada = InputSenadoPorSessao
    schema_saida = OutputSenadoSessoesRealizadas
    registros = ("*", "encontros", "encontro")
    listas = {
        "usosPalavra": "usoPalavra", "itensPauta": "itemPauta", "itensPauta.itensResultado": "itemResultado",
        "itensPauta.usosPalavra": "usoPalavra", "itensPauta.itensDiscussao": "itemDiscussao",
    }
    rotas = {'id_sessao': Rota("/plenario/encontro/{id}/resultado", corpo_vazio_sem_registros=True)}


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
            _avisar_lacuna(
                self, "a API não traz resultados de abril de 2017 a outubro de 2022 (salvo uma sessão de julho de "
                "2018), e o período pedido toca essa lacuna.", "senado_sessoes",
            )
        return kwargs


class ScraperSenadoSessoesCongresso(ScraperSenadoSessoes):
    """Agenda das sessões do Congresso (``/plenario/agenda/cn``): uma sessão por linha, em cada dia em que acontece.

    As colunas da agenda do mês, com o código e a sigla do tipo de sessão e o feriado. A
    rota leva o início e o fim do período e devolve os dois dias inclusive, numa consulta só.
    """

    nome = "SENADO_SESSOES_CONGRESSO"
    schema_entrada = InputSenadoSessoesCongresso
    schema_saida = OutputSenadoSessoesCongresso
    rotas = {
        None: Rota(
            "/plenario/agenda/cn/{data_inicio}/{data_fim}", exige_periodo=True, formato_data=AAAAMMDD,
            caminho_do_dia="/plenario/agenda/cn/{data_inicio}",
        ),
    }


class ScraperSenadoSessoesResultadosCongresso(SenadoAPIScraper):
    """Resultado das sessões do Congresso num dia (``/plenario/resultado/cn/{data}``): uma sessão por linha.

    A sessão legislativa vira colunas com prefixo ``legislatura_``; os itens, as partes da
    sessão (``pautas``), as cédulas e a lista de presença ficam em listas, sempre listas, e
    dentro dos itens também os avulsos, o veto e as votações. O dia na lacuna da API avisa
    com ``UserWarning``.
    """

    nome = "SENADO_SESSOES_RESULTADOS_CONGRESSO"
    schema_entrada = InputSenadoSessoesResultadosCongresso
    schema_saida = OutputSenadoSessoesResultadosCongresso
    registros = ("*", "Sessoes", "Sessao")
    listas = {
        "Itens": "Item", "Itens.Avulsos": "Avulso", "Itens.DetalheVeto": "ItemVeto",
        "Itens.ItensResultado": "itemResultado", "Itens.DetalheVeto.Dispositivos": "Dispositivo",
        "Pautas": "Pauta", "Pautas.Itens": "Item",
        "Pautas.Itens.Avulsos": "Avulso", "Cedulas": "Cedula", "ListaPresenca": "Presenca",
        "Continuacao.Datas": None,
    }
    rotas = {'data_sessao': Rota("/plenario/resultado/cn/{id}", formato_data=AAAAMMDD)}

    def _validar_parametros(self, **kwargs: Any) -> dict[str, Any]:
        """Valida como a base e avisa quando algum dia pedido cai na lacuna da API (ver o docstring do módulo).

        Warns:
            UserWarning: Se algum dia de ``data_sessao`` cai na lacuna.
        """
        kwargs = super()._validar_parametros(**kwargs)
        dias = kwargs["data_sessao"] if isinstance(kwargs["data_sessao"], list) else [kwargs["data_sessao"]]
        na_lacuna = [dia for dia in dias if _INICIO_DA_LACUNA_DO_CONGRESSO <= dia <= _FIM_DA_LACUNA_DO_CONGRESSO]
        if na_lacuna:
            _avisar_lacuna(
                self, "a API não traz o resultado do Congresso de abril de 2017 a 2019, e de 2020 a outubro de 2022 "
                f"falta boa parte dos dias; {na_lacuna} cai nessa lacuna, e o dia sem linhas pode ter tido sessão.",
                "senado_sessoes_congresso",
            )
        return kwargs


class ScraperSenadoLegislaturas(SenadoAPIScraper):
    """Legislatura de um dia (``/plenario/legislatura/{data}``): uma linha por dia pedido.

    As sessões legislativas da legislatura ficam em lista, sempre lista. Cada dia é uma
    consulta: para muitos dias, ``senado_referencias(tabela="plenario/lista/legislaturas")``
    traz todas as legislaturas numa consulta só.
    """

    nome = "SENADO_LEGISLATURAS"
    schema_entrada = InputSenadoLegislaturas
    schema_saida = OutputSenadoLegislaturas
    registros = ("*", "Legislaturas", "Legislatura")
    listas = {"SessoesLegislativas": "SessaoLegislativa"}
    rotas = {'data': Rota("/plenario/legislatura/{id}", formato_data=AAAAMMDD)}


class ScraperSenadoSessoesProximas(SenadoICalScraper):
    """Agenda do plenário dos próximos 30 dias em iCal (``/plenario/agenda/atual/iCal``): uma sessão por linha.

    As sessões do Senado e do Congresso, do dia da consulta a 30 dias depois. Cada linha é um
    evento do calendário, com as propriedades dele como colunas (``dtstart``, ``summary``...);
    ``uid`` é o código da sessão.
    """

    nome = "SENADO_SESSOES_PROXIMAS"
    schema_entrada = InputSenadoSessoesProximas
    schema_saida = OutputSenadoSessoesProximas
    rotas = {None: Rota("/plenario/agenda/atual/iCal")}
