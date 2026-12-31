"""Cadastro das instituições financeiras e dos pontos de atendimento, do Banco Central (serviços do Olinda).

Nenhuma tabela é paginada. A maior, a dos correspondentes (216.775 linhas, 73 MB em 2026-12-31), vem inteira num
pedido só, em cerca de 15 s.

Exemplo:
    >>> import raspe
    >>> bcb = raspe.scraper("bcb")
    >>> bancos = bcb.instituicoes(tipo="BancoComMultCE")
    >>> agencias = bcb.agencias(uf="AC")
    >>> entidades = bcb.entidades(data="2026-11-30")
"""

import re
from typing import Any, ClassVar

from ..api_scraper import Rota
from ..olinda_scraper import OlindaAPIScraper
from ..schemas.bcb_instituicoes import (
    InputBcbAgencias,
    InputBcbConsorciosFiliais,
    InputBcbCorrespondentes,
    InputBcbEntidades,
    InputBcbEntidadesCooperativas,
    InputBcbEntidadesReferencias,
    InputBcbInstituicoes,
    InputBcbInstituicoesDominios,
    InputBcbPostosAtendimento,
    InputBcbPostosEletronicos,
    InputBcbTomadoresBaas,
    OutputBcbAgencias,
    OutputBcbConsorciosFiliais,
    OutputBcbCorrespondentes,
    OutputBcbEntidades,
    OutputBcbEntidadesCooperativas,
    OutputBcbEntidadesReferencias,
    OutputBcbInstituicoes,
    OutputBcbInstituicoesDominios,
    OutputBcbPostosAtendimento,
    OutputBcbPostosEletronicos,
    OutputBcbTomadoresBaas,
)
from ..utils import verificadores_de_cpf_conferem


def _filtros(cnpj: str, nome: str, municipio: str) -> dict[str, str]:
    """As condições dos filtros comuns, com o nome dos campos no serviço."""
    return {
        'cnpj8': f"{cnpj} eq {{}}", 'nome': f"contains(toupper({nome}),{{}})",
        'uf': "UF eq {}", 'municipio_ibge': f"{municipio} eq {{}}",
    }


def _mascarar_cpf(nome: str) -> str:
    """O nome com o CPF na máscara com que o Banco Central o publica nas sanções (``***.456.789-**``).

    A razão social do microempreendedor individual pode trazer o CPF completo dele: em 2026-12-31, eram cerca de
    12,9 mil linhas na lista de correspondentes.
    """
    def mascara(achado: re.Match[str]) -> str:
        cpf = re.sub(r"\D", "", achado[0])
        return f"***.{cpf[3:6]}.{cpf[6:9]}-**" if verificadores_de_cpf_conferem(cpf) else achado[0]
    return re.sub(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)", mascara, nome)


