"""Sanções, regimes de resolução e processos de autorização do Banco Central (serviços do Olinda).

Exemplo:
    >>> import raspe
    >>> bcb = raspe.scraper("bcb")
    >>> df = bcb.penalidades(data_inicio="2024-01-01", data_fim="2024-12-31")
    >>> liquidacoes = bcb.regimes_resolucao()
"""

import warnings
from typing import Any, ClassVar

import requests

from ..api_scraper import Rota
from ..corpo_json import exigir_json
from ..exceptions import APIError
from ..olinda_scraper import OlindaAPIScraper
from ..schemas.bcb_supervisao import (
    InputBcbInabilitados,
    InputBcbMultas,
    InputBcbPenalidades,
    InputBcbProcessosAutorizacao,
    InputBcbProcessosAutorizacaoSituacao,
    InputBcbProibidos,
    InputBcbRegimesResolucao,
    OutputBcbInabilitados,
    OutputBcbMultas,
    OutputBcbPenalidades,
    OutputBcbProcessosAutorizacao,
    OutputBcbProcessosAutorizacaoSituacao,
    OutputBcbProibidos,
    OutputBcbRegimesResolucao,
)
from ..utils import nivel_de_pilha_fora_do_pacote

_NOME_E_PROCESSO = {'nome': "contains(toupper(Nome),{})", 'pas': "PAS eq {}"}


class _ScraperBcbConfirmado(OlindaAPIScraper):
    """Base das listas em que a resposta vazia precisa ser confirmada.

    Em 2026-12-30, os quadros de inabilitados e de proibidos responderam por instantes 200 com a lista vazia a
    filtros que acharam linhas logo depois. Sem a confirmação, a pessoa punida pareceria sem penalidade.
    """

    #: Se a lista inteira pode ficar vazia de fato: sai um aviso, e não um erro.
    PODE_ESVAZIAR: ClassVar[bool] = False

    def _vazia(self, r: requests.Response) -> bool:
        """Diz se a resposta foi aceita e não traz registro nenhum."""
        return r.status_code < 400 and not self._itens(exigir_json(r, self.nome_buscador))

    def _request_with_retry(self, query: dict, max_retries: int | None = None) -> requests.Response:
        """Pede como a base e confirma a resposta vazia.

        Com filtro, um pedido de uma linha diz se a lista tem dados, e a busca é refeita: só o segundo vazio vale.

        Args:
            query: Parâmetros da requisição.
            max_retries: Como na base.

        Returns:
            requests.Response: A resposta, ou a da busca refeita.

        Raises:
            APIError: Se a lista inteira vier vazia, salvo em :attr:`PODE_ESVAZIAR`.

        Warns:
            UserWarning: Se a lista inteira vier vazia, em :attr:`PODE_ESVAZIAR`.
        """
        r = super()._request_with_retry(query, max_retries)
        if not self._vazia(r):
            return r
        if '$filter' in query:
            lista = super()._request_with_retry({'$format': 'json', '$top': 1}, max_retries)
            if not self._vazia(lista):
                self._levantar_se_recusada(lista)
                return super()._request_with_retry(query, max_retries)
        motivo = (
            f"{self._metodo}: o Banco Central respondeu com a lista inteira vazia, e não dá para saber se a busca tem "
            "resultado. A base pode estar em atualização; tente de novo em alguns minutos."
        )
        if not self.PODE_ESVAZIAR:
            raise APIError(motivo)
        warnings.warn(motivo, stacklevel=nivel_de_pilha_fora_do_pacote())
        return r


class ScraperBcbPenalidades(_ScraperBcbConfirmado):
    """Penalidades dos processos sancionadores desde 2013 (``/QuadroGeralProcessoAdministrativoSancionador``).

    Visto ao vivo em 2026-12-30:

    - A base inteira (17.342 linhas, 9,7 MB) vem num pedido só, em 4 s, sem limite de linhas do servidor. Por
      isso a rota não é paginada.
    - Uma pessoa tem várias linhas no mesmo processo, uma por penalidade. São 31 as linhas iguais a outra em
      todas as colunas; ficam no resultado, porque nada diz que são repetição.
    """

    nome = "BCB_PENALIDADES"
    servico: ClassVar[str] = "Gepad_QuadroPenalidades"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbPenalidades
    schema_saida = OutputBcbPenalidades
    rotas = {None: Rota(
        "/QuadroGeralProcessoAdministrativoSancionador",
        filtros={
            'data_inicio': "Data_da_decisao_1_instancia ge {dia}",
            'data_fim': "Data_da_decisao_1_instancia le {dia}",
            'cpf_cnpj': "CPF_CNPJ eq {}",
            **_NOME_E_PROCESSO,
        },
    )}


