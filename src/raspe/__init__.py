"""
raspe - Raspadores para Pesquisas Acadêmicas

Biblioteca Python para coleta automatizada de dados de fontes brasileiras.
Fornece acesso simplificado a dados legislativos, jurídicos e acadêmicos.

Exemplo de uso:
    import raspe

    # Criar raspador da Presidência
    dados = raspe.presidencia(pesquisa="meio ambiente")

    # Criar raspador da Câmara
    dados = raspe.camara(pesquisa="educação")
"""

from importlib.metadata import version
from typing import Any

from . import scrapers
from .exceptions import SeleniumError  # Alias para compatibilidade
from .exceptions import (
    APIError,
    APIKeyError,
    BrowserError,
    CaptchaError,
    DriverNotInstalledError,
    RateLimitError,
    ScraperError,
    ValidationError,
)
from .utils import check, expand, extract, remove_duplicates, validar_data, validar_intervalo_datas

__version__ = version("raspe")


def presidencia(**kwargs):
    """
    Cria um raspador para dados da Presidência da República.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperPresidencia: Instância configurada do raspador.
    """
    return scrapers.ScraperPresidencia(**kwargs)


def ipea(**kwargs):
    """
    Cria um raspador para dados do IPEA (Instituto de Pesquisa Econômica Aplicada).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperIpea: Instância configurada do raspador.
    """
    return scrapers.ScraperIpea(**kwargs)


def senado(**kwargs):
    """
    Cria um raspador para dados do Senado Federal.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoFederal: Instância configurada do raspador.
    """
    return scrapers.ScraperSenadoFederal(**kwargs)


def camara(**kwargs):
    """
    Cria um raspador para dados da Câmara dos Deputados.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputados: Instância configurada do raspador.
    """
    return scrapers.ScraperCamaraDeputados(**kwargs)


def camara_proposicoes(**kwargs: Any) -> scrapers.ScraperCamaraProposicoes:
    """
    Cria um raspador para as proposições da Câmara dos Deputados, pela API oficial de Dados Abertos.

    Lista projetos de lei, PECs, requerimentos e demais proposições, tenham
    virado norma ou não. Para a legislação já publicada, use ``raspe.camara()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraProposicoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", ano=2020)
    """
    return scrapers.ScraperCamaraProposicoes(**kwargs)


def camara_arquivos(**kwargs: Any) -> scrapers.ScraperCamaraArquivos:
    """
    Cria um raspador para os arquivos de dados abertos da Câmara (por ano, por legislatura ou únicos).

    ``raspar(arquivo=..., ano=...)`` baixa um arquivo inteiro num pedido só: todos os votos de um ano
    (``votacoesVotos``), as proposições apresentadas num ano (``proposicoes``), as despesas da cota
    parlamentar de todos os deputados (``cotas``). ``orgaosDeputados`` pede ``legislatura``; os arquivos
    únicos (``deputados``, ``frentes``...) não pedem nada. As colunas são as do CSV, em snake_case e como
    texto, sem schema de saída; nos arquivos separados por ano ou legislatura, ``ano_arquivo`` ou
    ``legislatura_arquivo`` vem na frente. Ano sem arquivo levanta ``ScraperError``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraArquivos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> votos = raspe.camara_arquivos().raspar(arquivo="votacoesVotos", ano=2024)
        >>> deputados = raspe.camara_arquivos().raspar(arquivo="deputados")
    """
    return scrapers.ScraperCamaraArquivos(**kwargs)


def camara_votacoes(**kwargs: Any) -> scrapers.ScraperCamaraVotacoes:
    """
    Cria um raspador para as votações da Câmara dos Deputados, pela API oficial de Dados Abertos.

    ``raspar()`` busca por período (``data_inicio`` e ``data_fim``) ou pelas votações de uma
    proposição (``id_proposicao``), de um órgão (``id_orgao``, com período) ou de um evento
    (``id_evento``). Cada id aceita valor ou lista e volta como coluna. O período longo sai em
    várias consultas, porque a API corta o resultado sem avisar.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraVotacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_votacoes().raspar(data_inicio="2024-01-01", data_fim="2024-06-30")
        >>> df = raspe.camara_votacoes().raspar(id_proposicao=[2239462, 2196833])
    """
    return scrapers.ScraperCamaraVotacoes(**kwargs)


def camara_votacoes_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraVotacoesDetalhes:
    """
    Cria um raspador para os detalhes das votações da Câmara dos Deputados (API de Dados Abertos).

    ``raspar(id_votacao=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_votacoes()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraVotacoesDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_votacoes_detalhes().raspar(id_votacao="1713431-120")
    """
    return scrapers.ScraperCamaraVotacoesDetalhes(**kwargs)


def camara_votos(**kwargs: Any) -> scrapers.ScraperCamaraVotos:
    """
    Cria um raspador para os votos dos deputados nas votações nominais da Câmara (API de Dados Abertos).

    ``raspar(id_votacao=...)`` aceita um id ou uma lista. Votação simbólica não tem votos.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraVotos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_votos().raspar(id_votacao=["1713431-120", "1713431-127"])
    """
    return scrapers.ScraperCamaraVotos(**kwargs)


def camara_orientacoes(**kwargs: Any) -> scrapers.ScraperCamaraOrientacoes:
    """
    Cria um raspador para a orientação das lideranças nas votações da Câmara (API de Dados Abertos).

    ``raspar(id_votacao=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraOrientacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_orientacoes().raspar(id_votacao="1713431-120")
    """
    return scrapers.ScraperCamaraOrientacoes(**kwargs)


def camara_deputados(**kwargs: Any) -> scrapers.ScraperCamaraListaDeputados:
    """
    Cria um raspador para a lista de deputados da Câmara, pela API oficial de Dados Abertos.

    ``raspar()`` filtra por ``id_legislatura`` (valor ou lista), ``data_inicio`` e ``data_fim``, ``sigla_uf``,
    ``sigla_partido``, ``sigla_sexo`` e ``nome``. Sem legislatura nem datas, a API lista só os deputados em
    exercício hoje. Uma linha por deputado, legislatura e partido.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraListaDeputados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados().raspar(id_legislatura=57, sigla_uf="PB")
    """
    return scrapers.ScraperCamaraListaDeputados(**kwargs)


def camara_deputados_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosDetalhes:
    """
    Cria um raspador para os dados pessoais e o último status de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_deputados()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_detalhes().raspar(id_deputado=74041)
    """
    return scrapers.ScraperCamaraDeputadosDetalhes(**kwargs)


def camara_despesas(**kwargs: Any) -> scrapers.ScraperCamaraDespesas:
    """
    Cria um raspador para as despesas da cota parlamentar de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=..., ano=...)``: exige ``ano`` ou ``id_legislatura``, porque sem eles a API devolve
    só os últimos meses. Filtra também por ``mes`` e ``cnpj_cpf_fornecedor``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDespesas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_despesas().raspar(id_deputado=[74041, 204379], ano=2024)
    """
    return scrapers.ScraperCamaraDespesas(**kwargs)


