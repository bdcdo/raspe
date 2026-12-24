"""Notas taquigráficas e vídeos das sessões plenárias e das reuniões de comissão (API de Dados Abertos do Senado).

Duas tabelas, as duas pela sessão (``id_sessao``) ou pela reunião (``id_reuniao``):

- ``raspe.senado_notas_taquigraficas()``: o texto das notas, um quarto (o trecho de cerca de 4
  minutos) por linha, com as falas do quarto em lista.
- ``raspe.senado_videos()``: os trechos de vídeo e áudio, um por fala.

Regras da API, vistas em 2026-12-24:

- O encontro sem notas ou sem vídeo responde 404, como o código inexistente: parte das
  sessões e reuniões de novembro de 2026 não tem um ou outro, e as sessões antigas vistas
  não têm nenhum dos dois. Sozinho, o código levanta ``APIError``; numa lista, o que falta
  fica de fora, com um aviso.
- O quarto único vem como objeto, e não como lista, e o mesmo vale para a fala única do quarto.
- ``/comissao/reuniao/notas/{codigo}`` fica de fora: só diz se a reunião tem notas e dá o
  endereço da página delas.
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_taquigrafia import InputSenadoTaquigrafia, OutputSenadoNotasTaquigraficas, OutputSenadoVideos


class ScraperSenadoNotasTaquigraficas(SenadoAPIScraper):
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


class ScraperSenadoVideos(SenadoAPIScraper):
    """Trechos de vídeo de sessões e reuniões: um por fala."""

    nome = "SENADO_VIDEOS"
    schema_entrada = InputSenadoTaquigrafia
    schema_saida = OutputSenadoVideos
    rotas = {
        "id_sessao": Rota("/taquigrafia/videos/sessao/{id}"),
        "id_reuniao": Rota("/taquigrafia/videos/reuniao/{id}"),
    }
