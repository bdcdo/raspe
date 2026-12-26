"""Tabelas de referência da Câmara dos Deputados (códigos e siglas) pela API oficial de Dados Abertos.

``raspe.camara_referencias()`` traz os valores válidos dos filtros das demais
tabelas: os tipos de evento (``cod_tipo_evento`` de ``raspe.camara_eventos()``),
de órgão, de proposição, os temas, as situações...

Regras da API, vistas ao vivo em 2026-12-23:

- As 13 tabelas de ``/referencias/<area>/<tabela>`` têm as mesmas quatro colunas
  (``cod``, ``sigla``, ``nome``, ``descricao``), todas texto; a tabela que se
  identifica pela sigla deixa ``cod`` vazio (as situações de deputado).
- Dez endereços curtos devolvem as mesmas linhas de uma destas tabelas (visto em
  2026-12-23) e entram como valores de ``tabela``: ``situacoesDeputado`` e ``uf`` (as de
  deputados), ``situacoesEvento`` e ``tiposEvento``, ``situacoesOrgao`` e ``tiposOrgao``,
  ``situacoesProposicao``, ``tiposAutor``, ``tiposTramitacao`` e ``tiposProposicao``.
- ``/referencias/<area>`` junta listas da área num objeto, cada uma com o nome que a
  API lhe dá, às vezes outro que o da tabela (``siglaSituacao`` nos deputados,
  ``tiposTramitacao`` nas proposições): ``tabela="deputados"`` dá uma linha por item, e
  ``lista`` diz de qual lista ele veio. A área de deputados não traz ``tipoDespesa``; as
  demais trazem todas as suas tabelas (vistas em 2026-12-26).
- As tabelas respondem 400 a ``itens``.

Exemplo:
    >>> import raspe
    >>> tipos = raspe.camara_referencias().raspar(tabela="eventos/codTipoEvento")
"""

from typing import Any

from ..api_scraper import CamaraAPIScraper, Rota
from ..corpo_json import TRECHO
from ..exceptions import APIError
from ..schemas.camara_referencias import InputCamaraReferencias, OutputCamaraReferencias


class ScraperCamaraReferencias(CamaraAPIScraper):
    """Tabelas de referência da Câmara: por tabela, por área (``/referencias/<area>``) ou por endereço curto."""

    nome = "CAMARA_REFERENCIAS"
    schema_entrada = InputCamaraReferencias
    schema_saida = OutputCamaraReferencias
    rotas = {'tabela': Rota("/referencias/{caminho}", padrao_id=r"(?P<caminho>[a-z]+/[A-Za-z]+|[A-Za-z]+)")}

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os códigos da resposta; na de uma área, os de todas as listas dela, cada um com a ``lista`` de origem."""
        dados = corpo.get('dados') if isinstance(corpo, dict) else None
        if not isinstance(dados, dict):
            return super()._itens(corpo)
        # Só a área responde com um objeto: as listas dela, a nula como vazia.
        fora = [lista for lista, itens in dados.items() if itens is not None and not isinstance(itens, list)]
        if fora:
            raise APIError(
                f"{self.nome_buscador}: a área de {self._url} traz {fora} fora de lista, e a coleta parou. "
                f"Começo do corpo: {str(dados)[:TRECHO]}"
            )
        return [{**item, 'lista': lista} for lista, itens in dados.items() for item in itens or []]
