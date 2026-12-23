"""Deputados e despesas da Câmara dos Deputados pela API oficial de Dados Abertos.

Tabelas que se cruzam pelo identificador do deputado (``id`` em
``camara_deputados()``, ``id_deputado`` nas demais):

- ``raspe.camara_deputados()``: a lista de deputados, por legislatura, período,
  UF, partido, sexo ou nome;
- ``raspe.camara_deputados_detalhes()``: os dados pessoais e o último status;
- ``raspe.camara_despesas()``: as despesas da cota parlamentar;
- ``raspe.camara_deputados_frentes()``, ``camara_deputados_historico()``,
  ``camara_deputados_mandatos_externos()``, ``camara_deputados_ocupacoes()``,
  ``camara_deputados_orgaos()`` e ``camara_deputados_profissoes()``.

A classe da lista se chama ``ScraperCamaraListaDeputados`` porque
``ScraperCamaraDeputados`` já é o raspador de legislação de ``raspe.camara()``.

Exemplo:
    >>> import raspe
    >>> deputados = raspe.camara_deputados().raspar(id_legislatura=57, sigla_uf="PB")
    >>> despesas = raspe.camara_despesas().raspar(id_deputado=list(deputados["id"].unique()), ano=2024)
"""

from typing import Any

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..exceptions import ValidationError
from ..schemas.camara_deputados import (
    InputCamaraDeputados,
    InputCamaraDeputadosOrgaos,
    InputCamaraDespesas,
    InputCamaraPorDeputado,
    OutputCamaraDeputados,
    OutputCamaraDeputadosDetalhes,
    OutputCamaraDeputadosFrentes,
    OutputCamaraDeputadosHistorico,
    OutputCamaraDeputadosMandatosExternos,
    OutputCamaraDeputadosOcupacoes,
    OutputCamaraDeputadosOrgaos,
    OutputCamaraDeputadosProfissoes,
    OutputCamaraDespesas,
)

_DATAS = {'data_inicio': 'dataInicio', 'data_fim': 'dataFim'}


def legislaturas_do_ano(ano: int) -> str:
    """As legislaturas da Câmara que têm dias em ``ano``, separadas por vírgula.

    A legislatura começa em 1º de fevereiro e dura quatro anos desde a 39ª
    (1951); a 57ª começou em 2023. No ano em que uma começa, janeiro ainda é da
    anterior.

    Args:
        ano: Ano, a partir de 1951.

    Returns:
        str: Uma legislatura, ou as duas do ano em que uma começa.

    Examples:
        >>> legislaturas_do_ano(2024)
        '57'
        >>> legislaturas_do_ano(2023)
        '56,57'
    """
    janeiro, depois = (ano - 1 - 1795) // 4, (ano - 1795) // 4
    return ",".join(str(legislatura) for legislatura in sorted({janeiro, depois}))


class ScraperCamaraListaDeputados(APIScraper):
    """Lista de deputados da Câmara (``/deputados``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - Sem ``idLegislatura`` nem datas, só os deputados em exercício no dia (513).
      Com as datas, os que estiveram em exercício em algum dia do período, sem
      limite de distância: de 1823 até hoje vêm 19.401 linhas. Só com
      ``dataInicio``, vai até hoje; só com ``dataFim``, desde o começo.
    - Uma linha por deputado, legislatura e partido: a 57ª legislatura tem 883
      linhas e 649 deputados, porque quem trocou de partido aparece com cada
      sigla (às vezes com o mesmo ``uriPartido``). Duas das 883 linhas são
      idênticas a outras; o raspador as mantém, como a API as devolve. Não há
      campo único por linha, e as páginas da 57ª vieram iguais na ordem padrão e
      na ordem por ``id``.
    - Pagina com ``itens`` e manda ``X-Total-Count``. ``siglaUf`` aceita várias
      siglas separadas por vírgula, mas o raspador recebe uma.
    """

    nome = "CAMARA_DEPUTADOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraDeputados
    schema_saida = OutputCamaraDeputados
    rotas = {
        None: Rota(
            "/deputados",
            paginada=True,
            filtros={
                'nome': 'nome', 'id_legislatura': 'idLegislatura', 'sigla_uf': 'siglaUf',
                'sigla_partido': 'siglaPartido', 'sigla_sexo': 'siglaSexo', **_DATAS,
            },
        ),
    }


class ScraperCamaraDeputadosDetalhes(APIScraper):
    """Detalhes de deputados da Câmara (``/deputados/{id}``), uma linha por deputado.

    O id inexistente responde 404. O CPF vem na resposta e fica na coluna ``cpf``.
    """

    nome = "CAMARA_DEPUTADOS_DETALHES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorDeputado
    schema_saida = OutputCamaraDeputadosDetalhes
    rotas = {'id_deputado': Rota("/deputados/{id}")}


