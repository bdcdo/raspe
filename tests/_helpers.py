"""Helpers compartilhados pela suíte de testes.

Funções para carregar samples (HTML/JSON/etc.) capturados de respostas reais
e versionados em `tests/<scraper>/samples/`. Usados pelos contratos offline
com `responses`.
"""

import csv
import json
from collections.abc import Sequence
from contextlib import asynccontextmanager
from functools import cache
from http import HTTPStatus
from pathlib import Path
from typing import Any, TypeVar
from urllib.parse import urlsplit

import pandas as pd
import responses
from pytest_mock import MockerFixture
from responses import matchers

from raspe.api_scraper import APIScraper
from raspe.playwright_scraper import PlaywrightScraper
from raspe.schemas.documentacao import descobrir_raspadores
from raspe.utils import API_OLINDA, ARQUIVOS_CAMARA

P = TypeVar("P", bound=PlaywrightScraper)


class PlaywrightTimeoutFalso(Exception):
    """Timeout do Playwright no navegador falso de ``navegador_falso``."""


_TESTS_DIR = Path(__file__).parent


def _resolve(scraper: str, relative_path: str) -> Path:
    """Resolve o caminho absoluto de um sample.

    Args:
        scraper: Nome do scraper (ex.: "presidencia", "ipea").
        relative_path: Caminho relativo dentro de `tests/<scraper>/samples/`.

    Returns:
        Path absoluto do arquivo de sample.

    Raises:
        FileNotFoundError: Se o sample não existir no caminho esperado.
    """
    path = _TESTS_DIR / scraper / "samples" / relative_path
    if not path.is_file():
        raise FileNotFoundError(
            f"Sample não encontrado: {path}. "
            f"Capture com `python -m tests.fixtures.capture.{scraper}` a partir da raiz do repositório."
        )
    return path


def load_sample(scraper: str, relative_path: str, *, encoding: str = "utf-8") -> str:
    """Carrega um sample como texto.

    Args:
        scraper: Nome do scraper.
        relative_path: Caminho relativo (ex.: "raspar/page_01.html").
        encoding: Encoding do arquivo (padrão "utf-8"; eSAJ usa "latin-1").

    Returns:
        Conteúdo do arquivo como string.
    """
    return _resolve(scraper, relative_path).read_text(encoding=encoding)


def load_sample_bytes(scraper: str, relative_path: str) -> bytes:
    """Carrega um sample como bytes.

    Útil quando o `responses.add(body=...)` precisa de bytes para preservar
    o encoding original (ex.: páginas em latin-1) ou para arquivos binários.

    Args:
        scraper: Nome do scraper.
        relative_path: Caminho relativo (ex.: "raspar/page_01.html").

    Returns:
        Conteúdo do arquivo como bytes.
    """
    return _resolve(scraper, relative_path).read_bytes()


@cache
def _areas_das_tabelas() -> dict[str, str]:
    """``nome`` de cada tabela das APIs, em minúsculas -> pasta de testes da área (o módulo do raspador)."""
    return {
        classe.nome.lower(): classe.__module__.rsplit(".", 1)[-1]
        for classe in descobrir_raspadores()
        if issubclass(classe, APIScraper)
    }


def amostra_api(caminho: str) -> bytes:
    """Carrega um sample de tabela das APIs de Dados Abertos, ``<tabela>/<arquivo>``.

    A pasta sai do nome da tabela: ``senado_prazos/typical.json`` fica em
    ``tests/senado_processos_detalhes/samples/``, a área do módulo que define ``ScraperSenadoPrazos``.

    Args:
        caminho: ``<nome da tabela em minúsculas>/<arquivo com extensão>``.

    Returns:
        O conteúdo do sample.

    Raises:
        KeyError: Se a primeira parte do caminho não é o nome de uma tabela.
    """
    tabela = caminho.split("/", 1)[0]
    areas = _areas_das_tabelas()
    if tabela not in areas:
        raise KeyError(f"{tabela!r} não é o nome de uma tabela das APIs: o sample fica em <tabela>/<arquivo>.")
    return load_sample_bytes(areas[tabela], caminho)


def registrar_api(url: str, amostra: str, **params: str) -> None:
    """Registra no ``responses`` a resposta de uma rota sem paginação das APIs de Dados Abertos.

    A query tem de ser exatamente ``params``: nessas rotas o :class:`raspe.api_scraper.APIScraper`
    não manda ``itens`` nem ``pagina`` (a Câmara responde 400 a ``itens`` nos sub-recursos).

    Args:
        url: Endereço da rota, sem a query.
        amostra: ``<tabela>/<cenário>``, sem ``.json`` (ver :func:`amostra_api`).
        **params: A query, que tem de ser exatamente esta.
    """
    _registrar_amostra(url, f"{amostra}.json", "application/json", params)