class _ScraperBcbQuadrosGerais(_ScraperBcbConfirmado):
    """Base dos quadros de quem cumpre penalidade."""

    servico: ClassVar[str] = "Gepad_QuadrosGeraisInternet"
    versao: ClassVar[str] = "v1"


class ScraperBcbInabilitados(_ScraperBcbQuadrosGerais):
    """Quadro geral de inabilitados (``/QuadroGeralInabilitados``), uma linha por pessoa e processo."""

    nome = "BCB_INABILITADOS"
    schema_entrada = InputBcbInabilitados
    schema_saida = OutputBcbInabilitados
    rotas = {None: Rota("/QuadroGeralInabilitados", filtros={'cpf': "CPF eq {}", **_NOME_E_PROCESSO})}


class ScraperBcbProibidos(_ScraperBcbQuadrosGerais):
    """Quadro geral de proibidos de atuar (``/QuadroGeralProibidos``), uma linha por pessoa e processo.

    Eram duas linhas em 2026-12-30: o quadro pode ficar vazio de fato.
    """

    nome = "BCB_PROIBIDOS"
    PODE_ESVAZIAR = True
    schema_entrada = InputBcbProibidos
    schema_saida = OutputBcbProibidos
    rotas = {None: Rota("/QuadroGeralProibidos", filtros={'cpf_cnpj': "CPF_CNPJ eq {}", **_NOME_E_PROCESSO})}


class ScraperBcbMultas(OlindaAPIScraper):
    """Multas por ano, fundamento legal e fato gerador (``/ObterMultas``). São totais, sem a pessoa multada."""

    nome = "BCB_MULTAS"
    servico: ClassVar[str] = "SGM"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbMultas
    schema_saida = OutputBcbMultas
    rotas = {None: Rota("/ObterMultas", filtros={'ano': "anoMulta eq {}"})}


class ScraperBcbRegimesResolucao(_ScraperBcbConfirmado):
    """Instituições em regime de resolução (``/Regimes``): só os regimes em curso, sem histórico."""

    nome = "BCB_REGIMES_RESOLUCAO"
    servico: ClassVar[str] = "regimes_especiais"
    versao: ClassVar[str] = "v1"
    schema_entrada = InputBcbRegimesResolucao
    schema_saida = OutputBcbRegimesResolucao
    rotas = {None: Rota("/Regimes")}


class _ScraperBcbAutorizacao(OlindaAPIScraper):
    """Base das tabelas dos processos de autorização."""

    servico: ClassVar[str] = "Processos_Autorizacao"
    versao: ClassVar[str] = "v1"


class ScraperBcbProcessosAutorizacao(_ScraperBcbAutorizacao):
    """Pedidos de autorização em aberto no fim de um mês (``/ProcessosAutorizacaoFuncionamentoEmAberto``)."""

    nome = "BCB_PROCESSOS_AUTORIZACAO"
    schema_entrada = InputBcbProcessosAutorizacao
    schema_saida = OutputBcbProcessosAutorizacao
    rotas = {'mes': Rota("/ProcessosAutorizacaoFuncionamentoEmAberto(dataBase='{id}')")}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Separa a sigla da palavra em ``CNPJInteressado`` e ``CPFInteressado``, que a base juntaria numa só.

        O ``###########`` que a API manda no lugar de parte dos CNPJs vira nulo.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Os registros, com ``CNPJ_Interessado`` e ``CPF_Interessado``.
        """
        itens = super()._itens(corpo)
        for item in itens:
            cnpj = item.get('CNPJInteressado')
            item['CNPJ_Interessado'] = None if cnpj and not cnpj.strip("#") else cnpj
            item['CPF_Interessado'] = item.get('CPFInteressado')
        return itens


class ScraperBcbProcessosAutorizacaoSituacao(_ScraperBcbAutorizacao):
    """Situação atual de um processo de autorização (``/SituacaoProcessosAutorizacao``)."""

    nome = "BCB_PROCESSOS_AUTORIZACAO_SITUACAO"
    schema_entrada = InputBcbProcessosAutorizacaoSituacao
    schema_saida = OutputBcbProcessosAutorizacaoSituacao
    rotas = {'numero_pe': Rota("/SituacaoProcessosAutorizacao(numeroPE={id})")}
