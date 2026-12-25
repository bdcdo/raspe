"""Quadros de pessoal e gestão do Senado, pela API de Dados Abertos Administrativos.

Oito tabelas, todas com a lista completa do dia, sem filtro nem paginação:

- ``raspe.senado_quantitativos_pessoal()``: efetivos, aposentados e pensões por padrão da carreira.
- ``raspe.senado_quantitativos_cargos_funcoes()``: cargos em comissão e funções por nível.
- ``raspe.senado_previsao_aposentadoria()``: quantos servidores adquirem o direito em cada mês.
- ``raspe.senado_quadro_estabilidade()``: servidores estáveis e não estáveis por cargo.
- ``raspe.senado_diretores_coordenadores()``: titular e substituto de cada setor.
- ``raspe.senado_quadro_cargos_efetivos()``: cargos ocupados e vagos por especialidade.
- ``raspe.senado_quadro_cargos_efetivos_categorias()``: os totais desses cargos por categoria.
- ``raspe.senado_quadro_funcoes_comissionadas()``: funções ocupadas e livres por referência.

O que a API devolvia em 2026-12-24:

- Linhas: 52 nos quantitativos de pessoal, 20 nos de cargos e funções, 1.826 na previsão de
  aposentadoria (2.452 servidores, de 2007 a 2066), 5 na estabilidade, 234 setores, 43
  especialidades e 7 referências. Só a lista de setores traz nulos: 216 sem substituto, 48 sem
  telefone e 42 sem endereço.
- Nos quantitativos de pessoal, ``vagos`` e ``total_ativo`` são do grupo inteiro e se repetem em
  cada linha dele.
- Os dois quantitativos têm rota ``/csv``, com as mesmas linhas e os mesmos campos. As demais
  escolhem o CSV por ``?formato=csv`` na própria rota, com as mesmas linhas e nenhum campo a mais (o
  dos diretores não traz o setor superior nem o contato do setor): a tabela lê o JSON.
- ``/gestao/diretores-e-coordenadores/agrupado`` traz os mesmos 234 itens, na mesma ordem, num
  objeto com uma chave por setor superior (13), que já está em cada linha: é o
  ``formato="agrupado"`` da tabela, com as mesmas linhas.
- ``/gestao/quadro-cargos-efetivos/agrupado`` traz as mesmas 43 especialidades em 6 categorias, com
  os totais de cada uma e o geral, que são a soma delas (3.305 cargos, 2.360 ocupados). As duas
  rotas ``/agrupado`` ignoram ``?formato=csv``.
"""

from typing import Any

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..schemas.senado_adm import InputSenadoAdmSemFiltro
from ..schemas.senado_gestao import (
    InputSenadoDiretoresCoordenadores,
    InputSenadoQuantitativos,
    OutputSenadoDiretoresCoordenadores,
    OutputSenadoPrevisaoAposentadoria,
    OutputSenadoQuadroCargosEfetivos,
    OutputSenadoQuadroCargosEfetivosCategorias,
    OutputSenadoQuadroEstabilidade,
    OutputSenadoQuadroFuncoesComissionadas,
    OutputSenadoQuantitativosCargosFuncoes,
    OutputSenadoQuantitativosPessoal,
)


class ScraperSenadoQuantitativosPessoal(SenadoAdmAPIScraper):
    """Servidores efetivos, aposentados e pensões por padrão da carreira."""

    nome = "SENADO_QUANTITATIVOS_PESSOAL"
    schema_entrada = InputSenadoQuantitativos
    schema_saida = OutputSenadoQuantitativosPessoal
    registros = ()
    rotas = {
        None: Rota(
            "/v1/servidores/quantitativos/pessoal", formatos={"csv": "/v1/servidores/quantitativos/pessoal/csv"}
        ),
    }
    # O cabeçalho do CSV é o nome da coluna em maiúsculas.
    colunas_csv = {coluna.upper(): coluna for coluna in OutputSenadoQuantitativosPessoal.colunas()}