def registrar_olinda(rota: str, amostra: str, filtro: str | None = None, **extra: str) -> None:
    """Registra uma resposta do Olinda, do Banco Central, numa tabela sem paginação, com a query exata.

    Args:
        rota: Do serviço em diante (``SGM/versao/v1/odata/ObterMultas``).
        amostra: Como em :func:`registrar_api`.
        filtro: A condição do ``$filter``.
        **extra: O resto da query, como o ``$top=1`` do pedido que confirma a busca vazia.
    """
    query = {"$format": "json", **extra} | ({"$filter": filtro} if filtro else {})
    registrar_api(f"{API_OLINDA}/{rota}", amostra, **query)


def registrar_csv_api(
    url: str, amostra: str, *, tipo: str = "text/csv;charset=UTF-8", **params: str
) -> None:
    """Como :func:`registrar_api`, para a resposta em CSV (o ``formato="csv"`` da tabela).

    Exige o Accept do CSV: só com o do JSON, a API administrativa do Senado responde 406.

    Args:
        url: Endereço da rota, sem a query.
        amostra: ``<tabela>/<cenário>``, sem ``.csv`` (ver :func:`amostra_api`).
        tipo: O ``Content-Type``. Uma rota da API rotula o CSV como JSON: o que não diz CSV vem com o nome do
            anexo, que diz o que ele é.
        **params: A query, que tem de ser exatamente esta.
    """
    _registrar_amostra(url, f"{amostra}.csv", tipo, params,
                       matchers.header_matcher({"Accept": "text/csv, application/json"}),
                       headers=None if "csv" in tipo else {"Content-Disposition": "attachment; filename=dados.csv"})


def registrar_ical_api(url: str, amostra: str | None, **params: str) -> None:
    """Como :func:`registrar_api`, para a agenda em iCal (``text/calendar``).

    Exige o Accept do iCal: só com o do JSON, a API do Senado responde 406.

    Args:
        url: Endereço da rota, sem a query.
        amostra: ``<tabela>/<cenário>``, sem ``.ics`` (ver :func:`amostra_api`); ``None`` é o corpo vazio
            da agenda sem eventos.
        **params: A query, que tem de ser exatamente esta.
    """
    responses.add(
        responses.GET, url,
        body=b"" if amostra is None else amostra_api(f"{amostra}.ics"),
        content_type="text/calendar",
        match=[matchers.query_param_matcher(params),
               matchers.header_matcher({"Accept": "text/calendar, application/json"})],
    )


def _registrar_amostra(
    url: str, arquivo: str, tipo: str, params: dict[str, str], *extras: Any,
    headers: dict[str, str] | None = None,
) -> None:
    responses.add(
        responses.GET, url,
        body=amostra_api(arquivo),
        content_type=tipo,
        headers=headers,
        match=[matchers.query_param_matcher(params), *extras],
    )


def registrar_csv_camara(arquivo: str, linhas: list[dict[str, Any]], ano: int) -> None:
    """Registra no ``responses`` um arquivo anual da Câmara, no formato dela (``;``, tudo entre aspas, BOM).

    Args:
        arquivo: Nome do arquivo, como em ``camara.arquivos()``.
        linhas: As linhas, com os nomes de coluna do arquivo real.
        ano: Ano do arquivo.
    """
    corpo = pd.DataFrame(linhas).to_csv(sep=";", index=False, quoting=csv.QUOTE_ALL).encode("utf-8-sig")
    responses.add(responses.GET, f"{ARQUIVOS_CAMARA}/{arquivo}/csv/{arquivo}-{ano}.csv", body=corpo)


def registrar_404_camara(url: str) -> None:
    """Registra no ``responses`` o 404 que a Câmara dá a id inexistente, com a explicação no corpo.

    Args:
        url: Endereço da rota, sem a query.
    """
    responses.add(
        responses.GET, url, status=404,
        json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
    )


def registrar_erro_senado(url: str, status: int = 404, **campos: str) -> None:
    """Registra no ``responses`` o erro da API de Dados Abertos do Senado (``legis.senado.leg.br``).

    O corpo é o ``application/problem+json`` dela: o caminho pedido em ``instance``, o status e o
    título. Sem ``campos``, é o 404 de código inexistente (ou de pronunciamento sem texto);
    a rota inexistente e o 400 trazem também ``detail``.

    Args:
        url: Endereço da rota, sem a query.
        status: Status HTTP.
        **campos: Campos a mais no corpo, como ``detail``.
    """
    responses.add(
        responses.GET, url, status=status, content_type="application/problem+json",
        json={"instance": urlsplit(url).path, "status": status, "title": HTTPStatus(status).phrase, **campos},
    )


