"""Cadastro de servidores do Senado na API de Dados Abertos Administrativos.

Nove tabelas:

- ``raspe.senado_servidores()``: o cadastro de quem tem ou teve vínculo com o Senado, inteiro,
  filtrado ou por recorte (ativos, comissionados, efetivos, inativos).
- ``raspe.senado_servidores_ativos()``: os servidores ativos, com o dia da admissão, a jornada,
  o afastamento e a lotação na hierarquia, que o cadastro não traz.
- ``raspe.senado_servidores_aposentados()``: os aposentados, por vínculo ou matrícula.
- ``raspe.senado_servidores_cedidos_ao_senado()`` e ``raspe.senado_servidores_cedidos_pelo_senado()``.
- ``raspe.senado_servidores_exonerados()``: as exonerações.
- ``raspe.senado_servidores_pensionistas()``: os pensionistas, com quem instituiu a pensão.
- ``raspe.senado_servidores_referencias()``: as listas de cargos e de lotações.
- ``raspe.senado_estagiarios()``: os estagiários.

Regras da API, vistas em 2026-12-24:

- Nenhuma rota pagina: cada lista vem inteira. O cadastro tem 23.129 registros (9,8 MB): 12.520
  desligados, 6.697 ativos, 3.906 aposentados e 6 parlamentares sem situação. O ``sequencial`` não
  se repete.
- Os recortes são filtros prontos, com registros iguais aos do cadastro: ``ativos`` (6.697) é a
  situação ATIVO, ``inativos`` (3.906) é APOSENTADO, ``comissionados`` (14.794) e ``efetivos``
  (7.788) são o vínculo. Um de situação e um de vínculo se sobrepõem. Eles ignoram os filtros sem
  avisar, e por isso a tabela os recusa ali.
- O filtro de cargo casa o nome inteiro e o de lotação, a sigla, os dois sem diferença de
  maiúsculas. O filtro que não acha nada (como a situação INATIVO) responde 404 sem corpo e sai vazio.
- O CSV do cadastro, dos recortes e dos pensionistas traz os mesmos registros que o JSON, na mesma
  ordem e com os mesmos valores (comparados campo a campo), em menos da metade do tamanho no cadastro
  (4,2 MB). Falta nele só o código da função do cadastro e dos recortes.
- ``/servidores`` tem 6.613 ativos: os 6.697 do cadastro menos 83 parlamentares e 1 efetivo.
- São 3.593 efetivos e 4 comissionados aposentados. A matrícula fora da lista do vínculo responde
  404 sem corpo e sai sem linhas.
- São 175 cedidos ao Senado e, fora deles, 53 da Infraero, sem o órgão de origem. O exercício
  provisório veio vazio, e o Swagger não descreve os campos dele. O CSV da rota (``?formato=csv``)
  traz só o cabeçalho, com as colunas da Infraero (nome, matrícula, data de exercício e lotação):
  por isso ele está na mesma tabela. Se o JSON vier sem um desses campos, a coleta do
  grupo levanta erro; numa lista de grupos, ele fica de fora, com um aviso.
- São 14 os cedidos pelo Senado e 495 os estagiários.
- As 5.072 exonerações vão de 2022-01-01 a 2026-12-23 e são de 4.650 matrículas.
- São 2.070 pensionistas, 54 deles sem a data do óbito do instituidor.
- ``cargos`` repete nomes (3.707 linhas, 1.050 nomes distintos), sem código que os diferencie.
  ``lotacoes`` só tem 162 das 767 siglas do cadastro, e o nome vem com espaços à esquerda.
"""

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..schemas.senado_adm import InputSenadoAdmSemFiltro
from ..schemas.senado_servidores import (
    InputSenadoServidores,
    InputSenadoServidoresAposentados,
    InputSenadoServidoresCedidosAoSenado,
    InputSenadoServidoresPensionistas,
    InputSenadoServidoresReferencias,
    OutputSenadoEstagiarios,
    OutputSenadoServidores,
    OutputSenadoServidoresAposentados,
    OutputSenadoServidoresAtivos,
    OutputSenadoServidoresCedidosAoSenado,
    OutputSenadoServidoresCedidosPeloSenado,
    OutputSenadoServidoresExonerados,
    OutputSenadoServidoresPensionistas,
    OutputSenadoServidoresReferencias,
)