class ScraperCamaraDespesas(APIScraper):
    """Despesas da cota parlamentar de deputados da Câmara (``/deputados/{id}/despesas``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - Sem ``ano`` nem ``idLegislatura``, só os últimos meses (105 itens para o
      deputado 204379, que tem 434 só em 2024). O raspador exige um dos dois.
    - ``ano`` filtra só dentro da legislatura: sem ``idLegislatura``, a atual.
      O deputado 204379 tem 252 despesas em 2022 (56ª legislatura), mas
      ``ano=2022`` devolve 0; ``ano=2023`` devolve 250 e deixa de fora as 9 de
      janeiro, que são da 56ª. Com ``ano`` e sem ``id_legislatura``, o raspador
      manda ``idLegislatura`` com as legislaturas que têm dias no ano
      (``56,57`` em 2023), e vêm as 259.
    - Pagina com ``itens`` (no máximo 100) e manda ``X-Total-Count``. Não há
      campo único por despesa (``codDocumento`` é ``"0"`` em telefonia e outras)
      nem ordenação por mais de um campo: a conferência do total conta as linhas.
      As 1.811 despesas do deputado 74041 na 57ª legislatura (19 páginas) vieram
      iguais, sem repetição, na ordem padrão e na ordem por ``dataDocumento``.
    """

    nome = "CAMARA_DESPESAS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraDespesas
    schema_saida = OutputCamaraDespesas
    rotas = {
        'id_deputado': Rota(
            "/deputados/{id}/despesas",
            paginada=True,
            filtros={
                'ano': 'ano', 'mes': 'mes', 'id_legislatura': 'idLegislatura',
                'cnpj_cpf_fornecedor': 'cnpjCpfFornecedor',
            },
        ),
    }

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros e exige ``ano`` ou ``id_legislatura``.

        Args:
            **kwargs: Parâmetros de ``raspar()``.

        Returns:
            dict: Parâmetros validados.

        Raises:
            ValidationError: Se algum parâmetro for inválido; se faltarem ``ano`` e
                ``id_legislatura`` (a API devolveria só os últimos meses, sem avisar); ou se
                ``ano`` for anterior a 1951 sem ``id_legislatura``.
        """
        kwargs = super()._validar_parametros(**kwargs)
        if kwargs.get('ano') is None and kwargs.get('id_legislatura') is None:
            raise ValidationError(
                f"{type(self).__name__}.raspar() precisa de 'ano' ou 'id_legislatura': sem eles, a API devolve só "
                "os últimos meses, sem avisar que cortou o resultado."
            )
        if kwargs.get('ano') is not None and kwargs.get('id_legislatura') is None and kwargs['ano'] < 1951:
            raise ValidationError(
                f"{type(self).__name__}.raspar(): para 'ano' anterior a 1951, passe também 'id_legislatura' (o "
                "raspador só sabe a legislatura de cada ano a partir de 1951)."
            )
        return kwargs

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta a consulta e, com ``ano`` sem ``id_legislatura``, pede as legislaturas daquele ano.

        Args:
            **kwargs: Parâmetros de uma consulta.

        Returns:
            dict: Parâmetros comuns a todas as páginas.
        """
        query = super()._set_query_base(**kwargs)
        if kwargs.get('ano') is not None and kwargs.get('id_legislatura') is None:
            query['idLegislatura'] = legislaturas_do_ano(kwargs['ano'])
        return query


class ScraperCamaraDeputadosFrentes(APIScraper):
    """Frentes parlamentares de deputados da Câmara (``/deputados/{id}/frentes``), de todas as legislaturas."""

    nome = "CAMARA_DEPUTADOS_FRENTES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorDeputado
    schema_saida = OutputCamaraDeputadosFrentes
    rotas = {'id_deputado': Rota("/deputados/{id}/frentes")}


class ScraperCamaraDeputadosHistorico(APIScraper):
    """Mudanças no exercício do mandato de deputados da Câmara (``/deputados/{id}/historico``)."""

    nome = "CAMARA_DEPUTADOS_HISTORICO"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorDeputado
    schema_saida = OutputCamaraDeputadosHistorico
    rotas = {'id_deputado': Rota("/deputados/{id}/historico")}


class ScraperCamaraDeputadosMandatosExternos(APIScraper):
    """Outros cargos eletivos de deputados da Câmara (``/deputados/{id}/mandatosExternos``).

    A API manda os anos como texto (``"1995"``); o raspador os mantém assim.
    """

    nome = "CAMARA_DEPUTADOS_MANDATOS_EXTERNOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorDeputado
    schema_saida = OutputCamaraDeputadosMandatosExternos
    rotas = {'id_deputado': Rota("/deputados/{id}/mandatosExternos")}


class ScraperCamaraDeputadosOcupacoes(APIScraper):
    """Empregos e atividades de deputados da Câmara (``/deputados/{id}/ocupacoes``)."""

    nome = "CAMARA_DEPUTADOS_OCUPACOES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorDeputado
    schema_saida = OutputCamaraDeputadosOcupacoes
    rotas = {'id_deputado': Rota("/deputados/{id}/ocupacoes")}


class ScraperCamaraDeputadosOrgaos(APIScraper):
    """Órgãos de que deputados da Câmara foram ou são membros (``/deputados/{id}/orgaos``).

    Regras da API, vistas ao vivo em 2026-12-23:

    - Sem data, só os órgãos de que o deputado é membro hoje (3 para o deputado
      74041, que passou por 125). O raspador exige ``data_inicio``; sem
      ``data_fim``, a API vai até hoje.
    - Com datas, vêm as participações que tocam o período, sem limite de
      distância (``dataInicio=1900-01-01`` traz as 125).
    - Pagina com ``itens`` e manda ``X-Total-Count``.
    """

    nome = "CAMARA_DEPUTADOS_ORGAOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraDeputadosOrgaos
    schema_saida = OutputCamaraDeputadosOrgaos
    rotas = {'id_deputado': Rota("/deputados/{id}/orgaos", paginada=True, filtros=_DATAS, exige_periodo=True)}


class ScraperCamaraDeputadosProfissoes(APIScraper):
    """Profissões declaradas por deputados da Câmara (``/deputados/{id}/profissoes``)."""

    nome = "CAMARA_DEPUTADOS_PROFISSOES"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraPorDeputado
    schema_saida = OutputCamaraDeputadosProfissoes
    rotas = {'id_deputado': Rota("/deputados/{id}/profissoes")}
