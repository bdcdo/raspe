"""Listas de contratações do Senado na API de Dados Abertos Administrativos.

Oito tabelas:

- ``raspe.senado_contratos()``: contratos, acordos, credenciamentos e atas.
- ``raspe.senado_atas_registro_preco()`` e ``raspe.senado_notas_empenho()``.
- ``raspe.senado_empresas_contratadas()``: as empresas, com os contratos e as atas de cada uma.
- ``raspe.senado_licitacoes()``: as licitações, com os avisos e documentos.
- ``raspe.senado_contratacoes_diretas()``: dispensas e inexigibilidades, com o valor.
- ``raspe.senado_licitacoes_convocacoes()`` e ``raspe.senado_licitacoes_credenciamentos()``.

Regras da API, vistas em 2026-12-24:

- **Status.** ``/contratos`` sem ``statusContratoParam`` devolve 2.421 contratos, os vigentes (2.410) e
  em renovação (11), e deixa de fora os 6.109 encerrados, sem avisar. A tabela pede as três
  situações, uma consulta cada, e a situação vira a coluna ``status``, que a API não manda na linha.
  Nas atas (114 vigentes e 599 encerradas) e nas notas (165 e 3.964), a consulta sem ``status`` traz
  as duas; a tabela também as pede em separado, para ter a coluna. As situações não se sobrepõem.
- **Uma numeração por lista.** O contrato 6433 é um acordo com uma câmara municipal, e a ata 6433, de
  outra empresa. As 713 atas também estão em ``/contratos`` (subespécie ``RP``), com o ``id`` mais
  10.000.000; as 530 que só estão em ``/contratos`` (de 2010 a 2017, e uma de 2023) têm o ``id`` comum.
  Quatro notas de empenho de 2008 e 2009 (``NE``) também só estão em ``/contratos``.
- **Contratos à parte.** Atas e notas têm os mesmos campos; os contratos têm outros três
  (``numero_formatado`` e a unidade gestora), mais filtros, e o ``numero`` filtra por parte do texto.
  Cada lista tem a sua tabela para o ``status`` poder ser coluna e aceitar lista em cada uma.
- **Filtros.** O CNPJ só acha sem pontuação; o fornecedor, só em maiúsculas nas atas e notas (nos
  contratos, a própria API passa o termo para maiúsculas); o objeto diferencia maiúsculas e acentos (``MEDICAMENTOS``
  não acha nada, ``medicamentos`` acha 15 contratos); a subespécie, só em maiúsculas. O ano é o
  da numeração. Sem resultado, 404 sem corpo.
- **Empresas.** Ver :class:`ScraperSenadoEmpresasContratadas`.
- **Abertura das licitações.** ``aberturaRangeBegin`` e ``aberturaRangeEnd`` não funcionam: com
  AAAA-MM-DD, AAAAMMDD, com hora e em milissegundos, juntos ou sozinhos, a resposta é 404 (até para
  1990 em diante, ou junto com o número de uma licitação do período); com DD/MM/AAAA, erro 500. A
  tabela não os oferece: as 2.786 licitações (de 2006 a 2026) vêm inteiras, e o corte é por ``abertura``.
- **Contratações diretas.** Ver :class:`ScraperSenadoContratacoesDiretas`.
- **CSV.** Contratos, atas, notas, empresas e licitações saem em ``/csv`` com as mesmas linhas, na
  mesma ordem, e os mesmos valores do JSON, com menos campos (2.421, 713, 4.129, 3.000 e 2.786
  linhas comparadas campo a campo). Faltam, nas três primeiras, o processo, a modalidade da
  licitação, o CNPJ e a sigla da subespécie. Os órgãos gestores vêm só como siglas, em texto
  (``NGCTI, SEGESCTI``), nas atas e notas, e a coluna sai nula. As contratações diretas, as
  convocações e os credenciamentos têm CSV pelo parâmetro ``formato``, sem o ``id``: ficam no JSON.
"""

import re
import warnings
from typing import Any, ClassVar, get_args

