"""Schemas dos discursos e apartes na API de Dados Abertos do Senado.

Servem a ``raspe.senado_discursos()``, ``raspe.senado_senadores_discursos()``,
``raspe.senado_senadores_apartes()`` e ``raspe.senado_discursos_texto()``. As tabelas
se cruzam pelo código do pronunciamento (``codigo_pronunciamento``) e, com as demais
tabelas de senadores, pelo código do senador (``codigo_parlamentar`` na lista do
período, ``id_senador`` nas tabelas por senador).

As rotas são XML convertido: a API manda os números como texto (``"5672"``), e o
raspador os converte nas colunas declaradas ``int``. Os demais valores vêm como a API
os escreve, inclusive ``"Sim"``/``"Não"``.
"""

from typing import Any, Literal

from pydantic import Field

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, TextoMaiusculo, campo_de_ids
from .senado_senadores import InputSenadoPorSenador, _PorSenador

_RESUMO = "Resumo do pronunciamento."
_INDEXACAO = "Termos de indexação, separados por vírgula (às vezes em mais de uma linha)."
_URL_TEXTO = "Página do texto integral no site do Senado."
_URL_BINARIO = "Texto integral em arquivo."
_PUBLICACOES = "Publicações no diário: veículo, data, páginas, republicação e endereço."
_CODIGO = "Código do pronunciamento, o de `raspe.senado_discursos_texto()`."


def _url_diario(dia: str, pagina: str) -> str:
    """Endereço do diário no dia (DD/MM/AAAA) e na página, como a API o manda."""
    return f"http://legis.senado.leg.br/diarios/BuscaDiario?tipDiario=1&datDiario={dia}&paginaDireta={pagina}"


# ---------------------------------------------------------------- entradas


class _FiltrosSessao(InputBase):
    """Filtros de sessão, comuns às listas por período e por senador."""

    tipo_sessao: TextoMaiusculo | None = Field(
        default=None,
        description="Sigla do tipo de sessão (DOR é a deliberativa ordinária; a lista está em /plenario/tiposSessao).",
        examples=["DOR"],
    )
    numero_sessao: int | None = Field(default=None, description="Número da sessão.", examples=[169])


