"""Emendas ao orçamento na API de Dados Abertos do Senado.

Duas tabelas:

- ``raspe.senado_orcamento_lotes()``: os lotes de emendas que cada autor (parlamentar,
  bancada, comissão) apresentou a cada projeto de lei orçamentária (LOA, LDO, PPA).
- ``raspe.senado_orcamento_oficios()``: os ofícios de apoio às emendas, com as emendas
  apoiadas em lista, todos, pelo protocolo de apresentação ou pelo código do ofício sem protocolo.

Regras da API, vistas em 2026-12-24:

- As duas listas vêm inteiras, sem filtro nem paginação: 7.513 lotes (2,5 MB) e 1.558
  ofícios (8,6 MB).
- O detalhe do ofício vai pelo protocolo de apresentação. O ofício sem protocolo (cerca
  de um em cinco) vai pelo ``id``, no mesmo caminho; o ofício com protocolo responde 404
  pelo ``id``. O protocolo ou código inexistente responde 404, e a tabela levanta
  ``APIError``; numa lista, o que falta fica de fora, com um aviso.
- Parte das emendas dos ofícios vem só com tipo, favorecido e órgão, sem número nem
  autor. O favorecido é quase sempre pessoa jurídica (CNPJ); 5 de 26.444 emendas trazem
  um CPF no campo do CNPJ.
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_orcamento import (
    InputSenadoOrcamentoLotes,
    InputSenadoOrcamentoOficios,
    OutputSenadoOrcamentoLotes,
    OutputSenadoOrcamentoOficios,
)


class ScraperSenadoOrcamentoLotes(SenadoAPIScraper):
    """Lotes de emendas ao orçamento."""

    nome = "SENADO_ORCAMENTO_LOTES"
    schema_entrada = InputSenadoOrcamentoLotes
    schema_saida = OutputSenadoOrcamentoLotes
    registros = ("*", "LotesEmendasOrcamento", "LoteEmendasOrcamento")
    rotas = {None: Rota("/orcamento/lista")}


class ScraperSenadoOrcamentoOficios(SenadoAPIScraper):
    """Ofícios de apoio às emendas ao orçamento."""

    nome = "SENADO_ORCAMENTO_OFICIOS"
    schema_entrada = InputSenadoOrcamentoOficios
    schema_saida = OutputSenadoOrcamentoOficios
    listas = {"emendas": None}
    rotas = {
        None: Rota("/orcamento/oficios"),
        "protocolo": Rota("/orcamento/oficios/{id}"),
        "codigo": Rota("/orcamento/oficios/{id}"),
    }
