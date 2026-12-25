"""Schemas dos deputados e das despesas da Câmara na API de Dados Abertos.

Servem a ``raspe.camara_deputados()``, ``raspe.camara_deputados_detalhes()``,
``raspe.camara_despesas()`` e às tabelas por deputado (frentes, histórico,
mandatos externos, ocupações, órgãos e profissões). As tabelas não têm busca
por termo: a coluna ``id_deputado`` diz de qual deputado veio cada linha.
"""

import re
from typing import Any, Literal

from pydantic import Field, field_validator

from raspe.utils import API_CAMARA

from .base import AnoMixin, InputBase, IntervaloDatasMixin, OutputRaiz, TextoMaiusculo, campo_de_ids

_URI_DEPUTADO = f"{API_CAMARA}/deputados/74041"
_URI_PT = f"{API_CAMARA}/partidos/36844"
_FOTO = "https://www.camara.leg.br/internet/deputado/bandep/74041.jpg"


def _id_deputado() -> Any:
    """Campo obrigatório ``id_deputado``, que aceita valor ou lista."""
    return campo_de_ids(
        "Identificador do deputado, como o `id` de `raspe.camara_deputados()`.", 74041, obrigatorio=True
    )


def _coluna_id_deputado() -> Any:
    """Coluna ``id_deputado`` das tabelas por deputado."""
    return Field(description="Deputado pedido em `id_deputado`.", examples=[74041])


