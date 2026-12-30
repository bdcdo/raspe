"""Teses e dissertações da BDTD (Biblioteca Digital Brasileira de Teses e Dissertações), do IBICT.

Exemplo:
    >>> import raspe
    >>> bdtd = raspe.scraper("bdtd")
    >>> df = bdtd.teses(pesquisa='"ensino jurídico"', campo="titulo", ano_inicio=2004, ano_fim=2014)
    >>> df[["tipo", "titulo", "autor", "ano", "instituicao", "link"]].head()
"""

import json
import re
from collections.abc import Iterable
from typing import Any, Literal

import pandas as pd
import requests

from ..base_scraper import BaseScraper
from ..corpo_json import exigir_json, ler_json
from ..schemas.bdtd import InputBDTD, OutputBDTD
from ..utils import montar_busca

_CAMPOS = {"todos": "AllFields", "titulo": "Title", "autor": "Author", "assunto": "Subject"}
_FORMATOS = {"Tese": "doctoralThesis", "Dissertação": "masterThesis"}
_TIPOS = {formato: tipo for tipo, formato in _FORMATOS.items()}

# Os nomes dos orientadores ficam em chaves que variam com o repositório (``dc.contributor.advisor1.fl_str_mv``,
# ``dc.contributor.advisor-co1.fl_str_mv``, ``dc.contributor.advisorco.pt_BR.fl_str_mv``). As que terminam em
# ID, Lattes ou ORCID trazem documentos deles, até CPF, e não casam.
_ORIENTADOR = re.compile(r"dc\.contributor\.advisor\d*\..+")
_COORIENTADOR = re.compile(r"dc\.contributor\.advisor-?co\d*\..+")
# Coluna -> chave de ``rawData`` com a lista de textos que ela junta.
_LISTAS = {
    "autor": "author", "programa": "dc.publisher.program.fl_str_mv", "assuntos": "topic", "idioma": "language",
}
# As demais chaves que viram coluna: o que não está aqui, nem casa com os orientadores, sai antes da leitura.
_LIDAS = {
    *_LISTAS.values(), "id", "format", "title", "publishDate", "instname_str", "instacron_str", "description", "url",
}


def _juntar(valores: Iterable[str] | None, separador: str = "; ") -> str | None:
    """Junta os textos não vazios, sem repetir; nulo se não sobra nenhum."""
    return separador.join(dict.fromkeys(texto for valor in valores or () if (texto := valor.strip()))) or None


def _nomes(dados: dict[str, Any], chave: re.Pattern[str]) -> str | None:
    """Junta os nomes de todas as chaves do registro que casam com ``chave``."""
    return _juntar(nome for campo in sorted(dados) if chave.fullmatch(campo) for nome in dados[campo] or ())


def _so_as_lidas(corpo: Any) -> Any:
    """Copia a resposta sem as chaves que o raspador não lê, entre elas as dos documentos."""
    if 'records' not in corpo:
        return corpo
    return {**corpo, 'records': [
        {**registro, 'rawData': {
            chave: valor for chave, valor in (registro.get('rawData') or {}).items()
            if chave in _LIDAS or _ORIENTADOR.fullmatch(chave) or _COORIENTADOR.fullmatch(chave)
        }}
        for registro in corpo.get('records', [])
    ]}


