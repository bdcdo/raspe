"""Normas federais e catálogo de termos na API de Dados Abertos do Senado.

Três tabelas:

- ``raspe.senado_normas()``: a pesquisa de normas por tipo, número, ano ou dia da
  assinatura, uma norma por linha.
- ``raspe.senado_normas_detalhes()``: o detalhe de uma norma, pelo código (o ``id`` da
  pesquisa), pela URN ou por tipo, número e ano, com as publicações, as normas que ela
  altera e que a alteram, os dispositivos citados, a catalogação e as classes.
- ``raspe.senado_termos()``: o catálogo de termos que indexa as normas, por palavra ou
  tipo de termo.

Regras da API, vistas em 2026-12-24:

- A pesquisa não pagina: devolve todas as normas de uma vez (2.773 em 1967). Sem
  número, ano nem dia, a API devolve só o ano corrente, sem avisar: a tabela exige um
  deles. O dia só vai em YYYYMMDD. Os filtros de sequencial, reedição, letra de
  identificação e complemento ficam fora; a norma que só eles distinguem sai com as
  demais de mesmo tipo, número e ano. A pesquisa repete,
  idênticos, os atos internacionais com força de lei (4 de 8 em 2024), e a tabela tira a
  repetição pelo ``id``. Busca sem norma, tipo inexistente e norma inexistente no
  detalhe respondem 200 sem registro: a tabela sai vazia, também numa lista, sem aviso.
- O detalhe pelo caminho aceita o tipo com ou sem o sufixo (``LEI`` ou ``LEI-n``),
  sem diferenciar maiúsculas; a norma sem número vai por tipo, dia e sequencial
  (``AILEI/20240715/0``). As três rotas trazem o mesmo detalhe. O ato internacional
  não tem URN: ``url_documento`` termina em ``urn=``.
- As listas de dentro dos itens do detalhe (``itens`` de ``vides`` e ``edivs``,
  ``refs`` de ``disps``) ficam como a API as manda, embrulhadas.
- A palavra de ``pesquisa`` é procurada inteira nos termos, sem diferenciar
  maiúsculas nem acentos. ``tipo`` filtra sozinho ou junto com ela; sem nenhum dos dois
  vem o catálogo inteiro (cerca de 2 MB).
"""

from typing import Any

from ..api_scraper import Rota, SenadoAPIScraper
from ..exceptions import ValidationError
from ..schemas.senado_normas import (
    InputSenadoNormas,
    InputSenadoNormasDetalhes,
    InputSenadoTermos,
    OutputSenadoNormas,
    OutputSenadoNormasDetalhes,
    OutputSenadoTermos,
)


class ScraperSenadoNormas(SenadoAPIScraper):
    """Pesquisa de normas federais."""

    nome = "SENADO_NORMAS"
    schema_entrada = InputSenadoNormas
    schema_saida = OutputSenadoNormas
    registros = ("*", "documentos", "documento")
    coluna_id = "id"
    rotas = {
        None: Rota(
            "/legislacao/lista", filtros={"tipo": "tipo", "numero": "numero", "ano": "ano", "data": "data"},
            formato_data="%Y%m%d",
        )
    }

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida os parâmetros e exige número, ano ou dia.

        Raises:
            ValidationError: Se faltarem os três: a API devolveria só as normas do ano
                corrente, sem avisar que cortou o resultado.
        """
        kwargs = super()._validar_parametros(**kwargs)
        if all(kwargs.get(nome) is None for nome in ("numero", "ano", "data")):
            raise ValidationError(
                f"{type(self).__name__}.raspar() precisa de 'numero', 'ano' ou 'data': sem nenhum deles, a API "
                "devolve só as normas do ano corrente, sem avisar que cortou o resultado."
            )
        return kwargs


class ScraperSenadoNormasDetalhes(SenadoAPIScraper):
    """Detalhe de uma norma federal."""

    nome = "SENADO_NORMAS_DETALHES"
    schema_entrada = InputSenadoNormasDetalhes
    schema_saida = OutputSenadoNormasDetalhes
    registros = ("*", "documentos", "documento")
    sem_prefixo = ("identificacao",)
    listas = {
        "publicacoes": "publicacao",
        "vides": "vide",
        "edivs": "ediv",
        "disps": "disp",
        "catalogo": "frase",
        "indexacao": "frase",
        "classes": "classe",
    }
    listas_de_texto = frozenset({"catalogo", "indexacao", "classes"})
    rotas = {
        'codigo': Rota("/legislacao/{id}"),
        'urn': Rota("/legislacao/urn", filtros={"urn": "urn"}),
        'identificacao': Rota(
            "/legislacao/{tipo}/{numdata}/{anoseq}",
            padrao_id=r"(?P<tipo>[A-Za-z]+(?:-[A-Za-z]+)?)/(?P<numdata>\d+)/(?P<anoseq>\d+)",
        ),
    }


class ScraperSenadoTermos(SenadoAPIScraper):
    """Termos do catálogo que indexa as normas."""

    nome = "SENADO_TERMOS"
    schema_entrada = InputSenadoTermos
    schema_saida = OutputSenadoTermos
    registros = ("*", "TiposTermo", "TipoTermo")
    explodir = ("Termos", "Termo")
    rotas = {None: Rota("/legislacao/termos", filtros={"pesquisa": "termo", "tipo": "tipo"})}
