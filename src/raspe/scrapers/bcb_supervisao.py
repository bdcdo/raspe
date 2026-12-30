"""Sanções, regimes de resolução e processos de autorização do Banco Central (serviços do Olinda).

Exemplo:
    >>> import raspe
    >>> bcb = raspe.scraper("bcb")
    >>> df = bcb.penalidades(data_inicio="2024-01-01", data_fim="2024-12-31")
    >>> liquidacoes = bcb.regimes_resolucao()
"""

from typing import Any, ClassVar
from urllib.parse import quote

import requests

from ..api_scraper import Rota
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

_NOME_E_PROCESSO = {'nome': "contains(toupper(Nome),{})", 'pas': "PAS eq {}"}


class _ScraperBcbSancoes(OlindaAPIScraper):
    """Base dos quadros de penalidades, que confirma a busca vazia.

    Em 2026-12-30, os quadros de inabilitados e de proibidos responderam por instantes 200 com a lista vazia a
    filtros que acharam linhas logo depois. Sem a confirmação, a pessoa punida pareceria sem penalidade.
    """

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta como a base e, na busca com filtro que vem vazia, confere num pedido de uma linha se há dados.

        Args:
            r0: Resposta da busca.

        Returns:
            int: 1, ou 0 sem registros.

        Raises:
            APIError: Se o quadro inteiro vier vazio, além dos casos da base.
        """
        if super()._find_n_pags(r0):
            return 1
        # Sem filtro, a própria resposta já é o quadro inteiro.
        filtrada = quote('$filter') in r0.url
        if not filtrada or not super()._find_n_pags(self._request_with_retry({'$format': 'json', '$top': 1})):
            raise APIError(
                f"{self._metodo}: o Banco Central respondeu com o quadro inteiro vazio, e não dá para saber se a busca "
                "tem resultado. A base pode estar em atualização; tente de novo em alguns minutos."
            )
        return 0


class ScraperBcbPenalidades(_ScraperBcbSancoes):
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


class _ScraperBcbQuadrosGerais(_ScraperBcbSancoes):
    """Base dos quadros de quem cumpre penalidade."""

    servico: ClassVar[str] = "Gepad_QuadrosGeraisInternet"
    versao: ClassVar[str] = "v1"


class ScraperBcbInabilitados(_ScraperBcbQuadrosGerais):
    """Quadro geral de inabilitados (``/QuadroGeralInabilitados``), uma linha por pessoa e processo."""

    nome = "BCB_INABILITADOS"
    schema_entrada = InputBcbInabilitados
    schema_saida = OutputBcbInabilitados
    rotas = {None: Rota("/QuadroGeralInabilitados", filtros={'cpf_cnpj': "CPF eq {}", **_NOME_E_PROCESSO})}


class ScraperBcbProibidos(_ScraperBcbQuadrosGerais):
    """Quadro geral de proibidos de atuar (``/QuadroGeralProibidos``), uma linha por pessoa e processo."""

    nome = "BCB_PROIBIDOS"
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


class ScraperBcbRegimesResolucao(OlindaAPIScraper):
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