class InputCamaraDeputados(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraListaDeputados.raspar()``.

    Sem ``id_legislatura`` nem datas, a API lista só os deputados em exercício
    no dia da consulta. Com ``data_inicio`` e ``data_fim``, os que estiveram em
    exercício em algum dia do período.
    """

    nome: str | None = Field(
        default=None, description="Parte do nome parlamentar.", examples=["Couto"]
    )
    id_legislatura: int | list[int] | None = campo_de_ids("Legislatura (57 é a de 2023 a 2027).", 57)
    sigla_uf: TextoMaiusculo | None = Field(
        default=None, description="Unidade da federação do mandato.", examples=["PB"]
    )
    sigla_partido: str | None = Field(default=None, description="Sigla do partido.", examples=["PT"])
    sigla_sexo: Literal["M", "F"] | None = Field(
        default=None, description="Sexo: M para masculino, F para feminino.", examples=["F"]
    )


class InputCamaraPorDeputado(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas de um deputado sem filtro (detalhes, frentes, histórico...)."""

    id_deputado: int | list[int] = _id_deputado()


class InputCamaraDeputadosOrgaos(IntervaloDatasMixin):
    """Parâmetros de ``ScraperCamaraDeputadosOrgaos.raspar()``.

    ``data_inicio`` é obrigatória: sem ela, a API lista só os órgãos de que o
    deputado é membro hoje. Sem ``data_fim``, vai até hoje.
    """

    id_deputado: int | list[int] = _id_deputado()


class InputCamaraDespesas(AnoMixin):
    """Parâmetros de ``ScraperCamaraDespesas.raspar()``.

    Precisa de ``ano`` ou ``id_legislatura``: sem os dois, a API devolve só os
    últimos meses. A API filtra o ano só dentro da legislatura pedida (sem ela,
    a atual); com ``ano`` e sem ``id_legislatura``, o raspador pede as
    legislaturas que têm dias naquele ano.
    """

    id_deputado: int | list[int] = _id_deputado()
    ano: int | None = Field(
        default=None,
        description="Ano da despesa.",
        examples=[2024],
    )
    mes: int | None = Field(default=None, ge=1, le=12, description="Mês da despesa, de 1 a 12.", examples=[3])
    id_legislatura: int | None = Field(
        default=None, description="Legislatura em que a despesa ocorreu (57 é a de 2023 a 2027).", examples=[57]
    )
    cnpj_cpf_fornecedor: str | None = Field(
        default=None,
        description="CNPJ (14 dígitos) ou CPF (11) do fornecedor, com ou sem pontuação.",
        examples=["02012862000160", "02.012.862/0001-60"],
    )

    @field_validator("cnpj_cpf_fornecedor")
    @classmethod
    def _so_digitos(cls, documento: str | None) -> str | None:
        """Tira a pontuação e recusa o que não tem 11 ou 14 dígitos (a API só acha os dígitos puros)."""
        if documento is None:
            return None
        digitos = re.sub(r"\D", "", documento)
        if len(digitos) not in (11, 14):
            raise ValueError(
                f"'cnpj_cpf_fornecedor' precisa de 11 (CPF) ou 14 (CNPJ) dígitos; veio {documento!r}. "
                "Passe como texto, para não perder o zero à esquerda."
            )
        return digitos


def _coluna_uri_partido(exemplo: str) -> Any:
    """Coluna ``uri_partido`` da lista de deputados, com o exemplo que aparece nas amostras de cada tabela."""
    return Field(
        description="Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas "
        "diferentes do mesmo deputado.",
        examples=[exemplo],
    )


class OutputCamaraDeputados(OutputRaiz):
    """Deputados da Câmara (``/deputados``).

    Uma linha por deputado, legislatura e partido: o deputado que trocou de
    partido na legislatura aparece uma vez com cada sigla.
    """

    id: int = Field(
        description="Identificador do deputado: o `id` de `raspe.camara_deputados()` e o `id_deputado` das tabelas por "
        "deputado.",
        examples=[74041],
    )
    uri: str = Field(description="Endereço do deputado na API.", examples=[_URI_DEPUTADO])
    nome: str = Field(description="Nome parlamentar.", examples=["Luiz Couto"])
    sigla_partido: str | None = Field(description="Sigla do partido, ou nulo.", examples=["PT"])
    uri_partido: str | None = _coluna_uri_partido(_URI_PT)
    sigla_uf: str | None = Field(description="Unidade da federação do mandato, ou nulo.", examples=["PB"])
    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    url_foto: str | None = Field(description="Endereço da foto, ou nulo.", examples=[_FOTO])
    email: str | None = Field(
        description="E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual).",
        examples=["dep.luizcouto@camara.leg.br"],
    )


class OutputCamaraDeputadosDetalhes(OutputRaiz):
    """Detalhes de um deputado da Câmara (``/deputados/{id}``)."""

    id_deputado: int = _coluna_id_deputado()
    id: int = Field(description="Identificador do deputado.", examples=[74041])
    uri: str = Field(description="Endereço do deputado na API.", examples=[_URI_DEPUTADO])
    nome_civil: str = Field(description="Nome civil.", examples=["LUIZ ALBUQUERQUE COUTO"])
    ultimo_status_id: int = Field(description="Identificador do deputado, repetido no último status.", examples=[74041])
    ultimo_status_uri: str = Field(description="Endereço do deputado na API.", examples=[_URI_DEPUTADO])
    ultimo_status_nome: str = Field(description="Nome parlamentar no último status.", examples=["Luiz Couto"])
    ultimo_status_sigla_partido: str | None = Field(
        description="Partido no último status, ou nulo.", examples=["PT"]
    )
    ultimo_status_uri_partido: str | None = Field(
        description="Endereço do partido na API; nos detalhes, a API o deixa nulo.", examples=[None]
    )
    ultimo_status_sigla_uf: str | None = Field(description="Unidade da federação do mandato, ou nulo.", examples=["PB"])
    ultimo_status_id_legislatura: int = Field(description="Legislatura do último status.", examples=[57])
    ultimo_status_url_foto: str | None = Field(description="Endereço da foto, ou nulo.", examples=[_FOTO])
    ultimo_status_email: str | None = Field(
        description="E-mail no último status; a API o deixa nulo, e o do gabinete está em "
        "`ultimo_status_gabinete_email`.",
        examples=[None],
    )
    ultimo_status_data: str | None = Field(
        description="Dia do último status, em YYYY-MM-DD, ou nulo.", examples=["2023-02-01"]
    )
    ultimo_status_nome_eleitoral: str = Field(description="Nome eleitoral.", examples=["Luiz Couto"])
    ultimo_status_gabinete_nome: str | None = Field(description="Gabinete, ou nulo.", examples=["442"])
    ultimo_status_gabinete_predio: str | None = Field(description="Prédio do gabinete, ou nulo.", examples=["4"])
    ultimo_status_gabinete_sala: str | None = Field(description="Sala do gabinete, ou nulo.", examples=["442"])
    ultimo_status_gabinete_andar: str | None = Field(description="Andar do gabinete, ou nulo.", examples=["4"])
    ultimo_status_gabinete_telefone: str | None = Field(
        description="Telefone do gabinete, ou nulo.", examples=["3215-5442"]
    )
    ultimo_status_gabinete_email: str | None = Field(
        description="E-mail do gabinete, ou nulo.", examples=["dep.luizcouto@camara.leg.br"]
    )
    ultimo_status_situacao: str | None = Field(
        description="Situação no último status, ou nulo.", examples=["Exercício"]
    )
    ultimo_status_condicao_eleitoral: str | None = Field(
        description="Condição eleitoral (titular ou suplente), ou nulo.", examples=["Titular"]
    )
    ultimo_status_descricao_status: str | None = Field(
        description="Descrição da última mudança de status, ou nulo.", examples=[None]
    )
    cpf: str | None = Field(
        description="CPF do deputado, só os números, ou nulo. Nos samples do raspe, trocado por um fictício.",
        examples=["00000000000"],
    )
    sexo: str = Field(description="Sexo: M ou F.", examples=["M"])
    url_website: str | None = Field(description="Página pessoal, ou nulo.", examples=[None])
    rede_social: list[str] = Field(
        description="Endereços das redes sociais, como a API os lista.",
        examples=[["https://twitter.com/acaciofavacho"]],
    )
    data_nascimento: str | None = Field(
        description="Data de nascimento, em YYYY-MM-DD, ou nulo.", examples=["1945-02-13"]
    )
    data_falecimento: str | None = Field(
        description="Data de falecimento, em YYYY-MM-DD, ou nulo.", examples=[None]
    )
    uf_nascimento: str | None = Field(description="Unidade da federação de nascimento, ou nulo.", examples=["PB"])
    municipio_nascimento: str | None = Field(description="Município de nascimento, ou nulo.", examples=["Soledade"])
    escolaridade: str | None = Field(description="Escolaridade declarada, ou nulo.", examples=["Superior"])


class OutputCamaraDespesas(OutputRaiz):
    """Despesas da cota parlamentar de um deputado (``/deputados/{id}/despesas``)."""

    id_deputado: int = _coluna_id_deputado()
    ano: int = Field(description="Ano da despesa.", examples=[2025])
    mes: int = Field(description="Mês da despesa.", examples=[3])
    legislatura: int = Field(description="Legislatura em que a despesa ocorreu.", examples=[57])
    tipo_despesa: str = Field(description="Tipo de despesa, como a Câmara o registra.", examples=["TELEFONIA"])
    cod_documento: str = Field(
        description="Código do documento na Câmara (\"0\" quando não há).", examples=["301709"]
    )
    tipo_documento: str = Field(description="Tipo de documento fiscal.", examples=["Nota Fiscal"])
    cod_tipo_documento: int = Field(description="Código do tipo de documento.", examples=[0])
    data_documento: str | None = Field(
        description="Data de emissão do documento, em ISO 8601 sem fuso, ou nulo.", examples=["2025-01-10T12:00:00"]
    )
    num_documento: str = Field(description="Número do documento.", examples=["9572214853237"])
    valor_documento: float = Field(description="Valor do documento, em reais.", examples=[1490.67])
    url_documento: str | None = Field(
        description="Endereço da imagem do documento, ou nulo.",
        examples=["https://www.camara.leg.br/cota-parlamentar/documentos/publ/3308/2023/7506338.pdf"],
    )
    nome_fornecedor: str = Field(description="Nome do fornecedor.", examples=["RAMAL"])
    cnpj_cpf_fornecedor: str = Field(
        description="CNPJ ou CPF do fornecedor, só os números. Nos samples do raspe, o CPF de pessoa física é "
        "trocado por um fictício.",
        examples=["00000000000006"],
    )
    valor_liquido: float = Field(
        description="Valor líquido reembolsado, em reais, com o sinal trocado, como a API o publica: negativo, "
        "menos nas `PASSAGEM AÉREA - SIGEPA`, que vêm com o sinal certo.",
        examples=[-353.7],
    )
    valor_glosa: float = Field(description="Valor glosado (não reembolsado), em reais.", examples=[0.0])
    num_ressarcimento: str | None = Field(description="Número do ressarcimento, ou nulo.", examples=["0"])
    cod_lote: int = Field(description="Código do lote.", examples=[0])
    parcela: int = Field(description="Parcela do documento (0 quando não é parcelado).", examples=[0])


class OutputCamaraDeputadosFrentes(OutputRaiz):
    """Frentes parlamentares de que o deputado é membro (``/deputados/{id}/frentes``)."""

    id_deputado: int = _coluna_id_deputado()
    id: int = Field(description="Identificador da frente.", examples=[55703])
    uri: str = Field(description="Endereço da frente na API.", examples=[f"{API_CAMARA}/frentes/55703"])
    titulo: str = Field(
        description="Nome da frente.", examples=["Frente Parlamentar Mista do Serviço Exterior Brasileiro"]
    )
    id_legislatura: int = Field(description="Legislatura da frente.", examples=[57])


class OutputCamaraDeputadosHistorico(OutputRaiz):
    """Mudanças no exercício do mandato de um deputado (``/deputados/{id}/historico``)."""

    id_deputado: int = _coluna_id_deputado()
    id: int = Field(description="Identificador do deputado.", examples=[74041])
    uri: str = Field(description="Endereço do deputado na API.", examples=[_URI_DEPUTADO])
    nome: str = Field(description="Nome parlamentar.", examples=["Luiz Couto"])
    nome_eleitoral: str = Field(description="Nome eleitoral.", examples=["LUIZ COUTO"])
    sigla_partido: str | None = Field(description="Partido, ou nulo.", examples=["PT"])
    uri_partido: str | None = Field(description="Endereço do partido na API, ou nulo.", examples=[_URI_PT])
    sigla_uf: str | None = Field(description="Unidade da federação do mandato, ou nulo.", examples=["PB"])
    id_legislatura: int = Field(description="Legislatura.", examples=[57])
    email: str | None = Field(description="E-mail; a API costuma deixá-lo nulo.", examples=[None])
    url_foto: str | None = Field(description="Endereço da foto, ou nulo.", examples=[_FOTO])
    data_hora: str = Field(description="Data e hora da mudança, em ISO 8601 sem fuso.", examples=["2023-02-01T00:00"])
    situacao: str | None = Field(description="Situação depois da mudança, ou nulo.", examples=["Exercício"])
    condicao_eleitoral: str | None = Field(
        description="Condição eleitoral (titular ou suplente), ou nulo.", examples=["Titular"]
    )
    descricao_status: str | None = Field(
        description="Descrição da mudança, ou nulo.", examples=["Alteração de partido"]
    )


class OutputCamaraDeputadosMandatosExternos(OutputRaiz):
    """Outros cargos eletivos do deputado (``/deputados/{id}/mandatosExternos``)."""

    id_deputado: int = _coluna_id_deputado()
    cargo: str = Field(description="Cargo.", examples=["Deputado(a) Estadual"])
    sigla_uf: str | None = Field(description="Unidade da federação do cargo, ou nulo.", examples=["PB"])
    municipio: str | None = Field(description="Município do cargo, ou nulo.", examples=["Macapá"])
    ano_inicio: str | None = Field(description="Ano de início, como texto, ou nulo.", examples=["1995"])
    ano_fim: str | None = Field(description="Ano de fim, como texto, ou nulo.", examples=["1999"])
    sigla_partido_eleicao: str | None = Field(description="Partido pelo qual foi eleito, ou nulo.", examples=["PT"])
    uri_partido_eleicao: str | None = Field(description="Endereço desse partido na API, ou nulo.", examples=[_URI_PT])


class OutputCamaraDeputadosOcupacoes(OutputRaiz):
    """Empregos e atividades declarados pelo deputado (``/deputados/{id}/ocupacoes``)."""

    id_deputado: int = _coluna_id_deputado()
    titulo: str | None = Field(description="Cargo ou atividade, ou nulo.", examples=["Professor"])
    entidade: str | None = Field(description="Entidade, ou nulo.", examples=["Universidade Federal da Paraíba - UFPB"])
    entidade_uf: str | None = Field(description="Unidade da federação da entidade, ou nulo.", examples=["PB"])
    entidade_pais: str | None = Field(description="País da entidade, ou nulo.", examples=["BRASIL"])
    ano_inicio: int | None = Field(description="Ano de início, ou nulo.", examples=[1991])
    ano_fim: int | None = Field(description="Ano de fim, ou nulo.", examples=[1993])


class OutputCamaraDeputadosOrgaos(OutputRaiz):
    """Órgãos de que o deputado foi ou é membro (``/deputados/{id}/orgaos``)."""

    id_deputado: int = _coluna_id_deputado()
    id_orgao: int = Field(description="Identificador do órgão.", examples=[2003])
    uri_orgao: str = Field(description="Endereço do órgão na API.", examples=[f"{API_CAMARA}/orgaos/2003"])
    sigla_orgao: str = Field(description="Sigla do órgão.", examples=["CCJC"])
    nome_orgao: str = Field(
        description="Nome do órgão.", examples=["Comissão de Constituição e Justiça e de Cidadania"]
    )
    nome_publicacao: str | None = Field(
        description="Nome do órgão na publicação, ou nulo.",
        examples=["Comissão de Constituição e Justiça e de Cidadania"],
    )
    titulo: str = Field(description="Cargo do deputado no órgão.", examples=["Titular", "Suplente"])
    cod_titulo: str = Field(description="Código do cargo, como texto.", examples=["101"])
    data_inicio: str = Field(description="Início da participação, em ISO 8601 sem fuso.", examples=["2003-02-26T00:00"])
    data_fim: str | None = Field(
        description="Fim da participação, em ISO 8601 sem fuso, ou nulo se ainda é membro.",
        examples=["2004-02-15T23:59"],
    )


class OutputCamaraDeputadosProfissoes(OutputRaiz):
    """Profissões declaradas pelo deputado (``/deputados/{id}/profissoes``)."""

    id_deputado: int = _coluna_id_deputado()
    data_hora: str | None = Field(
        description="Data e hora da declaração, em ISO 8601 sem fuso, ou nulo.", examples=["2018-08-14T16:36"]
    )
    cod_tipo_profissao: int | None = Field(
        description="Código da profissão (ver `/referencias/deputados/codTipoProfissao`), ou nulo.", examples=[391]
    )
    titulo: str | None = Field(description="Profissão, ou nulo.", examples=["Professor"])
