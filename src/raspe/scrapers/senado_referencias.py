"""Listas de referência da API de Dados Abertos do Senado.

``raspe.senado_referencias()`` traz os tipos, siglas, classes e códigos que as demais
tabelas do Senado usam. Uma consulta por lista, sem paginação nem filtro.

Regras da API:

- As listas de ``processo/`` e de ``composicao/lideranca/`` são JSON (a resposta é a
  lista); as demais são XML convertido (``Lista* > coleção > item``).
- ``senador/partidos`` repete ``composicao/lista/partidos``, e
  ``plenario/legislatura/{data}`` traz a legislatura de uma data, uma linha de
  ``plenario/lista/legislaturas``: ficam fora.
- ``processo/entes`` é a maior lista (12 mil entes, 2,5 MB).

Example:
    >>> import raspe
    >>> siglas = raspe.senado_referencias().raspar(tabela="processo/siglas")
"""

from typing import Any

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_referencias import InputSenadoReferencias, OutputSenadoReferencias

#: Lista -> chaves até os itens: ``()`` na resposta que já é a lista (JSON).
REGISTROS: dict[str, tuple[str, ...]] = {
    "comissao/lista/tiposColegiado": ("*", "TiposColegiado", "TipoColegiado"),
    "composicao/lideranca/tipos": (),
    "composicao/lideranca/tipos-unidade": (),
    "composicao/lista/partidos": ("*", "Partidos", "Partido"),
    "composicao/lista/tiposCargo": ("*", "Cargos", "Cargo"),
    "legislacao/classes": ("*", "classes", "classe"),
    "legislacao/tiposNorma": ("*", "TiposDocumento", "TipoDocumento"),
    "legislacao/tiposPublicacao": ("*", "TiposAtoPublicacao", "TipoDocumento"),
    "legislacao/tiposVide": ("*", "TiposDeclaracao", "TipoDeclaracao"),
    "legislacao/tiposdeclaracao/detalhe": ("*", "TiposDeclaracaoDetalhe", "TipoDeclaracaoDetalhe"),
    "plenario/lista/legislaturas": ("*", "Legislaturas", "Legislatura"),
    "plenario/lista/tiposComparecimento": ("*", "TiposComparecimento", "TipoComparecimento"),
    "plenario/tiposSessao": ("*", "TiposSessao", "TipoSessao"),
    "processo/assuntos": (),
    "processo/classes": (),
    "processo/destinos": (),
    "processo/documento/tipos": (),
    "processo/documento/tipos-conteudo": (),
    "processo/entes": (),
    "processo/prazo/tipos": (),
    "processo/siglas": (),
    "processo/tipos-atualizacao": (),
    "processo/tipos-autor": (),
    "processo/tipos-decisao": (),
    "processo/tipos-situacao": (),
    "senador/lista/tiposUsoPalavra": ("*", "TiposUsoPalavra", "TipoUsoPalavra"),
}


class ScraperSenadoReferencias(SenadoAPIScraper):
    """Listas de referência do Senado (tipos, siglas, classes e códigos)."""

    nome = "SENADO_REFERENCIAS"
    schema_entrada = InputSenadoReferencias
    schema_saida = OutputSenadoReferencias
    listas = {"SessoesLegislativas": "SessaoLegislativa"}
    rotas = {'tabela': Rota("/{tabela}", padrao_id=r"(?P<tabela>[a-z]+(?:/[A-Za-z-]+)+)")}

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Acha os itens onde a lista pedida os põe e monta a consulta.

        Args:
            **kwargs: Parâmetros de uma consulta (uma lista só em ``tabela``).

        Returns:
            dict: Parâmetros da consulta (nenhum).
        """
        self.registros = REGISTROS[kwargs['tabela']]
        return super()._set_query_base(**kwargs)
