"""Senado Federal."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Senado(Orgao):
    """Senado Federal.

    A legislação federal sai da busca do portal; as demais coletas, das duas APIs de Dados Abertos, a
    legislativa e a administrativa.
    """

    @coleta(scrapers.ScraperSenadoFederal)
    def legislacao(self):
        """A legislação federal já publicada, na busca do portal do Senado.

        ``ano`` tem quatro dígitos, e ``tipo_materia`` é o tipo de norma escrito como no filtro do site. As
        normas pela API oficial estão em ``senado.normas()``; os projetos de lei e demais processos, em
        ``senado.processos()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.legislacao(pesquisa="saúde", ano=2023, tipo_materia="LEI - Lei")
        """

    @coleta(scrapers.ScraperSenadoProcessos)
    def processos(self):
        """Os processos legislativos do Senado Federal, pela API oficial de Dados Abertos.

        Lista projetos de lei, PECs, requerimentos e demais processos do Senado e
        do Congresso Nacional, tenham virado norma ou não. Para a legislação já
        publicada, use ``senado.legislacao()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.processos(pesquisa="telemedicina", ano=2020)
        """

    @coleta(scrapers.ScraperSenadoProcessosDetalhes)
    def processos_detalhes(self):
        """Os detalhes de processos do Senado (API de Dados Abertos).

        Uma linha por processo, com ementa, autoria, situação, deliberação, norma gerada e as listas de
        autuações, despachos e processos relacionados. ``processos_detalhes()`` pede ``id_processo`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.processos_detalhes(id_processo=[8294609, 8713398])
        """

    @coleta(scrapers.ScraperSenadoDocumentos)
    def documentos(self):
        """Os documentos apresentados em processos do Senado (API de Dados Abertos).

        Uma linha por documento. Sem ``id_processo``, ``id_documento``, ``codigo_materia``, ``id_autor`` ou
        ``id_ente_autor``, ``documentos()`` pede ``data_inicio`` e divide o período em janelas de 6 meses.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.documentos(id_processo=8294609)
            >>> df = senado.documentos(sigla_colegiado="CCJ", sigla_tipo="PARECER", data_inicio="2024-01-01")
        """

    @coleta(scrapers.ScraperSenadoEmendas)
    def emendas(self):
        """As emendas a processos do Senado (API de Dados Abertos).

        Uma linha por emenda. Sem nenhum outro filtro, ``emendas()`` pede ``data_inicio`` e divide o período
        em janelas de 12 meses.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.emendas(id_processo=8294609)
            >>> df = senado.emendas(data_inicio="2024-01-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperSenadoRelatorias)
    def relatorias(self):
        """As relatorias de processos do Senado (API de Dados Abertos).

        Uma linha por relator designado. Com ``id_processo``, ``codigo_materia`` ou ``id_senador`` (valor ou
        lista), vem o histórico inteiro; com ``data_referencia``, as relatorias em curso naquele dia; sem
        nenhum deles, as em curso hoje. Não há filtro por período (ver ``ScraperSenadoRelatorias``).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.relatorias(id_senador=[5672, 5012])
            >>> df = senado.relatorias(data_referencia="2024-11-12", sigla_tipo="PEC")
        """

    @coleta(scrapers.ScraperSenadoPrazos)
    def prazos(self):
        """Os prazos de processos do Senado (API de Dados Abertos).

        Uma linha por prazo regimental ou constitucional. Sem ``id_processo``, ``codigo_materia`` ou
        ``data_referencia``, ``prazos()`` pede ``data_inicio`` e divide o período em janelas de 12 meses.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.prazos(id_processo=7765027)
            >>> df = senado.prazos(data_inicio="2024-01-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperSenadoDiscursos)
    def discursos(self):
        """Os pronunciamentos nas sessões do Senado e do Congresso (API de Dados Abertos).

        Uma linha por pronunciamento, de senadores e de autores externos, com a sessão. ``discursos()``
        pede ``data_inicio`` e divide o período em janelas de um mês, o máximo que a API aceita.
        Filtros: ``sigla_casa`` (SF ou CN), ``tipo_sessao`` e ``numero_sessao``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.discursos(data_inicio="2024-11-01", data_fim="2024-11-30")
        """

    @coleta(scrapers.ScraperSenadoSenadoresDiscursos)
    def senadores_discursos(self):
        """Os pronunciamentos de senadores (API de Dados Abertos do Senado).

        Uma linha por pronunciamento, com a sessão e os aparteantes. ``senadores_discursos()`` pede ``data_inicio``
        e divide o período em janelas de 12 meses: com período maior, a API devolve só o último ano.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_discursos(id_senador=825, data_inicio="2023-01-01")
        """

    @coleta(scrapers.ScraperSenadoSenadoresApartes)
    def senadores_apartes(self):
        """Os apartes feitos por senadores (API de Dados Abertos do Senado).

        Uma linha por aparte, com o pronunciamento e o orador aparteados. Sem datas, vêm todos.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_apartes(id_senador=825, data_inicio="2024-01-01")
        """

    @coleta(scrapers.ScraperSenadoDiscursosTexto)
    def discursos_texto(self):
        """O texto integral de pronunciamentos no Senado (API de Dados Abertos).

        Uma linha por pronunciamento, com o texto puro em ``texto``; nulo quando a API não tem o texto
        (responde 404, como em parte das sessões do Congresso).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.discursos_texto(codigo_pronunciamento=[510287, 452027])
        """

    @coleta(scrapers.ScraperSenadoDiscursosArquivo)
    def discursos_arquivo(self):
        """O arquivo formatado do texto de pronunciamentos do Senado (API de Dados Abertos).

        Uma linha por pronunciamento, com o arquivo em bytes (``conteudo``) e o ``formato`` dele (em
        geral, ``docx`` ou ``rtf``). Sem o texto na API, a linha sai com as duas colunas nulas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.discursos_arquivo(codigo_pronunciamento=510287)
        """

    @coleta(scrapers.ScraperSenadoBlocos)
    def blocos(self):
        """Os blocos parlamentares do Senado em atividade (API de Dados Abertos).

        Uma linha por bloco, com os partidos que aderiram e os que saíram em ``membros``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.blocos()
        """

    @coleta(scrapers.ScraperSenadoBlocosDetalhes)
    def blocos_detalhes(self):
        """Os detalhes de blocos parlamentares, do Senado e da Câmara (API de Dados Abertos do Senado).

        Uma linha por bloco, também os da Câmara, com a composição e as lideranças em listas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.blocos_detalhes(codigo_bloco=[346, 335])
        """

    @coleta(scrapers.ScraperSenadoLiderancas)
    def liderancas(self):
        """As lideranças do Senado, da Câmara e do Congresso (API de Dados Abertos do Senado).

        Uma designação por linha. Sem filtro de código, só as vigentes. ``liderancas()`` filtra por ``casa``,
        ``vigente`` (``["S", "N"]`` traz toda a história), ``codigo_parlamentar``, ``codigo_partido``, ``codigo_bloco``
        e tipo. Não há filtro de período: a API só devolveria as lideranças contidas inteiras nele (filtre
        ``data_designacao``).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.liderancas(casa="SF", vigente=["S", "N"])
        """

    @coleta(scrapers.ScraperSenadoComissoes)
    def comissoes(self):
        """Os colegiados em atividade no Senado e no Congresso (API de Dados Abertos).

        Uma linha por colegiado: comissões, subcomissões, conselhos, frentes e grupos parlamentares.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes()
        """

    @coleta(scrapers.ScraperSenadoComissoesDetalhes)
    def comissoes_detalhes(self):
        """Os detalhes de colegiados do Senado e do Congresso (API de Dados Abertos).

        Uma linha por colegiado, com cargos, eventos e a composição por bloco em listas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes_detalhes(id_colegiado=[34, 449])
        """

    @coleta(scrapers.ScraperSenadoComissoesMembros)
    def comissoes_membros(self):
        """A composição atual de colegiados do Senado e do Congresso (API de Dados Abertos).

        Uma vaga por linha, titulares e suplentes; a vaga sem ninguém vem como ``VAGO``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes_membros(id_colegiado=[34, 38])
        """

    @coleta(scrapers.ScraperSenadoComissoesMistasMembros)
    def comissoes_mistas_membros(self):
        """Os membros de comissões do Congresso num período (API de Dados Abertos do Senado).

        Uma vaga ocupada por linha, com início e fim. ``comissoes_mistas_membros()`` pede ``data_inicio``. A API só tem
        a legislatura atual: o período anterior sai vazio.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes_mistas_membros(id_colegiado=449, data_inicio="2025-01-01")
        """

    @coleta(scrapers.ScraperSenadoComissoesTipo)
    def comissoes_tipo(self):
        """As comissões do Senado em atividade, por tipo (API de Dados Abertos do Senado).

        Uma comissão por linha: as permanentes, as CPIs ou as temporárias. ``comissoes_tipo()`` pede ``tipo``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes_tipo(tipo=["permanente", "cpi"])
        """

    @coleta(scrapers.ScraperSenadoComissoesMistas)
    def comissoes_mistas(self):
        """As comissões mistas permanentes do Congresso (API de Dados Abertos do Senado).

        Uma comissão por linha, com cargos, eventos, subcomissões e a composição por bloco em listas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes_mistas()
        """

    @coleta(scrapers.ScraperSenadoComissoesMistasComposicao)
    def comissoes_mistas_composicao(self):
        """A composição atual de comissões mistas (API de Dados Abertos do Senado).

        Uma comissão por linha, com os membros agrupados pelo dono da vaga (partido, bloco ou liderança) e as
        observações de cada vaga. O código inexistente sai sem linhas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.comissoes_mistas_composicao(id_colegiado=[449, 1664])
        """

    @coleta(scrapers.ScraperSenadoComposicoes)
    def composicoes(self):
        """A composição das comissões do Senado, por tipo (API de Dados Abertos do Senado).

        Uma comissão por linha, com cargos, membros por bloco (também as vagas vazias) e subcomissões em listas.
        ``composicoes()`` pede ``tipo``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.composicoes(tipo="permanente")
        """

    @coleta(scrapers.ScraperSenadoComposicoesCongresso)
    def composicoes_congresso(self):
        """A composição dos colegiados do Congresso, por tipo (API de Dados Abertos do Senado).

        Uma linha por colegiado, com as colunas de ``senado.comissoes_detalhes()``, menos o fax e a agenda da
        secretaria. ``composicoes_congresso()`` pede ``tipo`` (comissões permanentes, de medida provisória, mesa...) ou
        ``tipo_geral`` (conselhos e representações).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.composicoes_congresso(tipo="mpv")
        """

    @coleta(scrapers.ScraperSenadoMesaSenado)
    def mesa_senado(self):
        """A mesa diretora do Senado (API de Dados Abertos do Senado).

        Uma linha, com os cargos da Comissão Diretora em lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.mesa_senado()
        """

    @coleta(scrapers.ScraperSenadoMesaCongresso)
    def mesa_congresso(self):
        """A mesa diretora do Congresso (API de Dados Abertos do Senado).

        Uma linha, com os cargos e os membros das duas Casas em listas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.mesa_congresso()
        """

    @coleta(scrapers.ScraperSenadoReunioes)
    def reunioes(self):
        """As reuniões de comissão do Senado e do Congresso (API de Dados Abertos).

        Uma reunião por linha, com o colegiado, a situação, o presidente e as partes da pauta em lista. ``reunioes()``
        pede ``data_inicio`` (sem ``data_fim``, vai até hoje) e divide o período em janelas de um mês, ou pede
        ``id_reuniao``; o código inexistente sai sem linhas. A agenda começa em 2011. A consulta de um dia só vai à
        agenda do dia, e a de um mês inteiro, à do mês, com o mesmo registro.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.reunioes(data_inicio="2024-11-01", data_fim="2024-11-30")
        """

    @coleta(scrapers.ScraperSenadoReunioesDocumentos)
    def reunioes_documentos(self):
        """O endereço da pauta ou do resultado da última reunião de comissões (API de Dados Abertos).

        Uma linha por comissão, com o endereço do PDF, que não é baixado. ``reunioes_documentos()`` pede
        ``sigla_comissao`` e ``tipo_documento`` (``pauta``, ``pautacheia`` ou ``resultado``). A comissão inexistente, ou
        sem o documento pedido, sai sem linhas; a sigla diferencia maiúsculas (``CEsp``).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.reunioes_documentos(sigla_comissao=["CCJ", "CAE"], tipo_documento="pauta")
        """

    @coleta(scrapers.ScraperSenadoReferencias)
    def referencias(self):
        """As listas de referência do Senado (API de Dados Abertos).

        Os tipos, siglas, classes e códigos que as demais tabelas do Senado usam: tipos de colegiado, de cargo e de
        sessão, partidos, legislaturas, tipos de norma, assuntos, siglas e entes dos processos. ``referencias()`` pede
        ``tabela``, o caminho da lista na API (``processo/siglas``); cada lista tem colunas próprias, e a que ela não
        traz fica vazia.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.referencias(tabela=["processo/siglas", "composicao/lista/partidos"])
        """

    @coleta(scrapers.ScraperSenadoAutores)
    def autores(self):
        """Os autores de processos em tramitação no Senado e no Congresso (API de Dados Abertos).

        Um parlamentar por linha, com quantos processos de autoria dele tramitam hoje. ``autores()`` não tem
        parâmetros. O parlamentar autor por mais de um mandato (deputado e depois senador) vem uma vez por forma de
        tratamento.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.autores()
        """

    @coleta(scrapers.ScraperSenadoProcessosEmTramitacao)
    def processos_em_tramitacao(self):
        """Os processos em tramitação no Senado e no Congresso, por colegiado (API de Dados Abertos).

        Uma linha por colegiado, tipo e ano, com quantos processos estão ali hoje. ``processos_em_tramitacao()`` aceita
        os filtros ``sigla_tipo``, ``ano`` e ``sigla_comissao`` (``PLEN`` é o Plenário); sem eles, vêm todos os
        colegiados.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.processos_em_tramitacao(sigla_comissao="CCJ")
        """

    @coleta(scrapers.ScraperSenadoDistribuicaoAutoria)
    def distribuicao_autoria(self):
        """A distribuição dos processos de cada senador pelas comissões (API de Dados Abertos).

        Uma linha por comissão e senador, com quantos processos de autoria dele tramitam ali hoje.
        ``distribuicao_autoria()`` pede ``sigla_comissao`` ou ``id_senador`` (um dos dois, valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.distribuicao_autoria(sigla_comissao="CCJ")
        """

    @coleta(scrapers.ScraperSenadoDistribuicaoRelatoria)
    def distribuicao_relatoria(self):
        """A distribuição das relatorias de uma comissão do Senado (API de Dados Abertos).

        Uma linha por senador relator e unidade em que estão hoje os processos da comissão que ele relata.
        ``distribuicao_relatoria()`` pede ``sigla_comissao`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.distribuicao_relatoria(sigla_comissao="CCJ")
        """

    @coleta(scrapers.ScraperSenadoVetos)
    def vetos(self):
        """Os vetos presidenciais (Congresso Nacional) (API de Dados Abertos do Senado).

        Um veto por linha, com o projeto vetado, a norma gerada e a mensagem. ``vetos()`` pede ``ano`` (desde
        1994) ou ``situacao`` (``encerrados``, ``aposrcn`` ou ``antesrcn``, as em tramitação depois e antes da
        Resolução 1/2013-CN), um dos dois; um ano por vez. O ano da série sem vetos (1996, 1997) sai vazio, e o ano
        fora dela levanta ``APIError``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.vetos(ano=2024)
        """

    @coleta(scrapers.ScraperSenadoVetosDispositivos)
    def vetos_dispositivos(self):
        """Os dispositivos de um veto presidencial, com o resultado (API de Dados Abertos do Senado).

        Um dispositivo por linha, com o texto, a razão do veto e o resultado (mantido, rejeitado).
        ``vetos_dispositivos()`` pede ``id_veto`` (o ``codigo`` de ``senado.vetos()``) ou ``codigo_materia`` (o
        ``materia_codigo``), valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.vetos_dispositivos(id_veto=17011)
        """

    @coleta(scrapers.ScraperSenadoVetosVotacoes)
    def vetos_votacoes(self):
        """A votação nominal de um dispositivo de veto (API de Dados Abertos do Senado).

        Uma linha por dispositivo, com os votos da Câmara e do Senado em listas (nome, partido, UF e voto).
        ``vetos_votacoes()`` pede ``id_dispositivo`` (o ``codigo`` de ``senado.vetos_dispositivos()``), valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.vetos_votacoes(id_dispositivo=32549)
        """

    @coleta(scrapers.ScraperSenadoNormas)
    def normas(self):
        """A pesquisa de normas federais (API de Dados Abertos do Senado).

        Uma norma por linha, com tipo, número, ementa e dia da assinatura. ``normas()`` pede ``numero``, ``ano`` ou
        ``data`` (dia da assinatura), ao menos um, e filtra também por ``tipo``. A pesquisa não pagina, e a busca sem
        norma sai vazia.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.normas(tipo="LEI", ano=2024)
        """

    @coleta(scrapers.ScraperSenadoNormasDetalhes)
    def normas_detalhes(self):
        """O detalhe de normas federais (API de Dados Abertos do Senado).

        Uma norma por linha, com as publicações, as normas que ela altera e que a alteram, os dispositivos citados, a
        catalogação e as classes, em listas. ``normas_detalhes()`` pede ``codigo`` (o ``id`` de ``senado.normas()``),
        ``urn`` ou ``identificacao`` (``LEI/14133/2021``), um dos três, valor ou lista. A norma inexistente não dá
        linha.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.normas_detalhes(identificacao="LEI/14133/2021")
        """

    @coleta(scrapers.ScraperSenadoTermos)
    def termos(self):
        """O catálogo de termos que indexa as normas (API de Dados Abertos do Senado).

        Um termo por linha, com o tipo (Conceito, Órgão Público, Partido Político...). ``termos()`` filtra por
        ``pesquisa`` (palavra inteira, sem diferenciar maiúsculas nem acentos) e ``tipo`` (código do tipo); sem filtro,
        vem o catálogo inteiro.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.termos(pesquisa="saude")
        """

    @coleta(scrapers.ScraperSenadoOrcamentoLotes)
    def orcamento_lotes(self):
        """Os lotes de emendas ao orçamento (API de Dados Abertos do Senado).

        Um lote por linha: o autor (parlamentar, bancada, comissão), o projeto de lei orçamentária (LOA, LDO, PPA), o
        ano de execução e quantas emendas o lote tem. ``orcamento_lotes()`` não tem parâmetros: a API devolve a lista
        completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.orcamento_lotes()
        """

    @coleta(scrapers.ScraperSenadoOrcamentoOficios)
    def orcamento_oficios(self):
        """Os ofícios de apoio às emendas ao orçamento (API de Dados Abertos do Senado).

        Um ofício por linha, com quem assina e as emendas apoiadas em lista (favorecido, órgão, ação, empenho).
        ``orcamento_oficios()`` sem parâmetros traz todos; com ``protocolo`` (o ``numero_protocolo_apresentacao``) ou,
        no ofício sem protocolo, ``codigo`` (o ``id``), valor ou lista, só esses.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.orcamento_oficios(protocolo="CD261249149000")
        """

    @coleta(scrapers.ScraperSenadoNotasTaquigraficas)
    def notas_taquigraficas(self):
        """As notas taquigráficas de sessões e reuniões (API de Dados Abertos do Senado).

        Um quarto (o trecho de cerca de 4 minutos em que os taquígrafos dividem o encontro) por linha, com o texto, o
        áudio e as falas do quarto em lista. ``notas_taquigraficas()`` pede ``id_sessao`` (o ``codigo_sessao`` de
        ``senado.sessoes()``) ou ``id_reuniao`` (o ``codigo`` de ``senado.reunioes()``), valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.notas_taquigraficas(id_sessao=597365)
        """

    @coleta(scrapers.ScraperSenadoVideos)
    def videos(self):
        """Os trechos de vídeo de sessões e reuniões (API de Dados Abertos do Senado).

        Um trecho por fala, com quem fala, a duração e os endereços do vídeo, do áudio e da miniatura. ``videos()`` pede
        ``id_sessao`` (o ``codigo_sessao`` de ``senado.sessoes()``) ou ``id_reuniao`` (o ``codigo`` de
        ``senado.reunioes()``), valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.videos(id_reuniao=15014)
        """

    @coleta(scrapers.ScraperSenadoReunioesNotas)
    def reunioes_notas(self):
        """O indicador de notas taquigráficas das reuniões de comissão (API de Dados Abertos do Senado).

        Uma linha por reunião: se ela tem notas taquigráficas (S ou N) e o endereço da página delas no portal. O texto
        das notas está em ``senado.notas_taquigraficas()``. ``reunioes_notas()`` pede ``id_reuniao`` (o ``codigo`` de
        ``senado.reunioes()``), valor ou lista; a reunião inexistente sai sem linhas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.reunioes_notas(id_reuniao=[15061, 15032])
        """

    @coleta(scrapers.ScraperSenadoCeaps)
    def ceaps(self):
        """As despesas da cota parlamentar dos senadores (CEAPS)
        (API de Dados Abertos Administrativos do Senado).

        Uma despesa reembolsada por linha: o senador, o tipo de despesa, o fornecedor, o comprovante e o valor.
        ``ceaps()`` pede ``ano``, um por vez (a série começa em 2008), e aceita ``formato="csv"``, que traz as
        mesmas despesas pelo CSV que a API publica.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.ceaps(ano=2025)
            >>> df = senado.ceaps(ano=2025, formato="csv")
        """

    @coleta(scrapers.ScraperSenadoRecursosUtilizados)
    def recursos_utilizados(self):
        """O resumo anual dos recursos usados por um senador
        (API de Dados Abertos Administrativos do Senado).

        Um senador por linha: a cota parlamentar e os gastos fora dela por tipo, os benefícios e o pessoal do gabinete e
        dos escritórios. ``recursos_utilizados()`` pede ``id_senador`` (de senador em exercício), valor ou lista, e
        aceita ``ano`` (sem ele, o ano corrente).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.recursos_utilizados(id_senador=5012, ano=2024)
        """

    @coleta(scrapers.ScraperSenadoAuxilioMoradia)
    def auxilio_moradia(self):
        """O auxílio-moradia e os imóveis funcionais dos senadores
        (API de Dados Abertos Administrativos do Senado).

        Um senador por linha, com o partido e a UF pelos quais foi eleito e se recebe auxílio-moradia ou ocupa imóvel
        funcional. ``auxilio_moradia()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.auxilio_moradia()
        """

    @coleta(scrapers.ScraperSenadoEscritoriosApoio)
    def escritorios_apoio(self):
        """Os escritórios de apoio dos senadores nos estados
        (API de Dados Abertos Administrativos do Senado).

        Um escritório por linha, com o senador, o endereço e o telefone. ``escritorios_apoio()`` não tem parâmetros: a
        API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.escritorios_apoio()
        """

    @coleta(scrapers.ScraperSenadoGabinetes)
    def gabinetes(self):
        """Os gabinetes dos senadores em exercício
        (API de Dados Abertos Administrativos do Senado).

        Um senador por linha: o endereço, os telefones e o e-mail do gabinete, o chefe de gabinete, a data de
        nascimento, o partido, a UF e o mandato. ``gabinetes()`` traz todos, ou só os de ``id_senador`` (valor ou
        lista); ``formato="hal"`` traz a mesma lista com os links de cada senador nas duas APIs do Senado.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.gabinetes()
            >>> df = senado.gabinetes(id_senador=5012)
        """

    @coleta(scrapers.ScraperSenadoQuantitativosSenadores)
    def quantitativos_senadores(self):
        """A contagem de senadores e ex-senadores na folha de pagamento
        (API de Dados Abertos Administrativos do Senado).

        Uma data por linha, de quatro em quatro meses, de dezembro de 2017 a dezembro de 2021: os cargos ocupados e
        vagos, os aposentados, os instituidores e os beneficiários de pensão. ``quantitativos_senadores()`` só aceita
        ``formato`` (``"json"`` ou ``"csv"``): a API devolve a série completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quantitativos_senadores()
        """

    @coleta(scrapers.ScraperSenadoContratos)
    def contratos(self):
        """Os contratos do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um contrato, acordo, credenciamento ou ata por linha: o fornecedor, o objeto, a licitação, as datas e os órgãos
        gestores. ``contratos()`` aceita ``status`` (valor ou lista; o padrão traz também os encerrados, que a API
        omite), ``ano``, ``numero``, ``fornecedor`` (não acha os poucos nomes cadastrados com minúsculas), ``cnpj_cpf``,
        ``sub_especie``, ``objeto``, ``mao_de_obra``, ``obra_engenharia`` e ``formato``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratos(status="VIGENTE", sub_especie="CT")
        """

    @coleta(scrapers.ScraperSenadoAtasRegistroPreco)
    def atas_registro_preco(self):
        """As atas de registro de preços do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma ata por linha, desde 2017 (as anteriores estão em ``senado.contratos()``, com ``sub_especie="RP"``).
        ``atas_registro_preco()`` aceita ``status`` (valor ou lista), ``ano``, ``numero``, ``fornecedor``, ``cnpj_cpf``,
        ``objeto``, ``obra_engenharia`` e ``formato``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.atas_registro_preco(ano=2024)
        """

    @coleta(scrapers.ScraperSenadoNotasEmpenho)
    def notas_empenho(self):
        """As notas de empenho do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma nota de empenho por linha, com as colunas das atas. ``notas_empenho()`` aceita ``status`` (valor ou lista),
        ``ano``, ``numero``, ``fornecedor``, ``cnpj_cpf``, ``objeto``, ``obra_engenharia`` e ``formato``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.notas_empenho(ano=2024)
        """

    @coleta(scrapers.ScraperSenadoEmpresasContratadas)
    def empresas_contratadas(self):
        """As empresas contratadas pelo Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma empresa por linha, com a lista dos contratos e das atas dela. ``empresas_contratadas()`` aceita ``nome``,
        ``cnpj_cpf``, ``status``, ``mao_de_obra`` e ``formato``. A API omite algumas empresas da lista, e o raspador
        avisa disso em toda busca, salvo a que acha a empresa pelo CNPJ.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.empresas_contratadas(nome="dell")
        """

    @coleta(scrapers.ScraperSenadoLicitacoes)
    def licitacoes(self):
        """As licitações do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma licitação por linha, desde 2006, com os avisos e documentos em lista. ``licitacoes()`` aceita ``numero``,
        ``objeto`` e ``formato``; o filtro de data da API não funciona, e o corte por período é na coluna ``abertura``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.licitacoes(numero="16/2018")
        """

    @coleta(scrapers.ScraperSenadoContratacoesDiretas)
    def contratacoes_diretas(self):
        """As contratações do Senado sem licitação
        (API de Dados Abertos Administrativos do Senado).

        Uma dispensa ou inexigibilidade por linha, com o valor. ``contratacoes_diretas()`` aceita ``ano`` e
        ``vigentes``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratacoes_diretas(ano=2024)
        """

    @coleta(scrapers.ScraperSenadoLicitacoesConvocacoes)
    def licitacoes_convocacoes(self):
        """As convocações públicas do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um chamamento, audiência pública ou procedimento de manifestação de interesse por linha.
        ``licitacoes_convocacoes()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.licitacoes_convocacoes()
        """

    @coleta(scrapers.ScraperSenadoLicitacoesCredenciamentos)
    def licitacoes_credenciamentos(self):
        """Os editais de credenciamento do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um edital por linha, com a situação e os endereços. ``licitacoes_credenciamentos()`` não tem parâmetros: a API
        devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.licitacoes_credenciamentos()
        """

    @coleta(scrapers.ScraperSenadoSenadoresAposentados)
    def senadores_aposentados(self):
        """Os ex-senadores aposentados, com a remuneração
        (API de Dados Abertos Administrativos do Senado).

        Um ex-senador por linha: o regime (IPC ou PSSC), o início da aposentadoria e a remuneração, em reais.
        A API devolve a lista completa; ``senadores_aposentados()`` só aceita ``formato`` (``"json"`` ou ``"csv"``,
        com as mesmas linhas).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_aposentados()
        """

    @coleta(scrapers.ScraperSenadoSenadoresAposentadosRegime)
    def senadores_aposentados_regime(self):
        """Os ex-senadores aposentados de um regime
        (API de Dados Abertos Administrativos do Senado).

        Um ex-senador por linha, com a data da aposentadoria. ``senadores_aposentados_regime()`` pede ``regime``, valor
        ou lista: ``"ipc"`` (Instituto de Previdência dos Congressistas) ou ``"pssc"`` (Plano de Seguridade Social dos
        Congressistas). A remuneração está em ``senado.senadores_aposentados()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_aposentados_regime(regime=["ipc", "pssc"])
        """

    @coleta(scrapers.ScraperSenadoSenadoresPensionistas)
    def senadores_pensionistas(self):
        """Os pensionistas de ex-senadores, pelo IPC
        (API de Dados Abertos Administrativos do Senado).

        Um pensionista por linha, com o início e o fim da pensão (``---`` na que não tem data para acabar).
        ``senadores_pensionistas()`` não tem parâmetros: a API devolve a lista completa, sem dizer de qual ex-senador é
        a pensão.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_pensionistas()
        """

    @coleta(scrapers.ScraperSenadoServidores)
    def servidores(self):
        """O cadastro de servidores e parlamentares do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um vínculo por linha, com a situação (ativo, aposentado, desligado), o cargo, a função, a lotação, a cessão e o
        ano da admissão. ``servidores()`` sem parâmetros traz todo o cadastro (cerca de 23 mil registros). Aceita os
        filtros ``vinculo``, ``situacao``, ``lotacao`` (a sigla) e ``cargo`` (o nome inteiro), ou ``recorte``
        (``ativos``, ``inativos``, ``comissionados``, ``efetivos``), valor ou lista, que não se combina com eles.
        ``formato="csv"`` traz os mesmos registros pelo CSV da API, sem o código da função. Os aposentados têm a
        situação ``APOSENTADO``: ``situacao="INATIVO"``, que a API aceita, não traz registro.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores(situacao="ATIVO", cargo="ADVOGADO")
        """

    @coleta(scrapers.ScraperSenadoServidoresAtivos)
    def servidores_ativos(self):
        """Os servidores ativos do Senado, com jornada e lotação na hierarquia
        (API de Dados Abertos Administrativos do Senado).

        Um servidor por linha, com o que o cadastro de ``senado.servidores()`` não traz: o dia da admissão, a
        jornada, o afastamento em curso, o regime de frequência e a lotação do Senado até a unidade. Os parlamentares
        ficam de fora. ``servidores_ativos()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_ativos()
        """

    @coleta(scrapers.ScraperSenadoServidoresAposentados)
    def servidores_aposentados(self):
        """Os servidores aposentados do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um aposentado por linha, com a categoria, o cargo, o dia e o tipo da aposentadoria. ``servidores_aposentados()``
        pede um destes parâmetros, valor ou lista: ``vinculo`` (``efetivos`` ou ``comissionados``, a lista completa),
        ``matricula_efetivo`` ou ``matricula_comissionado``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_aposentados(vinculo=["efetivos", "comissionados"])
        """

    @coleta(scrapers.ScraperSenadoServidoresCedidosAoSenado)
    def servidores_cedidos_ao_senado(self):
        """Os servidores de outros órgãos em exercício no Senado
        (API de Dados Abertos Administrativos do Senado).

        Um servidor por linha, com o início do exercício e a lotação. ``servidores_cedidos_ao_senado()`` pede ``grupo``,
        valor ou lista: ``cedidos/para-senado`` (com o órgão de origem, sem os da Infraero),
        ``cedidos/infraero-para-senado`` ou ``exercicio-provisorio``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_cedidos_ao_senado(
            ...     grupo=["cedidos/para-senado", "cedidos/infraero-para-senado"]
            ... )
        """

    @coleta(scrapers.ScraperSenadoServidoresCedidosPeloSenado)
    def servidores_cedidos_pelo_senado(self):
        """Os servidores do Senado cedidos a outros órgãos
        (API de Dados Abertos Administrativos do Senado).

        Um servidor por linha, com o cargo, a categoria e o órgão de destino. ``servidores_cedidos_pelo_senado()`` não
        tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_cedidos_pelo_senado()
        """

    @coleta(scrapers.ScraperSenadoServidoresExonerados)
    def servidores_exonerados(self):
        """As exonerações de servidores do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma exoneração por linha, desde 2022, com a forma e os dias do início do exercício e da vacância. A mesma pessoa
        pode ter várias. ``servidores_exonerados()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_exonerados()
        """

    @coleta(scrapers.ScraperSenadoServidoresPensionistas)
    def servidores_pensionistas(self):
        """Os pensionistas do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um pensionista por linha, com o fundamento e o início da pensão, e o nome, o cargo e o óbito de quem a
        instituiu. ``servidores_pensionistas()`` só aceita ``formato``: a API devolve a lista completa, e
        ``formato="csv"`` traz os mesmos registros e campos pelo CSV dela.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_pensionistas()
        """

    @coleta(scrapers.ScraperSenadoServidoresReferencias)
    def servidores_referencias(self):
        """As listas de cargos e de lotações do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um item por linha. ``servidores_referencias()`` pede ``tabela``, valor ou lista: ``cargos`` (só o nome, que se
        repete) ou ``lotacoes`` (a sigla e o nome).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.servidores_referencias(tabela="lotacoes")
        """

    @coleta(scrapers.ScraperSenadoEstagiarios)
    def estagiarios(self):
        """Os estagiários do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um estagiário por linha, com o curso e a unidade. ``estagiarios()`` não tem parâmetros: a API devolve a lista
        completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.estagiarios()
        """

    @coleta(scrapers.ScraperSenadoRemuneracoes)
    def remuneracoes(self):
        """A folha de pagamento do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por pessoa e tipo de folha (Normal ou Suplementar), com cada parcela em reais. ``remuneracoes()`` pede
        ``ano`` (um por vez) e ``mes`` (valor ou lista), a partir de janeiro de 2013.
        ``grupo="servidores/pensionistas"`` usa a rota de pensionistas, que em 24/12/2026 devolvia a mesma folha dos
        servidores (a busca avisa).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.remuneracoes(ano=2026, mes=[10, 11])
        """

    @coleta(scrapers.ScraperSenadoHorasExtras)
    def horas_extras(self):
        """As horas extras pagas no Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por servidor e mês de prestação, com o valor pago e os dias na lista ``horas_extras``.
        ``horas_extras()`` pede ``ano`` (um por vez) e ``mes`` (valor ou lista) do pagamento, a partir de janeiro de
        2013.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.horas_extras(ano=2026, mes=11)
        """

    @coleta(scrapers.ScraperSenadoQuantitativosPessoal)
    def quantitativos_pessoal(self):
        """Os quantitativos de servidores efetivos, aposentados e pensões
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por padrão da carreira. ``vagos`` e ``total_ativo`` são do plano de carreira inteiro e se repetem nas
        linhas dele. ``quantitativos_pessoal()`` não tem filtro: só ``formato``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quantitativos_pessoal()
        """

    @coleta(scrapers.ScraperSenadoQuantitativosCargosFuncoes)
    def quantitativos_cargos_funcoes(self):
        """Os quantitativos de cargos em comissão e funções de confiança
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por nível, com os ocupados (com e sem vínculo) e os vagos. ``quantitativos_cargos_funcoes()`` não tem
        filtro: só ``formato``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quantitativos_cargos_funcoes()
        """

    @coleta(scrapers.ScraperSenadoPrevisaoAposentadoria)
    def previsao_aposentadoria(self):
        """A previsão de aposentadoria dos servidores do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por cargo e mês em que o direito é adquirido, com a quantidade de servidores.
        ``previsao_aposentadoria()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.previsao_aposentadoria()
        """

    @coleta(scrapers.ScraperSenadoQuadroEstabilidade)
    def quadro_estabilidade(self):
        """O quadro de servidores estáveis e não estáveis
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por cargo, com a quantidade hoje, a anterior e a variação. ``quadro_estabilidade()`` não tem
        parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quadro_estabilidade()
        """

    @coleta(scrapers.ScraperSenadoDiretoresCoordenadores)
    def diretores_coordenadores(self):
        """Os diretores e coordenadores do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um setor por linha, com o setor superior, o contato, o titular e, se houver, o substituto em exercício.
        ``diretores_coordenadores()`` não tem filtro: só ``formato="agrupado"``, a rota que agrupa as mesmas linhas por
        setor superior.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.diretores_coordenadores()
        """

    @coleta(scrapers.ScraperSenadoQuadroCargosEfetivos)
    def quadro_cargos_efetivos(self):
        """O quadro de cargos efetivos
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por especialidade, com os cargos ocupados e vagos hoje, os anteriores e a variação.
        ``quadro_cargos_efetivos()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quadro_cargos_efetivos()
        """

    @coleta(scrapers.ScraperSenadoQuadroCargosEfetivosCategorias)
    def quadro_cargos_efetivos_categorias(self):
        """Os totais dos cargos efetivos por categoria
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por categoria, com as especialidades na lista ``cargos``, e o total geral na última, com ``categoria``
        nula. ``quadro_cargos_efetivos_categorias()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quadro_cargos_efetivos_categorias()
        """

    @coleta(scrapers.ScraperSenadoQuadroFuncoesComissionadas)
    def quadro_funcoes_comissionadas(self):
        """O quadro de funções comissionadas
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por referência (FC-1 a FC-7), com o total hoje e no ano anterior, as ocupadas e as livres.
        ``quadro_funcoes_comissionadas()`` não tem parâmetros: a API devolve a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.quadro_funcoes_comissionadas()
        """

    @coleta(scrapers.ScraperSenadoContratacoesItens)
    def contratacoes_itens(self):
        """Os itens de uma contratação do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um item por linha, com a descrição e a quantidade. ``contratacoes_itens()`` pede ``id_contratacao``, valor ou
        lista, com o tipo na frente do id: ``contratos/9373``, ``atas_registro_preco/423`` ou ``notas_empenho/7593``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratacoes_itens(id_contratacao=["contratos/9373", "notas_empenho/7593"])
        """

    @coleta(scrapers.ScraperSenadoContratacoesGarantias)
    def contratacoes_garantias(self):
        """As garantias de uma contratação do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma garantia por linha, com o tipo, o valor e o vencimento. ``contratacoes_garantias()`` pede
        ``id_contratacao``, valor ou lista, com o tipo na frente do id (``contratos/9373``). Só contratos apareceram com
        garantias.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratacoes_garantias(id_contratacao="contratos/9373")
        """

    @coleta(scrapers.ScraperSenadoContratacoesPagamentos)
    def contratacoes_pagamentos(self):
        """Os pagamentos de uma contratação do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um pagamento por linha, com o valor cobrado, a multa, a glosa e os documentos fiscais da contratação inteira.
        ``contratacoes_pagamentos()`` pede ``id_contratacao``, valor ou lista, com o tipo na frente do id
        (``contratos/2412``). A API só tem os pagamentos de seis contratos (visto em 24/12/2026). Com ``formato="csv"``,
        ela só devolve o cabeçalho, mesmo nesses contratos, e o raspador avisa que o resultado saiu vazio.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratacoes_pagamentos(id_contratacao="contratos/2412")
        """

    @coleta(scrapers.ScraperSenadoContratacoesPagamentosDocumentos)
    def contratacoes_pagamentos_documentos(self):
        """Os documentos fiscais de um pagamento do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um documento por linha. ``contratacoes_pagamentos_documentos()`` pede ``id_pagamento``, valor ou lista: o
        ``id_contratacao`` e o ``id`` de ``senado.contratacoes_pagamentos()``, separados por barra
        (``contratos/3931/3862``).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratacoes_pagamentos_documentos(id_pagamento="contratos/3931/3862")
        """

    @coleta(scrapers.ScraperSenadoContratacoesPagamentosEmpenhos)
    def contratacoes_pagamentos_empenhos(self):
        """Os empenhos de um pagamento do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um empenho por linha, com a natureza da despesa e os valores. ``contratacoes_pagamentos_empenhos()`` pede
        ``id_pagamento``, valor ou lista: o ``id_contratacao`` e o ``id`` de ``senado.contratacoes_pagamentos()``,
        separados por barra (``contratos/3931/3862``).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratacoes_pagamentos_empenhos(id_pagamento="contratos/3931/3862")
        """

    @coleta(scrapers.ScraperSenadoContratosAditivos)
    def contratos_aditivos(self):
        """Os termos aditivos de um contrato do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um aditivo por linha, com o valor (negativo na supressão) e as datas. ``contratos_aditivos()`` pede
        ``id_contrato``, valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.contratos_aditivos(id_contrato=9373)
        """

    @coleta(scrapers.ScraperSenadoAtasAcionamentos)
    def atas_acionamentos(self):
        """Os acionamentos de uma ata de registro de preços do Senado
        (API de Dados Abertos Administrativos do Senado).

        Uma contratação feita com base na ata por linha. ``atas_acionamentos()`` pede ``id_ata``, valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.atas_acionamentos(id_ata=423)
        """

    @coleta(scrapers.ScraperSenadoLicitacoesDetalhamentos)
    def licitacoes_detalhamentos(self):
        """Os documentos publicados de uma licitação do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um comunicado, ata ou esclarecimento por linha, com os dados da licitação. ``licitacoes_detalhamentos()`` pede
        ``id_licitacao`` ou ``id_detalhamento`` (``202/322``, a licitação e o detalhamento), valor ou lista.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.licitacoes_detalhamentos(id_licitacao=202)
        """

    @coleta(scrapers.ScraperSenadoTerceirizados)
    def terceirizados(self):
        """Os terceirizados do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um terceirizado por linha, com a empresa, a lotação e o contrato. Sem parâmetros, ``terceirizados()`` traz os de
        todos os contratos; aceita ``id_contrato``, valor ou lista, e com ele ``situacao``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.terceirizados(id_contrato=9373)
        """

    @coleta(scrapers.ScraperSenadoMenoresAprendizes)
    def menores_aprendizes(self):
        """Os menores aprendizes do Senado
        (API de Dados Abertos Administrativos do Senado).

        Um aprendiz por linha, com o setor em que trabalha. ``menores_aprendizes()`` traz a lista completa.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.menores_aprendizes()
        """

    @coleta(scrapers.ScraperSenadoSessoes)
    def sessoes(self):
        """A agenda do plenário do Senado e do Congresso (API de Dados Abertos).

        Uma sessão por linha, em cada dia em que ela acontece (a que passa da meia-noite repete o código), com o tipo,
        a situação, os oradores e as matérias em lista. ``sessoes()`` pede ``data_inicio`` (sem ``data_fim``, vai até
        hoje) e faz uma consulta por mês. A agenda começa em dezembro de 2014.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes(data_inicio="2024-12-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperSenadoSessoesPauta)
    def sessoes_pauta(self):
        """A pauta das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

        Um item da pauta por linha, com a matéria e os resultados em lista. ``sessoes_pauta()`` pede ``id_sessao`` (o
        ``codigo_sessao`` de ``senado.sessoes()``); a sessão sem pauta sai sem linhas, e a inexistente levanta
        ``APIError`` (numa lista, fica de fora, com um aviso).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_pauta(id_sessao=273718)
        """

    @coleta(scrapers.ScraperSenadoSessoesDetalhes)
    def sessoes_detalhes(self):
        """O registro das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

        Uma sessão por linha, com o tipo, a situação, a abertura e o encerramento, e em listas a pauta, os oradores e
        os usos da palavra. ``sessoes_detalhes()`` pede ``id_sessao`` (o ``codigo_sessao`` de ``senado.sessoes()``); a
        inexistente levanta ``APIError`` (numa lista, fica de fora, com um aviso).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_detalhes(id_sessao=273718)
        """

    @coleta(scrapers.ScraperSenadoSessoesResultados)
    def sessoes_resultados(self):
        """O resultado das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

        Um item apreciado por linha, com os campos da sessão, a matéria e a deliberação. ``sessoes_resultados()`` pede
        ``data_inicio`` (sem ``data_fim``, vai até hoje) e faz uma consulta por mês. Os itens começam em fevereiro de
        2004, mas a deliberação só vem desde novembro de 2022: até 2018, o item vem sem ela, e de abril de 2017 a
        outubro de 2022 a API não traz nada (ali, use ``senado.sessoes_pauta()``), e a consulta que toca esses meses
        avisa com ``UserWarning``. A sessão de mais de um dia repete os itens em cada dia.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_resultados(data_inicio="2024-12-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperSenadoSessoesCongresso)
    def sessoes_congresso(self):
        """A agenda das sessões do Congresso Nacional (API de Dados Abertos do Senado).

        Uma sessão do Congresso por linha, em cada dia em que acontece, com o tipo (código e sigla), o evento, as
        matérias e os oradores. ``sessoes_congresso()`` pede ``data_inicio`` (sem ``data_fim``, vai até hoje) e faz uma
        consulta só; o dia único vai à agenda do dia. A agenda do Congresso começa em maio de 2012.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_congresso(data_inicio="2024-12-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperSenadoSessoesResultadosCongresso)
    def sessoes_resultados_congresso(self):
        """O resultado das sessões do Congresso Nacional num dia (API de Dados Abertos do Senado).

        Uma sessão do Congresso por linha, com a legislatura e, em listas, os itens com a apreciação, os vetos e as
        votações. ``sessoes_resultados_congresso()`` pede ``data_sessao`` (um dia ou uma lista, como ``data`` de
        ``senado.sessoes_congresso()``). O dia sem sessão sai sem linhas, também o que a API não traz: de abril de
        2017 a 2019, nenhum, e de 2020 a 2022, boa parte; o dia pedido nesse período avisa com ``UserWarning``. O código
        da sessão só cruza com o da agenda desde 15/08/2024.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_resultados_congresso(data_sessao="2024-12-19")
        """

    @coleta(scrapers.ScraperSenadoLegislaturas)
    def legislaturas(self):
        """A legislatura de um dia (API de Dados Abertos do Senado).

        Uma linha por dia pedido, com o número, o início, o fim e a eleição da legislatura e, em lista, as sessões
        legislativas. ``legislaturas()`` pede ``data`` (um dia ou uma lista); o dia anterior à primeira legislatura sai
        sem linhas.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.legislaturas(data="2024-12-19")
        """

    @coleta(scrapers.ScraperSenadoSessoesResumo)
    def sessoes_resumo(self):
        """O resumo das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

        Uma sessão por linha, com a sessão legislativa, o tipo, a situação e, na realizada, a abertura e o encerramento
        com o login e o nome de quem os registrou no painel, como a API os publica, e em listas as partes e a Mesa.
        ``sessoes_resumo()`` pede ``id_sessao`` (o ``codigo_sessao`` de ``senado.sessoes()``); a inexistente levanta
        ``APIError`` (numa lista, fica de fora, com um aviso).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_resumo(id_sessao=449578)
        """

    @coleta(scrapers.ScraperSenadoSessoesRealizadas)
    def sessoes_realizadas(self):
        """O registro das sessões plenárias realizadas do Senado e do Congresso (API de Dados Abertos).

        Uma sessão realizada por linha, com a abertura e o encerramento e, em listas, os usos da palavra e os itens
        apreciados, cada um com os resultados, os usos da palavra e as discussões. São as colunas
        ``encontro_realizado_*`` de ``senado.sessoes_detalhes()``, sem o prefixo. ``sessoes_realizadas()`` pede
        ``id_sessao``; a sessão não realizada sai sem linhas, e a inexistente levanta ``APIError`` (numa lista, fica de
        fora, com um aviso).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_realizadas(id_sessao=448189)
        """

    @coleta(scrapers.ScraperSenadoSessoesProximas)
    def sessoes_proximas(self):
        """A agenda do plenário do Senado e do Congresso dos próximos 30 dias, em iCal (API de Dados
        Abertos).

        Uma sessão por linha, do dia da consulta a 30 dias depois, com as propriedades do evento do calendário como
        colunas (``dtstart``, ``summary``, ``location``, ``organizer``, ``description``); ``uid`` é o código da sessão.
        ``sessoes_proximas()`` não pede parâmetros. Para um período qualquer, com mais campos, use ``senado.sessoes()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.sessoes_proximas()
        """

    @coleta(scrapers.ScraperSenadoSenadores)
    def senadores(self):
        """Os senadores em exercício hoje (API de Dados Abertos do Senado).

        Uma linha por senador, com o mandato atual e o bloco. Filtros: ``uf`` e ``participacao`` (T ou S).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores()
            >>> df = senado.senadores(uf="SP")
        """

    @coleta(scrapers.ScraperSenadoSenadoresAfastados)
    def senadores_afastados(self):
        """Os senadores afastados hoje (API de Dados Abertos do Senado).

        Uma linha por senador fora de exercício, com as colunas de ``senado.senadores()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_afastados()
        """

    @coleta(scrapers.ScraperSenadoSenadoresLegislatura)
    def senadores_legislatura(self):
        """Os senadores com mandato numa legislatura (API de Dados Abertos do Senado).

        Uma linha por senador e legislatura. ``senadores_legislatura()`` pede ``legislatura`` (valor ou lista), ou o
        intervalo ``legislatura_inicio`` e ``legislatura_fim`` (numa consulta, uma linha por senador, com
        ``legislatura`` nula), e aceita ``uf``, ``participacao`` (T ou S) e ``exercicio`` (S ou N).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_legislatura(legislatura=57)
            >>> df = senado.senadores_legislatura(legislatura=[55, 56, 57], uf="SP")
        """

    @coleta(scrapers.ScraperSenadoSenadoresDetalhes)
    def senadores_detalhes(self):
        """Os dados pessoais e de contato de senadores (API de Dados Abertos do Senado).

        Uma linha por senador. ``senadores_detalhes()`` pede ``id_senador`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_detalhes(id_senador=[5672, 5012])
        """

    @coleta(scrapers.ScraperSenadoSenadoresProfissoes)
    def senadores_profissoes(self):
        """As profissões de senadores (API de Dados Abertos do Senado).

        Uma linha por profissão. ``senadores_profissoes()`` pede ``id_senador`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_profissoes(id_senador=4981)
        """

    @coleta(scrapers.ScraperSenadoSenadoresMandatos)
    def senadores_mandatos(self):
        """Os mandatos de senadores (API de Dados Abertos do Senado).

        Uma linha por mandato, com suplentes, exercícios e partidos em listas. ``senadores_mandatos()`` pede
        ``id_senador`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_mandatos(id_senador=4981)
        """

    @coleta(scrapers.ScraperSenadoSenadoresLicencas)
    def senadores_licencas(self):
        """As licenças e os afastamentos de senadores (API de Dados Abertos do Senado).

        Uma linha por licença. ``senadores_licencas()`` pede ``id_senador`` (valor ou lista); ``data_inicio`` e
        ``data_fim`` filtram pelo início da licença.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_licencas(id_senador=4981, data_inicio="2020-01-01")
        """

    @coleta(scrapers.ScraperSenadoSenadoresHistoricoAcademico)
    def senadores_historico_academico(self):
        """O histórico acadêmico de senadores (API de Dados Abertos do Senado).

        Uma linha por curso. ``senadores_historico_academico()`` pede ``id_senador`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_historico_academico(id_senador=5012)
        """

    @coleta(scrapers.ScraperSenadoSenadoresFiliacoes)
    def senadores_filiacoes(self):
        """As filiações partidárias de senadores (API de Dados Abertos do Senado).

        Uma linha por filiação. ``senadores_filiacoes()`` pede ``id_senador`` (valor ou lista).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_filiacoes(id_senador=5672)
        """

    @coleta(scrapers.ScraperSenadoSenadoresComissoes)
    def senadores_comissoes(self):
        """As comissões de que senadores são ou foram membros (API de Dados Abertos do Senado).

        Uma linha por participação. ``senadores_comissoes()`` pede ``id_senador`` (valor ou lista) e aceita
        ``ativo`` (S ou N) e ``sigla_comissao``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_comissoes(id_senador=5672, ativo="S")
        """

    @coleta(scrapers.ScraperSenadoSenadoresCargos)
    def senadores_cargos(self):
        """Os cargos de senadores em comissões (API de Dados Abertos do Senado).

        Uma linha por cargo. ``senadores_cargos()`` pede ``id_senador`` (valor ou lista) e aceita ``ativo``
        (S ou N) e ``sigla_comissao``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.senadores_cargos(id_senador=4981)
        """

    @coleta(scrapers.ScraperSenadoVotacoes)
    def votacoes(self):
        """As votações nominais do Plenário do Senado (API de Dados Abertos).

        Uma linha por votação, com o voto de cada senador na coluna ``votos``. Sem
        ``id_senador``, ``id_processo``, ``codigo_sessao``, ``codigo_materia``, ``numero`` ou
        ``ano``, ``votacoes()`` pede ``data_inicio`` e divide o período em janelas de 12 meses.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.votacoes(data_inicio="2023-01-01", data_fim="2024-12-31")
            >>> df = senado.votacoes(id_senador=5672)
        """

    @coleta(scrapers.ScraperSenadoVotacoesComissao)
    def votacoes_comissao(self):
        """As votações nas comissões do Senado e do Congresso (API de Dados Abertos).

        ``votacoes_comissao()`` pede um de ``id_senador``, ``sigla_comissao`` ou ``materia`` (``"PEC 45/2019"``),
        com valor ou lista; ``data_inicio`` e ``data_fim`` são opcionais.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.votacoes_comissao(sigla_comissao="CCJ", data_inicio="2024-01-01")
            >>> df = senado.votacoes_comissao(materia="PEC 45/2019")
        """

    @coleta(scrapers.ScraperSenadoOrientacoes)
    def orientacoes(self):
        """A orientação das lideranças nas votações do Plenário do Senado (API de Dados Abertos).

        Uma linha por votação, com as orientações em ``orientacoes_lideranca``.
        ``orientacoes()`` pede ``data_inicio`` (sem ``data_fim``, vai até hoje).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.orientacoes(data_inicio="2024-12-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperSenadoSupridos)
    def supridos(self):
        """Os servidores que receberam suprimento de fundos num ano
        (API de Dados Abertos Administrativos do Senado).

        Uma linha por ato de concessão, com o suprido, o órgão dele e o ato numa lista de um: quem recebeu vários atos
        se repete. O suprimento de fundos é o adiantamento a um servidor para despesas que não esperam a contratação
        normal. ``supridos()`` pede ``ano``, um por vez (a série começa em 2013).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.supridos(ano=2025)
            >>> df = senado.supridos(ano=2025, formato="csv")  # pelo CSV da API
        """

    @coleta(scrapers.ScraperSenadoSupridosAtos)
    def supridos_atos(self):
        """Os atos de concessão de suprimento de fundos de um ano
        (API de Dados Abertos Administrativos do Senado).

        Um ato por linha: o suprido, o processo, os totais, os prazos e, em listas, os empenhos e as compras.
        ``supridos_atos()`` pede ``ano``, um por vez (a série começa em 2013).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.supridos_atos(ano=2025)
            >>> df = senado.supridos_atos(ano=2025, formato="csv")  # pelo CSV da API
        """

    @coleta(scrapers.ScraperSenadoSupridosEmpenhos)
    def supridos_empenhos(self):
        """Os empenhos dos atos de concessão de suprimento de fundos de um ano
        (API de Dados Abertos Administrativos do Senado).

        Um empenho por linha, com a natureza da despesa e os valores concedido e executado. ``supridos_empenhos()`` pede
        ``ano``, um por vez (a série começa em 2013).

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.supridos_empenhos(ano=2025)
            >>> df = senado.supridos_empenhos(ano=2025, formato="csv")  # pelo CSV da API
        """

    @coleta(scrapers.ScraperSenadoSupridosTransacoes)
    def supridos_transacoes(self):
        """As compras feitas com suprimento de fundos, desde 2020
        (API de Dados Abertos Administrativos do Senado).

        Um objeto comprado por linha, com o fornecedor, o comprovante e o valor da transação, que se repetem em cada
        objeto dela. ``supridos_transacoes()`` pede ``ano``, um por vez. Até 2019, use
        ``senado.supridos_movimentacoes()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.supridos_transacoes(ano=2025)
            >>> df = senado.supridos_transacoes(ano=2025, formato="csv")  # pelo CSV da API
        """

    @coleta(scrapers.ScraperSenadoSupridosMovimentacoes)
    def supridos_movimentacoes(self):
        """As compras feitas com suprimento de fundos, até 2019
        (API de Dados Abertos Administrativos do Senado).

        Um subtipo de despesa por linha, com o fornecedor, o comprovante e o valor da movimentação, que se repetem em
        cada subtipo dela. Os subtipos podem ser também de outra movimentação: ver a coluna ``id``.
        ``supridos_movimentacoes()`` pede ``ano``, um por vez, de 2013 a 2019. De 2020 em diante, use
        ``senado.supridos_transacoes()``.

        Examples:
            >>> senado = raspe.scraper("senado")
            >>> df = senado.supridos_movimentacoes(ano=2018)
            >>> df = senado.supridos_movimentacoes(ano=2018, formato="csv")  # pelo CSV da API
        """
