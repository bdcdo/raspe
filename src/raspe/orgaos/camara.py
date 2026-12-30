"""Câmara dos Deputados."""

from raspe import scrapers
from raspe.orgao import Orgao, coleta


class Camara(Orgao):
    """Câmara dos Deputados.

    A legislação federal sai da busca do portal; as demais coletas, da API de Dados Abertos e dos
    arquivos anuais que a Câmara publica.
    """

    @coleta(scrapers.ScraperCamaraDeputados)
    def legislacao(self):
        """A legislação federal já publicada, na busca do portal da Câmara.

        ``ano`` tem quatro dígitos, e ``tipo_materia`` é o tipo de norma como no filtro do site, em qualquer
        caixa e com ou sem acentos; vários vão separados por vírgula. Projetos de lei e demais proposições
        estão em ``camara.proposicoes()``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.legislacao(pesquisa="saúde", ano=2023, tipo_materia="Lei Ordinária")
        """

    @coleta(scrapers.ScraperCamaraProposicoes)
    def proposicoes(self):
        """As proposições da Câmara dos Deputados, pela API oficial de Dados Abertos.

        Lista projetos de lei, PECs, requerimentos e demais proposições, tenham
        virado norma ou não. Para a legislação já publicada, use ``camara.legislacao()``.
        ``pesquisa`` procura na ementa e nas palavras-chave; para procurar também no inteiro teor,
        use ``camara.proposicoes_busca()``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes(pesquisa="telemedicina", ano=2020)
        """

    @coleta(scrapers.ScraperCamaraProposicoesBusca)
    def proposicoes_busca(self):
        """As proposições na busca do site da Câmara, que procura também no inteiro teor.

        Acha mais do que ``camara.proposicoes()`` numa busca por termo, e traz a situação, os
        autores e os relatores de cada proposição. A rota do site não é documentada e pode mudar.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes_busca(pesquisa='"jogos de azar"', sigla_tipo="PL,PDL", ano=2019)
        """

    @coleta(scrapers.ScraperCamaraArquivos)
    def arquivos(self):
        """Os arquivos de dados abertos da Câmara (por ano, por legislatura ou únicos).

        ``arquivos(arquivo=..., ano=...)`` baixa um arquivo inteiro num pedido só: todos os votos de um ano
        (``votacoesVotos``), as proposições apresentadas num ano (``proposicoes``), as despesas da cota
        parlamentar de todos os deputados (``cotas``). ``orgaosDeputados`` pede ``legislatura``; os arquivos
        únicos (``deputados``, ``frentes``...) não pedem nada. As colunas são as do CSV, em snake_case e como
        texto, sem schema de saída; nos arquivos separados por ano ou legislatura, ``ano_arquivo`` ou
        ``legislatura_arquivo`` vem na frente. Ano sem arquivo levanta ``ScraperError``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> votos = camara.arquivos(arquivo="votacoesVotos", ano=2024)
            >>> deputados = camara.arquivos(arquivo="deputados")
        """

    @coleta(scrapers.ScraperCamaraVotacoes)
    def votacoes(self):
        """As votações da Câmara dos Deputados, pela API oficial de Dados Abertos.

        ``votacoes()`` busca por período (``data_inicio`` e ``data_fim``) ou pelas votações de uma
        proposição (``id_proposicao``), de um órgão (``id_orgao``, com período) ou de um evento
        (``id_evento``). Cada id aceita valor ou lista e volta como coluna. O período longo sai em
        várias consultas, porque a API corta o resultado sem avisar.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.votacoes(data_inicio="2024-01-01", data_fim="2024-06-30")
            >>> df = camara.votacoes(id_proposicao=[2239462, 2196833])
        """

    @coleta(scrapers.ScraperCamaraVotacoesDetalhes)
    def votacoes_detalhes(self):
        """Os detalhes das votações da Câmara dos Deputados (API de Dados Abertos).

        ``votacoes_detalhes(id_votacao=...)`` aceita um id ou uma lista (os ``id`` de ``camara.votacoes()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.votacoes_detalhes(id_votacao="1713431-120")
        """

    @coleta(scrapers.ScraperCamaraVotos)
    def votos(self):
        """Os votos dos deputados nas votações nominais da Câmara (API de Dados Abertos).

        ``votos(id_votacao=...)`` aceita um id ou uma lista. Votação simbólica não tem votos.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.votos(id_votacao=["1713431-120", "1713431-127"])
        """

    @coleta(scrapers.ScraperCamaraOrientacoes)
    def orientacoes(self):
        """A orientação das lideranças nas votações da Câmara (API de Dados Abertos).

        ``orientacoes(id_votacao=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.orientacoes(id_votacao="1713431-120")
        """

    @coleta(scrapers.ScraperCamaraListaDeputados)
    def deputados(self):
        """A lista de deputados da Câmara, pela API oficial de Dados Abertos.

        ``deputados()`` filtra por ``id_legislatura`` (valor ou lista), ``data_inicio`` e ``data_fim``, ``sigla_uf``,
        ``sigla_partido``, ``sigla_sexo`` e ``nome``. Sem legislatura nem datas, a API lista só os deputados em
        exercício hoje. Uma linha por deputado, legislatura e partido.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados(id_legislatura=57, sigla_uf="PB")
        """

    @coleta(scrapers.ScraperCamaraDeputadosDetalhes)
    def deputados_detalhes(self):
        """Os dados pessoais e o último status de deputados da Câmara (API de Dados Abertos).

        ``deputados_detalhes(id_deputado=...)`` aceita um id ou uma lista (os ``id`` de ``camara.deputados()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_detalhes(id_deputado=74041)
        """

    @coleta(scrapers.ScraperCamaraDespesas)
    def deputados_despesas(self):
        """As despesas da cota parlamentar de deputados da Câmara (API de Dados Abertos).

        ``deputados_despesas(id_deputado=..., ano=...)``: exige ``ano`` ou ``id_legislatura``, porque sem eles a API
        devolve só os últimos meses. Filtra também por ``mes`` e ``cnpj_cpf_fornecedor``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_despesas(id_deputado=[74041, 204379], ano=2024)
        """

    @coleta(scrapers.ScraperCamaraDeputadosFrentes)
    def deputados_frentes(self):
        """As frentes parlamentares de deputados da Câmara (API de Dados Abertos).

        ``deputados_frentes(id_deputado=...)`` aceita um id ou uma lista e traz as frentes de todas as legislaturas.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_frentes(id_deputado=74041)
        """

    @coleta(scrapers.ScraperCamaraDeputadosHistorico)
    def deputados_historico(self):
        """As mudanças no exercício do mandato de deputados da Câmara (API de Dados Abertos).

        ``deputados_historico(id_deputado=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_historico(id_deputado=74041)
        """

    @coleta(scrapers.ScraperCamaraDeputadosMandatosExternos)
    def deputados_mandatos_externos(self):
        """Os outros cargos eletivos de deputados da Câmara (API de Dados Abertos).

        ``deputados_mandatos_externos(id_deputado=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_mandatos_externos(id_deputado=74041)
        """

    @coleta(scrapers.ScraperCamaraDeputadosOcupacoes)
    def deputados_ocupacoes(self):
        """Os empregos e atividades de deputados da Câmara (API de Dados Abertos).

        ``deputados_ocupacoes(id_deputado=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_ocupacoes(id_deputado=74041)
        """

    @coleta(scrapers.ScraperCamaraDeputadosOrgaos)
    def deputados_orgaos(self):
        """Os órgãos de que deputados da Câmara foram ou são membros (API de Dados Abertos).

        ``deputados_orgaos(id_deputado=..., data_inicio=...)``: exige ``data_inicio``, porque sem ela a API lista só os
        órgãos de hoje; sem ``data_fim``, vai até hoje.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_orgaos(id_deputado=74041, data_inicio="2023-02-01")
        """

    @coleta(scrapers.ScraperCamaraDeputadosProfissoes)
    def deputados_profissoes(self):
        """As profissões declaradas por deputados da Câmara (API de Dados Abertos).

        ``deputados_profissoes(id_deputado=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.deputados_profissoes(id_deputado=74041)
        """

    @coleta(scrapers.ScraperCamaraProposicoesDetalhes)
    def proposicoes_detalhes(self):
        """Os detalhes e o status atual de proposições da Câmara (API de Dados Abertos).

        ``proposicoes_detalhes(id_proposicao=...)`` aceita um id ou uma lista (os ``id`` de ``camara.proposicoes()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes_detalhes(id_proposicao=2239462)
        """

    @coleta(scrapers.ScraperCamaraProposicoesAutores)
    def proposicoes_autores(self):
        """Os autores de proposições da Câmara (API de Dados Abertos).

        ``proposicoes_autores(id_proposicao=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes_autores(id_proposicao=[2239462, 2350000])
        """

    @coleta(scrapers.ScraperCamaraProposicoesInteiroTeor)
    def proposicoes_inteiro_teor(self):
        """O arquivo do inteiro teor das proposições da Câmara.

        Aceita ``id_proposicao`` ou ``url_inteiro_teor``, um valor ou uma lista, e devolve o arquivo em
        bytes na coluna ``conteudo``. Das proposições anteriores a abril de 2002, a Câmara só tem o Diário
        digitalizado: a linha traz o endereço dele em ``url_diario``. Com a opção ``pasta`` de
        ``raspe.scraper()``, os arquivos ficam guardados nela, e o que já está lá não é baixado de novo.

        Examples:
            >>> camara = raspe.scraper("camara", pasta="textos")
            >>> df = camara.proposicoes_inteiro_teor(id_proposicao=[2239462, 2190788])
        """

    @coleta(scrapers.ScraperCamaraProposicoesRelacionadas)
    def proposicoes_relacionadas(self):
        """As proposições relacionadas a proposições da Câmara (API de Dados Abertos).

        ``proposicoes_relacionadas(id_proposicao=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes_relacionadas(id_proposicao=2239462)
        """

    @coleta(scrapers.ScraperCamaraProposicoesTemas)
    def proposicoes_temas(self):
        """As áreas temáticas de proposições da Câmara (API de Dados Abertos).

        ``proposicoes_temas(id_proposicao=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes_temas(id_proposicao=2239462)
        """

    @coleta(scrapers.ScraperCamaraProposicoesTramitacoes)
    def proposicoes_tramitacoes(self):
        """O histórico de tramitação de proposições da Câmara (API de Dados Abertos).

        ``proposicoes_tramitacoes(id_proposicao=...)`` aceita um id ou uma lista; ``data_inicio`` e ``data_fim`` são
        opcionais (sem elas, vem o histórico inteiro).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.proposicoes_tramitacoes(id_proposicao=2239462)
        """

    @coleta(scrapers.ScraperCamaraDiscursos)
    def discursos(self):
        """Os discursos de deputados da Câmara (API de Dados Abertos).

        ``discursos(id_deputado=...)`` aceita um id ou uma lista (os ``id`` de ``camara.deputados()``) e pede
        ``data_inicio``; sem ``data_fim``, vai até hoje. O período longo sai em janelas de 4 anos.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.discursos(id_deputado=74041, data_inicio="2023-02-01")
        """

    @coleta(scrapers.ScraperCamaraOrgaos)
    def orgaos(self):
        """A lista de órgãos da Câmara (comissões, Mesa, Plenário...), pela API de Dados Abertos.

        Filtra por ``sigla``, ``cod_tipo_orgao`` e pela data de criação (``data_inicio`` e ``data_fim``); sem
        datas, vêm os órgãos sem data de fim.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.orgaos(cod_tipo_orgao=2)
        """

    @coleta(scrapers.ScraperCamaraOrgaosDetalhes)
    def orgaos_detalhes(self):
        """Os detalhes de órgãos da Câmara (API de Dados Abertos).

        ``orgaos_detalhes(id_orgao=...)`` aceita um id ou uma lista (os ``id`` de ``camara.orgaos()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.orgaos_detalhes(id_orgao=2003)
        """

    @coleta(scrapers.ScraperCamaraOrgaosMembros)
    def orgaos_membros(self):
        """Os membros de órgãos da Câmara num período (API de Dados Abertos).

        ``orgaos_membros(id_orgao=...)`` aceita um id ou uma lista e pede ``data_inicio``; sem ``data_fim``, vai até
        hoje.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.orgaos_membros(id_orgao=2003, data_inicio="2023-02-01")
        """

    @coleta(scrapers.ScraperCamaraEventos)
    def eventos(self):
        """Os eventos da Câmara (sessões, reuniões, audiências), pela API de Dados Abertos.

        ``eventos(data_inicio=...)``: exige ``data_inicio``, porque sem ela a API devolve só os eventos em volta de
        hoje. Filtra por ``id_deputado`` ou ``id_orgao`` (valor ou lista), ``cod_tipo_evento``, ``cod_situacao`` e
        ``cod_tipo_orgao``. Uma linha por evento e órgão.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.eventos(id_orgao=2003, data_inicio="2024-01-01", data_fim="2024-12-31")
        """

    @coleta(scrapers.ScraperCamaraEventosDetalhes)
    def eventos_detalhes(self):
        """Os detalhes de eventos da Câmara (API de Dados Abertos).

        ``eventos_detalhes(id_evento=...)`` aceita um id ou uma lista (os ``id`` de ``camara.eventos()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.eventos_detalhes(id_evento=72163)
        """

    @coleta(scrapers.ScraperCamaraEventosDeputados)
    def eventos_deputados(self):
        """A presença de deputados em eventos da Câmara (API de Dados Abertos).

        ``eventos_deputados(id_evento=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.eventos_deputados(id_evento=72163)
        """

    @coleta(scrapers.ScraperCamaraEventosOrgaos)
    def eventos_orgaos(self):
        """Os órgãos que promovem eventos da Câmara (API de Dados Abertos).

        ``eventos_orgaos(id_evento=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.eventos_orgaos(id_evento=72163)
        """

    @coleta(scrapers.ScraperCamaraEventosPauta)
    def eventos_pauta(self):
        """A pauta de eventos da Câmara (API de Dados Abertos).

        ``eventos_pauta(id_evento=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.eventos_pauta(id_evento=72163)
        """

    @coleta(scrapers.ScraperCamaraPartidos)
    def partidos(self):
        """Os partidos da Câmara, pela API oficial de Dados Abertos.

        ``partidos()`` filtra por ``sigla``, ``id_legislatura``, ``data_inicio`` e ``data_fim``. Sem filtro, a API lista
        só os partidos com deputados em exercício hoje.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.partidos(data_inicio="1990-01-01")
        """

    @coleta(scrapers.ScraperCamaraPartidosDetalhes)
    def partidos_detalhes(self):
        """A situação, o líder e as páginas de partidos da Câmara (API de Dados Abertos).

        ``partidos_detalhes(id_partido=...)`` aceita um id ou uma lista (os ``id`` de ``camara.partidos()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.partidos_detalhes(id_partido=36898)
        """

    @coleta(scrapers.ScraperCamaraPartidosMembros)
    def partidos_membros(self):
        """Os deputados de partidos da Câmara (API de Dados Abertos).

        ``partidos_membros(id_partido=...)`` traz os membros de hoje; as datas e ``id_legislatura`` não dão o histórico
        (use ``camara.deputados(id_legislatura=..., sigla_partido=...)``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.partidos_membros(id_partido=36844)
        """

    @coleta(scrapers.ScraperCamaraPartidosLideres)
    def partidos_lideres(self):
        """Os líderes e vice-líderes de partidos da Câmara na legislatura atual (API de Dados
        Abertos).

        ``partidos_lideres(id_partido=...)`` aceita um id ou uma lista. Outras legislaturas: ``camara.lideres()``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.partidos_lideres(id_partido=37906)
        """

    @coleta(scrapers.ScraperCamaraBlocos)
    def blocos(self):
        """Os blocos partidários e federações da Câmara (API de Dados Abertos).

        ``blocos()`` sem filtro traz os blocos em vigor; filtra por ``id_legislatura`` ou ``id_bloco`` (valor ou lista).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.blocos(id_legislatura=57)
        """

    @coleta(scrapers.ScraperCamaraBlocosPartidos)
    def blocos_partidos(self):
        """Os partidos de blocos da Câmara em vigor (API de Dados Abertos).

        ``blocos_partidos(id_bloco=...)`` aceita um id ou uma lista (os ``id`` de ``camara.blocos()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.blocos_partidos(id_bloco=589)
        """

    @coleta(scrapers.ScraperCamaraLegislaturas)
    def legislaturas(self):
        """As legislaturas da Câmara, com início e fim (API de Dados Abertos).

        ``legislaturas()`` traz todas; filtra por ``id_legislatura`` (valor ou lista) ou ``data``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.legislaturas()
        """

    @coleta(scrapers.ScraperCamaraLideres)
    def lideres(self):
        """Os líderes, vice-líderes e representantes de uma legislatura da Câmara (API de
        Dados Abertos).

        ``lideres(id_legislatura=...)`` aceita um id ou uma lista; há dados da 52ª legislatura em diante.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.lideres(id_legislatura=57)
        """

    @coleta(scrapers.ScraperCamaraMesa)
    def mesa(self):
        """A Mesa Diretora de legislaturas da Câmara (API de Dados Abertos).

        ``mesa(id_legislatura=...)`` aceita um id ou uma lista. Os dados abertos da Câmara têm a Mesa da 51ª
        legislatura (1999) em diante; das anteriores, a coleta avisa. A 51ª, que a API omite, sai do arquivo
        ``legislaturasMesas``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.mesa(id_legislatura=57)
        """

    @coleta(scrapers.ScraperCamaraFrentes)
    def frentes(self):
        """As frentes parlamentares da Câmara (API de Dados Abertos).

        ``frentes()`` traz as de todas as legislaturas; filtra por ``id_legislatura``.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.frentes(id_legislatura=57)
        """

    @coleta(scrapers.ScraperCamaraFrentesDetalhes)
    def frentes_detalhes(self):
        """O coordenador, o contato e o registro de frentes parlamentares da Câmara (API de
        Dados Abertos).

        ``frentes_detalhes(id_frente=...)`` aceita um id ou uma lista (os ``id`` de ``camara.frentes()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.frentes_detalhes(id_frente=55703)
        """

    @coleta(scrapers.ScraperCamaraFrentesMembros)
    def frentes_membros(self):
        """Os deputados de frentes parlamentares da Câmara (API de Dados Abertos).

        ``frentes_membros(id_frente=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.frentes_membros(id_frente=55703)
        """

    @coleta(scrapers.ScraperCamaraGrupos)
    def grupos(self):
        """Os grupos interparlamentares da Câmara (API de Dados Abertos).

        ``grupos()`` não tem filtro: traz os grupos ativos e inativos.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.grupos()
        """

    @coleta(scrapers.ScraperCamaraGruposDetalhes)
    def grupos_detalhes(self):
        """Os detalhes de grupos interparlamentares da Câmara (API de Dados Abertos).

        ``grupos_detalhes(id_grupo=...)`` aceita um id ou uma lista (os ``id`` de ``camara.grupos()``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.grupos_detalhes(id_grupo=4)
        """

    @coleta(scrapers.ScraperCamaraGruposHistorico)
    def grupos_historico(self):
        """As mudanças de estado de grupos interparlamentares da Câmara (API de Dados Abertos).

        ``grupos_historico(id_grupo=...)`` aceita um id ou uma lista.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.grupos_historico(id_grupo=4)
        """

    @coleta(scrapers.ScraperCamaraGruposMembros)
    def grupos_membros(self):
        """Os membros de grupos interparlamentares da Câmara (API de Dados Abertos).

        ``grupos_membros(id_grupo=..., data_inicio=...)``: exige ``data_inicio``, porque sem ela a API lista só os
        membros de hoje.

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.grupos_membros(id_grupo=4, data_inicio="2023-02-01")
        """

    @coleta(scrapers.ScraperCamaraReferencias)
    def referencias(self):
        """As tabelas de referência da Câmara: códigos e siglas dos filtros (API de Dados
        Abertos).

        ``referencias(tabela=...)`` aceita uma tabela ou uma lista: uma tabela (``"eventos/codTipoEvento"``), uma área
        com as listas que a API põe nela (``"deputados"``, com o nome de cada lista na coluna ``lista``) ou um endereço
        curto da API (``"uf"``).

        Examples:
            >>> camara = raspe.scraper("camara")
            >>> df = camara.referencias(tabela="eventos/codTipoEvento")
        """
