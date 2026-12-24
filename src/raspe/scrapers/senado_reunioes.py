"""Reuniões das comissões do Senado e do Congresso pela API oficial de Dados Abertos.

Uma tabela, ``raspe.senado_reunioes()``: as reuniões de comissão de um período
(``data_inicio``, ``data_fim``) ou de códigos dados (``id_reuniao``), uma por linha,
com o mesmo registro nas duas rotas. Cruza com as comissões pelo código do colegiado
(``colegiado_criador_codigo``, o ``codigo`` de ``raspe.senado_comissoes()``).

Regras da API, vistas ao vivo em 2026-12-24:

- ``/comissao/agenda/{dataInicio}/{dataFim}`` (AAAAMMDD) corta o período em
  ``dataInicio`` mais 31 dias, sem avisar (de 01/10 a 30/11/2024 vieram só as
  reuniões até 01/11); a documentação diz "máximo de 30 dias". O período sai em
  janelas de um mês, que cabem no corte. ``dataFim`` entra (de um dia só vêm as
  reuniões do dia), e cada reunião vem na janela do dia em que começa: de março a
  junho de 2024, nenhuma repetida entre janelas. A agenda começa em 2011 (a primeira
  reunião vista é de 05/04/2011).
- ``/comissao/reuniao/{codigo}`` traz o mesmo registro da agenda (40 reuniões de
  novembro de 2024 iguais campo a campo), direto na raiz (``DetalheReuniao`` >
  ``reuniao``, sem ``reunioes``). Código inexistente responde 200 com corpo vazio, e
  a busca sai sem linhas.
- A agenda de um dia (``/comissao/agenda/{data}``) e a de um mês
  (``/comissao/agenda/mes/{mes}``) são recortes da do período e ficam de fora (ver
  ``EXCLUIDOS`` no teste de cobertura), como os requerimentos de CPI
  (``/comissao/cpi/{sigla}/requerimentos``), que responderam 200 sem corpo nas duas
  CPIs em atividade e 400 nas encerradas.

Exemplo:
    >>> import raspe
    >>> reunioes = raspe.senado_reunioes().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")
    >>> raspe.senado_reunioes().raspar(id_reuniao=[12437, 13159])
"""

from typing import Any

import requests

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_reunioes import InputSenadoReunioes, OutputSenadoReunioes


class ScraperSenadoReunioes(SenadoAPIScraper):
    """Reuniões de comissão, por período (``/comissao/agenda``) ou por código (``/comissao/reuniao``), uma por linha.

    Os objetos da reunião (o colegiado que a criou, o tipo, a sessão legislativa, o
    presidente, o local) viram colunas com prefixo; as coleções da reunião (os
    colegiados, as datas, as partes da pauta, os vídeos) ficam em listas, sempre
    listas, também quando a API manda um objeto só. As coleções de dentro delas (os
    itens de pauta de cada parte, por exemplo) vêm como a API as manda: objeto quando
    há um item só.
    """

    nome = "SENADO_REUNIOES"
    schema_entrada = InputSenadoReunioes
    schema_saida = OutputSenadoReunioes
    # Tira a reunião que viesse em duas janelas (a adiada guarda mais de uma data).
    coluna_id = 'codigo'
    registros = ("*", "reunioes", "reuniao")
    listas = {
        "colegiados": None, "dataReuniao": None, "partes": None, "videos": None,
        "colegiadoCriador.materiasOriginadoras": None, "presidente.liderancas": None,
    }
    rotas = {
        None: Rota(
            "/comissao/agenda/{data_inicio}/{data_fim}", meses_por_consulta=1, exige_periodo=True,
            formato_data="%Y%m%d",
        ),
        'id_reuniao': Rota("/comissao/reuniao/{id}"),
    }

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros da agenda e os do detalhe, que traz a reunião sem ``reunioes``.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por reunião (ver :meth:`SenadoAPIScraper._itens`).
        """
        detalhe = corpo.get("DetalheReuniao") if isinstance(corpo, dict) else None
        if isinstance(detalhe, dict) and "reuniao" in detalhe:
            corpo = {"DetalheReuniao": {**detalhe, "reunioes": {"reuniao": detalhe["reuniao"]}}}
        return super()._itens(corpo)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas; na rota por código, a resposta 200 sem corpo (código inexistente) não tem nenhuma.

        Na agenda, o corpo vazio continua erro: a agenda sem reuniões vem em JSON, e
        uma janela vazia por falha sumiria com um mês da busca sem aviso.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: 0 sem registros, 1 com.
        """
        if self._rota_atual is self.rotas['id_reuniao'] and r0.status_code == 200 and not r0.content.strip():
            return 0
        return super()._find_n_pags(r0)
