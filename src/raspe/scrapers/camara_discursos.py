"""Discursos de deputados da Câmara dos Deputados pela API oficial de Dados Abertos.

``raspe.camara_discursos()`` lê ``/deputados/{id}/discursos``: um discurso por
linha, com a transcrição, o resumo, as palavras-chave e o tipo. A coluna
``id_deputado`` cruza com o ``id`` de ``raspe.camara_deputados()``.

Regras da API, vistas ao vivo em 2026-12-23:

- Sem ``dataInicio``, só os discursos dos últimos sete dias (1 contra os 240
  da 57ª legislatura do deputado 74041). Só com ``dataFim``, nenhum (0). O
  raspador exige ``data_inicio``; sem ``data_fim``, vai até hoje.
- ``idLegislatura`` mistura no resultado os discursos dos últimos sete dias: o
  deputado 74041 tem 773 discursos de 01/02/2015 a 31/01/2019, e a 55ª
  legislatura dá 774, com um de 16/12/2026 (na 52ª, 647 contra 646; na 56ª, em
  que ele não estava na Câmara, 1). O raspador não oferece o filtro: a
  legislatura N vai de 1º de fevereiro de ``1795 + 4 * N`` a 31 de janeiro,
  quatro anos depois, e sai pelas datas.
- As datas não podem distar 5 anos ou mais (de 01/01/2019 a 31/12/2023 vale;
  até 01/01/2024, 400). O raspador divide o período em janelas de 4 anos.
  As datas contam dias inteiros.
- Pagina com ``itens`` (no máximo 100) e manda ``X-Total-Count``. O discurso não
  tem id: os 240 do deputado 74041 na 57ª vieram iguais, sem repetição, na ordem
  padrão (do mais novo ao mais velho) e na ordem por ``dataHoraInicio``.
- ``dataHoraFim``, ``urlAudio``, ``urlVideo`` e as datas da fase vêm sempre
  nulos (590 discursos de dois deputados); ``uriEvento`` vem vazio em 418 deles.

Exemplo:
    >>> import raspe
    >>> df = raspe.camara_discursos().raspar(id_deputado=[74041, 160541], data_inicio="2023-02-01")
    >>> df = raspe.camara_discursos().raspar(id_deputado=160541, data_inicio="2015-01-01", data_fim="2023-12-31")
"""

from ..api_scraper import API_CAMARA, APIScraper, Rota
from ..schemas.camara_discursos import InputCamaraDiscursos, OutputCamaraDiscursos


class ScraperCamaraDiscursos(APIScraper):
    """Discursos de deputados da Câmara (``/deputados/{id}/discursos``), por período."""

    nome = "CAMARA_DISCURSOS"
    api_raiz = API_CAMARA
    schema_entrada = InputCamaraDiscursos
    schema_saida = OutputCamaraDiscursos
    rotas = {
        'id_deputado': Rota(
            "/deputados/{id}/discursos",
            paginada=True,
            filtros={'data_inicio': 'dataInicio', 'data_fim': 'dataFim'},
            meses_por_consulta=48,
            exige_periodo=True,
        ),
    }
