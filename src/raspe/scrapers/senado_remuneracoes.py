"""Folha de pagamento e horas extras do Senado, pela API de Dados Abertos Administrativos.

Duas tabelas, por mês (``ano`` e ``mes``, que aceita lista):

- ``raspe.senado_remuneracoes()``: a remuneração de cada pessoa na folha do mês.
- ``raspe.senado_horas_extras()``: as horas extras pagas no mês, com os dias em que foram feitas.

Regras da API, vistas em 2026-12-24:

- As duas séries começam em 2013-01. O mês sem dados (2012-12, 2027-01) e o mês 13 respondem
  404 sem corpo e saem vazios. Não há paginação nem filtro: a API ignora ``pagina`` e ``tipo_folha``.
- **A rota de pensionistas repete a dos servidores.** Nos seis meses vistos (2013-01, 2020-03,
  2025-06, 2026-10, 2026-11 e 2026-12), ``/servidores/pensionistas/remuneracoes`` devolveu o mesmo
  corpo de ``/servidores/remuneracoes``, no JSON e no CSV. É a folha dos servidores: dos 1.843 nomes
  do cadastro de pensionistas, só 80 estão na de 2026-11, e todos os 80 são também servidores. O
  Swagger prevê para a rota um formato sem seis campos da folha dos servidores (horas extras,
  faltas, diárias...). A tabela devolve o que a API manda e avisa (``UserWarning``) enquanto esses
  campos vierem; a folha dos pensionistas não sai em nenhuma das duas.
- A folha de 2026-11 tem 11.180 linhas de 10.652 pessoas (5,7 MB): quem está na folha normal e na
  suplementar sai em duas. Uma linha (``sequencial`` 2037440) vem repetida, igual, na própria API.
- O ``sequencial`` da folha não é o do cadastro de servidores: dos 10.402 nomes em comum, 9 têm
  o mesmo código. O das horas extras é o do cadastro (790 de 798 pessoas).
- Os valores vêm como texto com vírgula decimal (``"11.018,24"``) nos dois formatos, e saem como
  número. A remuneração líquida é a soma das demais parcelas, fora diárias, auxílios e
  vantagens indenizatórias (todas as 30.659 linhas de 2025-06 e 2026-11).
- O CSV da folha tem as mesmas linhas, na mesma ordem, com os mesmos campos (2,1 MB em 2026-11).
  O das horas extras tem uma linha por dia (9.687, para 870 pagamentos em 2026-11) e só preenche
  o servidor, o valor e os meses na primeira linha de cada pagamento: a tabela junta os dias na
  lista ``horas_extras``, e os dois formatos dão as mesmas linhas.
"""

import warnings
from collections.abc import Mapping
from typing import Any

import pandas as pd

from ..api_scraper import Rota, SenadoAdmAPIScraper
from ..exceptions import APIError
from ..schemas.senado_remuneracoes import (
    InputSenadoHorasExtras,
    InputSenadoRemuneracoes,
    OutputSenadoHorasExtras,
    OutputSenadoRemuneracoes,
)
from ..utils import nivel_de_pilha_fora_do_pacote


