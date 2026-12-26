"""Senadores pela API oficial de Dados Abertos do Senado.

Tabelas que se cruzam pelo código do senador (``codigo_parlamentar`` nas listas,
``id_senador`` nas demais):

- ``raspe.senado_senadores()``: os senadores em exercício hoje;
- ``raspe.senado_senadores_afastados()``: os senadores afastados hoje;
- ``raspe.senado_senadores_legislatura()``: os senadores com mandato numa legislatura;
- ``raspe.senado_senadores_detalhes()``: dados pessoais e de contato;
- ``raspe.senado_senadores_profissoes()``, ``senado_senadores_mandatos()``,
  ``senado_senadores_licencas()``, ``senado_senadores_historico_academico()``,
  ``senado_senadores_filiacoes()``, ``senado_senadores_comissoes()`` e
  ``senado_senadores_cargos()``.

Todas as rotas são XML convertido: os números chegam como texto, o registro único
chega como objeto e a coleção vazia some da resposta (código de senador
inexistente devolve 200 só com os metadados, e a tabela sai vazia).

Exemplo:
    >>> import raspe
    >>> senadores = raspe.senado_senadores_legislatura().raspar(legislatura=57, uf="SP")
    >>> mandatos = raspe.senado_senadores_mandatos().raspar(id_senador=list(senadores["codigo_parlamentar"]))
"""

from ..api_scraper import AAAAMMDD, FILTROS_DE_DATA, Rota, SenadoAPIScraper
from ..schemas.senado_senadores import (
    InputSenadoPorSenador,
    InputSenadoSenadores,
    InputSenadoSenadoresAfastados,
    InputSenadoSenadoresComissoes,
    InputSenadoSenadoresLegislatura,
    InputSenadoSenadoresLicencas,
    OutputSenadoSenadores,
    OutputSenadoSenadoresCargos,
    OutputSenadoSenadoresComissoes,
    OutputSenadoSenadoresDetalhes,
    OutputSenadoSenadoresFiliacoes,
    OutputSenadoSenadoresHistoricoAcademico,
    OutputSenadoSenadoresLegislatura,
    OutputSenadoSenadoresLicencas,
    OutputSenadoSenadoresMandatos,
    OutputSenadoSenadoresProfissoes,
)

_LISTA = ("*", "Parlamentares", "Parlamentar")
_PARLAMENTAR = ("IdentificacaoParlamentar",)
_TELEFONES = {"Telefones": "Telefone"}
_FILTROS_LISTA = {'uf': 'uf', 'participacao': 'participacao'}
_FILTROS_COMISSAO = {'ativo': 'ativo', 'sigla_comissao': 'comissao'}


def _do_senador(*chaves: str) -> tuple[str, ...]:
    """Caminho dos registros nas rotas ``/senador/{codigo}/...``: ``Parlamentar`` > ``chaves``."""
    return ("*", "Parlamentar", *chaves)


class ScraperSenadoSenadores(SenadoAPIScraper):
    """Senadores em exercício hoje (``/senador/lista/atual``).

    Visto ao vivo em 2026-12-23: 81 senadores; ``uf=SP`` dá 3 e ``participacao=S``
    (suplentes em exercício) dá 10. Os suplentes trazem o titular em ``mandato_titular_*``.
    """

    nome = "SENADO_SENADORES"
    schema_entrada = InputSenadoSenadores
    schema_saida = OutputSenadoSenadores
    registros = _LISTA
    sem_prefixo = _PARLAMENTAR
    listas = _TELEFONES
    rotas = {None: Rota("/senador/lista/atual", filtros=_FILTROS_LISTA)}


class ScraperSenadoSenadoresAfastados(SenadoAPIScraper):
    """Senadores afastados hoje (``/senador/afastados``): 45 em 2026-12-23, a maioria suplentes."""

    nome = "SENADO_SENADORES_AFASTADOS"
    schema_entrada = InputSenadoSenadoresAfastados
    schema_saida = OutputSenadoSenadores
    registros = _LISTA
    sem_prefixo = _PARLAMENTAR
    listas = _TELEFONES
    rotas = {None: Rota("/senador/afastados")}


class ScraperSenadoSenadoresLegislatura(SenadoAPIScraper):
    """Senadores com mandato numa legislatura (``/senador/lista/legislatura/{legislatura}``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - Vêm titulares e suplentes, em exercício ou não: 245 na 57ª legislatura, 127 com
      ``exercicio=S``, 118 com ``exercicio=N``. A série começa na 1ª legislatura (52
      senadores); legislatura futura devolve só os metadados (tabela vazia).
    - Um registro por senador, com ``Mandatos`` > ``Mandato`` em lista: na 57ª, um
      senador tem dois mandatos.
    - ``/senador/lista/legislatura/{inicio}/{fim}`` dá os mesmos senadores que a lista
      das legislaturas do intervalo, um registro por senador: de 55 a 57 vieram 474, a
      união exata das três. É a consulta por ``legislatura_inicio`` e ``legislatura_fim``,
      com ``legislatura`` nula. O intervalo invertido (57 a 56) vem com outra lista, sem
      erro (visto em 2026-12-26): o schema o recusa.
    - Valor fora do domínio em ``participacao`` é ignorado (vem tudo); a UF não
      diferencia maiúsculas.
    """

    nome = "SENADO_SENADORES_LEGISLATURA"
    schema_entrada = InputSenadoSenadoresLegislatura
    schema_saida = OutputSenadoSenadoresLegislatura
    registros = _LISTA
    sem_prefixo = _PARLAMENTAR
    listas = {"Mandatos": "Mandato", "Mandatos.Suplentes": "Suplente", "Mandatos.Exercicios": "Exercicio"}
    rotas = {
        'legislatura': Rota(
            "/senador/lista/legislatura/{id}", filtros={**_FILTROS_LISTA, 'exercicio': 'exercicio'}
        ),
        None: Rota(
            "/senador/lista/legislatura/{legislatura_inicio}/{legislatura_fim}",
            filtros={**_FILTROS_LISTA, 'exercicio': 'exercicio'},
        ),
    }