import pandas as pd
import requests

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..exceptions import APIError
from ..schemas.senado_adm import InputSenadoAdmSemFiltro
from ..schemas.senado_contratacoes import (
    InputSenadoAtasNotas,
    InputSenadoContratacoesDiretas,
    InputSenadoContratos,
    InputSenadoEmpresasContratadas,
    InputSenadoLicitacoes,
    OutputSenadoAtasNotas,
    OutputSenadoContratacoesDiretas,
    OutputSenadoContratos,
    OutputSenadoEmpresasContratadas,
    OutputSenadoLicitacoes,
    OutputSenadoLicitacoesConvocacoes,
    OutputSenadoLicitacoesCredenciamentos,
    StatusContratacao,
    StatusContrato,
)
from ..utils import nivel_de_pilha_fora_do_pacote

# Filtros com o mesmo nome em contratos, atas e notas de empenho.
_FILTROS_COMUNS = {
    "ano": "anoEquals",
    "fornecedor": "nomeFornecedorContains",
    "cnpj_cpf": "cnpjCpfEquals",
    "objeto": "objetoDescricaoContains",
    "obra_engenharia": "obraEngenhariaEquals",
}

# Cabeçalhos do CSV comuns às três listas.
_CSV_COMUM = {
    "CODIGO": "id",
    "NUMERO": "numero",
    "FUNDAMENTACAO_LEGAL": "fundamentacao_legal",
    "DATA_ATUALIZACAO": "data_ultima_atualizacao",
    "LICITACAO": "licitacao_numero",
    "SUBESPECIE": "sub_especie_nome",
    "INICIO_VIGENCIA": "data_inicio_vigencia",
    "DATA_ASSINATURA": "data_assinatura",
    "DATA_PUBLICACAO": "data_publicacao",
    "FIM_VIGENCIA": "data_fim_vigencia",
    "OBJETO": "objeto",
    "MAO_DE_OBRA": "ind_mao_de_obra",
    "EMPRESA": "empresa_nome",
}


def _rota_por_status(lista: str, **filtros: str) -> dict[str | None, Rota]:
    """A rota de uma lista, com e sem ``status``, que assim aceita lista e volta como coluna."""
    caminho = f"/v1/contratacoes/{lista}"
    rota = Rota(caminho, filtros={**_FILTROS_COMUNS, **filtros}, formatos={"csv": f"{caminho}/csv"})
    return {None: rota, "status": rota}