class ScraperSenadoRemuneracoes(SenadoAdmAPIScraper):
    """Remuneração de cada pessoa na folha do Senado num mês."""

    nome = "SENADO_REMUNERACOES"
    schema_entrada = InputSenadoRemuneracoes
    schema_saida = OutputSenadoRemuneracoes
    registros = ()
    rotas = {
        "grupo": Rota(
            "/v1/{grupo}/remuneracoes/{ano}/{mes}",
            formatos={"csv": "/v1/{grupo}/remuneracoes/{ano}/{mes}/csv"},
            padrao_id=r"(?P<grupo>[a-z]+(?:/[a-z]+)?)",
        ),
    }
    colunas_csv = {
        "SEQUENCIAL": "sequencial",
        "NOME": "nome",
        "MES": "mes",
        "ANO": "ano",
        "TIPO FOLHA": "tipo_folha",
        "REMUNERAÇÃO BÁSICA": "remuneracao_basica",
        "VANTAGENS PESSOAIS": "vantagens_pessoais",
        "FUNÇÃO COMISSIONADA": "funcao_comissionada",
        "GRATIFICAÇÃO NATALINA": "gratificacao_natalina",
        "HORAS EXTRAS": "horas_extras",
        "OUTRAS EVENTUAIS": "outras_eventuais",
        "ABONO PERMANÊNCIA": "abono_permanencia",
        "REVERSÃO TETO CONSTITUCIONAL": "reversao_teto_constitucional",
        "IMPOSTO DE RENDA": "imposto_renda",
        "PREVIDÊNCIA": "previdencia",
        "FALTAS": "faltas",
        "REMUNERAÇÃO LÍQUIDA": "remuneracao_liquida",
        "DIÁRIAS": "diarias",
        "AUXÍLIOS": "auxilios",
        "VANTAGENS INDENIZATÓRIAS": "vantagens_indenizatorias",
    }
    # Colunas da folha dos servidores que o Swagger não prevê na de pensionistas.
    _SO_DOS_SERVIDORES = ["horas_extras", "outras_eventuais", "abono_permanencia", "faltas", "diarias", "auxilios"]

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a folha de um mês.

        Args:
            **kwargs: Parâmetros de uma consulta.

        Returns:
            pd.DataFrame: As linhas, como a API as manda.

        Warns:
            UserWarning: Se a rota de pensionistas trouxer campos que só a folha dos servidores tem.
        """
        df = super()._coletar(**kwargs)
        if kwargs["grupo"] == "servidores/pensionistas" and df[self._SO_DOS_SERVIDORES].notna().any(axis=None):
            warnings.warn(
                f"{self.nome_buscador}: a rota de pensionistas ({self._url}) devolveu a folha no formato da dos "
                "servidores. Em 24/12/2026, as duas rotas traziam as mesmas linhas, as dos servidores: não use o "
                "resultado como remuneração de pensionistas sem conferir.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return df


class ScraperSenadoHorasExtras(SenadoAdmAPIScraper):
    """Horas extras pagas no Senado num mês, uma linha por servidor e mês de prestação."""

    nome = "SENADO_HORAS_EXTRAS"
    schema_entrada = InputSenadoHorasExtras
    schema_saida = OutputSenadoHorasExtras
    registros = ()
    listas = {"horas_extras": None}
    rotas = {
        None: Rota(
            "/v1/servidores/horas-extras/{ano}/{mes}",
            formatos={"csv": "/v1/servidores/horas-extras/{ano}/{mes}/csv"},
        ),
    }
    colunas_csv = {
        "SEQUENCIAL": "sequencial",
        "NOME": "nome",
        "VALOR TOTAL": "valor_total",
        "MES/ANO PRESTACAO": "mes_ano_prestacao",
        "MES/ANO PAGAMENTO": "mes_ano_pagamento",
    }
    # Cabeçalhos do dia no CSV, que a tabela junta na lista ``horas_extras`` do pagamento.
    _COLUNAS_DO_DIA = ("DIA", "QUANTIDADE", "SIGLA SETOR", "NOME SETOR")

    def _tabela_csv(self, path: str, campos: Mapping[str, Any]) -> pd.DataFrame:
        """Junta as linhas do CSV, uma por dia, num registro por pagamento, como no JSON.

        Args:
            path: Página gravada.
            campos: Os campos do schema de saída.

        Returns:
            pd.DataFrame: Uma linha por pagamento, com os dias na lista ``horas_extras``.

        Raises:
            APIError: Se o cabeçalho ou uma linha fugir do formato (ver :meth:`_ler_csv`), ou se uma linha sem
                ``sequencial`` não for a continuação (com os demais campos do pagamento vazios) de um pagamento.
        """
        tabela = self._ler_csv(path, (*self.colunas_csv, *self._COLUNAS_DO_DIA))
        pagamentos: list[dict[str, Any]] = []
        for registro in tabela.to_dict("records"):
            linha = {coluna: registro[cabecalho] or None for cabecalho, coluna in self.colunas_csv.items()}
            dia, quantidade, sigla, setor = (registro[cabecalho] for cabecalho in self._COLUNAS_DO_DIA)
            if linha["sequencial"] is not None:
                pagamentos.append({**linha, "horas_extras": []})
            elif not pagamentos or any(valor is not None for valor in linha.values()):
                raise APIError(
                    f"{self.nome_buscador}: o CSV de {self._url} traz uma linha sem o código do servidor que não "
                    f"continua um pagamento, e a coleta parou. Linha: {linha}"
                )
            if dia or quantidade or sigla or setor:
                pagamentos[-1]["horas_extras"].append({
                    "dia": dia,
                    "quantidade": quantidade,
                    "setor_prestacao": {"sigla": sigla or None, "nome": setor or None},
                })
        return pd.DataFrame(pagamentos, columns=self.colunas)