class ScraperSenadoQuantitativosCargosFuncoes(SenadoAdmAPIScraper):
    """Cargos em comissão e funções de confiança por nível."""

    nome = "SENADO_QUANTITATIVOS_CARGOS_FUNCOES"
    schema_entrada = InputSenadoQuantitativos
    schema_saida = OutputSenadoQuantitativosCargosFuncoes
    registros = ()
    rotas = {
        None: Rota(
            "/v1/servidores/quantitativos/cargos-funcoes",
            formatos={"csv": "/v1/servidores/quantitativos/cargos-funcoes/csv"},
        ),
    }
    colunas_csv = {
        "NIVEL": "nivel",
        "TABVENC": "tab_venc",
        "COM_OPCAO": "com_opcao",
        "SEM_OPCAO": "sem_opcao",
        "SEM_VINCULO": "sem_vinculo",
        "SUBTOTAL": "subtotal",
        "VAGO": "vago",
        "TOTAL": "total",
    }


class ScraperSenadoPrevisaoAposentadoria(SenadoAdmAPIScraper):
    """Quantidade de servidores por mês em que adquirem o direito à aposentadoria."""

    nome = "SENADO_PREVISAO_APOSENTADORIA"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoPrevisaoAposentadoria
    rotas = {None: Rota("/v1/servidores/previsao-aposentadoria")}


class ScraperSenadoQuadroEstabilidade(SenadoAdmAPIScraper):
    """Servidores estáveis e não estáveis por cargo."""

    nome = "SENADO_QUADRO_ESTABILIDADE"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoQuadroEstabilidade
    rotas = {None: Rota("/v1/servidores/quadro-servidores-estaveis-e-nao-estaveis")}


class ScraperSenadoDiretoresCoordenadores(SenadoAdmAPIScraper):
    """Titular e substituto de cada setor do Senado."""

    nome = "SENADO_DIRETORES_COORDENADORES"
    schema_entrada = InputSenadoDiretoresCoordenadores
    schema_saida = OutputSenadoDiretoresCoordenadores
    rotas = {
        None: Rota(
            "/v1/gestao/diretores-e-coordenadores",
            formatos={"agrupado": "/v1/gestao/diretores-e-coordenadores/agrupado"},
        ),
    }

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros; na resposta agrupada (só listas, sem ``data``), os de todos os grupos, na ordem em que vêm.

        A agrupada sem nenhum registro segue para a base, que a acusa como fora do formato.
        """
        if isinstance(corpo, dict) and "data" not in corpo and all(
            isinstance(grupo, list) for grupo in corpo.values()
        ) and any(corpo.values()):
            corpo = {"data": [item for grupo in corpo.values() for item in grupo]}
        return super()._itens(corpo)


class ScraperSenadoQuadroCargosEfetivos(SenadoAdmAPIScraper):
    """Cargos efetivos ocupados e vagos por especialidade."""

    nome = "SENADO_QUADRO_CARGOS_EFETIVOS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoQuadroCargosEfetivos
    rotas = {None: Rota("/v1/gestao/quadro-cargos-efetivos")}


class ScraperSenadoQuadroCargosEfetivosCategorias(SenadoAdmAPIScraper):
    """Totais dos cargos efetivos por categoria, com o total geral na última linha."""

    nome = "SENADO_QUADRO_CARGOS_EFETIVOS_CATEGORIAS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoQuadroCargosEfetivosCategorias
    registros = ("gruposCategoria",)
    sem_prefixo = ("total",)
    listas = {"cargos": None}
    rotas = {None: Rota("/v1/gestao/quadro-cargos-efetivos/agrupado")}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """As categorias e, se houver alguma, a linha do total geral (``totalGeral``), sem categoria nem cargos.

        Raises:
            APIError: Se a resposta não trouxer ``totalGeral``.
        """
        categorias = super()._itens(corpo)
        if not categorias:
            return []
        if not isinstance(corpo.get("totalGeral"), dict):
            self._fora_do_formato(corpo)
        return [*categorias, {"categoria": None, "cargos": [], **corpo["totalGeral"]}]


class ScraperSenadoQuadroFuncoesComissionadas(SenadoAdmAPIScraper):
    """Funções comissionadas ocupadas e livres por referência."""

    nome = "SENADO_QUADRO_FUNCOES_COMISSIONADAS"
    schema_entrada = InputSenadoAdmSemFiltro
    schema_saida = OutputSenadoQuadroFuncoesComissionadas
    rotas = {None: Rota("/v1/gestao/quadro-funcoes-comissionadas")}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros, com ``ocupadasEBloqueadasHoje`` já no nome da coluna: o ``E`` solto sairia grudado."""
        return [
            {"ocupadas_e_bloqueadas_hoje" if campo == "ocupadasEBloqueadasHoje" else campo: valor
             for campo, valor in item.items()}
            for item in super()._itens(corpo)
        ]