class ScraperSenadoServidores(SenadoAdmAPIScraper):
    """Cadastro de servidores e parlamentares do Senado, inteiro, filtrado ou por recorte."""

    nome = "SENADO_SERVIDORES"
    schema_entrada = InputSenadoServidores
    schema_saida = OutputSenadoServidores
    registros = ()
    rotas = {
        "recorte": Rota(
            "/v1/servidores/servidores/{recorte}",
            padrao_id=r"(?P<recorte>[a-z]+)",
            formatos={"csv": "/v1/servidores/servidores/{recorte}/csv"},
        ),
        None: Rota(
            "/v1/servidores/servidores",
            filtros={
                "vinculo": "tipoVinculoEquals",
                "situacao": "situacaoEquals",
                "lotacao": "lotacaoEquals",
                "cargo": "cargoEquals",
            },
            formatos={"csv": "/v1/servidores/servidores/csv"},
        ),
    }
    colunas_csv = {
        "SEQUENCIAL": "sequencial",
        "NOME": "nome",
        "VINCULO": "vinculo",
        "SITUAÇÃO": "situacao",
        "ANO": "ano_admissao",
        "PADRÃO": "padrao",
        "ESPECIALIDADE": "especialidade",
        "CARGO": "cargo_nome",
        "FUNÇÃO": "funcao_nome",
        "SIGLA LOTAÇÃO": "lotacao_sigla",
        "NOME LOTAÇÃO": "lotacao_nome",
        "CODIGO CATEGORIA": "categoria_codigo",
        "NOME CATEGORIA": "categoria_nome",
        "TIPO_CESSAO": "cedido_tipo_cessao",
        "ORGAO_ORIGEM": "cedido_orgao_origem",
        "ORGAO_DESTINO": "cedido_orgao_destino",
    }


class ScraperSenadoServidoresAtivos(SenadoAdmAPIScraper):
    """Servidores ativos, com a admissão, a jornada, o afastamento e a lotação na hierarquia."""

    nome = "SENADO_SERVIDORES_ATIVOS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoServidoresAtivos
    rotas = {None: Rota("/v1/servidores")}


class ScraperSenadoServidoresAposentados(SenadoAdmAPIScraper):
    """Servidores aposentados, por vínculo (a lista completa) ou por matrícula."""

    nome = "SENADO_SERVIDORES_APOSENTADOS"
    schema_entrada = InputSenadoServidoresAposentados
    schema_saida = OutputSenadoServidoresAposentados
    rotas = {
        "vinculo": Rota("/v1/servidores/aposentados-{vinculo}", padrao_id=r"(?P<vinculo>[a-z]+)"),
        "matricula_efetivo": Rota("/v1/servidores/aposentados-efetivos/{id}"),
        "matricula_comissionado": Rota("/v1/servidores/aposentados-comissionados/{id}"),
    }


class ScraperSenadoServidoresCedidosAoSenado(SenadoAdmAPIScraper):
    """Servidores de outros órgãos no Senado: cedidos, cedidos da Infraero e em exercício provisório."""

    nome = "SENADO_SERVIDORES_CEDIDOS_AO_SENADO"
    schema_entrada = InputSenadoServidoresCedidosAoSenado
    schema_saida = OutputSenadoServidoresCedidosAoSenado
    rotas = {"grupo": Rota("/v1/servidores/{grupo}", padrao_id=r"(?P<grupo>[a-z/-]+)")}


class ScraperSenadoServidoresCedidosPeloSenado(SenadoAdmAPIScraper):
    """Servidores do Senado cedidos a outros órgãos."""

    nome = "SENADO_SERVIDORES_CEDIDOS_PELO_SENADO"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoServidoresCedidosPeloSenado
    rotas = {None: Rota("/v1/servidores/cedidos/pelo-senado")}


class ScraperSenadoServidoresExonerados(SenadoAdmAPIScraper):
    """Exonerações do Senado."""

    nome = "SENADO_SERVIDORES_EXONERADOS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoServidoresExonerados
    rotas = {None: Rota("/v1/servidores/exonerados")}


class ScraperSenadoServidoresPensionistas(SenadoAdmAPIScraper):
    """Pensionistas de servidores e parlamentares."""

    nome = "SENADO_SERVIDORES_PENSIONISTAS"
    schema_entrada = InputSenadoServidoresPensionistas
    schema_saida = OutputSenadoServidoresPensionistas
    registros = ()
    rotas = {None: Rota("/v1/servidores/pensionistas", formatos={"csv": "/v1/servidores/pensionistas/csv"})}
    colunas_csv = {
        "SEQUENCIAL": "sequencial",
        "NOME": "nome",
        "NOME DO INSTITUIDOR": "nome_instituidor",
        "ANO DE EXERCÍCIO": "ano_exercicio",
        "VÍNCULO": "vinculo",
        "DATA DE ÓBITO": "data_obito",
        "DATA DE INÍCIO DA PENSÃO": "data_inicio_pensao",
        "FUNDAMENTO": "fundamento",
        "CÓDIGO CATEGORIA": "categoria_codigo",
        "NOME CATEGORIA": "categoria_nome",
        "NOME CARGO": "cargo_nome",
        "CÓDIGO FUNÇÃO": "funcao_codigo",
        "NOME FUNÇÃO": "funcao_nome",
    }


class ScraperSenadoServidoresReferencias(SenadoAdmAPIScraper):
    """Listas de cargos e de lotações do Senado."""

    nome = "SENADO_SERVIDORES_REFERENCIAS"
    schema_entrada = InputSenadoServidoresReferencias
    schema_saida = OutputSenadoServidoresReferencias
    registros = ()
    rotas = {"tabela": Rota("/v1/servidores/{tabela}", padrao_id=r"(?P<tabela>[a-z]+)")}


class ScraperSenadoEstagiarios(SenadoAdmAPIScraper):
    """Estagiários do Senado."""

    nome = "SENADO_ESTAGIARIOS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoEstagiarios
    rotas = {None: Rota("/v1/colaboradores/estagiarios")}