def camara_deputados_frentes(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosFrentes:
    """
    Cria um raspador para as frentes parlamentares de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista e traz as frentes de todas as legislaturas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosFrentes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_frentes().raspar(id_deputado=74041)
    """
    return scrapers.ScraperCamaraDeputadosFrentes(**kwargs)


def camara_deputados_historico(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosHistorico:
    """
    Cria um raspador para as mudanças no exercício do mandato de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosHistorico: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_historico().raspar(id_deputado=74041)
    """
    return scrapers.ScraperCamaraDeputadosHistorico(**kwargs)


def camara_deputados_mandatos_externos(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosMandatosExternos:
    """
    Cria um raspador para os outros cargos eletivos de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosMandatosExternos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_mandatos_externos().raspar(id_deputado=74041)
    """
    return scrapers.ScraperCamaraDeputadosMandatosExternos(**kwargs)


def camara_deputados_ocupacoes(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosOcupacoes:
    """
    Cria um raspador para os empregos e atividades de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosOcupacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_ocupacoes().raspar(id_deputado=74041)
    """
    return scrapers.ScraperCamaraDeputadosOcupacoes(**kwargs)


def camara_deputados_orgaos(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosOrgaos:
    """
    Cria um raspador para os órgãos de que deputados da Câmara foram ou são membros (API de Dados Abertos).

    ``raspar(id_deputado=..., data_inicio=...)``: exige ``data_inicio``, porque sem ela a API lista só os
    órgãos de hoje; sem ``data_fim``, vai até hoje.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosOrgaos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_orgaos().raspar(id_deputado=74041, data_inicio="2023-02-01")
    """
    return scrapers.ScraperCamaraDeputadosOrgaos(**kwargs)


def camara_deputados_profissoes(**kwargs: Any) -> scrapers.ScraperCamaraDeputadosProfissoes:
    """
    Cria um raspador para as profissões declaradas por deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDeputadosProfissoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_deputados_profissoes().raspar(id_deputado=74041)
    """
    return scrapers.ScraperCamaraDeputadosProfissoes(**kwargs)


def camara_proposicoes_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraProposicoesDetalhes:
    """
    Cria um raspador para os detalhes e o status atual de proposições da Câmara (API de Dados Abertos).

    ``raspar(id_proposicao=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_proposicoes()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraProposicoesDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_proposicoes_detalhes().raspar(id_proposicao=2239462)
    """
    return scrapers.ScraperCamaraProposicoesDetalhes(**kwargs)


def camara_proposicoes_autores(**kwargs: Any) -> scrapers.ScraperCamaraProposicoesAutores:
    """
    Cria um raspador para os autores de proposições da Câmara (API de Dados Abertos).

    ``raspar(id_proposicao=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraProposicoesAutores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_proposicoes_autores().raspar(id_proposicao=[2239462, 2350000])
    """
    return scrapers.ScraperCamaraProposicoesAutores(**kwargs)


def camara_proposicoes_relacionadas(**kwargs: Any) -> scrapers.ScraperCamaraProposicoesRelacionadas:
    """
    Cria um raspador para as proposições relacionadas a proposições da Câmara (API de Dados Abertos).

    ``raspar(id_proposicao=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraProposicoesRelacionadas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_proposicoes_relacionadas().raspar(id_proposicao=2239462)
    """
    return scrapers.ScraperCamaraProposicoesRelacionadas(**kwargs)


def camara_proposicoes_temas(**kwargs: Any) -> scrapers.ScraperCamaraProposicoesTemas:
    """
    Cria um raspador para as áreas temáticas de proposições da Câmara (API de Dados Abertos).

    ``raspar(id_proposicao=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraProposicoesTemas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_proposicoes_temas().raspar(id_proposicao=2239462)
    """
    return scrapers.ScraperCamaraProposicoesTemas(**kwargs)


def camara_proposicoes_tramitacoes(**kwargs: Any) -> scrapers.ScraperCamaraProposicoesTramitacoes:
    """
    Cria um raspador para o histórico de tramitação de proposições da Câmara (API de Dados Abertos).

    ``raspar(id_proposicao=...)`` aceita um id ou uma lista; ``data_inicio`` e ``data_fim`` são opcionais
    (sem elas, vem o histórico inteiro).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraProposicoesTramitacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_proposicoes_tramitacoes().raspar(id_proposicao=2239462)
    """
    return scrapers.ScraperCamaraProposicoesTramitacoes(**kwargs)


def camara_discursos(**kwargs: Any) -> scrapers.ScraperCamaraDiscursos:
    """
    Cria um raspador para os discursos de deputados da Câmara (API de Dados Abertos).

    ``raspar(id_deputado=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_deputados()``) e pede
    ``data_inicio``; sem ``data_fim``, vai até hoje. O período longo sai em janelas de 4 anos.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraDiscursos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_discursos().raspar(id_deputado=74041, data_inicio="2023-02-01")
    """
    return scrapers.ScraperCamaraDiscursos(**kwargs)


def camara_orgaos(**kwargs: Any) -> scrapers.ScraperCamaraOrgaos:
    """
    Cria um raspador para a lista de órgãos da Câmara (comissões, Mesa, Plenário...), pela API de Dados Abertos.

    Filtra por ``sigla``, ``cod_tipo_orgao`` e pela data de criação (``data_inicio`` e ``data_fim``); sem
    datas, vêm os órgãos sem data de fim.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraOrgaos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_orgaos().raspar(cod_tipo_orgao=2)
    """
    return scrapers.ScraperCamaraOrgaos(**kwargs)


def camara_orgaos_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraOrgaosDetalhes:
    """
    Cria um raspador para os detalhes de órgãos da Câmara (API de Dados Abertos).

    ``raspar(id_orgao=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_orgaos()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraOrgaosDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_orgaos_detalhes().raspar(id_orgao=2003)
    """
    return scrapers.ScraperCamaraOrgaosDetalhes(**kwargs)


def camara_orgaos_membros(**kwargs: Any) -> scrapers.ScraperCamaraOrgaosMembros:
    """
    Cria um raspador para os membros de órgãos da Câmara num período (API de Dados Abertos).

    ``raspar(id_orgao=...)`` aceita um id ou uma lista e pede ``data_inicio``; sem ``data_fim``, vai até hoje.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraOrgaosMembros: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_orgaos_membros().raspar(id_orgao=2003, data_inicio="2023-02-01")
    """
    return scrapers.ScraperCamaraOrgaosMembros(**kwargs)


def camara_eventos(**kwargs: Any) -> scrapers.ScraperCamaraEventos:
    """
    Cria um raspador para os eventos da Câmara (sessões, reuniões, audiências), pela API de Dados Abertos.

    ``raspar(data_inicio=...)``: exige ``data_inicio``, porque sem ela a API devolve só os eventos em volta de
    hoje. Filtra por ``id_deputado`` ou ``id_orgao`` (valor ou lista), ``cod_tipo_evento``, ``cod_situacao`` e
    ``cod_tipo_orgao``. Uma linha por evento e órgão.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraEventos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_eventos().raspar(id_orgao=2003, data_inicio="2024-01-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperCamaraEventos(**kwargs)


def camara_eventos_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraEventosDetalhes:
    """
    Cria um raspador para os detalhes de eventos da Câmara (API de Dados Abertos).

    ``raspar(id_evento=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_eventos()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraEventosDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_eventos_detalhes().raspar(id_evento=72163)
    """
    return scrapers.ScraperCamaraEventosDetalhes(**kwargs)


def camara_eventos_deputados(**kwargs: Any) -> scrapers.ScraperCamaraEventosDeputados:
    """
    Cria um raspador para a presença de deputados em eventos da Câmara (API de Dados Abertos).

    ``raspar(id_evento=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraEventosDeputados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_eventos_deputados().raspar(id_evento=72163)
    """
    return scrapers.ScraperCamaraEventosDeputados(**kwargs)


def camara_eventos_orgaos(**kwargs: Any) -> scrapers.ScraperCamaraEventosOrgaos:
    """
    Cria um raspador para os órgãos que promovem eventos da Câmara (API de Dados Abertos).

    ``raspar(id_evento=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraEventosOrgaos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_eventos_orgaos().raspar(id_evento=72163)
    """
    return scrapers.ScraperCamaraEventosOrgaos(**kwargs)


def camara_eventos_pauta(**kwargs: Any) -> scrapers.ScraperCamaraEventosPauta:
    """
    Cria um raspador para a pauta de eventos da Câmara (API de Dados Abertos).

    ``raspar(id_evento=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraEventosPauta: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_eventos_pauta().raspar(id_evento=72163)
    """
    return scrapers.ScraperCamaraEventosPauta(**kwargs)


def camara_partidos(**kwargs: Any) -> scrapers.ScraperCamaraPartidos:
    """
    Cria um raspador para os partidos da Câmara, pela API oficial de Dados Abertos.

    ``raspar()`` filtra por ``sigla``, ``id_legislatura``, ``data_inicio`` e ``data_fim``. Sem filtro, a API lista
    só os partidos com deputados em exercício hoje.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraPartidos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_partidos().raspar(data_inicio="1990-01-01")
    """
    return scrapers.ScraperCamaraPartidos(**kwargs)


def camara_partidos_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraPartidosDetalhes:
    """
    Cria um raspador para a situação, o líder e as páginas de partidos da Câmara (API de Dados Abertos).

    ``raspar(id_partido=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_partidos()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraPartidosDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_partidos_detalhes().raspar(id_partido=36898)
    """
    return scrapers.ScraperCamaraPartidosDetalhes(**kwargs)


def camara_partidos_membros(**kwargs: Any) -> scrapers.ScraperCamaraPartidosMembros:
    """
    Cria um raspador para os deputados de partidos da Câmara (API de Dados Abertos).

    ``raspar(id_partido=...)`` traz os membros de hoje; as datas e ``id_legislatura`` não dão o histórico (use
    ``raspe.camara_deputados(id_legislatura=..., sigla_partido=...)``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraPartidosMembros: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_partidos_membros().raspar(id_partido=36844)
    """
    return scrapers.ScraperCamaraPartidosMembros(**kwargs)


def camara_partidos_lideres(**kwargs: Any) -> scrapers.ScraperCamaraPartidosLideres:
    """
    Cria um raspador para os líderes e vice-líderes de partidos da Câmara na legislatura atual (API de Dados
    Abertos).

    ``raspar(id_partido=...)`` aceita um id ou uma lista. Outras legislaturas: ``raspe.camara_lideres()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraPartidosLideres: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_partidos_lideres().raspar(id_partido=37906)
    """
    return scrapers.ScraperCamaraPartidosLideres(**kwargs)


def camara_blocos(**kwargs: Any) -> scrapers.ScraperCamaraBlocos:
    """
    Cria um raspador para os blocos partidários e federações da Câmara (API de Dados Abertos).

    ``raspar()`` sem filtro traz os blocos em vigor; filtra por ``id_legislatura`` ou ``id_bloco`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraBlocos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_blocos().raspar(id_legislatura=57)
    """
    return scrapers.ScraperCamaraBlocos(**kwargs)


def camara_blocos_partidos(**kwargs: Any) -> scrapers.ScraperCamaraBlocosPartidos:
    """
    Cria um raspador para os partidos de blocos da Câmara em vigor (API de Dados Abertos).

    ``raspar(id_bloco=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_blocos()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraBlocosPartidos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_blocos_partidos().raspar(id_bloco=589)
    """
    return scrapers.ScraperCamaraBlocosPartidos(**kwargs)


def camara_legislaturas(**kwargs: Any) -> scrapers.ScraperCamaraLegislaturas:
    """
    Cria um raspador para as legislaturas da Câmara, com início e fim (API de Dados Abertos).

    ``raspar()`` traz todas; filtra por ``id_legislatura`` (valor ou lista) ou ``data``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraLegislaturas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_legislaturas().raspar()
    """
    return scrapers.ScraperCamaraLegislaturas(**kwargs)


def camara_lideres(**kwargs: Any) -> scrapers.ScraperCamaraLideres:
    """
    Cria um raspador para os líderes, vice-líderes e representantes de uma legislatura da Câmara (API de
    Dados Abertos).

    ``raspar(id_legislatura=...)`` aceita um id ou uma lista; há dados da 52ª legislatura em diante.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraLideres: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_lideres().raspar(id_legislatura=57)
    """
    return scrapers.ScraperCamaraLideres(**kwargs)


def camara_mesa(**kwargs: Any) -> scrapers.ScraperCamaraMesa:
    """
    Cria um raspador para a Mesa Diretora de legislaturas da Câmara (API de Dados Abertos).

    ``raspar(id_legislatura=...)`` aceita um id ou uma lista; há dados da 52ª legislatura em diante.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraMesa: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_mesa().raspar(id_legislatura=57)
    """
    return scrapers.ScraperCamaraMesa(**kwargs)


def camara_frentes(**kwargs: Any) -> scrapers.ScraperCamaraFrentes:
    """
    Cria um raspador para as frentes parlamentares da Câmara (API de Dados Abertos).

    ``raspar()`` traz as de todas as legislaturas; filtra por ``id_legislatura``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraFrentes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_frentes().raspar(id_legislatura=57)
    """
    return scrapers.ScraperCamaraFrentes(**kwargs)


def camara_frentes_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraFrentesDetalhes:
    """
    Cria um raspador para o coordenador, o contato e o registro de frentes parlamentares da Câmara (API de
    Dados Abertos).

    ``raspar(id_frente=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_frentes()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraFrentesDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_frentes_detalhes().raspar(id_frente=55703)
    """
    return scrapers.ScraperCamaraFrentesDetalhes(**kwargs)


def camara_frentes_membros(**kwargs: Any) -> scrapers.ScraperCamaraFrentesMembros:
    """
    Cria um raspador para os deputados de frentes parlamentares da Câmara (API de Dados Abertos).

    ``raspar(id_frente=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraFrentesMembros: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_frentes_membros().raspar(id_frente=55703)
    """
    return scrapers.ScraperCamaraFrentesMembros(**kwargs)


def camara_grupos(**kwargs: Any) -> scrapers.ScraperCamaraGrupos:
    """
    Cria um raspador para os grupos interparlamentares da Câmara (API de Dados Abertos).

    ``raspar()`` não tem filtro: traz os grupos ativos e inativos.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraGrupos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_grupos().raspar()
    """
    return scrapers.ScraperCamaraGrupos(**kwargs)


def camara_grupos_detalhes(**kwargs: Any) -> scrapers.ScraperCamaraGruposDetalhes:
    """
    Cria um raspador para os detalhes de grupos interparlamentares da Câmara (API de Dados Abertos).

    ``raspar(id_grupo=...)`` aceita um id ou uma lista (os ``id`` de ``raspe.camara_grupos()``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraGruposDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_grupos_detalhes().raspar(id_grupo=4)
    """
    return scrapers.ScraperCamaraGruposDetalhes(**kwargs)


def camara_grupos_historico(**kwargs: Any) -> scrapers.ScraperCamaraGruposHistorico:
    """
    Cria um raspador para as mudanças de estado de grupos interparlamentares da Câmara (API de Dados Abertos).

    ``raspar(id_grupo=...)`` aceita um id ou uma lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraGruposHistorico: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_grupos_historico().raspar(id_grupo=4)
    """
    return scrapers.ScraperCamaraGruposHistorico(**kwargs)


def camara_grupos_membros(**kwargs: Any) -> scrapers.ScraperCamaraGruposMembros:
    """
    Cria um raspador para os membros de grupos interparlamentares da Câmara (API de Dados Abertos).

    ``raspar(id_grupo=..., data_inicio=...)``: exige ``data_inicio``, porque sem ela a API lista só os membros
    de hoje.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraGruposMembros: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_grupos_membros().raspar(id_grupo=4, data_inicio="2023-02-01")
    """
    return scrapers.ScraperCamaraGruposMembros(**kwargs)


def camara_referencias(**kwargs: Any) -> scrapers.ScraperCamaraReferencias:
    """
    Cria um raspador para as tabelas de referência da Câmara: códigos e siglas dos filtros (API de Dados
    Abertos).

    ``raspar(tabela=...)`` aceita uma tabela ou uma lista: uma tabela (``"eventos/codTipoEvento"``), uma área com
    as listas que a API põe nela (``"deputados"``, com o nome de cada lista na coluna ``lista``) ou um endereço curto
    da API (``"uf"``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCamaraReferencias: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.camara_referencias().raspar(tabela="eventos/codTipoEvento")
    """
    return scrapers.ScraperCamaraReferencias(**kwargs)


def senado_processos(**kwargs: Any) -> scrapers.ScraperSenadoProcessos:
    """
    Cria um raspador para os processos legislativos do Senado Federal, pela API oficial de Dados Abertos.

    Lista projetos de lei, PECs, requerimentos e demais processos do Senado e
    do Congresso Nacional, tenham virado norma ou não. Para a legislação já
    publicada, use ``raspe.senado()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoProcessos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_processos().raspar(pesquisa="telemedicina", ano=2020)
    """
    return scrapers.ScraperSenadoProcessos(**kwargs)


def senado_processos_detalhes(**kwargs: Any) -> scrapers.ScraperSenadoProcessosDetalhes:
    """
    Cria um raspador para os detalhes de processos do Senado (API de Dados Abertos).

    Uma linha por processo, com ementa, autoria, situação, deliberação, norma gerada e as listas de
    autuações, despachos e processos relacionados. ``raspar()`` pede ``id_processo`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoProcessosDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_processos_detalhes().raspar(id_processo=[8294609, 8713398])
    """
    return scrapers.ScraperSenadoProcessosDetalhes(**kwargs)


def senado_documentos(**kwargs: Any) -> scrapers.ScraperSenadoDocumentos:
    """
    Cria um raspador para os documentos apresentados em processos do Senado (API de Dados Abertos).

    Uma linha por documento. Sem ``id_processo``, ``id_documento``, ``codigo_materia``, ``id_autor`` ou
    ``id_ente_autor``, ``raspar()`` pede ``data_inicio`` e divide o período em janelas de 6 meses.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDocumentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_documentos().raspar(id_processo=8294609)
        >>> df = raspe.senado_documentos().raspar(sigla_colegiado="CCJ", sigla_tipo="PARECER", data_inicio="2024-01-01")
    """
    return scrapers.ScraperSenadoDocumentos(**kwargs)


def senado_emendas(**kwargs: Any) -> scrapers.ScraperSenadoEmendas:
    """
    Cria um raspador para as emendas a processos do Senado (API de Dados Abertos).

    Uma linha por emenda. Sem nenhum outro filtro, ``raspar()`` pede ``data_inicio`` e divide o período
    em janelas de 12 meses.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoEmendas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_emendas().raspar(id_processo=8294609)
        >>> df = raspe.senado_emendas().raspar(data_inicio="2024-01-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperSenadoEmendas(**kwargs)


def senado_relatorias(**kwargs: Any) -> scrapers.ScraperSenadoRelatorias:
    """
    Cria um raspador para as relatorias de processos do Senado (API de Dados Abertos).

    Uma linha por relator designado. Com ``id_processo``, ``codigo_materia`` ou ``id_senador`` (valor ou
    lista), vem o histórico inteiro; com ``data_referencia``, as relatorias em curso naquele dia; sem
    nenhum deles, as em curso hoje. Não há filtro por período (ver ``ScraperSenadoRelatorias``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoRelatorias: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_relatorias().raspar(id_senador=[5672, 5012])
        >>> df = raspe.senado_relatorias().raspar(data_referencia="2024-11-12", sigla_tipo="PEC")
    """
    return scrapers.ScraperSenadoRelatorias(**kwargs)


def senado_prazos(**kwargs: Any) -> scrapers.ScraperSenadoPrazos:
    """
    Cria um raspador para os prazos de processos do Senado (API de Dados Abertos).

    Uma linha por prazo regimental ou constitucional. Sem ``id_processo``, ``codigo_materia`` ou
    ``data_referencia``, ``raspar()`` pede ``data_inicio`` e divide o período em janelas de 12 meses.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoPrazos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_prazos().raspar(id_processo=7765027)
        >>> df = raspe.senado_prazos().raspar(data_inicio="2024-01-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperSenadoPrazos(**kwargs)


def senado_discursos(**kwargs: Any) -> scrapers.ScraperSenadoDiscursos:
    """
    Cria um raspador para os pronunciamentos nas sessões do Senado e do Congresso (API de Dados Abertos).

    Uma linha por pronunciamento, de senadores e de autores externos, com a sessão. ``raspar()``
    pede ``data_inicio`` e divide o período em janelas de um mês, o máximo que a API aceita.
    Filtros: ``sigla_casa`` (SF ou CN), ``tipo_sessao`` e ``numero_sessao``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDiscursos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_discursos().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")
    """
    return scrapers.ScraperSenadoDiscursos(**kwargs)


def senado_senadores_discursos(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresDiscursos:
    """
    Cria um raspador para os pronunciamentos de senadores (API de Dados Abertos do Senado).

    Uma linha por pronunciamento, com a sessão e os aparteantes. ``raspar()`` pede ``data_inicio``
    e divide o período em janelas de 12 meses: com período maior, a API devolve só o último ano.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresDiscursos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_discursos().raspar(id_senador=825, data_inicio="2023-01-01")
    """
    return scrapers.ScraperSenadoSenadoresDiscursos(**kwargs)


def senado_senadores_apartes(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresApartes:
    """
    Cria um raspador para os apartes feitos por senadores (API de Dados Abertos do Senado).

    Uma linha por aparte, com o pronunciamento e o orador aparteados. Sem datas, vêm todos.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresApartes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_apartes().raspar(id_senador=825, data_inicio="2024-01-01")
    """
    return scrapers.ScraperSenadoSenadoresApartes(**kwargs)


def senado_discursos_texto(**kwargs: Any) -> scrapers.ScraperSenadoDiscursosTexto:
    """
    Cria um raspador para o texto integral de pronunciamentos no Senado (API de Dados Abertos).

    Uma linha por pronunciamento, com o texto puro em ``texto``; nulo quando a API não tem o texto
    (responde 404, como em parte das sessões do Congresso).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDiscursosTexto: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_discursos_texto().raspar(codigo_pronunciamento=[510287, 452027])
    """
    return scrapers.ScraperSenadoDiscursosTexto(**kwargs)


def senado_discursos_arquivo(**kwargs: Any) -> scrapers.ScraperSenadoDiscursosArquivo:
    """
    Cria um raspador para o arquivo formatado do texto de pronunciamentos do Senado (API de Dados Abertos).

    Uma linha por pronunciamento, com o arquivo em bytes (``conteudo``) e o ``formato`` dele (``docx`` ou
    ``rtf``). Sem o texto na API, a linha sai com as duas colunas nulas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDiscursosArquivo: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_discursos_arquivo().raspar(codigo_pronunciamento=510287)
    """
    return scrapers.ScraperSenadoDiscursosArquivo(**kwargs)


def senado_blocos(**kwargs: Any) -> scrapers.ScraperSenadoBlocos:
    """
    Cria um raspador para os blocos parlamentares do Senado em atividade (API de Dados Abertos).

    Uma linha por bloco, com os partidos que aderiram e os que saíram em ``membros``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoBlocos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_blocos().raspar()
    """
    return scrapers.ScraperSenadoBlocos(**kwargs)


def senado_blocos_detalhes(**kwargs: Any) -> scrapers.ScraperSenadoBlocosDetalhes:
    """
    Cria um raspador para os detalhes de blocos parlamentares, do Senado e da Câmara (API de Dados Abertos do Senado).

    Uma linha por bloco, também os da Câmara, com a composição e as lideranças em listas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoBlocosDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_blocos_detalhes().raspar(codigo_bloco=[346, 335])
    """
    return scrapers.ScraperSenadoBlocosDetalhes(**kwargs)


def senado_liderancas(**kwargs: Any) -> scrapers.ScraperSenadoLiderancas:
    """
    Cria um raspador para as lideranças do Senado, da Câmara e do Congresso (API de Dados Abertos do Senado).

    Uma designação por linha. Sem filtro de código, só as vigentes. ``raspar()`` filtra por ``casa``, ``vigente``
    (``["S", "N"]`` traz toda a história), ``codigo_parlamentar``, ``codigo_partido``, ``codigo_bloco`` e tipo. Não
    há filtro de período: a API só devolveria as lideranças contidas inteiras nele (filtre ``data_designacao``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoLiderancas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_liderancas().raspar(casa="SF", vigente=["S", "N"])
    """
    return scrapers.ScraperSenadoLiderancas(**kwargs)


def senado_comissoes(**kwargs: Any) -> scrapers.ScraperSenadoComissoes:
    """
    Cria um raspador para os colegiados em atividade no Senado e no Congresso (API de Dados Abertos).

    Uma linha por colegiado: comissões, subcomissões, conselhos, frentes e grupos parlamentares.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes().raspar()
    """
    return scrapers.ScraperSenadoComissoes(**kwargs)


def senado_comissoes_detalhes(**kwargs: Any) -> scrapers.ScraperSenadoComissoesDetalhes:
    """
    Cria um raspador para os detalhes de colegiados do Senado e do Congresso (API de Dados Abertos).

    Uma linha por colegiado, com cargos, eventos e a composição por bloco em listas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoesDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes_detalhes().raspar(id_colegiado=[34, 449])
    """
    return scrapers.ScraperSenadoComissoesDetalhes(**kwargs)


def senado_comissoes_membros(**kwargs: Any) -> scrapers.ScraperSenadoComissoesMembros:
    """
    Cria um raspador para a composição atual de colegiados do Senado e do Congresso (API de Dados Abertos).

    Uma vaga por linha, titulares e suplentes; a vaga sem ninguém vem como ``VAGO``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoesMembros: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes_membros().raspar(id_colegiado=[34, 38])
    """
    return scrapers.ScraperSenadoComissoesMembros(**kwargs)


def senado_comissoes_mistas_membros(**kwargs: Any) -> scrapers.ScraperSenadoComissoesMistasMembros:
    """
    Cria um raspador para os membros de comissões do Congresso num período (API de Dados Abertos do Senado).

    Uma vaga ocupada por linha, com início e fim. ``raspar()`` pede ``data_inicio``. A API só tem a
    legislatura atual: o período anterior sai vazio.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoesMistasMembros: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes_mistas_membros().raspar(id_colegiado=449, data_inicio="2025-01-01")
    """
    return scrapers.ScraperSenadoComissoesMistasMembros(**kwargs)


def senado_comissoes_tipo(**kwargs: Any) -> scrapers.ScraperSenadoComissoesTipo:
    """
    Cria um raspador para as comissões do Senado em atividade, por tipo (API de Dados Abertos do Senado).

    Uma comissão por linha: as permanentes, as CPIs ou as temporárias. ``raspar()`` pede ``tipo``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoesTipo: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes_tipo().raspar(tipo=["permanente", "cpi"])
    """
    return scrapers.ScraperSenadoComissoesTipo(**kwargs)


def senado_comissoes_mistas(**kwargs: Any) -> scrapers.ScraperSenadoComissoesMistas:
    """
    Cria um raspador para as comissões mistas permanentes do Congresso (API de Dados Abertos do Senado).

    Uma comissão por linha, com cargos, eventos, subcomissões e a composição por bloco em listas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoesMistas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes_mistas().raspar()
    """
    return scrapers.ScraperSenadoComissoesMistas(**kwargs)


def senado_comissoes_mistas_composicao(**kwargs: Any) -> scrapers.ScraperSenadoComissoesMistasComposicao:
    """
    Cria um raspador para a composição atual de comissões mistas (API de Dados Abertos do Senado).

    Uma comissão por linha, com os membros agrupados pelo dono da vaga (partido, bloco ou liderança) e as
    observações de cada vaga. O código inexistente sai sem linhas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComissoesMistasComposicao: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_comissoes_mistas_composicao().raspar(id_colegiado=[449, 1664])
    """
    return scrapers.ScraperSenadoComissoesMistasComposicao(**kwargs)


def senado_composicoes(**kwargs: Any) -> scrapers.ScraperSenadoComposicoes:
    """
    Cria um raspador para a composição das comissões do Senado, por tipo (API de Dados Abertos do Senado).

    Uma comissão por linha, com cargos, membros por bloco (também as vagas vazias) e subcomissões em listas.
    ``raspar()`` pede ``tipo``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComposicoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_composicoes().raspar(tipo="permanente")
    """
    return scrapers.ScraperSenadoComposicoes(**kwargs)


def senado_composicoes_congresso(**kwargs: Any) -> scrapers.ScraperSenadoComposicoesCongresso:
    """
    Cria um raspador para a composição dos colegiados do Congresso, por tipo (API de Dados Abertos do Senado).

    Uma linha por colegiado, com as colunas de ``senado_comissoes_detalhes()``, menos o fax e a agenda da
    secretaria. ``raspar()`` pede ``tipo`` (comissões permanentes, de medida provisória, mesa...) ou
    ``tipo_geral`` (conselhos e representações).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoComposicoesCongresso: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_composicoes_congresso().raspar(tipo="mpv")
    """
    return scrapers.ScraperSenadoComposicoesCongresso(**kwargs)


def senado_mesa_senado(**kwargs: Any) -> scrapers.ScraperSenadoMesaSenado:
    """
    Cria um raspador para a mesa diretora do Senado (API de Dados Abertos do Senado).

    Uma linha, com os cargos da Comissão Diretora em lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoMesaSenado: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_mesa_senado().raspar()
    """
    return scrapers.ScraperSenadoMesaSenado(**kwargs)


def senado_mesa_congresso(**kwargs: Any) -> scrapers.ScraperSenadoMesaCongresso:
    """
    Cria um raspador para a mesa diretora do Congresso (API de Dados Abertos do Senado).

    Uma linha, com os cargos e os membros das duas Casas em listas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoMesaCongresso: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_mesa_congresso().raspar()
    """
    return scrapers.ScraperSenadoMesaCongresso(**kwargs)


def senado_reunioes(**kwargs: Any) -> scrapers.ScraperSenadoReunioes:
    """
    Cria um raspador para as reuniões de comissão do Senado e do Congresso (API de Dados Abertos).

    Uma reunião por linha, com o colegiado, a situação, o presidente e as partes da pauta em lista. ``raspar()``
    pede ``data_inicio`` (sem ``data_fim``, vai até hoje) e divide o período em janelas de um mês, ou pede
    ``id_reuniao``; o código inexistente sai sem linhas. A agenda começa em 2011. A consulta de um dia só vai à
    agenda do dia, e a de um mês inteiro, à do mês, com o mesmo registro.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoReunioes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_reunioes().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")
    """
    return scrapers.ScraperSenadoReunioes(**kwargs)


def senado_reunioes_documentos(**kwargs: Any) -> scrapers.ScraperSenadoReunioesDocumentos:
    """
    Cria um raspador para o endereço da pauta ou do resultado da última reunião de comissões (API de Dados Abertos).

    Uma linha por comissão, com o endereço do PDF, que não é baixado. ``raspar()`` pede ``sigla_comissao`` e
    ``tipo_documento`` (``pauta``, ``pautacheia`` ou ``resultado``). A comissão inexistente, ou sem o
    documento pedido, sai sem linhas; a sigla diferencia maiúsculas (``CEsp``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoReunioesDocumentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_reunioes_documentos().raspar(sigla_comissao=["CCJ", "CAE"], tipo_documento="pauta")
    """
    return scrapers.ScraperSenadoReunioesDocumentos(**kwargs)


def senado_referencias(**kwargs: Any) -> scrapers.ScraperSenadoReferencias:
    """
    Cria um raspador para as listas de referência do Senado (API de Dados Abertos).

    Os tipos, siglas, classes e códigos que as demais tabelas do Senado usam: tipos de colegiado, de cargo e de
    sessão, partidos, legislaturas, tipos de norma, assuntos, siglas e entes dos processos. ``raspar()`` pede
    ``tabela``, o caminho da lista na API (``processo/siglas``); cada lista tem colunas próprias, e a que ela não
    traz fica vazia.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoReferencias: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_referencias().raspar(tabela=["processo/siglas", "composicao/lista/partidos"])
    """
    return scrapers.ScraperSenadoReferencias(**kwargs)


def senado_autores(**kwargs: Any) -> scrapers.ScraperSenadoAutores:
    """
    Cria um raspador para os autores de processos em tramitação no Senado e no Congresso (API de Dados Abertos).

    Um parlamentar por linha, com quantos processos de autoria dele tramitam hoje. ``raspar()`` não tem
    parâmetros. O parlamentar autor por mais de um mandato (deputado e depois senador) vem uma vez por forma de
    tratamento.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoAutores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_autores().raspar()
    """
    return scrapers.ScraperSenadoAutores(**kwargs)


def senado_processos_em_tramitacao(**kwargs: Any) -> scrapers.ScraperSenadoProcessosEmTramitacao:
    """
    Cria um raspador para os processos em tramitação no Senado e no Congresso, por colegiado (API de Dados Abertos).

    Uma linha por colegiado, tipo e ano, com quantos processos estão ali hoje. ``raspar()`` aceita os filtros
    ``sigla_tipo``, ``ano`` e ``sigla_comissao`` (``PLEN`` é o Plenário); sem eles, vêm todos os colegiados.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoProcessosEmTramitacao: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_processos_em_tramitacao().raspar(sigla_comissao="CCJ")
    """
    return scrapers.ScraperSenadoProcessosEmTramitacao(**kwargs)


def senado_distribuicao_autoria(**kwargs: Any) -> scrapers.ScraperSenadoDistribuicaoAutoria:
    """
    Cria um raspador para a distribuição dos processos de cada senador pelas comissões (API de Dados Abertos).

    Uma linha por comissão e senador, com quantos processos de autoria dele tramitam ali hoje. ``raspar()`` pede
    ``sigla_comissao`` ou ``id_senador`` (um dos dois, valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDistribuicaoAutoria: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_distribuicao_autoria().raspar(sigla_comissao="CCJ")
    """
    return scrapers.ScraperSenadoDistribuicaoAutoria(**kwargs)


def senado_distribuicao_relatoria(**kwargs: Any) -> scrapers.ScraperSenadoDistribuicaoRelatoria:
    """
    Cria um raspador para a distribuição das relatorias de uma comissão do Senado (API de Dados Abertos).

    Uma linha por senador relator e unidade em que estão hoje os processos da comissão que ele relata.
    ``raspar()`` pede ``sigla_comissao`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDistribuicaoRelatoria: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_distribuicao_relatoria().raspar(sigla_comissao="CCJ")
    """
    return scrapers.ScraperSenadoDistribuicaoRelatoria(**kwargs)


def senado_vetos(**kwargs: Any) -> scrapers.ScraperSenadoVetos:
    """
    Cria um raspador para os vetos presidenciais (Congresso Nacional) (API de Dados Abertos do Senado).

    Um veto por linha, com o projeto vetado, a norma gerada e a mensagem. ``raspar()`` pede ``ano`` (desde
    1994) ou ``situacao`` (``encerrados``, ``aposrcn`` ou ``antesrcn``, as em tramitação depois e antes da
    Resolução 1/2013-CN), um dos dois; um ano por vez. O ano da série sem vetos (1996, 1997) sai vazio, e o ano
    fora dela levanta ``APIError``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoVetos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_vetos().raspar(ano=2024)
    """
    return scrapers.ScraperSenadoVetos(**kwargs)


def senado_vetos_dispositivos(**kwargs: Any) -> scrapers.ScraperSenadoVetosDispositivos:
    """
    Cria um raspador para os dispositivos de um veto presidencial, com o resultado (API de Dados Abertos do Senado).

    Um dispositivo por linha, com o texto, a razão do veto e o resultado (mantido, rejeitado). ``raspar()`` pede
    ``id_veto`` (o ``codigo`` de ``senado_vetos()``) ou ``codigo_materia`` (o ``materia_codigo``), valor ou lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoVetosDispositivos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_vetos_dispositivos().raspar(id_veto=17011)
    """
    return scrapers.ScraperSenadoVetosDispositivos(**kwargs)


def senado_vetos_votacoes(**kwargs: Any) -> scrapers.ScraperSenadoVetosVotacoes:
    """
    Cria um raspador para a votação nominal de um dispositivo de veto (API de Dados Abertos do Senado).

    Uma linha por dispositivo, com os votos da Câmara e do Senado em listas (nome, partido, UF e voto).
    ``raspar()`` pede ``id_dispositivo`` (o ``codigo`` de ``senado_vetos_dispositivos()``), valor ou lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoVetosVotacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_vetos_votacoes().raspar(id_dispositivo=32549)
    """
    return scrapers.ScraperSenadoVetosVotacoes(**kwargs)


def senado_normas(**kwargs: Any) -> scrapers.ScraperSenadoNormas:
    """
    Cria um raspador para a pesquisa de normas federais (API de Dados Abertos do Senado).

    Uma norma por linha, com tipo, número, ementa e dia da assinatura. ``raspar()`` pede ``numero``, ``ano`` ou
    ``data`` (dia da assinatura), ao menos um, e filtra também por ``tipo``. A pesquisa não pagina, e a busca sem
    norma sai vazia.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoNormas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_normas().raspar(tipo="LEI", ano=2024)
    """
    return scrapers.ScraperSenadoNormas(**kwargs)


def senado_normas_detalhes(**kwargs: Any) -> scrapers.ScraperSenadoNormasDetalhes:
    """
    Cria um raspador para o detalhe de normas federais (API de Dados Abertos do Senado).

    Uma norma por linha, com as publicações, as normas que ela altera e que a alteram, os dispositivos citados, a
    catalogação e as classes, em listas. ``raspar()`` pede ``codigo`` (o ``id`` de ``senado_normas()``), ``urn`` ou
    ``identificacao`` (``LEI/14133/2021``), um dos três, valor ou lista. A norma inexistente não dá linha.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoNormasDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_normas_detalhes().raspar(identificacao="LEI/14133/2021")
    """
    return scrapers.ScraperSenadoNormasDetalhes(**kwargs)


def senado_termos(**kwargs: Any) -> scrapers.ScraperSenadoTermos:
    """
    Cria um raspador para o catálogo de termos que indexa as normas (API de Dados Abertos do Senado).

    Um termo por linha, com o tipo (Conceito, Órgão Público, Partido Político...). ``raspar()`` filtra por
    ``pesquisa`` (palavra inteira, sem diferenciar maiúsculas nem acentos) e ``tipo`` (código do tipo); sem filtro,
    vem o catálogo inteiro.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoTermos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_termos().raspar(pesquisa="saude")
    """
    return scrapers.ScraperSenadoTermos(**kwargs)


def senado_orcamento_lotes(**kwargs: Any) -> scrapers.ScraperSenadoOrcamentoLotes:
    """
    Cria um raspador para os lotes de emendas ao orçamento (API de Dados Abertos do Senado).

    Um lote por linha: o autor (parlamentar, bancada, comissão), o projeto de lei orçamentária (LOA, LDO, PPA), o ano
    de execução e quantas emendas o lote tem. ``raspar()`` não tem parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoOrcamentoLotes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_orcamento_lotes().raspar()
    """
    return scrapers.ScraperSenadoOrcamentoLotes(**kwargs)


def senado_orcamento_oficios(**kwargs: Any) -> scrapers.ScraperSenadoOrcamentoOficios:
    """
    Cria um raspador para os ofícios de apoio às emendas ao orçamento (API de Dados Abertos do Senado).

    Um ofício por linha, com quem assina e as emendas apoiadas em lista (favorecido, órgão, ação, empenho).
    ``raspar()`` sem parâmetros traz todos; com ``protocolo`` (o ``numero_protocolo_apresentacao``) ou, no ofício
    sem protocolo, ``codigo`` (o ``id``), valor ou lista, só esses.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoOrcamentoOficios: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_orcamento_oficios().raspar(protocolo="CD261249149000")
    """
    return scrapers.ScraperSenadoOrcamentoOficios(**kwargs)


def senado_notas_taquigraficas(**kwargs: Any) -> scrapers.ScraperSenadoNotasTaquigraficas:
    """
    Cria um raspador para as notas taquigráficas de sessões e reuniões (API de Dados Abertos do Senado).

    Um quarto (o trecho de cerca de 4 minutos em que os taquígrafos dividem o encontro) por linha, com o texto, o
    áudio e as falas do quarto em lista. ``raspar()`` pede ``id_sessao`` (o ``codigo_sessao`` de
    :func:`senado_sessoes`) ou ``id_reuniao`` (o ``codigo`` de :func:`senado_reunioes`), valor ou lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoNotasTaquigraficas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_notas_taquigraficas().raspar(id_sessao=597365)
    """
    return scrapers.ScraperSenadoNotasTaquigraficas(**kwargs)


def senado_videos(**kwargs: Any) -> scrapers.ScraperSenadoVideos:
    """
    Cria um raspador para os trechos de vídeo de sessões e reuniões (API de Dados Abertos do Senado).

    Um trecho por fala, com quem fala, a duração e os endereços do vídeo, do áudio e da miniatura. ``raspar()`` pede
    ``id_sessao`` (o ``codigo_sessao`` de :func:`senado_sessoes`) ou ``id_reuniao`` (o ``codigo`` de
    :func:`senado_reunioes`), valor ou lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoVideos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_videos().raspar(id_reuniao=15014)
    """
    return scrapers.ScraperSenadoVideos(**kwargs)


def senado_reunioes_notas(**kwargs: Any) -> scrapers.ScraperSenadoReunioesNotas:
    """
    Cria um raspador para o indicador de notas taquigráficas das reuniões de comissão (API de Dados Abertos do Senado).

    Uma linha por reunião: se ela tem notas taquigráficas (S ou N) e o endereço da página delas no portal. O texto
    das notas está em :func:`senado_notas_taquigraficas`. ``raspar()`` pede ``id_reuniao`` (o ``codigo`` de
    :func:`senado_reunioes`), valor ou lista; a reunião inexistente sai sem linhas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoReunioesNotas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_reunioes_notas().raspar(id_reuniao=[15061, 15032])
    """
    return scrapers.ScraperSenadoReunioesNotas(**kwargs)


def senado_ceaps(**kwargs: Any) -> scrapers.ScraperSenadoCeaps:
    """
    Cria um raspador para as despesas da cota parlamentar dos senadores (CEAPS)
    (API de Dados Abertos Administrativos do Senado).

    Uma despesa reembolsada por linha: o senador, o tipo de despesa, o fornecedor, o comprovante e o valor.
    ``raspar()`` pede ``ano``, um por vez (a série começa em 2008), e aceita ``formato="csv"``, que traz as
    mesmas despesas pelo CSV que a API publica.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoCeaps: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_ceaps().raspar(ano=2025)
        >>> df = raspe.senado_ceaps().raspar(ano=2025, formato="csv")
    """
    return scrapers.ScraperSenadoCeaps(**kwargs)


def senado_recursos_utilizados(**kwargs: Any) -> scrapers.ScraperSenadoRecursosUtilizados:
    """
    Cria um raspador para o resumo anual dos recursos usados por um senador
    (API de Dados Abertos Administrativos do Senado).

    Um senador por linha: a cota parlamentar e os gastos fora dela por tipo, os benefícios e o pessoal do
    gabinete e dos escritórios. ``raspar()`` pede ``id_senador`` (de senador em exercício), valor ou lista, e
    aceita ``ano`` (sem ele, o ano corrente).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoRecursosUtilizados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_recursos_utilizados().raspar(id_senador=5012, ano=2024)
    """
    return scrapers.ScraperSenadoRecursosUtilizados(**kwargs)


def senado_auxilio_moradia(**kwargs: Any) -> scrapers.ScraperSenadoAuxilioMoradia:
    """
    Cria um raspador para o auxílio-moradia e os imóveis funcionais dos senadores
    (API de Dados Abertos Administrativos do Senado).

    Um senador por linha, com o partido e a UF pelos quais foi eleito e se recebe auxílio-moradia ou ocupa imóvel
    funcional. ``raspar()`` não tem parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoAuxilioMoradia: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_auxilio_moradia().raspar()
    """
    return scrapers.ScraperSenadoAuxilioMoradia(**kwargs)


def senado_escritorios_apoio(**kwargs: Any) -> scrapers.ScraperSenadoEscritoriosApoio:
    """
    Cria um raspador para os escritórios de apoio dos senadores nos estados
    (API de Dados Abertos Administrativos do Senado).

    Um escritório por linha, com o senador, o endereço e o telefone. ``raspar()`` não tem parâmetros: a API
    devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoEscritoriosApoio: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_escritorios_apoio().raspar()
    """
    return scrapers.ScraperSenadoEscritoriosApoio(**kwargs)


def senado_contratos(**kwargs: Any) -> scrapers.ScraperSenadoContratos:
    """
    Cria um raspador para os contratos do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um contrato, acordo, credenciamento ou ata por linha: o fornecedor, o objeto, a licitação, as datas e os órgãos
    gestores. ``raspar()`` aceita ``status`` (valor ou lista; o padrão traz também os encerrados, que a API omite),
    ``ano``, ``numero``, ``fornecedor`` (não acha os poucos nomes cadastrados com minúsculas), ``cnpj_cpf``,
    ``sub_especie``, ``objeto``, ``mao_de_obra``, ``obra_engenharia`` e ``formato``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratos().raspar(status="VIGENTE", sub_especie="CT")
    """
    return scrapers.ScraperSenadoContratos(**kwargs)


def senado_atas_registro_preco(**kwargs: Any) -> scrapers.ScraperSenadoAtasRegistroPreco:
    """
    Cria um raspador para as atas de registro de preços do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma ata por linha, desde 2017 (as anteriores estão em ``raspe.senado_contratos()``, com ``sub_especie="RP"``).
    ``raspar()`` aceita ``status`` (valor ou lista), ``ano``, ``numero``, ``fornecedor``, ``cnpj_cpf``, ``objeto``,
    ``obra_engenharia`` e ``formato``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoAtasRegistroPreco: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_atas_registro_preco().raspar(ano=2024)
    """
    return scrapers.ScraperSenadoAtasRegistroPreco(**kwargs)


def senado_notas_empenho(**kwargs: Any) -> scrapers.ScraperSenadoNotasEmpenho:
    """
    Cria um raspador para as notas de empenho do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma nota de empenho por linha, com as colunas das atas. ``raspar()`` aceita ``status`` (valor ou lista), ``ano``,
    ``numero``, ``fornecedor``, ``cnpj_cpf``, ``objeto``, ``obra_engenharia`` e ``formato``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoNotasEmpenho: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_notas_empenho().raspar(ano=2024)
    """
    return scrapers.ScraperSenadoNotasEmpenho(**kwargs)


def senado_empresas_contratadas(**kwargs: Any) -> scrapers.ScraperSenadoEmpresasContratadas:
    """
    Cria um raspador para as empresas contratadas pelo Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma empresa por linha, com a lista dos contratos e das atas dela. ``raspar()`` aceita ``nome``, ``cnpj_cpf``,
    ``status``, ``mao_de_obra`` e ``formato``. A API omite algumas empresas da lista, e o raspador avisa disso
    em toda busca, salvo a que acha a empresa pelo CNPJ.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoEmpresasContratadas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_empresas_contratadas().raspar(nome="dell")
    """
    return scrapers.ScraperSenadoEmpresasContratadas(**kwargs)


def senado_licitacoes(**kwargs: Any) -> scrapers.ScraperSenadoLicitacoes:
    """
    Cria um raspador para as licitações do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma licitação por linha, desde 2006, com os avisos e documentos em lista. ``raspar()`` aceita ``numero``,
    ``objeto`` e ``formato``; o filtro de data da API não funciona, e o corte por período é na coluna ``abertura``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoLicitacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_licitacoes().raspar(numero="16/2018")
    """
    return scrapers.ScraperSenadoLicitacoes(**kwargs)


def senado_contratacoes_diretas(**kwargs: Any) -> scrapers.ScraperSenadoContratacoesDiretas:
    """
    Cria um raspador para as contratações do Senado sem licitação
    (API de Dados Abertos Administrativos do Senado).

    Uma dispensa ou inexigibilidade por linha, com o valor. ``raspar()`` aceita ``ano`` e ``vigentes``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratacoesDiretas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratacoes_diretas().raspar(ano=2024)
    """
    return scrapers.ScraperSenadoContratacoesDiretas(**kwargs)


def senado_licitacoes_convocacoes(**kwargs: Any) -> scrapers.ScraperSenadoLicitacoesConvocacoes:
    """
    Cria um raspador para as convocações públicas do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um chamamento, audiência pública ou procedimento de manifestação de interesse por linha. ``raspar()`` não tem
    parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoLicitacoesConvocacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_licitacoes_convocacoes().raspar()
    """
    return scrapers.ScraperSenadoLicitacoesConvocacoes(**kwargs)


def senado_licitacoes_credenciamentos(**kwargs: Any) -> scrapers.ScraperSenadoLicitacoesCredenciamentos:
    """
    Cria um raspador para os editais de credenciamento do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um edital por linha, com a situação e os endereços. ``raspar()`` não tem parâmetros: a API devolve a lista
    completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoLicitacoesCredenciamentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_licitacoes_credenciamentos().raspar()
    """
    return scrapers.ScraperSenadoLicitacoesCredenciamentos(**kwargs)


def senado_senadores_aposentados(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresAposentados:
    """
    Cria um raspador para os ex-senadores aposentados, com a remuneração
    (API de Dados Abertos Administrativos do Senado).

    Um ex-senador por linha: o regime (IPC ou PSSC), o início da aposentadoria e a remuneração, em reais.
    A API devolve a lista completa; ``raspar()`` só aceita ``formato`` (``"json"`` ou ``"csv"``,
    com as mesmas linhas).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresAposentados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_aposentados().raspar()
    """
    return scrapers.ScraperSenadoSenadoresAposentados(**kwargs)


def senado_senadores_aposentados_regime(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresAposentadosRegime:
    """
    Cria um raspador para os ex-senadores aposentados de um regime
    (API de Dados Abertos Administrativos do Senado).

    Um ex-senador por linha, com a data da aposentadoria. ``raspar()`` pede ``regime``, valor ou lista: ``"ipc"``
    (Instituto de Previdência dos Congressistas) ou ``"pssc"`` (Plano de Seguridade Social dos Congressistas). A
    remuneração está em :func:`senado_senadores_aposentados`.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresAposentadosRegime: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_aposentados_regime().raspar(regime=["ipc", "pssc"])
    """
    return scrapers.ScraperSenadoSenadoresAposentadosRegime(**kwargs)


def senado_senadores_pensionistas(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresPensionistas:
    """
    Cria um raspador para os pensionistas de ex-senadores, pelo IPC
    (API de Dados Abertos Administrativos do Senado).

    Um pensionista por linha, com o início e o fim da pensão (``---`` na que não tem data para acabar).
    ``raspar()`` não tem parâmetros: a API devolve a lista completa, sem dizer de qual ex-senador é a pensão.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresPensionistas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_pensionistas().raspar()
    """
    return scrapers.ScraperSenadoSenadoresPensionistas(**kwargs)


def senado_servidores(**kwargs: Any) -> scrapers.ScraperSenadoServidores:
    """
    Cria um raspador para o cadastro de servidores e parlamentares do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um vínculo por linha, com a situação (ativo, aposentado, desligado), o cargo, a função, a lotação, a cessão e o
    ano da admissão. ``raspar()`` sem parâmetros traz todo o cadastro (cerca de 23 mil registros). Aceita os filtros
    ``vinculo``, ``situacao``, ``lotacao`` (a sigla) e ``cargo`` (o nome inteiro), ou ``recorte`` (``ativos``,
    ``inativos``, ``comissionados``, ``efetivos``), valor ou lista, que não se combina com eles. ``formato="csv"``
    traz os mesmos registros pelo CSV da API, sem o código da função. Os aposentados têm a situação ``APOSENTADO``:
    ``situacao="INATIVO"``, que a API aceita, não traz registro.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores().raspar(situacao="ATIVO", cargo="ADVOGADO")
    """
    return scrapers.ScraperSenadoServidores(**kwargs)


def senado_servidores_ativos(**kwargs: Any) -> scrapers.ScraperSenadoServidoresAtivos:
    """
    Cria um raspador para os servidores ativos do Senado, com jornada e lotação na hierarquia
    (API de Dados Abertos Administrativos do Senado).

    Um servidor por linha, com o que o cadastro de ``raspe.senado_servidores()`` não traz: o dia da admissão, a
    jornada, o afastamento em curso, o regime de frequência e a lotação do Senado até a unidade. Os parlamentares
    ficam de fora. ``raspar()`` não tem parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresAtivos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores_ativos().raspar()
    """
    return scrapers.ScraperSenadoServidoresAtivos(**kwargs)


def senado_servidores_aposentados(**kwargs: Any) -> scrapers.ScraperSenadoServidoresAposentados:
    """
    Cria um raspador para os servidores aposentados do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um aposentado por linha, com a categoria, o cargo, o dia e o tipo da aposentadoria. ``raspar()`` pede um destes
    parâmetros, valor ou lista: ``vinculo`` (``efetivos`` ou ``comissionados``, a lista completa),
    ``matricula_efetivo`` ou ``matricula_comissionado``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresAposentados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores_aposentados().raspar(vinculo=["efetivos", "comissionados"])
    """
    return scrapers.ScraperSenadoServidoresAposentados(**kwargs)


def senado_servidores_cedidos_ao_senado(**kwargs: Any) -> scrapers.ScraperSenadoServidoresCedidosAoSenado:
    """
    Cria um raspador para os servidores de outros órgãos em exercício no Senado
    (API de Dados Abertos Administrativos do Senado).

    Um servidor por linha, com o início do exercício e a lotação. ``raspar()`` pede ``grupo``, valor ou lista:
    ``cedidos/para-senado`` (com o órgão de origem, sem os da Infraero), ``cedidos/infraero-para-senado`` ou
    ``exercicio-provisorio``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresCedidosAoSenado: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> cedidos = raspe.senado_servidores_cedidos_ao_senado()
        >>> df = cedidos.raspar(grupo=["cedidos/para-senado", "cedidos/infraero-para-senado"])
    """
    return scrapers.ScraperSenadoServidoresCedidosAoSenado(**kwargs)


def senado_servidores_cedidos_pelo_senado(**kwargs: Any) -> scrapers.ScraperSenadoServidoresCedidosPeloSenado:
    """
    Cria um raspador para os servidores do Senado cedidos a outros órgãos
    (API de Dados Abertos Administrativos do Senado).

    Um servidor por linha, com o cargo, a categoria e o órgão de destino. ``raspar()`` não tem parâmetros: a API
    devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresCedidosPeloSenado: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores_cedidos_pelo_senado().raspar()
    """
    return scrapers.ScraperSenadoServidoresCedidosPeloSenado(**kwargs)


def senado_servidores_exonerados(**kwargs: Any) -> scrapers.ScraperSenadoServidoresExonerados:
    """
    Cria um raspador para as exonerações de servidores do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma exoneração por linha, desde 2022, com a forma e os dias do início do exercício e da vacância. A mesma pessoa
    pode ter várias. ``raspar()`` não tem parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresExonerados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores_exonerados().raspar()
    """
    return scrapers.ScraperSenadoServidoresExonerados(**kwargs)


def senado_servidores_pensionistas(**kwargs: Any) -> scrapers.ScraperSenadoServidoresPensionistas:
    """
    Cria um raspador para os pensionistas do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um pensionista por linha, com o fundamento e o início da pensão, e o nome, o cargo e o óbito de quem a instituiu.
    ``raspar()`` só aceita ``formato``: a API devolve a lista completa, e ``formato="csv"`` traz os mesmos registros
    e campos pelo CSV dela.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresPensionistas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores_pensionistas().raspar()
    """
    return scrapers.ScraperSenadoServidoresPensionistas(**kwargs)


def senado_servidores_referencias(**kwargs: Any) -> scrapers.ScraperSenadoServidoresReferencias:
    """
    Cria um raspador para as listas de cargos e de lotações do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um item por linha. ``raspar()`` pede ``tabela``, valor ou lista: ``cargos`` (só o nome, que se repete) ou
    ``lotacoes`` (a sigla e o nome).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoServidoresReferencias: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_servidores_referencias().raspar(tabela="lotacoes")
    """
    return scrapers.ScraperSenadoServidoresReferencias(**kwargs)


def senado_estagiarios(**kwargs: Any) -> scrapers.ScraperSenadoEstagiarios:
    """
    Cria um raspador para os estagiários do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um estagiário por linha, com o curso e a unidade. ``raspar()`` não tem parâmetros: a API devolve a lista
    completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoEstagiarios: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_estagiarios().raspar()
    """
    return scrapers.ScraperSenadoEstagiarios(**kwargs)


def senado_gabinetes(**kwargs: Any) -> scrapers.ScraperSenadoGabinetes:
    """
    Cria um raspador para os gabinetes dos senadores em exercício
    (API de Dados Abertos Administrativos do Senado).

    Um senador por linha: o endereço, os telefones e o e-mail do gabinete, o chefe de gabinete, a data de
    nascimento, o partido, a UF e o mandato. ``raspar()`` traz todos, ou só os de ``id_senador`` (valor ou lista);
    ``formato="hal"`` traz a mesma lista com os links de cada senador nas duas APIs do Senado.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoGabinetes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_gabinetes().raspar()
        >>> df = raspe.senado_gabinetes().raspar(id_senador=5012)
    """
    return scrapers.ScraperSenadoGabinetes(**kwargs)


def senado_quantitativos_senadores(**kwargs: Any) -> scrapers.ScraperSenadoQuantitativosSenadores:
    """
    Cria um raspador para a contagem de senadores e ex-senadores na folha de pagamento
    (API de Dados Abertos Administrativos do Senado).

    Uma data por linha, de quatro em quatro meses, de dezembro de 2017 a dezembro de 2021: os cargos ocupados e
    vagos, os aposentados, os instituidores e os beneficiários de pensão. ``raspar()`` só aceita ``formato``
    (``"json"`` ou ``"csv"``): a API devolve a série completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuantitativosSenadores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quantitativos_senadores().raspar()
    """
    return scrapers.ScraperSenadoQuantitativosSenadores(**kwargs)


def senado_remuneracoes(**kwargs: Any) -> scrapers.ScraperSenadoRemuneracoes:
    """
    Cria um raspador para a folha de pagamento do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por pessoa e tipo de folha (Normal ou Suplementar), com cada parcela em reais. ``raspar()`` pede ``ano``
    (um por vez) e ``mes`` (valor ou lista), a partir de janeiro de 2013. ``grupo="servidores/pensionistas"`` usa a
    rota de pensionistas, que em 24/12/2026 devolvia a mesma folha dos servidores (a busca avisa).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoRemuneracoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_remuneracoes().raspar(ano=2026, mes=[10, 11])
    """
    return scrapers.ScraperSenadoRemuneracoes(**kwargs)


def senado_horas_extras(**kwargs: Any) -> scrapers.ScraperSenadoHorasExtras:
    """
    Cria um raspador para as horas extras pagas no Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por servidor e mês de prestação, com o valor pago e os dias na lista ``horas_extras``. ``raspar()`` pede
    ``ano`` (um por vez) e ``mes`` (valor ou lista) do pagamento, a partir de janeiro de 2013.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoHorasExtras: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_horas_extras().raspar(ano=2026, mes=11)
    """
    return scrapers.ScraperSenadoHorasExtras(**kwargs)


def senado_quantitativos_pessoal(**kwargs: Any) -> scrapers.ScraperSenadoQuantitativosPessoal:
    """
    Cria um raspador para os quantitativos de servidores efetivos, aposentados e pensões
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por padrão da carreira. ``vagos`` e ``total_ativo`` são do plano de carreira inteiro e se repetem nas
    linhas dele. ``raspar()`` não tem filtro: só ``formato``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuantitativosPessoal: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quantitativos_pessoal().raspar()
    """
    return scrapers.ScraperSenadoQuantitativosPessoal(**kwargs)


def senado_quantitativos_cargos_funcoes(**kwargs: Any) -> scrapers.ScraperSenadoQuantitativosCargosFuncoes:
    """
    Cria um raspador para os quantitativos de cargos em comissão e funções de confiança
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por nível, com os ocupados (com e sem vínculo) e os vagos. ``raspar()`` não tem filtro: só ``formato``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuantitativosCargosFuncoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quantitativos_cargos_funcoes().raspar()
    """
    return scrapers.ScraperSenadoQuantitativosCargosFuncoes(**kwargs)


def senado_previsao_aposentadoria(**kwargs: Any) -> scrapers.ScraperSenadoPrevisaoAposentadoria:
    """
    Cria um raspador para a previsão de aposentadoria dos servidores do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por cargo e mês em que o direito é adquirido, com a quantidade de servidores. ``raspar()`` não tem
    parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoPrevisaoAposentadoria: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_previsao_aposentadoria().raspar()
    """
    return scrapers.ScraperSenadoPrevisaoAposentadoria(**kwargs)


def senado_quadro_estabilidade(**kwargs: Any) -> scrapers.ScraperSenadoQuadroEstabilidade:
    """
    Cria um raspador para o quadro de servidores estáveis e não estáveis
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por cargo, com a quantidade hoje, a anterior e a variação. ``raspar()`` não tem
    parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuadroEstabilidade: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quadro_estabilidade().raspar()
    """
    return scrapers.ScraperSenadoQuadroEstabilidade(**kwargs)


def senado_diretores_coordenadores(**kwargs: Any) -> scrapers.ScraperSenadoDiretoresCoordenadores:
    """
    Cria um raspador para os diretores e coordenadores do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um setor por linha, com o setor superior, o contato, o titular e, se houver, o substituto em exercício.
    ``raspar()`` não tem filtro: só ``formato="agrupado"``, a rota que agrupa as mesmas linhas por setor superior.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoDiretoresCoordenadores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_diretores_coordenadores().raspar()
    """
    return scrapers.ScraperSenadoDiretoresCoordenadores(**kwargs)


def senado_quadro_cargos_efetivos(**kwargs: Any) -> scrapers.ScraperSenadoQuadroCargosEfetivos:
    """
    Cria um raspador para o quadro de cargos efetivos
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por especialidade, com os cargos ocupados e vagos hoje, os anteriores e a variação. ``raspar()`` não tem
    parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuadroCargosEfetivos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quadro_cargos_efetivos().raspar()
    """
    return scrapers.ScraperSenadoQuadroCargosEfetivos(**kwargs)


def senado_quadro_cargos_efetivos_categorias(**kwargs: Any) -> scrapers.ScraperSenadoQuadroCargosEfetivosCategorias:
    """
    Cria um raspador para os totais dos cargos efetivos por categoria
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por categoria, com as especialidades na lista ``cargos``, e o total geral na última, com ``categoria``
    nula. ``raspar()`` não tem parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuadroCargosEfetivosCategorias: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quadro_cargos_efetivos_categorias().raspar()
    """
    return scrapers.ScraperSenadoQuadroCargosEfetivosCategorias(**kwargs)


def senado_quadro_funcoes_comissionadas(**kwargs: Any) -> scrapers.ScraperSenadoQuadroFuncoesComissionadas:
    """
    Cria um raspador para o quadro de funções comissionadas
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por referência (FC-1 a FC-7), com o total hoje e no ano anterior, as ocupadas e as livres.
    ``raspar()`` não tem parâmetros: a API devolve a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoQuadroFuncoesComissionadas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_quadro_funcoes_comissionadas().raspar()
    """
    return scrapers.ScraperSenadoQuadroFuncoesComissionadas(**kwargs)


def senado_contratacoes_itens(**kwargs: Any) -> scrapers.ScraperSenadoContratacoesItens:
    """
    Cria um raspador para os itens de uma contratação do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um item por linha, com a descrição e a quantidade. ``raspar()`` pede ``id_contratacao``, valor ou lista, com o tipo
    na frente do id: ``contratos/9373``, ``atas_registro_preco/423`` ou ``notas_empenho/7593``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratacoesItens: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratacoes_itens().raspar(id_contratacao=["contratos/9373", "notas_empenho/7593"])
    """
    return scrapers.ScraperSenadoContratacoesItens(**kwargs)


def senado_contratacoes_garantias(**kwargs: Any) -> scrapers.ScraperSenadoContratacoesGarantias:
    """
    Cria um raspador para as garantias de uma contratação do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma garantia por linha, com o tipo, o valor e o vencimento. ``raspar()`` pede ``id_contratacao``, valor ou lista,
    com o tipo na frente do id (``contratos/9373``). Só contratos apareceram com garantias.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratacoesGarantias: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratacoes_garantias().raspar(id_contratacao="contratos/9373")
    """
    return scrapers.ScraperSenadoContratacoesGarantias(**kwargs)


def senado_contratacoes_pagamentos(**kwargs: Any) -> scrapers.ScraperSenadoContratacoesPagamentos:
    """
    Cria um raspador para os pagamentos de uma contratação do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um pagamento por linha, com o valor cobrado, a multa, a glosa e os documentos fiscais da contratação inteira.
    ``raspar()`` pede ``id_contratacao``, valor ou lista, com o tipo na frente do id (``contratos/2412``). A API só tem
    os pagamentos de seis contratos (visto em 24/12/2026). Com ``formato="csv"``, ela só devolve o cabeçalho, mesmo
    nesses contratos, e o raspador avisa que o resultado saiu vazio.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratacoesPagamentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratacoes_pagamentos().raspar(id_contratacao="contratos/2412")
    """
    return scrapers.ScraperSenadoContratacoesPagamentos(**kwargs)


def senado_contratacoes_pagamentos_documentos(**kwargs: Any) -> scrapers.ScraperSenadoContratacoesPagamentosDocumentos:
    """
    Cria um raspador para os documentos fiscais de um pagamento do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um documento por linha. ``raspar()`` pede ``id_pagamento``, valor ou lista: o ``id_contratacao`` e o ``id`` de
    ``raspe.senado_contratacoes_pagamentos()``, separados por barra (``contratos/3931/3862``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratacoesPagamentosDocumentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratacoes_pagamentos_documentos().raspar(id_pagamento="contratos/3931/3862")
    """
    return scrapers.ScraperSenadoContratacoesPagamentosDocumentos(**kwargs)


def senado_contratacoes_pagamentos_empenhos(**kwargs: Any) -> scrapers.ScraperSenadoContratacoesPagamentosEmpenhos:
    """
    Cria um raspador para os empenhos de um pagamento do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um empenho por linha, com a natureza da despesa e os valores. ``raspar()`` pede ``id_pagamento``, valor ou lista: o
    ``id_contratacao`` e o ``id`` de ``raspe.senado_contratacoes_pagamentos()``, separados por barra
    (``contratos/3931/3862``).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratacoesPagamentosEmpenhos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratacoes_pagamentos_empenhos().raspar(id_pagamento="contratos/3931/3862")
    """
    return scrapers.ScraperSenadoContratacoesPagamentosEmpenhos(**kwargs)


def senado_contratos_aditivos(**kwargs: Any) -> scrapers.ScraperSenadoContratosAditivos:
    """
    Cria um raspador para os termos aditivos de um contrato do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um aditivo por linha, com o valor (negativo na supressão) e as datas. ``raspar()`` pede ``id_contrato``, valor ou
    lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoContratosAditivos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_contratos_aditivos().raspar(id_contrato=9373)
    """
    return scrapers.ScraperSenadoContratosAditivos(**kwargs)


def senado_atas_acionamentos(**kwargs: Any) -> scrapers.ScraperSenadoAtasAcionamentos:
    """
    Cria um raspador para os acionamentos de uma ata de registro de preços do Senado
    (API de Dados Abertos Administrativos do Senado).

    Uma contratação feita com base na ata por linha. ``raspar()`` pede ``id_ata``, valor ou lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoAtasAcionamentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_atas_acionamentos().raspar(id_ata=423)
    """
    return scrapers.ScraperSenadoAtasAcionamentos(**kwargs)


def senado_licitacoes_detalhamentos(**kwargs: Any) -> scrapers.ScraperSenadoLicitacoesDetalhamentos:
    """
    Cria um raspador para os documentos publicados de uma licitação do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um comunicado, ata ou esclarecimento por linha, com os dados da licitação. ``raspar()`` pede ``id_licitacao`` ou
    ``id_detalhamento`` (``202/322``, a licitação e o detalhamento), valor ou lista.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoLicitacoesDetalhamentos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_licitacoes_detalhamentos().raspar(id_licitacao=202)
    """
    return scrapers.ScraperSenadoLicitacoesDetalhamentos(**kwargs)


def senado_terceirizados(**kwargs: Any) -> scrapers.ScraperSenadoTerceirizados:
    """
    Cria um raspador para os terceirizados do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um terceirizado por linha, com a empresa, a lotação e o contrato. Sem parâmetros, ``raspar()`` traz os de todos os
    contratos; aceita ``id_contrato``, valor ou lista, e com ele ``situacao``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoTerceirizados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_terceirizados().raspar(id_contrato=9373)
    """
    return scrapers.ScraperSenadoTerceirizados(**kwargs)


def senado_menores_aprendizes(**kwargs: Any) -> scrapers.ScraperSenadoMenoresAprendizes:
    """
    Cria um raspador para os menores aprendizes do Senado
    (API de Dados Abertos Administrativos do Senado).

    Um aprendiz por linha, com o setor em que trabalha. ``raspar()`` traz a lista completa.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoMenoresAprendizes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_menores_aprendizes().raspar()
    """
    return scrapers.ScraperSenadoMenoresAprendizes(**kwargs)


def senado_sessoes(**kwargs: Any) -> scrapers.ScraperSenadoSessoes:
    """
    Cria um raspador para a agenda do plenário do Senado e do Congresso (API de Dados Abertos).

    Uma sessão por linha, em cada dia em que ela acontece (a que passa da meia-noite repete o código), com o tipo,
    a situação, os oradores e as matérias em lista. ``raspar()`` pede ``data_inicio`` (sem ``data_fim``, vai até
    hoje) e faz uma consulta por mês. A agenda começa em dezembro de 2014.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperSenadoSessoes(**kwargs)


def senado_sessoes_pauta(**kwargs: Any) -> scrapers.ScraperSenadoSessoesPauta:
    """
    Cria um raspador para a pauta das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

    Um item da pauta por linha, com a matéria e os resultados em lista. ``raspar()`` pede ``id_sessao`` (o
    ``codigo_sessao`` de ``senado_sessoes()``); a sessão sem pauta sai sem linhas, e a inexistente levanta
    ``APIError`` (numa lista, fica de fora, com um aviso).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesPauta: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_pauta().raspar(id_sessao=273718)
    """
    return scrapers.ScraperSenadoSessoesPauta(**kwargs)


def senado_sessoes_detalhes(**kwargs: Any) -> scrapers.ScraperSenadoSessoesDetalhes:
    """
    Cria um raspador para o registro das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

    Uma sessão por linha, com o tipo, a situação, a abertura e o encerramento, e em listas a pauta, os oradores e
    os usos da palavra. ``raspar()`` pede ``id_sessao`` (o ``codigo_sessao`` de ``senado_sessoes()``); a
    inexistente levanta ``APIError`` (numa lista, fica de fora, com um aviso).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_detalhes().raspar(id_sessao=273718)
    """
    return scrapers.ScraperSenadoSessoesDetalhes(**kwargs)


def senado_sessoes_resultados(**kwargs: Any) -> scrapers.ScraperSenadoSessoesResultados:
    """
    Cria um raspador para o resultado das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

    Um item apreciado por linha, com os campos da sessão, a matéria e a deliberação. ``raspar()`` pede
    ``data_inicio`` (sem ``data_fim``, vai até hoje) e faz uma consulta por mês. Os itens começam em fevereiro de 2004,
    mas a deliberação só vem desde novembro de 2022: até 2018, o item vem sem ela, e de abril de 2017 a outubro de
    2022 a API não traz nada (ali, use ``senado_sessoes_pauta()``), e a consulta que toca esses meses avisa com
    ``UserWarning``. A sessão de mais de um dia repete os itens em cada dia.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesResultados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_resultados().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperSenadoSessoesResultados(**kwargs)


def senado_sessoes_congresso(**kwargs: Any) -> scrapers.ScraperSenadoSessoesCongresso:
    """
    Cria um raspador para a agenda das sessões do Congresso Nacional (API de Dados Abertos do Senado).

    Uma sessão do Congresso por linha, em cada dia em que acontece, com o tipo (código e sigla), o evento, as
    matérias e os oradores. ``raspar()`` pede ``data_inicio`` (sem ``data_fim``, vai até hoje) e faz uma consulta
    só; o dia único vai à agenda do dia. A agenda do Congresso começa em maio de 2012.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesCongresso: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_congresso().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperSenadoSessoesCongresso(**kwargs)


def senado_sessoes_resultados_congresso(**kwargs: Any) -> scrapers.ScraperSenadoSessoesResultadosCongresso:
    """
    Cria um raspador para o resultado das sessões do Congresso Nacional num dia (API de Dados Abertos do Senado).

    Uma sessão do Congresso por linha, com a legislatura e, em listas, os itens com a apreciação, os vetos e as
    votações. ``raspar()`` pede ``data_sessao`` (um dia ou uma lista, como ``data`` de
    ``senado_sessoes_congresso()``). O dia sem sessão sai sem linhas, também o que a API não traz: de abril de
    2017 a 2019, nenhum, e de 2020 a 2022, boa parte; o dia pedido nesse período avisa com ``UserWarning``. O código
    da sessão só cruza com o da agenda desde 15/08/2024.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesResultadosCongresso: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_resultados_congresso().raspar(data_sessao="2024-12-19")
    """
    return scrapers.ScraperSenadoSessoesResultadosCongresso(**kwargs)


def senado_legislaturas(**kwargs: Any) -> scrapers.ScraperSenadoLegislaturas:
    """
    Cria um raspador para a legislatura de um dia (API de Dados Abertos do Senado).

    Uma linha por dia pedido, com o número, o início, o fim e a eleição da legislatura e, em lista, as sessões
    legislativas. ``raspar()`` pede ``data`` (um dia ou uma lista); o dia anterior à primeira legislatura sai sem
    linhas.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoLegislaturas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_legislaturas().raspar(data="2024-12-19")
    """
    return scrapers.ScraperSenadoLegislaturas(**kwargs)


def senado_sessoes_resumo(**kwargs: Any) -> scrapers.ScraperSenadoSessoesResumo:
    """
    Cria um raspador para o resumo das sessões plenárias do Senado e do Congresso (API de Dados Abertos).

    Uma sessão por linha, com a sessão legislativa, o tipo, a situação e, na realizada, a abertura e o encerramento
    com o login e o nome de quem os registrou no painel, como a API os publica, e em listas as partes e a Mesa.
    ``raspar()`` pede ``id_sessao`` (o ``codigo_sessao`` de ``senado_sessoes()``); a inexistente levanta ``APIError``
    (numa lista, fica de fora, com um aviso).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesResumo: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_resumo().raspar(id_sessao=449578)
    """
    return scrapers.ScraperSenadoSessoesResumo(**kwargs)


def senado_sessoes_realizadas(**kwargs: Any) -> scrapers.ScraperSenadoSessoesRealizadas:
    """
    Cria um raspador para o registro das sessões plenárias realizadas do Senado e do Congresso (API de Dados Abertos).

    Uma sessão realizada por linha, com a abertura e o encerramento e, em listas, os usos da palavra e os itens
    apreciados, cada um com os resultados, os usos da palavra e as discussões. São as colunas ``encontro_realizado_*``
    de ``senado_sessoes_detalhes()``, sem o prefixo. ``raspar()`` pede ``id_sessao``; a sessão não realizada sai sem
    linhas, e a inexistente levanta ``APIError`` (numa lista, fica de fora, com um aviso).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesRealizadas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_realizadas().raspar(id_sessao=448189)
    """
    return scrapers.ScraperSenadoSessoesRealizadas(**kwargs)


def senado_sessoes_proximas(**kwargs: Any) -> scrapers.ScraperSenadoSessoesProximas:
    """
    Cria um raspador para a agenda do plenário do Senado e do Congresso dos próximos 30 dias, em iCal (API de Dados
    Abertos).

    Uma sessão por linha, do dia da consulta a 30 dias depois, com as propriedades do evento do calendário como
    colunas (``dtstart``, ``summary``, ``location``, ``organizer``, ``description``); ``uid`` é o código da sessão.
    ``raspar()`` não pede parâmetros. Para um período qualquer, com mais campos, use ``senado_sessoes()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSessoesProximas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_sessoes_proximas().raspar()
    """
    return scrapers.ScraperSenadoSessoesProximas(**kwargs)


def senado_senadores(**kwargs: Any) -> scrapers.ScraperSenadoSenadores:
    """
    Cria um raspador para os senadores em exercício hoje (API de Dados Abertos do Senado).

    Uma linha por senador, com o mandato atual e o bloco. Filtros: ``uf`` e ``participacao`` (T ou S).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores().raspar()
        >>> df = raspe.senado_senadores().raspar(uf="SP")
    """
    return scrapers.ScraperSenadoSenadores(**kwargs)


def senado_senadores_afastados(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresAfastados:
    """
    Cria um raspador para os senadores afastados hoje (API de Dados Abertos do Senado).

    Uma linha por senador fora de exercício, com as colunas de ``senado_senadores()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresAfastados: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_afastados().raspar()
    """
    return scrapers.ScraperSenadoSenadoresAfastados(**kwargs)


def senado_senadores_legislatura(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresLegislatura:
    """
    Cria um raspador para os senadores com mandato numa legislatura (API de Dados Abertos do Senado).

    Uma linha por senador e legislatura. ``raspar()`` pede ``legislatura`` (valor ou lista), ou o intervalo
    ``legislatura_inicio`` e ``legislatura_fim`` (numa consulta, uma linha por senador, com ``legislatura`` nula), e
    aceita ``uf``, ``participacao`` (T ou S) e ``exercicio`` (S ou N).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresLegislatura: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_legislatura().raspar(legislatura=57)
        >>> df = raspe.senado_senadores_legislatura().raspar(legislatura=[55, 56, 57], uf="SP")
    """
    return scrapers.ScraperSenadoSenadoresLegislatura(**kwargs)


def senado_senadores_detalhes(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresDetalhes:
    """
    Cria um raspador para os dados pessoais e de contato de senadores (API de Dados Abertos do Senado).

    Uma linha por senador. ``raspar()`` pede ``id_senador`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresDetalhes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_detalhes().raspar(id_senador=[5672, 5012])
    """
    return scrapers.ScraperSenadoSenadoresDetalhes(**kwargs)


def senado_senadores_profissoes(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresProfissoes:
    """
    Cria um raspador para as profissões de senadores (API de Dados Abertos do Senado).

    Uma linha por profissão. ``raspar()`` pede ``id_senador`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresProfissoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_profissoes().raspar(id_senador=4981)
    """
    return scrapers.ScraperSenadoSenadoresProfissoes(**kwargs)


def senado_senadores_mandatos(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresMandatos:
    """
    Cria um raspador para os mandatos de senadores (API de Dados Abertos do Senado).

    Uma linha por mandato, com suplentes, exercícios e partidos em listas. ``raspar()`` pede
    ``id_senador`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresMandatos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_mandatos().raspar(id_senador=4981)
    """
    return scrapers.ScraperSenadoSenadoresMandatos(**kwargs)


def senado_senadores_licencas(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresLicencas:
    """
    Cria um raspador para as licenças e os afastamentos de senadores (API de Dados Abertos do Senado).

    Uma linha por licença. ``raspar()`` pede ``id_senador`` (valor ou lista); ``data_inicio`` e
    ``data_fim`` filtram pelo início da licença.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresLicencas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_licencas().raspar(id_senador=4981, data_inicio="2020-01-01")
    """
    return scrapers.ScraperSenadoSenadoresLicencas(**kwargs)


def senado_senadores_historico_academico(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresHistoricoAcademico:
    """
    Cria um raspador para o histórico acadêmico de senadores (API de Dados Abertos do Senado).

    Uma linha por curso. ``raspar()`` pede ``id_senador`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresHistoricoAcademico: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_historico_academico().raspar(id_senador=5012)
    """
    return scrapers.ScraperSenadoSenadoresHistoricoAcademico(**kwargs)


def senado_senadores_filiacoes(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresFiliacoes:
    """
    Cria um raspador para as filiações partidárias de senadores (API de Dados Abertos do Senado).

    Uma linha por filiação. ``raspar()`` pede ``id_senador`` (valor ou lista).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresFiliacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_filiacoes().raspar(id_senador=5672)
    """
    return scrapers.ScraperSenadoSenadoresFiliacoes(**kwargs)


def senado_senadores_comissoes(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresComissoes:
    """
    Cria um raspador para as comissões de que senadores são ou foram membros (API de Dados Abertos do Senado).

    Uma linha por participação. ``raspar()`` pede ``id_senador`` (valor ou lista) e aceita
    ``ativo`` (S ou N) e ``sigla_comissao``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresComissoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_comissoes().raspar(id_senador=5672, ativo="S")
    """
    return scrapers.ScraperSenadoSenadoresComissoes(**kwargs)


def senado_senadores_cargos(**kwargs: Any) -> scrapers.ScraperSenadoSenadoresCargos:
    """
    Cria um raspador para os cargos de senadores em comissões (API de Dados Abertos do Senado).

    Uma linha por cargo. ``raspar()`` pede ``id_senador`` (valor ou lista) e aceita ``ativo``
    (S ou N) e ``sigla_comissao``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSenadoresCargos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_senadores_cargos().raspar(id_senador=4981)
    """
    return scrapers.ScraperSenadoSenadoresCargos(**kwargs)


def senado_votacoes(**kwargs: Any) -> scrapers.ScraperSenadoVotacoes:
    """
    Cria um raspador para as votações nominais do Plenário do Senado (API de Dados Abertos).

    Uma linha por votação, com o voto de cada senador na coluna ``votos``. Sem
    ``id_senador``, ``id_processo``, ``codigo_sessao``, ``codigo_materia``, ``numero`` ou
    ``ano``, ``raspar()`` pede ``data_inicio`` e divide o período em janelas de 12 meses.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoVotacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_votacoes().raspar(data_inicio="2023-01-01", data_fim="2024-12-31")
        >>> df = raspe.senado_votacoes().raspar(id_senador=5672)
    """
    return scrapers.ScraperSenadoVotacoes(**kwargs)


def senado_votacoes_comissao(**kwargs: Any) -> scrapers.ScraperSenadoVotacoesComissao:
    """
    Cria um raspador para as votações nas comissões do Senado e do Congresso (API de Dados Abertos).

    ``raspar()`` pede um de ``id_senador``, ``sigla_comissao`` ou ``materia`` (``"PEC 45/2019"``),
    com valor ou lista; ``data_inicio`` e ``data_fim`` são opcionais.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoVotacoesComissao: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_votacoes_comissao().raspar(sigla_comissao="CCJ", data_inicio="2024-01-01")
        >>> df = raspe.senado_votacoes_comissao().raspar(materia="PEC 45/2019")
    """
    return scrapers.ScraperSenadoVotacoesComissao(**kwargs)


def senado_orientacoes(**kwargs: Any) -> scrapers.ScraperSenadoOrientacoes:
    """
    Cria um raspador para a orientação das lideranças nas votações do Plenário do Senado (API de Dados Abertos).

    Uma linha por votação, com as orientações em ``orientacoes_lideranca``.
    ``raspar()`` pede ``data_inicio`` (sem ``data_fim``, vai até hoje).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoOrientacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_orientacoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
    """
    return scrapers.ScraperSenadoOrientacoes(**kwargs)


def receita(**kwargs: Any) -> scrapers.ScraperReceita:
    """
    Cria um raspador para o portal de normas da Receita Federal.

    Busca instruções normativas, portarias, atos declaratórios, soluções de
    consulta e os demais atos da Receita, inclusive os revogados.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperReceita: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.receita().raspar(pesquisa="drawback", tipo="IN", ano=2022)
    """
    return scrapers.ScraperReceita(**kwargs)


def drj(**kwargs: Any) -> scrapers.ScraperDRJ:
    """
    Cria um raspador para os atos decisórios da Receita Federal, como os acórdãos das DRJ.

    Busca as ementas dos acórdãos das Delegacias de Julgamento, das câmaras e turmas
    recursais e do CEJUL, das decisões e das soluções de consulta e de divergência. O
    inteiro teor não vem, porque o portal pede captcha para abrir cada ato.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperDRJ: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.drj().raspar(pesquisa='"stock options"', data_fim="2023-04-18")
    """
    return scrapers.ScraperDRJ(**kwargs)


def receita_textos(**kwargs: Any) -> scrapers.ScraperReceitaTextos:
    """
    Cria um raspador para o texto integral dos atos do portal de normas da Receita Federal.

    Cada ato traz o texto original, o compilado (última redação) e o anotado
    (todas as redações, com as anotações do portal).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperReceitaTextos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> atos = raspe.receita().raspar(pesquisa="drawback", ano=2020)
        >>> df = raspe.receita_textos().raspar(id_ato=list(atos["id"]))
    """
    return scrapers.ScraperReceitaTextos(**kwargs)


def receita_relacoes(**kwargs: Any) -> scrapers.ScraperReceitaRelacoes:
    """
    Cria um raspador para as relações entre atos do portal de normas da Receita Federal.

    Traz os atos que cada ato altera, revoga ou retifica, e os que o alteram,
    revogam ou retificam.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperReceitaRelacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.receita_relacoes().raspar(id_ato=[15453, 113050])
    """
    return scrapers.ScraperReceitaRelacoes(**kwargs)


def carf(**kwargs: Any) -> scrapers.ScraperCarf:
    """
    Cria um raspador para os acórdãos do CARF (Conselho Administrativo de Recursos Fiscais).

    A base cobre também os antigos Conselhos de Contribuintes e a Câmara Superior de
    Recursos Fiscais, com a ementa e o texto da decisão. O PDF do inteiro teor sai de
    :func:`carf_inteiro_teor`.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCarf: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.carf().raspar(pesquisa='"stock options"', data_fim="2023-04-20")
    """
    return scrapers.ScraperCarf(**kwargs)


def carf_inteiro_teor(**kwargs: Any) -> scrapers.ScraperCarfInteiroTeor:
    """
    Cria um raspador para o inteiro teor, em PDF, dos acórdãos do CARF.

    Uma linha por arquivo, com o PDF em bytes na coluna ``conteudo``, fora do invólucro em
    que o portal o entrega.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCarfInteiroTeor: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> acordaos = raspe.carf().raspar(processo="10925.723207/2011-49")
        >>> df = raspe.carf_inteiro_teor().raspar(arquivo_pdf=list(acordaos["arquivo_pdf"].dropna()))
    """
    return scrapers.ScraperCarfInteiroTeor(**kwargs)


def cfm(**kwargs):
    """
    Cria um raspador para normas do CFM (Conselho Federal de Medicina).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCFM: Instância configurada do raspador.
    """
    return scrapers.ScraperCFM(**kwargs)


def nyt(api_key: str | None = None, **kwargs):
    """
    Cria um raspador para o New York Times (requer API key).

    Obtenha uma API key gratuita em: https://developer.nytimes.com/get-started

    Args:
        api_key: Chave de API do NYT Developer Portal.
                 Também pode ser configurada via variável de ambiente NYT_API_KEY.
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperNYT: Instância configurada do raspador.

    Raises:
        APIKeyError: Se nenhuma API key for fornecida ou encontrada.
    """
    return scrapers.ScraperNYT(api_key=api_key, **kwargs)


def folha(**kwargs):
    """
    Cria um raspador para a Folha de São Paulo.

    Args:
        pesquisa: Termo de busca.
        site: 'todos', 'online' ou 'jornal' (default: 'todos').
        data_inicio: Data inicial no formato YYYY-MM-DD.
        data_fim: Data final no formato YYYY-MM-DD.
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperFolha: Instância configurada do raspador.
    """
    return scrapers.ScraperFolha(**kwargs)


def capes(**kwargs):
    """
    Cria um raspador para o Portal de Periódicos da CAPES.

    Coleta metadados (título, autores, ano, revista, DOI, etc.) da
    base bibliográfica acadêmica indexada pela CAPES via OpenAlex.

    Args:
        pesquisa: Termo de busca.
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperCapes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.capes().raspar(pesquisa="natjus")
    """
    return scrapers.ScraperCapes(**kwargs)


def saudelegis(**kwargs):
    """
    Cria um raspador para o portal SaudeLegis do Ministério da Saúde.

    Este scraper usa Playwright para automação de navegador.
    Requer instalação das dependências: pip install raspe[browser]

    Args:
        headless: Se True, executa em modo headless (default: True).
        debug: Se True, mantém arquivos baixados (default: True).

    Returns:
        ScraperSaudeLegis: Instância configurada do raspador.

    Raises:
        DriverNotInstalledError: Se Playwright não estiver instalado.

    Exemplo:
        >>> import raspe
        >>> df = raspe.saudelegis().raspar(pesquisa="doença rara")
    """
    return scrapers.ScraperSaudeLegis(**kwargs)


def ans(**kwargs):
    """
    Cria um raspador para o portal ANSLegis da ANS.

    Este scraper usa Playwright com stealth para bypass do Cloudflare.
    Requer instalação das dependências: pip install raspe[browser]

    Args:
        headless: Se True, executa em modo headless (default: True).
        debug: Se True, mantém arquivos baixados (default: True).

    Returns:
        ScraperANS: Instância configurada do raspador.

    Raises:
        DriverNotInstalledError: Se Playwright não estiver instalado.

    Exemplo:
        >>> import raspe
        >>> df = raspe.ans().raspar(pesquisa="doença rara")
    """
    return scrapers.ScraperANS(**kwargs)


def capes_docentes(**kwargs: Any) -> scrapers.ScraperCapesDocentes:
    """
    Cria um raspador para os docentes da pós-graduação stricto sensu, dos dados abertos da CAPES.

    Lê os arquivos anuais, de 2013 em diante, com uma linha por vínculo entre docente e programa: área de
    avaliação, instituição, categoria e titulação. Eles ficam num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperCapesDocentes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.capes_docentes().raspar(ano_inicio=2016, ano_fim=2016, area_avaliacao="direito")
    """
    return scrapers.ScraperCapesDocentes(**kwargs)


def cgu_pedidos(**kwargs: Any) -> scrapers.ScraperCGUPedidos:
    """
    Cria um raspador para os pedidos de acesso à informação do Fala.BR, dos dados abertos da CGU.

    Lê os arquivos anuais, de 2012 em diante, com órgão, datas, decisão e motivo da negativa.
    Eles ficam num cache local, sem os dados dos solicitantes.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperCGUPedidos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.cgu_pedidos().raspar(data_inicio="2012-01-01", data_fim="2016-12-31")
    """
    return scrapers.ScraperCGUPedidos(**kwargs)


def cgu_recursos(**kwargs: Any) -> scrapers.ScraperCGURecursos:
    """
    Cria um raspador para os recursos e reclamações dos pedidos de acesso à informação, dos dados abertos da CGU.

    Lê os arquivos anuais, de 2012 em diante, com instância, razão do recurso e resultado.
    Eles ficam num cache local, sem os dados dos solicitantes.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperCGURecursos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.cgu_recursos().raspar(data_inicio="2016-01-01", data_fim="2016-12-31", orgao="inss")
    """
    return scrapers.ScraperCGURecursos(**kwargs)


def cgu_pedidos_textos(**kwargs: Any) -> scrapers.ScraperCGUPedidosTextos:
    """
    Cria um raspador para os pedidos da Busca LAI, com o texto do pedido e da resposta, dos dados abertos da CGU.

    Lê os arquivos anuais, de 2015 em diante. São parte do total de ``raspe.cgu_pedidos()``, e o
    arquivo de um ano tem de 48 MB (2015) a 92 MB (2025).
    Eles ficam num cache local, sem os dados dos solicitantes.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperCGUPedidosTextos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.cgu_pedidos_textos().raspar(data_inicio="2024-01-01", data_fim="2024-03-31")
    """
    return scrapers.ScraperCGUPedidosTextos(**kwargs)


def cgu_recursos_textos(**kwargs: Any) -> scrapers.ScraperCGURecursosTextos:
    """
    Cria um raspador para os recursos da Busca LAI, com o texto do recurso e da resposta, dos dados abertos da CGU.

    Lê os arquivos anuais, de 2015 em diante, do mesmo arquivo de ``raspe.cgu_pedidos_textos()``.
    Eles ficam num cache local, sem os dados dos solicitantes.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperCGURecursosTextos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.cgu_recursos_textos().raspar(data_inicio="2024-01-01", data_fim="2024-03-31")
    """
    return scrapers.ScraperCGURecursosTextos(**kwargs)


def ans_nip(**kwargs: Any) -> scrapers.ScraperANSNip:
    """
    Cria um raspador para as demandas de consumidores tratadas pela NIP, dos dados abertos da ANS.

    ``raspar()`` lê os arquivos anuais (de 2011 em diante) do período pedido, com filtro de operadora e de
    assunto. Eles ficam num cache local, e as chamadas seguintes só baixam o que mudou no portal. As
    linhas trazem idade, sexo e município do beneficiário, sem nome.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperANSNip: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.ans_nip().raspar(data_inicio="2013-01-01", data_fim="2018-10-31")
        >>> df = raspe.ans_nip().raspar(data_inicio="2024-01-01", operadora="unimed", assunto="reembolso")
    """
    return scrapers.ScraperANSNip(**kwargs)


def inpi_patentes(**kwargs: Any) -> scrapers.ScraperINPIPatentes:
    """
    Cria um raspador para os pedidos de patente, dos microdados do INPI (BADEPI).

    Um pedido por linha, com o título e as datas de depósito e de entrada no INPI.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes().raspar(ano_inicio=2010, ano_fim=2013)
    """
    return scrapers.ScraperINPIPatentes(**kwargs)


def inpi_patentes_depositantes(**kwargs: Any) -> scrapers.ScraperINPIPatentesDepositantes:
    """
    Cria um raspador para os depositantes dos pedidos de patente, dos microdados do INPI (BADEPI).

    Traz o nome, também de pessoas físicas, o domicílio e o CNPJ. O documento de pessoa física fica fora.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentesDepositantes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes_depositantes().raspar(nome="universidade federal", uf="MG")
    """
    return scrapers.ScraperINPIPatentesDepositantes(**kwargs)


def inpi_patentes_inventores(**kwargs: Any) -> scrapers.ScraperINPIPatentesInventores:
    """
    Cria um raspador para os inventores dos pedidos de patente, dos microdados do INPI (BADEPI).

    Traz o nome e o domicílio. São pessoas físicas: o CPF, que o INPI mascara, fica fora.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentesInventores: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes_inventores().raspar(no_pedido="102012000290")
    """
    return scrapers.ScraperINPIPatentesInventores(**kwargs)


def inpi_patentes_despachos(**kwargs: Any) -> scrapers.ScraperINPIPatentesDespachos:
    """
    Cria um raspador para os despachos dos pedidos de patente na RPI, dos microdados do INPI (BADEPI).

    A concessão tem o código 16.1. Como só entram pedidos feitos desde 2000, faltam concessões nos primeiros anos.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentesDespachos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes_despachos().raspar(codigo_despacho="16.1", data_inicio="2020-01-01")
    """
    return scrapers.ScraperINPIPatentesDespachos(**kwargs)


def inpi_patentes_ipc(**kwargs: Any) -> scrapers.ScraperINPIPatentesIPC:
    """
    Cria um raspador para as classificações (IPC) dos pedidos de patente, dos microdados do INPI (BADEPI).

    Uma classificação por linha, com o campo tecnológico.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentesIPC: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes_ipc().raspar(ipc="A61K")
    """
    return scrapers.ScraperINPIPatentesIPC(**kwargs)


def inpi_patentes_pct(**kwargs: Any) -> scrapers.ScraperINPIPatentesPCT:
    """
    Cria um raspador para os pedidos de patente que vieram pelo PCT, dos microdados do INPI (BADEPI).

    Traz o número e as datas do pedido internacional e da publicação dele. Dispensa filtro.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentesPCT: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes_pct().raspar()
    """
    return scrapers.ScraperINPIPatentesPCT(**kwargs)


def inpi_patentes_prioridades(**kwargs: Any) -> scrapers.ScraperINPIPatentesPrioridades:
    """
    Cria um raspador para as prioridades unionistas dos pedidos de patente, dos microdados do INPI (BADEPI).

    Traz o número e o país do pedido de origem; a data não vem na base. Dispensa filtro.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIPatentesPrioridades: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_patentes_prioridades().raspar()
    """
    return scrapers.ScraperINPIPatentesPrioridades(**kwargs)


def inpi_marcas(**kwargs: Any) -> scrapers.ScraperINPIMarcas:
    """
    Cria um raspador para os pedidos de registro de marca, dos microdados do INPI (BADEPI).

    Um pedido por linha, com o nome da marca, a natureza, a apresentação e as datas.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIMarcas: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_marcas().raspar(ano_inicio=2024, titulo="café")
    """
    return scrapers.ScraperINPIMarcas(**kwargs)


def inpi_marcas_depositantes(**kwargs: Any) -> scrapers.ScraperINPIMarcasDepositantes:
    """
    Cria um raspador para os depositantes dos pedidos de marca, dos microdados do INPI (BADEPI).

    Traz o nome, também de pessoas físicas, o domicílio e o CNPJ. O documento de pessoa física fica fora.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIMarcasDepositantes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_marcas_depositantes().raspar(nome="sociedade esportiva palmeiras")
    """
    return scrapers.ScraperINPIMarcasDepositantes(**kwargs)


def inpi_marcas_despachos(**kwargs: Any) -> scrapers.ScraperINPIMarcasDespachos:
    """
    Cria um raspador para os despachos dos pedidos de marca na RPI, dos microdados do INPI (BADEPI).

    A base traz só o código do despacho, sem a descrição.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIMarcasDespachos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_marcas_despachos().raspar(data_inicio="2025-01-01", data_fim="2025-01-31")
    """
    return scrapers.ScraperINPIMarcasDespachos(**kwargs)


def inpi_marcas_classes(**kwargs: Any) -> scrapers.ScraperINPIMarcasClasses:
    """
    Cria um raspador para as classes de Nice dos pedidos de marca, dos microdados do INPI (BADEPI).

    Uma classe por linha, com a edição da classificação e a situação.
    A tabela inteira fica num cache local.

    Args:
        debug: Se True, ativa logs de depuração (default: True).
        pasta_cache: Pasta do cache (default: ``~/.cache/raspe``).

    Returns:
        ScraperINPIMarcasClasses: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.inpi_marcas_classes().raspar(classe_nice=41)
    """
    return scrapers.ScraperINPIMarcasClasses(**kwargs)


def anvisa(**kwargs):
    """
    Cria um raspador para o portal ANVISALegis da ANVISA.

    Este scraper usa Playwright com stealth para bypass do Cloudflare.
    Requer instalação das dependências: pip install raspe[browser]

    Args:
        headless: Se True, executa em modo headless (default: True).
        debug: Se True, mantém arquivos baixados (default: True).

    Returns:
        ScraperANVISA: Instância configurada do raspador.

    Raises:
        DriverNotInstalledError: Se Playwright não estiver instalado.

    Exemplo:
        >>> import raspe
        >>> df = raspe.anvisa().raspar(pesquisa="doença rara")
    """
    return scrapers.ScraperANVISA(**kwargs)


def senado_supridos(**kwargs: Any) -> scrapers.ScraperSenadoSupridos:
    """
    Cria um raspador para os servidores que receberam suprimento de fundos num ano
    (API de Dados Abertos Administrativos do Senado).

    Uma linha por ato de concessão, com o suprido, o órgão dele e o ato numa lista de um: quem recebeu vários atos se
    repete. O suprimento de fundos é o adiantamento a um servidor para despesas que não esperam a contratação normal.
    ``raspar()`` pede ``ano``, um por vez (a série começa em 2013).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSupridos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_supridos().raspar(ano=2025)
        >>> df = raspe.senado_supridos().raspar(ano=2025, formato="csv")  # pelo CSV da API
    """
    return scrapers.ScraperSenadoSupridos(**kwargs)


def senado_supridos_atos(**kwargs: Any) -> scrapers.ScraperSenadoSupridosAtos:
    """
    Cria um raspador para os atos de concessão de suprimento de fundos de um ano
    (API de Dados Abertos Administrativos do Senado).

    Um ato por linha: o suprido, o processo, os totais, os prazos e, em listas, os empenhos e as compras.
    ``raspar()`` pede ``ano``, um por vez (a série começa em 2013).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSupridosAtos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_supridos_atos().raspar(ano=2025)
        >>> df = raspe.senado_supridos_atos().raspar(ano=2025, formato="csv")  # pelo CSV da API
    """
    return scrapers.ScraperSenadoSupridosAtos(**kwargs)


def senado_supridos_empenhos(**kwargs: Any) -> scrapers.ScraperSenadoSupridosEmpenhos:
    """
    Cria um raspador para os empenhos dos atos de concessão de suprimento de fundos de um ano
    (API de Dados Abertos Administrativos do Senado).

    Um empenho por linha, com a natureza da despesa e os valores concedido e executado. ``raspar()`` pede ``ano``,
    um por vez (a série começa em 2013).

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSupridosEmpenhos: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_supridos_empenhos().raspar(ano=2025)
        >>> df = raspe.senado_supridos_empenhos().raspar(ano=2025, formato="csv")  # pelo CSV da API
    """
    return scrapers.ScraperSenadoSupridosEmpenhos(**kwargs)


def senado_supridos_transacoes(**kwargs: Any) -> scrapers.ScraperSenadoSupridosTransacoes:
    """
    Cria um raspador para as compras feitas com suprimento de fundos, desde 2020
    (API de Dados Abertos Administrativos do Senado).

    Um objeto comprado por linha, com o fornecedor, o comprovante e o valor da transação, que se repetem em cada objeto
    dela. ``raspar()`` pede ``ano``, um por vez. Até 2019, use ``senado_supridos_movimentacoes()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSupridosTransacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_supridos_transacoes().raspar(ano=2025)
        >>> df = raspe.senado_supridos_transacoes().raspar(ano=2025, formato="csv")  # pelo CSV da API
    """
    return scrapers.ScraperSenadoSupridosTransacoes(**kwargs)


def senado_supridos_movimentacoes(**kwargs: Any) -> scrapers.ScraperSenadoSupridosMovimentacoes:
    """
    Cria um raspador para as compras feitas com suprimento de fundos, até 2019
    (API de Dados Abertos Administrativos do Senado).

    Um subtipo de despesa por linha, com o fornecedor, o comprovante e o valor da movimentação, que se repetem em cada
    subtipo dela. Os subtipos podem ser também de outra movimentação: ver a coluna ``id``. ``raspar()`` pede ``ano``,
    um por vez, de 2013 a 2019. De 2020 em diante, use ``senado_supridos_transacoes()``.

    Args:
        debug: Se True, ativa logs de depuração e mantém arquivos baixados (default: True).

    Returns:
        ScraperSenadoSupridosMovimentacoes: Instância configurada do raspador.

    Exemplo:
        >>> import raspe
        >>> df = raspe.senado_supridos_movimentacoes().raspar(ano=2018)
        >>> df = raspe.senado_supridos_movimentacoes().raspar(ano=2018, formato="csv")  # pelo CSV da API
    """
    return scrapers.ScraperSenadoSupridosMovimentacoes(**kwargs)


__all__ = [
    # Scrapers HTTP
    "presidencia",
    "ipea",
    "senado",
    "senado_processos",
    "senado_processos_detalhes",
    "senado_documentos",
    "senado_emendas",
    "senado_relatorias",
    "senado_prazos",
    "senado_discursos",
    "senado_discursos_arquivo",
    "senado_senadores_discursos",
    "senado_senadores_apartes",
    "senado_discursos_texto",
    "senado_blocos",
    "senado_blocos_detalhes",
    "senado_liderancas",
    "senado_comissoes",
    "senado_comissoes_detalhes",
    "senado_comissoes_membros",
    "senado_comissoes_mistas_membros",
    "senado_comissoes_mistas",
    "senado_comissoes_mistas_composicao",
    "senado_comissoes_tipo",
    "senado_composicoes",
    "senado_composicoes_congresso",
    "senado_mesa_congresso",
    "senado_mesa_senado",
    "senado_reunioes",
    "senado_reunioes_documentos",
    "senado_referencias",
    "senado_sessoes",
    "senado_vetos",
    "senado_vetos_dispositivos",
    "senado_vetos_votacoes",
    "senado_normas",
    "senado_normas_detalhes",
    "senado_termos",
    "senado_orcamento_lotes",
    "senado_orcamento_oficios",
    "senado_notas_taquigraficas",
    "senado_videos",
    "senado_reunioes_notas",
    "senado_ceaps",
    "senado_recursos_utilizados",
    "senado_auxilio_moradia",
    "senado_escritorios_apoio",
    "senado_contratos",
    "senado_atas_registro_preco",
    "senado_notas_empenho",
    "senado_empresas_contratadas",
    "senado_licitacoes",
    "senado_contratacoes_diretas",
    "senado_licitacoes_convocacoes",
    "senado_licitacoes_credenciamentos",
    "senado_senadores_aposentados",
    "senado_senadores_aposentados_regime",
    "senado_senadores_pensionistas",
    "senado_servidores",
    "senado_servidores_ativos",
    "senado_servidores_aposentados",
    "senado_servidores_cedidos_ao_senado",
    "senado_servidores_cedidos_pelo_senado",
    "senado_servidores_exonerados",
    "senado_servidores_pensionistas",
    "senado_servidores_referencias",
    "senado_estagiarios",
    "senado_gabinetes",
    "senado_quantitativos_senadores",
    "senado_remuneracoes",
    "senado_horas_extras",
    "senado_quantitativos_pessoal",
    "senado_quantitativos_cargos_funcoes",
    "senado_previsao_aposentadoria",
    "senado_quadro_estabilidade",
    "senado_diretores_coordenadores",
    "senado_quadro_cargos_efetivos",
    "senado_quadro_cargos_efetivos_categorias",
    "senado_quadro_funcoes_comissionadas",
    "senado_contratacoes_itens",
    "senado_contratacoes_garantias",
    "senado_contratacoes_pagamentos",
    "senado_contratacoes_pagamentos_documentos",
    "senado_contratacoes_pagamentos_empenhos",
    "senado_contratos_aditivos",
    "senado_atas_acionamentos",
    "senado_licitacoes_detalhamentos",
    "senado_terceirizados",
    "senado_menores_aprendizes",
    "senado_autores",
    "senado_processos_em_tramitacao",
    "senado_distribuicao_autoria",
    "senado_distribuicao_relatoria",
    "senado_sessoes_detalhes",
    "senado_sessoes_pauta",
    "senado_sessoes_resultados",
    "senado_sessoes_congresso",
    "senado_sessoes_resultados_congresso",
    "senado_legislaturas",
    "senado_sessoes_resumo",
    "senado_sessoes_realizadas",
    "senado_sessoes_proximas",
    "senado_senadores",
    "senado_senadores_afastados",
    "senado_senadores_legislatura",
    "senado_senadores_detalhes",
    "senado_senadores_profissoes",
    "senado_senadores_mandatos",
    "senado_senadores_licencas",
    "senado_senadores_historico_academico",
    "senado_senadores_filiacoes",
    "senado_senadores_comissoes",
    "senado_senadores_cargos",
    "senado_votacoes",
    "senado_votacoes_comissao",
    "senado_orientacoes",
    "camara",
    "camara_proposicoes",
    "camara_votacoes",
    "camara_votacoes_detalhes",
    "camara_votos",
    "camara_orientacoes",
    "camara_referencias",
    "camara_grupos",
    "camara_grupos_detalhes",
    "camara_grupos_historico",
    "camara_grupos_membros",
    "camara_frentes",
    "camara_frentes_detalhes",
    "camara_frentes_membros",
    "camara_legislaturas",
    "camara_arquivos",
    "camara_lideres",
    "camara_mesa",
    "camara_partidos",
    "camara_partidos_detalhes",
    "camara_partidos_membros",
    "camara_partidos_lideres",
    "camara_blocos",
    "camara_blocos_partidos",
    "camara_eventos",
    "camara_eventos_detalhes",
    "camara_eventos_deputados",
    "camara_eventos_orgaos",
    "camara_eventos_pauta",
    "camara_orgaos",
    "camara_orgaos_detalhes",
    "camara_orgaos_membros",
    "camara_discursos",
    "camara_proposicoes_detalhes",
    "camara_proposicoes_autores",
    "camara_proposicoes_relacionadas",
    "camara_proposicoes_temas",
    "camara_proposicoes_tramitacoes",
    "camara_deputados",
    "camara_deputados_detalhes",
    "camara_despesas",
    "camara_deputados_frentes",
    "camara_deputados_historico",
    "camara_deputados_mandatos_externos",
    "camara_deputados_ocupacoes",
    "camara_deputados_orgaos",
    "camara_deputados_profissoes",
    "drj",
    "receita",
    "receita_relacoes",
    "receita_textos",
    "carf",
    "carf_inteiro_teor",
    "cfm",
    "nyt",
    "folha",
    "capes",
    "capes_docentes",
    # Scrapers Browser (Playwright)
    "saudelegis",
    "ans",
    "ans_nip",
    "cgu_pedidos",
    "cgu_recursos",
    "cgu_pedidos_textos",
    "cgu_recursos_textos",
    "inpi_patentes",
    "inpi_patentes_depositantes",
    "inpi_patentes_inventores",
    "inpi_patentes_despachos",
    "inpi_patentes_ipc",
    "inpi_patentes_pct",
    "inpi_patentes_prioridades",
    "inpi_marcas",
    "inpi_marcas_depositantes",
    "inpi_marcas_despachos",
    "inpi_marcas_classes",
    "anvisa",
    # Utilitários
    "expand",
    "remove_duplicates",
    "extract",
    "check",
    "validar_data",
    "validar_intervalo_datas",
    # Exceções
    "ScraperError",
    "APIKeyError",
    "RateLimitError",
    "CaptchaError",
    "APIError",
    "ValidationError",
    "BrowserError",
    "SeleniumError",  # Alias para compatibilidade
    "DriverNotInstalledError",
    "senado_supridos",
    "senado_supridos_atos",
    "senado_supridos_empenhos",
    "senado_supridos_transacoes",
    "senado_supridos_movimentacoes",
]
