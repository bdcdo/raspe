"""Notas taquigráficas e vídeos das sessões plenárias e das reuniões de comissão (API de Dados Abertos do Senado).

Três tabelas:

- ``raspe.senado_notas_taquigraficas()``: o texto das notas, um quarto (o trecho de cerca de 4
  minutos) por linha, com as falas do quarto em lista, pela sessão (``id_sessao``) ou pela
  reunião (``id_reuniao``).
- ``raspe.senado_videos()``: os trechos de vídeo e áudio, um por fala, pela sessão ou pela reunião.
- ``raspe.senado_reunioes_notas()``: se a reunião tem notas taquigráficas, com o endereço da
  página delas, pela reunião.

Regras da API, vistas em 2026-12-24:

- O encontro sem notas ou sem vídeo responde 404, igual ao código inexistente. Parte das
  sessões e reuniões de novembro de 2026 não tem um ou outro; nas sessões de 2015 vistas, há
  vídeo e não há notas. O raspe separa os dois casos com uma consulta a mais, só no 404: a
  sessão em ``/plenario/encontro/{codigo}`` (404 se não existe) e a reunião no indicador de
  notas (200 sem corpo se não existe). O encontro que existe sai sem linhas, e o código que
  não existe levanta ``APIError`` (numa lista, fica de fora, com um aviso).
- O quarto único vem como objeto, e não como lista, e o mesmo vale para a fala única do quarto.
- A reunião inexistente responde 200 sem corpo em ``/comissao/reuniao/notas/{codigo}`` e sai sem linhas.
"""

from typing import Any, ClassVar

import requests

from ..api_scraper import Rota, SenadoAPIScraper
from ..corpo_json import exigir_json
from ..exceptions import APIError
from ..schemas.senado_taquigrafia import (
    InputSenadoReunioesNotas,
    InputSenadoTaquigrafia,
    OutputSenadoNotasTaquigraficas,
    OutputSenadoReunioesNotas,
    OutputSenadoVideos,
)


class _PorEncontro(SenadoAPIScraper):
    """Base das tabelas por encontro, cujo 404 serve ao código inexistente e ao encontro sem o dado.

    No 404 do registro (ver :meth:`SenadoAPIScraper._404_do_registro`), confere se o encontro
    existe: se existe, a consulta sai sem linhas; se não, levanta ``APIError``.
    """

    # Chave de raspar() -> onde conferir se o encontro existe.
    conferencia: ClassVar[dict[str, str]] = {
        "id_sessao": "/plenario/encontro/{}",
        "id_reuniao": "/comissao/reuniao/notas/{}",
    }

    def _set_query_base(self, **kwargs: Any) -> dict[str, Any]:
        """Monta a consulta como a base e guarda o encontro, para a conferência do 404."""
        self._encontro = next((chave, kwargs[chave]) for chave in self.conferencia if kwargs.get(chave) is not None)
        return super()._set_query_base(**kwargs)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas como a base, com o 404 do encontro que existe como consulta sem linhas.

        Raises:
            APIError: Se o encontro do 404 não existe, se a conferência falhar ou se a API
                recusar a consulta com outro erro.
        """
        if r0.status_code == 404 and self._404_do_registro(r0):
            self._conferir_encontro()
            self._total_esperado = None
            return 0
        return super()._find_n_pags(r0)

    def _conferir_encontro(self) -> None:
        """Levanta ``APIError`` se o encontro do 404 não existe (404, ou 200 sem corpo) ou se a conferência falhar."""
        chave, valor = self._encontro
        url = self.api_raiz + self.conferencia[chave].format(valor)
        r = self._com_retry(lambda: self.session.get(url, timeout=self.timeout))
        if r.status_code == 404 or (r.status_code == 200 and not r.content.strip()):
            raise APIError(f"{self.nome_buscador}: {chave}={valor} não existe na API ({url}).", status_code=404)
        self._levantar_se_recusada(r)
        exigir_json(r, self.nome_buscador)


class ScraperSenadoNotasTaquigraficas(_PorEncontro):
    """Notas taquigráficas de sessões e reuniões: um quarto por linha."""

    nome = "SENADO_NOTAS_TAQUIGRAFICAS"
    schema_entrada = InputSenadoTaquigrafia
    schema_saida = OutputSenadoNotasTaquigraficas
    registros = ("notasTaquigraficas",)
    explodir = ("quartos", None)
    listas = {"itens": None}
    rotas = {
        "id_sessao": Rota("/taquigrafia/notas/sessao/{id}"),
        "id_reuniao": Rota("/taquigrafia/notas/reuniao/{id}"),
    }


class ScraperSenadoVideos(_PorEncontro):
    """Trechos de vídeo de sessões e reuniões: um por fala."""

    nome = "SENADO_VIDEOS"
    schema_entrada = InputSenadoTaquigrafia
    schema_saida = OutputSenadoVideos
    rotas = {
        "id_sessao": Rota("/taquigrafia/videos/sessao/{id}"),
        "id_reuniao": Rota("/taquigrafia/videos/reuniao/{id}"),
    }


class ScraperSenadoReunioesNotas(SenadoAPIScraper):
    """Se a reunião de comissão tem notas taquigráficas, com o endereço da página delas."""

    nome = "SENADO_REUNIOES_NOTAS"
    schema_entrada = InputSenadoReunioesNotas
    schema_saida = OutputSenadoReunioesNotas
    registros = ("NotasTaquigraficasReuniao",)
    rotas = {"id_reuniao": Rota("/comissao/reuniao/notas/{id}", corpo_vazio_sem_registros=True)}
