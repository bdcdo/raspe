"""Texto integral e relações dos atos do portal de normas da Receita Federal.

Duas tabelas, que se cruzam com ``receita.normas()`` pelo id do ato:

- ``receita.normas_textos()``: o texto de cada ato, original, compilado e anotado;
- ``receita.normas_relacoes()``: os atos que cada ato altera ou revoga, e os que o alteram ou revogam.

Exemplo:
    >>> import raspe
    >>> receita = raspe.scraper("receita")
    >>> atos = receita.normas(pesquisa="drawback", ano=2020)
    >>> textos = receita.normas_textos(id_ato=list(atos["id"]))
    >>> relacoes = receita.normas_relacoes(id_ato=list(atos["id"]))
"""

import base64
from abc import abstractmethod
from typing import Any

import requests
from bs4 import BeautifulSoup

from ..api_scraper import APIScraper, Rota
from ..exceptions import APIError
from ..schemas.receita_atos import InputReceitaPorAto, OutputReceitaRelacoes, OutputReceitaTextos
from ..utils import texto_exibido
from .receita import _data_iso

# idTipoArquivo dos anexos em HTML (.htm e .html), os únicos cujo conteúdo é texto.
_ANEXOS_HTML = (4, 5)


def _texto(html: str | None) -> str:
    """Texto de um trecho de HTML do portal, com o espaço em branco normalizado."""
    if not html or not ('<' in html or '&' in html):
        return " ".join((html or "").split())
    return texto_exibido(BeautifulSoup(html, 'html.parser'))


def _texto_do_anexo(conteudo: str) -> str:
    """Texto de um anexo em HTML, que o portal manda em base64."""
    soup = BeautifulSoup(base64.b64decode(conteudo).decode('utf-8', 'replace'), 'html.parser')
    for oculto in soup(['title', 'xml']):
        oculto.decompose()
    for celula in soup(['td', 'th', 'tr']):
        # Sem isso, o texto de células vizinhas sairia colado.
        celula.insert_after(' ')
    return texto_exibido(soup)


def _texto_do_segmento(segmento: dict[str, Any]) -> str:
    """O que a página do portal mostra de um dispositivo, sem as anotações.

    Args:
        segmento: Item de ``ementas`` ou ``outrosSegmentos``.

    Returns:
        str: O texto; no anexo que não é HTML, o nome do arquivo.
    """
    texto = _texto(segmento['textoIntegra'])
    anexo = segmento['arquivoBinario'] or {}
    if not anexo.get('idTipoArquivo'):
        return texto
    if anexo['idTipoArquivo'] not in _ANEXOS_HTML:
        # Aqui textoIntegra às vezes traz o texto extraído do arquivo, que a página não mostra.
        return _texto(anexo['nomeArquivoBinario']) or texto
    tabela = _texto_do_anexo(anexo['arquivoBinario'] or '')
    # textoIntegra é o texto que antecede a tabela ("Art. 1º") ou, quando longo, uma cópia dela.
    return tabela if 2 * len(texto) >= len(tabela) > 0 else f"{texto} {tabela}".strip()


def _anotacoes(ancoras: list[dict[str, Any]] | None) -> list[str]:
    return [_texto(ancora['texto']) for ancora in ancoras or []]


def _linhas(textos: list[str]) -> str:
    return "\n".join(texto for texto in textos if texto)


class _ScraperReceitaPorAto(APIScraper):
    """Base das tabelas por ato: a API devolve cada ato inteiro, sem paginação."""

    api_raiz = "https://normasinternet2.receita.fazenda.gov.br/api/consulta-externa/ato"
    schema_entrada = InputReceitaPorAto

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        # O portal monta os atos longos na hora: a IN SRF 79/2000 (id 14331) levou mais de cinco minutos.
        self.timeout = (10, 120)

    def _levantar_se_recusada(self, r0: requests.Response) -> None:
        """Explica o 403, que o portal manda sem corpo; os demais erros seguem a regra comum.

        Args:
            r0: Resposta do portal.

        Raises:
            APIError: Se o status for de erro (400 ou mais).
        """
        if r0.status_code == 403:
            raise APIError(
                f"{self.nome_buscador}: o portal não abre {self._url} (HTTP 403). O ato não existe ou essa "
                "consulta não está liberada para ele.",
                status_code=r0.status_code,
                response_text=r0.text,
            )
        super()._levantar_se_recusada(r0)

    def _itens(self, corpo: Any) -> list[dict[str, Any]]:
        """Os registros de um ato, de :meth:`_linhas_do_ato`.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um dicionário por linha.

        Raises:
            APIError: Se faltar um campo esperado; a API mudou de formato.
        """
        try:
            return self._linhas_do_ato(corpo)
        except KeyError as e:
            raise APIError(f"{self.nome_buscador}: a resposta de {self._url} não traz o campo {e}.") from e

    @abstractmethod
    def _linhas_do_ato(self, corpo: dict[str, Any]) -> list[dict[str, Any]]:
        """As linhas de um ato, já com os nomes das colunas."""
        ...