def registrar_404_sem_corpo_senado(url: str) -> None:
    """Registra no ``responses`` o 404 sem corpo do documento da reunião (comissão ou documento inexistente)."""
    responses.add(responses.GET, url, status=404)


def registrar_404_senado_adm(url: str, msg: str | None = None, **params: str) -> None:
    """Registra no ``responses`` o 404 da API administrativa do Senado (``adm.senado.gov.br``).

    Args:
        url: Endereço da rota, sem a query.
        msg: A explicação, que a API manda em ``msg`` (senador fora de exercício). Sem ela, o 404
            vem sem corpo, como no ano sem despesas.
        **params: A query, que, se informada, tem de ser exatamente esta.
    """
    match = [matchers.query_param_matcher(params)] if params else []
    if msg is None:
        responses.add(responses.GET, url, status=404, body=b"", match=match)
    else:
        corpo = json.dumps({"statusCode": 404, "msg": msg, "data": []}, ensure_ascii=False)
        responses.add(responses.GET, url, status=404, body=corpo.encode(), content_type="application/json",
                      match=match)


def registrar_pagina_api(
    url: str, amostra: str, total: int, pagina: int = 1, **params: str
) -> None:
    """Registra no ``responses`` uma página de rota paginada das APIs de Dados Abertos.

    A query tem de ser exatamente ``params`` mais ``itens`` e ``pagina``, como o
    :class:`raspe.api_scraper.APIScraper` manda; o header ``X-Total-Count`` leva ``total``.

    Args:
        url: Endereço da rota, sem a query.
        amostra: ``<tabela>/<cenário>``, sem ``.json`` (ver :func:`amostra_api`).
        total: Total que a API informa.
        pagina: Página pedida.
        **params: Os demais parâmetros da query.
    """
    responses.add(
        responses.GET, url,
        body=amostra_api(f"{amostra}.json"),
        headers={"X-Total-Count": str(total)},
        content_type="application/json",
        match=[matchers.query_param_matcher(
            {**params, "itens": str(APIScraper.ITENS_POR_PAGINA), "pagina": str(pagina)}
        )],
    )


def navegador_falso(mocker: MockerFixture, raspador: P) -> P:
    """Troca o navegador de um raspador Playwright por uma página falsa, sem abrir o Chromium.

    A página falsa (``AsyncMock``) fica em ``raspador.pagina_falsa``; o teste
    define o HTML que ela devolve em ``pagina_falsa.content``. As esperas
    (``page_load_wait``, ``between_pages_wait`` e Cloudflare) são anuladas.
    O timeout do Playwright vira ``PlaywrightTimeoutFalso``, para o contrato
    rodar sem o extra ``browser``.

    Args:
        mocker: Fixture ``mocker`` do pytest-mock.
        raspador: Instância de uma subclasse de ``PlaywrightScraper``.

    Returns:
        O próprio raspador, já com o navegador falso.
    """
    raspador.page_load_wait = raspador.between_pages_wait = 0
    raspador.pagina_falsa = mocker.AsyncMock()

    @asynccontextmanager
    async def _contexto_falso():
        raspador._page = raspador.pagina_falsa
        try:
            yield raspador._page
        finally:
            raspador._page = None

    mocker.patch.object(raspador, "_browser_context", _contexto_falso)
    mocker.patch.object(raspador, "_aguardar_cloudflare", mocker.AsyncMock())
    mocker.patch.object(raspador, "_ensure_playwright", return_value={"PlaywrightTimeout": PlaywrightTimeoutFalso})
    return raspador


def janelas_contiguas(consultas: Sequence[dict], inicio: str, fim: str) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Confere que as janelas de um período dividido o cobrem inteiro, sem buraco nem sobreposição.

    Args:
        consultas: Saída de ``_dividir_busca``, com ``data_inicio`` e ``data_fim`` em cada consulta.
        inicio: Primeiro dia do período pedido.
        fim: Último dia do período pedido.

    Returns:
        As janelas, como ``(início, fim)``, para o teste conferir o limite da API.
    """
    janelas = [(pd.Timestamp(c["data_inicio"]), pd.Timestamp(c["data_fim"])) for c in consultas]
    assert janelas[0][0] == pd.Timestamp(inicio) and janelas[-1][1] == pd.Timestamp(fim)
    for (_, fim_anterior), (inicio_seguinte, _) in zip(janelas, janelas[1:]):
        assert inicio_seguinte == fim_anterior + pd.Timedelta(days=1)
    assert all(comeco <= termino for comeco, termino in janelas)
    return janelas