class ScraperBDTD(BaseScraper):
    """Raspador da busca da BDTD, pela API pública (VuFind) do IBICT.

    Regras da API, vistas ao vivo em 2026-12-28, com 1.159.416 trabalhos na base:

    - A busca lê os metadados, e não o texto do trabalho.
    - A página tem no máximo 100 trabalhos (``limit=150`` já dá erro 400), com 620 KB e 1,6 s. Não se achou teto na
      paginação: a página 1.001 de ``direito`` (122.979 trabalhos) veio cheia.
    - Palavras soltas têm de aparecer todas: ``ensino jurídico`` no título dá 201, como com ``AND``, e entre
      aspas, 147. Aspas curvas valem como retas. A aspa que não fecha é ignorada (201), e ``ensino AND`` dá erro
      502; o raspador recusa as duas.
    - ``AND`` e ``OR`` misturados sem parênteses viram outra busca: ``ensino AND jurídico OR drawback`` dá 55.422
      trabalhos, e ``(ensino AND jurídico) OR drawback``, 213. O raspador põe os parênteses.
    - O servidor responde 503 de vez em quando (sete de 25 consultas, uma a cada 2 s) e volta na seguinte: por
      isso são cinco tentativas, e não três.
    - A negação vale também sozinha: ``-jurídico`` no título traz o resto da base. A ordem se repete entre pedidos.
    - Só ``rawData`` traz o orientador, o programa e o nome da instituição. Ele traz também documentos de autores
      e orientadores, até CPF, que o raspador não lê nem grava.
    - Repositórios diferentes informam o mesmo trabalho com ids diferentes (nove pares de título e autor iguais
      nos 147 de ``"ensino jurídico"`` no título, seis deles com anos diferentes). O raspador não os junta.
    """

    schema_entrada = InputBDTD
    schema_saida = OutputBDTD
    coluna_id = 'id'
    unidade = "trabalhos"

    # O máximo da API.
    ITENS_POR_PAGINA = 100

    def __init__(self, debug: bool = True):
        super().__init__("BDTD", debug)
        self.session.headers.update({"Accept": "application/json"})
        self.max_retries = 5

    @property
    def api_base(self) -> str:
        return "https://bdtd.ibict.br/vufind/api/v1/search"

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return 'JSON'

    @property
    def query_page_name(self) -> str:
        return 'page'

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'GET'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        filtros = []
        if tipo := kwargs.get('tipo'):
            filtros.append(f'format:"{_FORMATOS[tipo]}"')
        inicio, fim = kwargs.get('ano_inicio'), kwargs.get('ano_fim')
        if inicio or fim:
            filtros.append(f'publishDate:"[{inicio or "*"} TO {fim or "*"}]"')
        return {
            'lookfor': montar_busca(kwargs.get('pesquisa') or ""),
            'type': _CAMPOS[kwargs['campo']],
            'limit': self.ITENS_POR_PAGINA,
            'field[]': 'rawData',
            **({'filter[]': filtros} if filtros else {}),
        }

    def _motivo_da_recusa(self, r0: requests.Response) -> Any:
        """O motivo, que a API dá em ``statusMessage``; fora desse formato, o corpo."""
        try:
            return r0.json()['statusMessage']
        except (ValueError, KeyError, TypeError):
            return r0.text

    def _find_n_pags(self, r0: requests.Response) -> int:
        self._levantar_se_recusada(r0)
        total = int(exigir_json(r0, self.nome_buscador)['resultCount'])
        self._total_esperado = total
        return self._paginas_para(total, self.ITENS_POR_PAGINA)

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> Any:
        """Grava só o que o raspador lê: os documentos de autores e orientadores não vão para o disco."""
        corpo = _so_as_lidas(exigir_json(r, self.nome_buscador))
        with open(arquivo, "w", encoding="utf-8") as f:
            json.dump(corpo, f, ensure_ascii=False)
        return corpo

    def _parse_page(self, path: str) -> pd.DataFrame:
        registros = []
        erros: list[Exception] = []
        for registro in ler_json(path).get('records', []):
            try:
                registros.append(self._parse_trabalho(registro['rawData']))
            except Exception as e:
                self.logger.warning(f"Erro lendo um trabalho em {path}: {e}")
                erros.append(e)
        self._conferir_itens(path, erros, len(registros))
        # Int64 guarda o ano como inteiro também na página em que falta algum.
        return pd.DataFrame(registros, columns=self.colunas).astype({'ano': "Int64"})

    def _parse_trabalho(self, dados: dict[str, Any]) -> dict[str, Any]:
        """Lê um registro de ``rawData``: textos soltos em umas chaves, listas em outras."""
        formato = dados['format'][0]
        links = list(dict.fromkeys(link for url in dados.get('url') or [] if (link := url.strip())))
        return {
            'id': dados['id'],
            'tipo': _TIPOS.get(formato, formato),
            'titulo': _juntar([dados.get('title') or ""]),
            'orientador': _nomes(dados, _ORIENTADOR),
            'coorientador': _nomes(dados, _COORIENTADOR),
            'ano': next((int(ano) for ano in dados.get('publishDate') or [] if re.fullmatch(r"\d{4}", ano)), None),
            'instituicao': dados.get('instname_str'),
            'sigla_instituicao': dados.get('instacron_str'),
            'resumo': _juntar([dados.get('description') or ""]),
            'link': links[0] if links else None,
            'outros_links': _juntar(links[1:], " "),
            **{coluna: _juntar(dados.get(chave)) for coluna, chave in _LISTAS.items()},
        }
