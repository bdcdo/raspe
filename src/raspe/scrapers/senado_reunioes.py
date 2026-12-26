"""Reuniões das comissões do Senado e do Congresso pela API oficial de Dados Abertos.

Duas tabelas:

- ``raspe.senado_reunioes()``: as reuniões de comissão de um período (``data_inicio``,
  ``data_fim``) ou de códigos dados (``id_reuniao``), uma por linha, com o mesmo registro
  nas duas rotas. Cruza com as comissões pelo código do colegiado
  (``colegiado_criador_codigo``, o ``codigo`` de ``raspe.senado_comissoes()``);
- ``raspe.senado_reunioes_documentos()``: o endereço da pauta ou do resultado da última
  reunião de uma comissão.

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
  (``/comissao/agenda/mes/{mes}``, AAAAMM) são recortes da do período, com o mesmo
  registro (as 4 reuniões de 28/11/2024 e as 83 de novembro de 2024 nas duas): a
  consulta de um dia só vai à do dia, e a janela do dia 1 ao último dia de um mês, à do
  mês.
- ``/comissao/reuniao/{sigla}/documento/{tipoDocumento}`` responde 307, com o endereço do
  PDF em ``Location``, ou 404 sem corpo se a comissão ou o documento não existe (vista em
  2026-12-26). A sigla diferencia maiúsculas (``CEsp`` responde, ``CESP`` é 404). O raspe
  devolve o endereço e não baixa o PDF. O endereço dos documentos das demais reuniões está
  nas colunas ``url_*`` de ``raspe.senado_reunioes()``.
- Os requerimentos de CPI (``/comissao/cpi/{sigla}/requerimentos``) responderam 200 sem
  corpo nas duas CPIs em atividade e 400 nas encerradas: ficam de fora (ver
  ``EXCLUIDOS`` no teste de cobertura).

Exemplo:
    >>> import raspe
    >>> reunioes = raspe.senado_reunioes().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")
    >>> raspe.senado_reunioes().raspar(id_reuniao=[12437, 13159])
"""

import json
from typing import Any

import requests

from ..api_scraper import AAAAMMDD, Rota, SenadoAPIScraper
from ..exceptions import APIError
from ..schemas.senado_reunioes import (
    InputSenadoReunioes,
    InputSenadoReunioesDocumentos,
    OutputSenadoReunioes,
    OutputSenadoReunioesDocumentos,
)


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
            formato_data=AAAAMMDD, caminho_do_dia="/comissao/agenda/{data_inicio}",
            caminho_do_mes="/comissao/agenda/mes/{mes}",
        ),
        'id_reuniao': Rota("/comissao/reuniao/{id}", corpo_vazio_sem_registros=True),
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


class ScraperSenadoReunioesDocumentos(SenadoAPIScraper):
    """Endereço de um documento da última reunião de comissões (``/comissao/reuniao/{sigla}/documento/{tipo}``).

    A resposta é um redirecionamento, que não é seguido: a página gravada é um JSON com o
    endereço e o tipo pedido.
    """

    nome = "SENADO_REUNIOES_DOCUMENTOS"
    schema_entrada = InputSenadoReunioesDocumentos
    schema_saida = OutputSenadoReunioesDocumentos
    rotas = {'sigla_comissao': Rota("/comissao/reuniao/{id}/documento/{tipo_documento}")}

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Pede o endereço sem seguir o redirecionamento, que baixaria o PDF."""
        return self.session.get(self.api_base, params=query_atual, timeout=self.timeout, allow_redirects=False)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Um endereço, ou nenhum no 404 sem corpo (comissão ou documento inexistente).

        Raises:
            APIError: Se a API recusar a consulta com outro erro, ou se a resposta não
                for o redirecionamento 307 para um documento (página de manutenção, por exemplo).
        """
        if r0.status_code == 404 and not r0.content.strip():
            return 0
        self._levantar_se_recusada(r0)
        destino = r0.headers.get("Location", "")
        if r0.status_code != 307 or "/documento/" not in destino:
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} não traz o endereço do documento "
                f"(HTTP {r0.status_code}, Location: {destino!r}), e a coleta parou.",
                status_code=r0.status_code,
                response_text=r0.text,
            )
        return 1

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava o endereço do redirecionamento e o tipo de documento, o fim do caminho pedido."""
        registro = {"tipo_documento": self._url.rsplit("/", 1)[-1], "url": r.headers["Location"]}
        with open(arquivo, "w", encoding="utf-8") as pagina:
            json.dump([registro], pagina)
