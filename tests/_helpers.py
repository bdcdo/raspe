"""Helpers compartilhados pela suíte de testes.

Funções para carregar samples (HTML/JSON/etc.) capturados de respostas reais
e versionados em `tests/<scraper>/samples/`. Usados pelos contratos offline
com `responses`.
"""

from collections.abc import Sequence
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, TypeVar

import pandas as pd
import responses
from pytest_mock import MockerFixture
from responses import matchers

from raspe.api_scraper import APIScraper
from raspe.playwright_scraper import PlaywrightScraper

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


def registrar_api(url: str, scraper: str, amostra: str, **params: str) -> None:
    """Registra no ``responses`` a resposta de uma rota sem paginação das APIs de Dados Abertos.

    A query tem de ser exatamente ``params``: nessas rotas o :class:`raspe.api_scraper.APIScraper`
    não manda ``itens`` nem ``pagina`` (a Câmara responde 400 a ``itens`` nos sub-recursos).

    Args:
        url: Endereço da rota, sem a query.
        scraper: Pasta de testes da área (``camara_deputados``, ``senado_senadores``).
        amostra: Caminho do sample dentro de ``samples/``, sem ``.json``.
        **params: A query, que tem de ser exatamente esta.
    """
    _registrar_amostra(url, scraper, f"{amostra}.json", "application/json", params)


def registrar_csv_api(url: str, scraper: str, amostra: str, **params: str) -> None:
    """Como :func:`registrar_api`, para a resposta em CSV (o ``formato="csv"`` da tabela).

    Exige o Accept do CSV: só com o do JSON, a API administrativa do Senado responde 406.

    Args:
        url: Endereço da rota, sem a query.
        scraper: Pasta de testes da área (``senado_adm``).
        amostra: Caminho do sample dentro de ``samples/``, sem ``.csv``.
        **params: A query, que tem de ser exatamente esta.
    """
    _registrar_amostra(url, scraper, f"{amostra}.csv", "text/csv;charset=UTF-8", params,
                       matchers.header_matcher({"Accept": "text/csv, application/json"}))


def _registrar_amostra(
    url: str, scraper: str, arquivo: str, tipo: str, params: dict[str, str], *extras: Any
) -> None:
    responses.add(
        responses.GET, url,
        body=load_sample_bytes(scraper, arquivo),
        content_type=tipo,
        match=[matchers.query_param_matcher(params), *extras],
    )


def registrar_404_api(url: str) -> None:
    """Registra no ``responses`` o 404 que a Câmara dá a id inexistente, com a explicação no corpo.

    Args:
        url: Endereço da rota, sem a query.
    """
    responses.add(
        responses.GET, url, status=404,
        json={"status": 404, "detail": "A URL passada se refere a um recurso que não existe no sistema."},
    )


def registrar_pagina_api(
    url: str, scraper: str, amostra: str, total: int, pagina: int = 1, **params: str
) -> None:
    """Registra no ``responses`` uma página de rota paginada das APIs de Dados Abertos.

    A query tem de ser exatamente ``params`` mais ``itens`` e ``pagina``, como o
    :class:`raspe.api_scraper.APIScraper` manda; o header ``X-Total-Count`` leva ``total``.

    Args:
        url: Endereço da rota, sem a query.
        scraper: Pasta de testes da área (``camara_deputados``).
        amostra: Caminho do sample dentro de ``samples/``, sem ``.json``.
        total: Total que a API informa.
        pagina: Página pedida.
        **params: Os demais parâmetros da query.
    """
    responses.add(
        responses.GET, url,
        body=load_sample_bytes(scraper, f"{amostra}.json"),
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