class InputSenadoDiscursos(_FiltrosSessao, IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoDiscursos.raspar()``.

    ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje) e filtra pelo dia
    da sessão. O período sai em janelas de um mês, o máximo que a API aceita.
    """

    sigla_casa: Literal["SF", "CN"] | None = Field(
        default=None, description="SF para só as sessões do Senado, CN para só as do Congresso.", examples=["SF"]
    )


class InputSenadoSenadoresDiscursos(_FiltrosSessao, IntervaloDatasMixin, InputSenadoPorSenador):
    """Parâmetros de ``raspar()`` nos discursos e nos apartes de um senador.

    ``data_inicio`` e ``data_fim`` filtram pelo dia do pronunciamento. Nos discursos,
    ``data_inicio`` é obrigatória (sem ``data_fim``, vai até hoje) e o período sai em
    janelas de 12 meses; nos apartes, sem datas vêm todos.
    """

    casa: Literal["SF", "CD", "CN", "PR", "CR", "AC"] | None = Field(
        default=None,
        description=(
            "Casa do pronunciamento: SF (Senado), CD (Câmara), CN (Congresso), PR (Presidência), CR (Comissão "
            "Representativa do Congresso) ou AC (Assembleia Constituinte)."
        ),
        examples=["SF"],
    )


class InputSenadoDiscursosTexto(InputBase):
    """Parâmetros de ``raspar()`` no texto e no arquivo de pronunciamentos."""

    codigo_pronunciamento: int | list[int] = campo_de_ids(
        "Código do pronunciamento, como o `codigo_pronunciamento` das tabelas de discursos e apartes.", 510287,
        obrigatorio=True,
    )


# ---------------------------------------------------------------- saídas


class _Pronunciamento(OutputRaiz):
    """Tipo do pronunciamento, comum às três listas (o código de cada uma vem na classe dela)."""

    codigo_pronunciamento: int = Field(description=_CODIGO, examples=[452027])
    tipo_uso_palavra_codigo: int = Field(description="Código do tipo de uso da palavra.", examples=[4819])
    tipo_uso_palavra_sigla: str = Field(description="Sigla do tipo de uso da palavra.", examples=["DIS"])
    tipo_uso_palavra_descricao: str = Field(
        description="Tipo de uso da palavra (discurso, pela ordem, como relator...).", examples=["Discurso"]
    )
    tipo_uso_palavra_indicador_ativo: str = Field(
        description="Se o tipo de uso da palavra ainda é usado (Sim ou Não).", examples=["Sim"]
    )


class OutputSenadoDiscursos(_Pronunciamento):
    """Saída de ``ScraperSenadoDiscursos.raspar()``: um pronunciamento por linha, com a sessão."""

    data: str = Field(description="Dia do pronunciamento (YYYY-MM-DD).", examples=["2019-03-29"])
    casa: str = Field(description="Casa do pronunciamento, por extenso.", examples=["Senado Federal"])
    nome_autor: str = Field(description="Nome do autor.", examples=["Paulo Paim"])
    tipo_autor: str = Field(
        description="Tipo do autor: Senador(a), Deputado(a) ou Autor Externo.", examples=["Senador(a)"]
    )
    funcao_autor: str = Field(description="Função do autor na sessão.", examples=["SENADOR"])
    cargo_autor: str | None = Field(
        default=None,
        description="Cargo do autor externo; às vezes vem o texto \"null\", como a API o manda.",
        examples=["Escoteira"],
    )
    orgao_autor: str | None = Field(
        default=None,
        description="Órgão do autor externo; às vezes vem o texto \"null\", como a API o manda.",
        examples=["União dos Escoteiros do Brasil"],
    )
    pais_autor: str | None = Field(
        default=None,
        description="País do autor externo, raro (o único da amostra, de 25/11/2024, veio com o texto \"null\").",
        examples=["null"],
    )
    codigo_parlamentar: int | None = Field(
        default=None,
        description=(
            "Código do parlamentar autor; nulo no autor externo. No senador, é o `id_senador` das tabelas por "
            "senador; no deputado, o código dele no Senado, que não cruza com elas."
        ),
        examples=[825],
    )
    partido: str | None = Field(default=None, description="Partido do parlamentar autor na data.", examples=["PT"])
    uf: str | None = Field(default=None, description="UF do parlamentar autor na data.", examples=["RS"])
    resumo: str | None = Field(
        default=None,
        description=_RESUMO,
        examples=["Registro sobre a proposta de reforma da previdência social"],
    )
    indexacao: str | None = Field(
        default=None,
        description=_INDEXACAO,
        examples=["REGISTRO, PROPOSTA, REFORMA, PREVIDENCIA SOCIAL"],
    )
    texto_integral: str = Field(
        description=_URL_TEXTO,
        examples=["https://www25.senado.leg.br/web/atividade/pronunciamentos/-/p/texto/452027"],
    )
    texto_integral_txt: str = Field(
        description="Texto integral em texto puro, na API (o de `raspe.senado_discursos_texto()`).",
        examples=["https://legis.senado.leg.br/dadosabertos/discurso/texto-integral/452027"],
    )
    url_texto_binario: str = Field(
        description="Texto integral em arquivo, na API.",
        examples=["https://legis.senado.leg.br/dadosabertos/discurso/texto-binario/452027"],
    )
    publicacoes: list[dict[str, Any]] = Field(
        description="Publicações no diário: tipo, data, fonte, páginas e endereço.",
        examples=[[{
            "TipoPublicacao": "PUB", "DataPublicacao": "2019-03-30", "SiglaFonte": "DSF",
            "FontePublicacao": "Diário do Senado Federal", "PaginaInicial": "58", "PaginaFinal": "60",
            "UrlDiario": _url_diario("30/03/2019", "58"),
        }]],
    )
    apartes: list[str] = Field(description="Nomes de quem aparteou o pronunciamento.", examples=[["Paulo Paim"]])
    codigo_sessao: int = Field(description="Código da sessão.", examples=[90849])
    codigo_sessao_legislativa: int = Field(description="Código da sessão legislativa.", examples=[858])
    sigla_casa: str = Field(description="Casa da sessão: SF (Senado) ou CN (Congresso).", examples=["SF"])
    tipo_sessao: str = Field(description="Sigla do tipo de sessão.", examples=["NDL"])
    descricao_sessao: str = Field(description="Tipo de sessão, por extenso.", examples=["Sessão Não Deliberativa"])
    numero_sessao: int = Field(description="Número da sessão.", examples=[38])
    data_sessao: str = Field(description="Dia da sessão (YYYY-MM-DD).", examples=["2019-03-29"])
    hora_inicio: str = Field(description="Hora de início da sessão.", examples=["09:00:00"])


class _DoSenador(_Pronunciamento, _PorSenador):
    """Campos comuns aos discursos e aos apartes de um senador, depois de ``id_senador``.

    Os exemplos dos campos do pronunciamento são de um discurso; os apartes trocam os seus.
    """

    codigo_pronunciamento: int = Field(description=_CODIGO, examples=[502944])
    data_pronunciamento: str = Field(description="Dia do pronunciamento (YYYY-MM-DD).", examples=["2024-02-27"])
    sigla_partido_parlamentar_na_data: str | None = Field(
        default=None, description="Partido na data: do senador nos discursos, do orador nos apartes.", examples=["PT"]
    )
    uf_parlamentar_na_data: str | None = Field(
        default=None, description="UF na data: do senador nos discursos, do orador nos apartes.", examples=["RS"]
    )
    sigla_casa_pronunciamento: str = Field(description="Sigla da casa do pronunciamento.", examples=["SF"])
    nome_casa_pronunciamento: str = Field(
        description="Casa do pronunciamento, por extenso.", examples=["Senado Federal"]
    )
    texto_resumo: str | None = Field(
        default=None,
        description=_RESUMO,
        examples=["Solidariedade ao povo de Maceió (AL) pela crise ambiental que enfrentam"],
    )
    indexacao: str | None = Field(
        default=None,
        description=_INDEXACAO,
        examples=["SOLIDARIEDADE, POPULAÇÃO, MACEIO (AL), DESASTRE, CALAMIDADE PUBLICA, EMPRESA DE MINERAÇÃO."],
    )
    url_texto: str = Field(
        description=_URL_TEXTO,
        examples=["https://www25.senado.leg.br/web/atividade/pronunciamentos/-/p/texto/502944"],
    )
    url_texto_binario: str = Field(
        description=_URL_BINARIO,
        examples=["https://legis.senado.gov.br/disse/dadosabertos/arquivoTextoPronunciamento/502944"],
    )
    publicacoes: list[dict[str, Any]] = Field(
        description=_PUBLICACOES,
        examples=[[{
            "DescricaoVeiculoPublicacao": "DSF", "DataPublicacao": "2023-12-05", "NumeroPagInicioPublicacao": "25",
            "NumeroPagFimPublicacao": "28", "IndicadorRepublicacao": "Não",
            "UrlDiario": _url_diario("05/12/2023", "25"),
        }]],
    )
    codigo_sessao: int | None = Field(
        default=None, description="Código da sessão (nulo no pronunciamento sem sessão plenária).", examples=[385968]
    )
    sigla_casa_sessao: str | None = Field(default=None, description="Sigla da casa da sessão.", examples=["SF"])
    nome_casa_sessao: str | None = Field(
        default=None, description="Casa da sessão, por extenso.", examples=["Senado Federal"]
    )
    codigo_sessao_legislativa: int | None = Field(
        default=None, description="Código da sessão legislativa.", examples=[868]
    )
    sigla_tipo_sessao: str | None = Field(default=None, description="Sigla do tipo de sessão.", examples=["DOR"])
    numero_sessao: int | None = Field(default=None, description="Número da sessão.", examples=[8])
    data_sessao: str | None = Field(default=None, description="Dia da sessão (YYYY-MM-DD).", examples=["2024-02-27"])
    hora_inicio_sessao: str | None = Field(
        default=None, description="Hora de início da sessão.", examples=["14:00:00"]
    )


class OutputSenadoSenadoresDiscursos(_DoSenador):
    """Saída de ``ScraperSenadoSenadoresDiscursos.raspar()``: um pronunciamento do senador por linha."""

    aparteantes: list[dict[str, Any]] = Field(
        description="Quem aparteou o discurso: código e nome do parlamentar.",
        examples=[[{"CodigoParlamentar": "5976", "NomeAparteante": "Eduardo Girão"}]],
    )


class OutputSenadoSenadoresApartes(_DoSenador):
    """Saída de ``ScraperSenadoSenadoresApartes.raspar()``: um aparte por linha, no pronunciamento do orador.

    Os campos do pronunciamento são os do discurso aparteado, e o partido e a UF na data
    são os do orador (iguais aos de ``orador_*`` em todos os apartes da amostra).
    """

    codigo_pronunciamento: int = Field(
        description="Código do pronunciamento aparteado, o de `raspe.senado_discursos_texto()`.", examples=[508337]
    )
    texto_resumo: str | None = Field(
        default=None,
        description="Resumo do pronunciamento aparteado.",
        examples=["Tributo à trajetória do ex-Ministro de Estado e ex-Governador de Pernambuco, Eduardo Campos"],
    )
    indexacao: str | None = Field(
        default=None,
        description=_INDEXACAO,
        examples=["HOMENAGEM POSTUMA, EDUARDO CAMPOS, EX-DEPUTADO, EX-GOVERNADOR, ESTADO DE PERNAMBUCO (PE)."],
    )
    url_texto: str = Field(
        description=_URL_TEXTO,
        examples=["https://www25.senado.leg.br/web/atividade/pronunciamentos/-/p/texto/508337"],
    )
    url_texto_binario: str = Field(
        description=_URL_BINARIO,
        examples=["https://legis.senado.gov.br/disse/dadosabertos/arquivoTextoPronunciamento/508337"],
    )
    publicacoes: list[dict[str, Any]] = Field(
        description=_PUBLICACOES,
        examples=[[{
            "DescricaoVeiculoPublicacao": "DSF", "DataPublicacao": "2024-08-15", "NumeroPagInicioPublicacao": "14",
            "NumeroPagFimPublicacao": "17", "IndicadorRepublicacao": "Não",
            "UrlDiario": _url_diario("15/08/2024", "14"),
        }]],
    )
    orador_codigo_parlamentar: int | None = Field(
        default=None, description="Código do orador aparteado (nulo se a API não o traz).", examples=[5895]
    )
    orador_nome_parlamentar: str | None = Field(
        default=None, description="Nome do orador aparteado.", examples=["Jorge Kajuru"]
    )
    orador_sigla_partido_parlamentar_na_data: str | None = Field(
        default=None, description="Partido do orador na data.", examples=["PSB"]
    )
    orador_uf_parlamentar_na_data: str | None = Field(
        default=None, description="UF do orador na data.", examples=["GO"]
    )


_PEDIDO = "Pronunciamento pedido em `codigo_pronunciamento`."


class OutputSenadoDiscursosTexto(OutputRaiz):
    """Saída de ``ScraperSenadoDiscursosTexto.raspar()``: o texto integral de um pronunciamento por linha."""

    codigo_pronunciamento: int = Field(description=_PEDIDO, examples=[510287])
    texto: str | None = Field(
        default=None,
        description="Texto integral, como a API o manda; nulo quando a API responde 404 (sem texto puro).",
        examples=["Primeiro homenageado, Rafael Cervone."],
    )


class OutputSenadoDiscursosArquivo(OutputRaiz):
    """Saída de ``ScraperSenadoDiscursosArquivo.raspar()``: o arquivo do texto de um pronunciamento por linha."""

    codigo_pronunciamento: int = Field(description=_PEDIDO, examples=[510287])
    formato: str | None = Field(
        default=None,
        description=(
            "Formato do arquivo, visto no conteúdo: `docx` ou `rtf` (a API chama todos de `.rtf`). Nulo sem o arquivo "
            "ou em outro formato."
        ),
        examples=["docx"],
    )
    conteudo: bytes | None = Field(
        default=None,
        description="O arquivo inteiro, em bytes; nulo quando a API responde 404 (sem o texto).",
        examples=[b"{\\rtf1"],
    )