class ScraperReceitaTextos(_ScraperReceitaPorAto):
    """Texto integral dos atos (``/{id}/visao/multivigente``), uma linha por ato.

    Regras do portal, vistas ao vivo em 2026-12-23:

    - A visão multivigente traz todas as redações de cada dispositivo. ``original``
      marca as da visão original do portal (iguais em 38 de 38 atos alterados), e
      ``compilado``, as da visão vigente, menos os dispositivos revogados, que ela
      mostra riscados. Por isso um pedido só dá os três textos.
    - Parte dos atos (5% de 2.500 sorteados) só tem a visão original. O portal
      responde 406 à multivigente, e o raspador pede a original, que vem marcada
      como ``exclusiva`` e sem distinguir redações: os três textos saem iguais, fora as anotações.
    - Anexo em HTML vem dentro da resposta, em base64. De PDF, Word e ODT vem só o nome.
    - Id que não existe responde 403 sem corpo.
    """

    nome = "RECEITA_TEXTOS"
    schema_saida = OutputReceitaTextos
    rotas = {'id_ato': Rota("/{id}/visao/multivigente")}

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Pede a visão multivigente e, se o ato não a tiver (406), a original.

        Args:
            query_atual: Parâmetros da requisição.

        Returns:
            requests.Response: Resposta do portal.
        """
        resposta = super()._set_r(query_atual)
        if resposta.status_code == 406:
            self._url = self._url.replace("/multivigente", "/original")
            resposta = super()._set_r(query_atual)
        return resposta

    def _linhas_do_ato(self, corpo: dict[str, Any]) -> list[dict[str, Any]]:
        """Monta a linha do ato: os dados da publicação e os três textos.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Um item só.
        """
        ementas, outros = (
            # ``omitir`` esconde da página o dispositivo, em qualquer visão.
            [(s, _texto_do_segmento(s)) for s in corpo[parte] or [] if not s['omitir']]
            for parte in ('ementas', 'outrosSegmentos')
        )

        def redacao(marca: str) -> str:
            return _linhas([t for s, t in ementas + outros if s[marca] or corpo['ehVisaoExclusiva']])

        def anotados(segmentos: list[tuple[dict[str, Any], str]]) -> list[str]:
            return [
                linha for s, t in segmentos
                for linha in (t, *_anotacoes(s['ancorasOrigem']), *_anotacoes(s['ancorasDestino']))
            ]

        do_ato = _anotacoes(corpo['ancorasNoAto']) + _anotacoes(corpo['historico'])
        return [{
            'titulo': _texto(corpo['epigrafeCompleta']),
            'publicacao': _texto(corpo['dadosPublicacao']),
            'data_publicacao': corpo['dataPublicacao'],
            'data_vigencia_inicio': corpo['dataVigenciaInicio'],
            'vigente': corpo['vigente'],
            'texto_original': redacao('original'),
            'texto_compilado': redacao('compilado'),
            'texto_anotado': _linhas([*anotados(ementas), *do_ato, *anotados(outros)]),
        }]


class ScraperReceitaRelacoes(_ScraperReceitaPorAto):
    """Relações entre atos (``/{id}/visao-relacional``), uma linha por relação.

    Regras do portal, vistas ao vivo em 2026-12-23:

    - ``impactosPoloAtivo`` traz os atos que alteram o ato pedido, e
      ``impactosPoloPassivo``, os que ele altera.
    - O ato que só tem a visão original (ver :class:`ScraperReceitaTextos`)
      responde 406: não tem relações registradas e sai sem linhas.
    - Cada relação aparece nos dois atos, uma vez como feita e outra como
      sofrida. Quem pede os dois recebe duas linhas.
    - A data em que a relação passou a valer falta em quatro de cada cinco.
    """

    nome = "RECEITA_RELACOES"
    schema_saida = OutputReceitaRelacoes
    rotas = {'id_ato': Rota("/{id}/visao-relacional")}

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Diz se há relações a ler.

        Args:
            r0: Resposta do portal.

        Returns:
            int: 1, ou 0 se o ato não tiver relações nem visão relacional (406).

        Raises:
            APIError: Se o portal recusar o pedido.
        """
        return 0 if r0.status_code == 406 else super()._find_n_pags(r0)

    def _linhas_do_ato(self, corpo: dict[str, Any]) -> list[dict[str, Any]]:
        """Junta as relações feitas e sofridas numa lista só.

        Args:
            corpo: Resposta decodificada.

        Returns:
            list[dict]: Uma relação por item.
        """
        return [
            {
                'direcao': direcao,
                'sigla': outro['sigla'],
                'relacao': outro['hint'],
                'id_outro_ato': outro['idAto'],
                'titulo_outro_ato': outro['epigrafeBase'],
                'data_outro_ato': _data_iso(outro['dataAtoDMY']),
                'data_publicacao_outro_ato': _data_iso(outro['dataPublicacaoDMY']),
                'data_vigencia': (
                    _data_iso(outro['dataVigenciaPrimeiraAnotacao']) if outro['dataVigenciaPrimeiraAnotacao'] else None
                ),
            }
            for direcao, polo in (('feita', 'impactosPoloPassivo'), ('sofrida', 'impactosPoloAtivo'))
            for outro in corpo[polo]
        ]