class ScraperSenadoSenadoresDetalhes(SenadoAPIScraper):
    """Dados pessoais e de contato de senadores (``/senador/{codigo}``), uma linha por senador.

    ``OutrasInformacoes``, que só lista os endereços das outras rotas do senador, fica de fora.
    """

    nome = "SENADO_SENADORES_DETALHES"
    schema_entrada = InputSenadoPorSenador
    schema_saida = OutputSenadoSenadoresDetalhes
    registros = ("*", "Parlamentar")
    sem_prefixo = (*_PARLAMENTAR, "DadosBasicosParlamentar")
    listas = _TELEFONES
    rotas = {'id_senador': Rota("/senador/{id}")}


class ScraperSenadoSenadoresProfissoes(SenadoAPIScraper):
    """Profissões de senadores (``/senador/{codigo}/profissao``). A raiz da resposta se chama ``HistoricoAcademico``."""

    nome = "SENADO_SENADORES_PROFISSOES"
    schema_entrada = InputSenadoPorSenador
    schema_saida = OutputSenadoSenadoresProfissoes
    registros = _do_senador("Profissoes", "Profissao")
    rotas = {'id_senador': Rota("/senador/{id}/profissao")}


class ScraperSenadoSenadoresMandatos(SenadoAPIScraper):
    """Mandatos de senadores (``/senador/{codigo}/mandatos``), com suplentes, exercícios e partidos."""

    nome = "SENADO_SENADORES_MANDATOS"
    schema_entrada = InputSenadoPorSenador
    schema_saida = OutputSenadoSenadoresMandatos
    registros = _do_senador("Mandatos", "Mandato")
    listas = {"Suplentes": "Suplente", "Exercicios": "Exercicio", "Partidos": "Partido"}
    rotas = {'id_senador': Rota("/senador/{id}/mandatos")}


class ScraperSenadoSenadoresLicencas(SenadoAPIScraper):
    """Licenças e afastamentos de senadores (``/senador/{codigo}/licencas``).

    Visto ao vivo em 2026-12-23: as datas vão em AAAAMMDD (``2020-01-01`` dá 400) e
    filtram pelo início da licença, com as duas pontas incluídas. Sem datas vêm
    todas (64 do senador 4981, de 2009 a 2022); só ``data_inicio`` vai até hoje,
    só ``data_fim`` vem desde a primeira. Não há janela máxima.
    """

    nome = "SENADO_SENADORES_LICENCAS"
    schema_entrada = InputSenadoSenadoresLicencas
    schema_saida = OutputSenadoSenadoresLicencas
    registros = _do_senador("Licencas", "Licenca")
    rotas = {
        'id_senador': Rota(
            "/senador/{id}/licencas", filtros=FILTROS_DE_DATA,
            formato_data=AAAAMMDD,
        ),
    }


class ScraperSenadoSenadoresHistoricoAcademico(SenadoAPIScraper):
    """Cursos de senadores (``/senador/{codigo}/historicoAcademico``). Muitos senadores não têm nenhum."""

    nome = "SENADO_SENADORES_HISTORICO_ACADEMICO"
    schema_entrada = InputSenadoPorSenador
    schema_saida = OutputSenadoSenadoresHistoricoAcademico
    registros = _do_senador("HistoricoAcademico", "Curso")
    rotas = {'id_senador': Rota("/senador/{id}/historicoAcademico")}


class ScraperSenadoSenadoresFiliacoes(SenadoAPIScraper):
    """Filiações partidárias de senadores (``/senador/{codigo}/filiacoes``)."""

    nome = "SENADO_SENADORES_FILIACOES"
    schema_entrada = InputSenadoPorSenador
    schema_saida = OutputSenadoSenadoresFiliacoes
    registros = _do_senador("Filiacoes", "Filiacao")
    rotas = {'id_senador': Rota("/senador/{id}/filiacoes")}


class ScraperSenadoSenadoresComissoes(SenadoAPIScraper):
    """Comissões de que senadores são ou foram membros (``/senador/{codigo}/comissoes``).

    Visto ao vivo em 2026-12-23: o senador 5672 tem 83 participações, 27 com
    ``ativo=S`` e 56 com ``ativo=N``; ``sigla_comissao="CCJ"`` dá 12. Valor fora do
    domínio em ``ativo`` é ignorado (vem tudo).
    """

    nome = "SENADO_SENADORES_COMISSOES"
    schema_entrada = InputSenadoSenadoresComissoes
    schema_saida = OutputSenadoSenadoresComissoes
    registros = _do_senador("MembroComissoes", "Comissao")
    sem_prefixo = ("IdentificacaoComissao",)
    rotas = {'id_senador': Rota("/senador/{id}/comissoes", filtros=_FILTROS_COMISSAO)}


class ScraperSenadoSenadoresCargos(SenadoAPIScraper):
    """Cargos de senadores em comissões (``/senador/{codigo}/cargos``), com os mesmos filtros das comissões."""

    nome = "SENADO_SENADORES_CARGOS"
    schema_entrada = InputSenadoSenadoresComissoes
    schema_saida = OutputSenadoSenadoresCargos
    registros = _do_senador("Cargos", "Cargo")
    sem_prefixo = ("IdentificacaoComissao",)
    rotas = {'id_senador': Rota("/senador/{id}/cargos", filtros=_FILTROS_COMISSAO)}