class _ListaPorStatus(SenadoAdmAPIScraper):
    """Lista de contratações coletada situação por situação, para a tabela dizer a de cada linha.

    Attributes:
        situacoes: As situações que a busca sem ``status`` pede.
    """

    registros = ()
    situacoes: ClassVar[tuple[str, ...]] = get_args(StatusContratacao)

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta uma situação ou, sem ``status``, todas; a que falha interrompe a coleta.

        A lista em ``status`` seguiria sem o item que falha, com um aviso. Quem não a passou pediu a
        lista completa, e a tabela sem os encerrados é a omissão da API que esta busca existe para evitar.
        As consultas são seguidas, e não simultâneas: a contratação que mudar de situação no meio delas pode
        sair nas duas ou em nenhuma.

        Args:
            **kwargs: Parâmetros já validados.

        Returns:
            pd.DataFrame: Uma linha por contratação.
        """
        if kwargs.get("status") is not None:
            return super()._coletar(**kwargs)
        dfs = [self._coletar(**{**kwargs, "status": situacao}) for situacao in self.situacoes]
        # Como na busca por lista: a consulta vazia só entra se todas vierem vazias.
        return pd.concat([df for df in dfs if not df.empty] or dfs[:1], ignore_index=True)


class ScraperSenadoContratos(_ListaPorStatus):
    """Contratos, acordos, credenciamentos e atas do Senado, de todas as situações."""

    nome = "SENADO_CONTRATOS"
    schema_entrada = InputSenadoContratos
    schema_saida = OutputSenadoContratos
    situacoes = get_args(StatusContrato)
    rotas = _rota_por_status(
        "contratos",
        status="statusContratoParam",
        numero="numeroContains",
        sub_especie="subEspecieSiglaEquals",
        mao_de_obra="maoDeObraEquals",
    )
    colunas_csv = {
        **_CSV_COMUM, "NUMERO_FORMATADO": "numero_formatado", "UNIDADE_GESTORA": "unidade_gestora_nome",
    }


class ScraperSenadoAtasRegistroPreco(_ListaPorStatus):
    """Atas de registro de preços do Senado (desde 2017; as anteriores estão só nos contratos)."""

    nome = "SENADO_ATAS_REGISTRO_PRECO"
    schema_entrada = InputSenadoAtasNotas
    schema_saida = OutputSenadoAtasNotas
    rotas = _rota_por_status("atas_registro_preco", status="status", numero="numeroEquals")
    colunas_csv = _CSV_COMUM


class ScraperSenadoNotasEmpenho(_ListaPorStatus):
    """Notas de empenho do Senado que fazem as vezes de contrato (desde 2015)."""

    nome = "SENADO_NOTAS_EMPENHO"
    schema_entrada = InputSenadoAtasNotas
    schema_saida = OutputSenadoAtasNotas
    rotas = _rota_por_status("notas_empenho", status="status", numero="numeroEquals")
    colunas_csv = _CSV_COMUM


class ScraperSenadoEmpresasContratadas(SenadoAdmAPIScraper):
    """Empresas contratadas pelo Senado, com os contratos e as atas de cada uma.

    Visto em 2026-12-24:

    - Sem ``pagina``, a API manda 3.000 linhas, que não são um teto: os filtros (situação, mão de obra,
      cada vogal no nome) e as 20 páginas, somados, acham 3.000 empresas, e nenhuma além delas.
    - A lista repetia 5 empresas (duas linhas iguais), que a tabela tira, e omitia 5: quatro das 17 sem
      CNPJ, estrangeiras, e uma pessoa com o nome igual ao de outra. No dia seguinte, repetia 3 (2.998
      linhas): o conjunto muda. Cada filtro omite as suas (``google`` acha uma das duas; ``isko`` acha uma
      que a lista inteira não traz). A tabela avisa.
    - ``pagina`` não serve para coletar: as 20 páginas têm 207 itens que se repetem entre elas (4.142
      linhas, 2.999 empresas), e da 21 em diante vem 404. A tabela não a oferece.
    - A API passa ``nome`` para maiúsculas: os poucos nomes em minúsculas no cadastro não são achados.
    - ``contratos``, ``notas_empenho`` e ``atas_registro_preco`` trazem a mesma lista, com os mesmos ids,
      nas 3.000 empresas: contratos e atas, como em ``/contratos``. Fica ``contratos``, com mais campos.
    - Estão aqui os fornecedores de contratos, cartas-contrato, atas e notas de empenho. Quem só tem
      acordo, credenciamento ou convênio (2.471 nomes) não está, nem pelo CNPJ. A Philips, com uma das
      notas de empenho antigas de ``/contratos``, também não: a busca vazia pelo CNPJ avisa.
    - O CSV vem rotulado como JSON e só traz o código, o CNPJ e o nome.
    """

    nome = "SENADO_EMPRESAS_CONTRATADAS"
    schema_entrada = InputSenadoEmpresasContratadas
    schema_saida = OutputSenadoEmpresasContratadas
    registros = ()
    coluna_id = "id"
    rotas = {
        None: Rota(
            "/v1/contratacoes/empresas",
            filtros={
                "status": "status",
                "nome": "nomeContains",
                "cnpj_cpf": "cnpjCpfEquals",
                "mao_de_obra": "maoDeObraEquals",
            },
            formatos={"csv": "/v1/contratacoes/empresas/csv"},
        )
    }
    colunas_csv = {"CODIGO": "id", "CNPJ_CPF": "cpf_cnpj", "NOME": "nome"}

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        # A lista inteira tem 14 MB e, fora do cache da API, levou 26 s.
        self.timeout = (10, 120)

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a lista e avisa de que a API pode ter omitido empresas.

        Args:
            **kwargs: Parâmetros já validados.

        Returns:
            pd.DataFrame: Uma linha por empresa.

        Warns:
            UserWarning: Em toda busca, salvo a que acha a empresa pelo CNPJ: não há total da API para conferir.
        """
        df = super()._coletar(**kwargs)
        if df.empty or not kwargs.get("cnpj_cpf"):
            warnings.warn(
                f"{self.nome_buscador}: a API omite algumas empresas desta lista, sem dizer quais nem quantas (em "
                "24/12/2026 eram 5 de 3.000, quase todas estrangeiras sem CNPJ), nem traz quem só tem acordo, "
                "convênio ou credenciamento. Confira a que faltar em raspe.senado_contratos(), por 'cnpj_cpf' ou "
                "'fornecedor'.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return df


class ScraperSenadoLicitacoes(SenadoAdmAPIScraper):
    """Licitações do Senado, com os avisos e documentos de cada uma."""

    nome = "SENADO_LICITACOES"
    schema_entrada = InputSenadoLicitacoes
    schema_saida = OutputSenadoLicitacoes
    registros = ()
    rotas = {
        None: Rota(
            "/v1/contratacoes/licitacoes",
            filtros={"numero": "numeroEquals", "objeto": "objetoContains"},
            formatos={"csv": "/v1/contratacoes/licitacoes/csv"},
        )
    }
    colunas_csv = {
        "CODIGO": "id",
        "NUMERO": "numero",
        "MODALIDADE": "modalidade",
        "OBJETO": "objeto",
        "ABERTURA": "abertura",
        "REGISTRO_PRECO": "registro_preco",
        "SITUACAO": "situacao",
        "ORGAO_ORIGEM": "orgao_origem",
        "EDITAL": "edital",
    }


class ScraperSenadoContratacoesDiretas(SenadoAdmAPIScraper):
    """Contratações sem licitação do Senado (dispensa e inexigibilidade), com o valor.

    Visto em 2026-12-24: 2.129 linhas (279 vigentes ou em renovação e 1.850 encerradas), 1.525 da lista
    de contratos e 604 da de notas de empenho, com o ``id`` de lá. Uma nota vem duas vezes, igual, e a
    tabela tira a repetida. O ano sem contratação responde 412 sem corpo, e sai vazio.

    O valor vem em texto com a moeda (``16.277,10 BRL``), que a tabela separa em ``valor`` e ``moeda``: 2.080
    em reais, 2 em dólar e 1 em euro; em 46 contratações vem `` - ``, e as duas saem nulas.
    """

    nome = "SENADO_CONTRATACOES_DIRETAS"
    schema_entrada = InputSenadoContratacoesDiretas
    schema_saida = OutputSenadoContratacoesDiretas
    # O contrato e a nota de mesmo código têm números diferentes.
    coluna_id = ("id_contratacao", "numero_contratacao")
    rotas = {None: Rota("/v1/contratacoes/contratacoes-diretas", filtros={"ano": "ano", "vigentes": "vigentes"})}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """As contratações, com ``valorFormatado`` separado em ``valor`` e ``moeda``.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por contratação.

        Raises:
            APIError: Se o valor faltar ou vier noutro formato.
        """
        # Copia a contratação: a página 1 é lida de novo, do mesmo corpo decodificado, ao ser gravada.
        return [{**item, **self._valor_e_moeda(item)} for item in super()._itens(corpo)]

    def _valor_e_moeda(self, item: dict[str, Any]) -> dict[str, str | None]:
        # Sem o campo, o valor sairia nulo em todas as linhas, como se nenhuma o informasse.
        formatado = item.get("valorFormatado", "ausente")
        if formatado is None or formatado == " - ":
            return {"valor": None, "moeda": None}
        partes = re.fullmatch(r"(-?[\d.]+,\d+) ([A-Z]{3})", str(formatado))
        if partes is None:
            raise APIError(
                f"{self.nome_buscador}: valorFormatado veio como {formatado!r}, e não como número e moeda "
                "('16.277,10 BRL'). A API pode ter mudado o formato."
            )
        return {"valor": partes[1], "moeda": partes[2]}

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas como a base, com o 412 sem corpo da busca por ``ano`` como busca sem registros."""
        if r0.status_code == 412 and not r0.content and "ano=" in r0.url:
            self._total_esperado = None
            return 0
        return super()._find_n_pags(r0)


class ScraperSenadoLicitacoesConvocacoes(SenadoAdmAPIScraper):
    """Chamamentos públicos, audiências públicas e procedimentos de manifestação de interesse."""

    nome = "SENADO_LICITACOES_CONVOCACOES"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoLicitacoesConvocacoes
    rotas = {None: Rota("/v1/licitacoes/convocacoes")}


class ScraperSenadoLicitacoesCredenciamentos(SenadoAdmAPIScraper):
    """Editais de credenciamento de fornecedores do Senado."""

    nome = "SENADO_LICITACOES_CREDENCIAMENTOS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoLicitacoesCredenciamentos
    rotas = {None: Rota("/v1/licitacoes/credenciamentos")}