class _ScraperBcbSemCpf(OlindaAPIScraper):
    """Base das listas de empresas em que o nome pode trazer o CPF do microempreendedor."""

    #: O campo da API com o nome.
    CAMPO_DO_NOME: ClassVar[str]

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com o CPF mascarado no nome."""
        itens = super()._itens(corpo)
        for item in itens:
            if item.get(self.CAMPO_DO_NOME):
                item[self.CAMPO_DO_NOME] = _mascarar_cpf(item[self.CAMPO_DO_NOME])
        return itens


class _ScraperBcbEmFuncionamento(OlindaAPIScraper):
    """Base das listas de instituições em funcionamento."""

    servico: ClassVar[str] = "Instituicoes_em_funcionamento"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    RENOMEADOS = {'CNPJ': 'cnpj8', 'E_MAIL': 'email'}


class ScraperBcbInstituicoes(_ScraperBcbEmFuncionamento):
    """Sedes das instituições (``/Sedes<tipo>``): os bancos, as sociedades, as administradoras de consórcio e as
    cooperativas. As quatro listas têm quase as mesmas colunas."""

    nome = "BCB_INSTITUICOES"
    schema_entrada = InputBcbInstituicoes
    schema_saida = OutputBcbInstituicoes
    rotas = {'tipo': Rota(
        "/Sedes{sede}", padrao_id=r"(?P<sede>\w+)", filtros=_filtros("CNPJ", "NOME_INSTITUICAO", "MUNICIPIO_IBGE")
    )}


class ScraperBcbInstituicoesDominios(_ScraperBcbEmFuncionamento):
    """Domínios de internet das instituições (``/DominiosVerificados``).

    Com qualquer ``$filter``, a API responde erro 500.
    """

    nome = "BCB_INSTITUICOES_DOMINIOS"
    schema_entrada = InputBcbInstituicoesDominios
    schema_saida = OutputBcbInstituicoesDominios
    rotas = {None: Rota("/DominiosVerificados")}


class ScraperBcbTomadoresBaas(_ScraperBcbSemCpf, _ScraperBcbEmFuncionamento):
    """Contratos de *banking as a service* (``/TomadoresDeServicosBaas``), vigentes e encerrados.

    Com qualquer ``$filter``, a API responde erro 500, como em ``/DominiosVerificados``.
    """

    nome = "BCB_TOMADORES_BAAS"
    CAMPO_DO_NOME = 'TomadorDeServicos'
    schema_entrada = InputBcbTomadoresBaas
    schema_saida = OutputBcbTomadoresBaas
    rotas = {None: Rota("/TomadoresDeServicosBaas()")}


class ScraperBcbCorrespondentes(_ScraperBcbSemCpf):
    """Pontos de atendimento dos correspondentes bancários (``/Correspondentes``)."""

    nome = "BCB_CORRESPONDENTES"
    servico: ClassVar[str] = "Informes_Correspondentes"
    CAMPO_DO_NOME = 'NomeCorrespondente'
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    schema_entrada = InputBcbCorrespondentes
    schema_saida = OutputBcbCorrespondentes
    rotas = {None: Rota("/Correspondentes", filtros={
        'cnpj_contratante': "CnpjContratante eq {}", 'cnpj_correspondente': "CnpjCorrespondente eq {}",
        'uf': "UF eq {}", 'municipio_ibge': "MunicipioIBGE eq {}",
    })}


class ScraperBcbAgencias(OlindaAPIScraper):
    """Agências bancárias (``/Agencias``)."""

    nome = "BCB_AGENCIAS"
    servico: ClassVar[str] = "Informes_Agencias"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    RENOMEADOS = {'CnpjBase': 'cnpj8'}
    schema_entrada = InputBcbAgencias
    schema_saida = OutputBcbAgencias
    rotas = {None: Rota("/Agencias", filtros=_filtros("CnpjBase", "NomeIf", "MunicipioIbge"))}


class ScraperBcbPostosAtendimento(OlindaAPIScraper):
    """Postos de atendimento (``/PostosAtendimento``). A API repete linhas iguais (47 em 2026-12-31), que ficam."""

    nome = "BCB_POSTOS_ATENDIMENTO"
    servico: ClassVar[str] = "Informes_PostosDeAtendimento"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    RENOMEADOS = {'Cnpj': 'cnpj8'}
    schema_entrada = InputBcbPostosAtendimento
    schema_saida = OutputBcbPostosAtendimento
    rotas = {None: Rota("/PostosAtendimento", filtros=_filtros("Cnpj", "NomeIf", "MunicipioIbge"))}


class ScraperBcbPostosEletronicos(OlindaAPIScraper):
    """Postos de atendimento eletrônico (``/PostosAtendimentoEletronico``), com as linhas iguais que a API repete."""

    nome = "BCB_POSTOS_ELETRONICOS"
    servico: ClassVar[str] = "Informes_PostosDeAtendimentoEletronico"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    RENOMEADOS = {'Cnpj': 'cnpj8'}
    schema_entrada = InputBcbPostosEletronicos
    schema_saida = OutputBcbPostosEletronicos
    rotas = {None: Rota("/PostosAtendimentoEletronico", filtros=_filtros("Cnpj", "NomeIf", "MunicipioIbge"))}


class ScraperBcbConsorciosFiliais(OlindaAPIScraper):
    """Filiais das administradoras de consórcio (``/Filiais``)."""

    nome = "BCB_CONSORCIOS_FILIAIS"
    servico: ClassVar[str] = "Informes_FiliaisAdministradorasConsorcios"
    versao: ClassVar[str] = "v1"
    LISTA_VAZIA = "recusa"
    RENOMEADOS = {'CNPJ': 'cnpj8'}
    schema_entrada = InputBcbConsorciosFiliais
    schema_saida = OutputBcbConsorciosFiliais
    rotas = {None: Rota("/Filiais", filtros=_filtros("CNPJ", "NomeInstituicao", "MunicipioIbge"))}


class _ScraperBcbBase(OlindaAPIScraper):
    """Base das tabelas do BcBase, o cadastro histórico. A data vai em MM-DD-YYYY: nos outros formatos, erro 500."""

    servico: ClassVar[str] = "BcBase"
    versao: ClassVar[str] = "v2"
    RENOMEADOS = {'codigoCNPJ14': 'cnpj', 'codigoCNPJ8': 'cnpj8'}


_ENTIDADE = {'cnpj8': "codigoCNPJ8 eq {}", 'nome': "contains(toupper(nomeEntidadeInteresse),{})"}


class ScraperBcbEntidades(_ScraperBcbBase):
    """Entidades supervisionadas num dia (``/EntidadesSupervisionadas``), também as já encerradas."""

    nome = "BCB_ENTIDADES"
    schema_entrada = InputBcbEntidades
    schema_saida = OutputBcbEntidades
    rotas = {'data': Rota(
        "/EntidadesSupervisionadas(dataBase='{id}')", filtros=_ENTIDADE, formato_data="%m-%d-%Y"
    )}


class ScraperBcbEntidadesCooperativas(_ScraperBcbBase):
    """Cooperativas de crédito num dia (``/Cooperativas``), também as já encerradas."""

    nome = "BCB_ENTIDADES_COOPERATIVAS"
    schema_entrada = InputBcbEntidadesCooperativas
    schema_saida = OutputBcbEntidadesCooperativas
    rotas = {'data': Rota(
        "/Cooperativas(dataBase='{id}')", filtros=_ENTIDADE, formato_data="%m-%d-%Y"
    )}


class ScraperBcbEntidadesReferencias(_ScraperBcbBase):
    """Códigos das colunas de ``bcb.entidades()`` e de ``bcb.entidades_cooperativas()``, uma tabela por vez."""

    nome = "BCB_ENTIDADES_REFERENCIAS"
    LISTA_VAZIA = "recusa"
    schema_entrada = InputBcbEntidadesReferencias
    schema_saida = OutputBcbEntidadesReferencias
    rotas = {'tabela': Rota("/{tabela}", padrao_id=r"(?P<tabela>\w+)")}
    # Cada tabela dá um nome à descrição.
    RENOMEADOS = dict.fromkeys(
        ('descricaoTipo', 'descricaoNatureza', 'descricaoEsfera', 'descricaoClasse', 'descricaoCategoria'), 'descricao'
    )
