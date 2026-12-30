"""Busca de proposições do site da Câmara dos Deputados, que procura também no inteiro teor.

Consulta a rota JSON que a própria busca do site (``https://www.camara.leg.br/busca-portal``) usa. Ela
não é documentada e pode mudar. A API oficial, de ``camara.proposicoes()``, procura só na ementa e
nas palavras-chave.

Exemplo:
    >>> import raspe
    >>> camara = raspe.scraper("camara")
    >>> df = camara.proposicoes_busca(pesquisa='"jogos de azar"', sigla_tipo="PL", ano=2019)
    >>> df[["titulo", "situacao", "encontrado_em"]].head()
"""

import re
import warnings
from typing import Any, Literal

import pandas as pd
import requests

from ..base_scraper import BaseScraper
from ..corpo_json import TRECHO, exigir_json, ler_json
from ..exceptions import APIError
from ..schemas.camara_proposicoes_busca import InputCamaraProposicoesBusca, OutputCamaraProposicoesBusca
from ..utils import API_CAMARA, montar_busca, nivel_de_pilha_fora_do_pacote

_SIM_NAO = {"Sim": True, "Não": False}
# Campo do destaque na resposta -> como a coluna ``encontrado_em`` o chama.
_CAMPOS_DO_DESTAQUE = {'ementa': 'ementa', 'indexacao': 'palavras_chave', 'inteiroTeor': 'inteiro_teor'}
# Uma frase entre aspas ou um caractere que a sintaxe do site leria como operador.
_FRASE_OU_OPERADOR = re.compile(r'"[^"]*"|[\\/:\[\]{}^~!?]')


def _escapar(busca: str) -> str:
    """Faz valer como texto os caracteres que o site lê como operador (a barra de ``11.340/2006``).

    Dentro das aspas, só a barra invertida é operador.
    """
    return _FRASE_OU_OPERADOR.sub(
        lambda achado: achado[0].replace("\\", "\\\\") if achado[0].startswith('"') else f"\\{achado[0]}", busca
    )


def _minuto(data: str | None) -> str | None:
    """A data até o minuto, como a API oficial a dá; a vazia vira nula."""
    return data[:16] if data else None


class ScraperCamaraProposicoesBusca(BaseScraper):
    """Raspador da busca de proposições do site da Câmara.

    Regras do site, vistas ao vivo em 2026-12-27:

    - A busca lê o inteiro teor, a ementa e as palavras-chave: ``aborto`` nos PLs de 01/02/2019 a
      31/01/2023 dá 110, contra 32 na API oficial, todos entre os 110.
    - Palavras soltas têm de aparecer todas. ``OR``, ``NOT``, ``-termo``, ``termo*`` e aspas
      funcionam. O site junta o filtro de tipo ao texto sem parênteses, e o ``OR`` perde um lado
      (``jogos OR azar`` dá 390 PLs; entre parênteses, 2.193): o raspador põe os parênteses.
    - Barra, dois-pontos, colchetes e interrogação são operadores: ``lei 11.340/2006`` dá erro 400, e
      ``loteria?``, 21 dos 88 PLs de 2015. O raspador os escapa.
    - O firewall do site recusa (403) alguns textos com parênteses, como ``(jogos OR azar) -bingo``;
      ``-bingo (jogos OR azar)`` passa.
    - A página aceita até 1.000 itens (parâmetro ``size``; ``itensPorPagina`` é ignorado), e a busca
      entrega os 10 mil primeiros. Mil PLs pesam 10 MB e levam de 9 a 12 s; 500 PECs, 13 MB e 3 s.
      Numa busca com seis termos em ``OR``, a página de 500 levou 12 s.
    - A ordem por data é estável: os 2.244 PLs de ``loteria`` vieram sem repetição, na mesma ordem em
      páginas de 100 e de 1.000.
    - ``ano`` é o da identificação da proposição, que pode não ser o de apresentação.
    """

    schema_entrada = InputCamaraProposicoesBusca
    schema_saida = OutputCamaraProposicoesBusca
    coluna_id = 'id'
    unidade = "proposições"

    ITENS_POR_PAGINA = 500
    MAX_RESULTADOS = 10_000

    def __init__(self, debug: bool = True):
        super().__init__("CAMARA_PROPOSICOES_BUSCA", debug)
        self.session.headers.update({"Accept": "application/json"})
        self.timeout = (10, 60)

    @property
    def api_base(self) -> str:
        return "https://www.camara.leg.br/api/v1/busca/proposicoes/_search"

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return 'JSON'

    @property
    def query_page_name(self) -> str:
        return 'pagina'

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return 'POST'

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta o corpo da consulta.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            dict: Corpo comum a todas as páginas.
        """
        busca = _escapar(montar_busca(kwargs['pesquisa'], ligacao=" "))
        filtros = {
            'tiposDeProposicao': kwargs['sigla_tipo'],
            'ano': kwargs['ano'],
            'dataInicial': (kwargs['data_inicio'] or "").strip(),
            'dataFinal': (kwargs['data_fim'] or "").strip(),
        }
        return {
            'q': f"({busca})" if busca else "",
            'order': 'data',
            'size': self.ITENS_POR_PAGINA,
            **{nome: valor for nome, valor in filtros.items() if valor},
        }

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Envia a consulta como JSON."""
        return self.session.post(self.api_base, json=query_atual, timeout=self.timeout)

    def _request_with_retry(self, query: dict[str, Any], max_retries: int | None = None) -> requests.Response:
        """Pede uma página e confere, em todas, a recusa e o aviso de busca parcial.

        Raises:
            APIError: Se o site recusar a consulta, ou se a resposta não for um objeto JSON.
        """
        r = super()._request_with_retry(query, max_retries)
        self._levantar_se_recusada(r)
        corpo = exigir_json(r, self.nome_buscador)
        if not isinstance(corpo, dict):
            raise APIError(
                f"{self._metodo}: a resposta do site não é um objeto JSON",
                status_code=r.status_code,
                response_text=r.text,
            )
        self._avisar_se_parcial(corpo)
        return r

    def _motivo_da_recusa(self, r0: requests.Response) -> str:
        """O começo do corpo do erro; no 403, o que costuma causá-lo."""
        if r0.status_code == 403:
            return (
                "o firewall do site da Câmara recusou o pedido. Ele costuma recusar textos com parênteses seguidos de "
                "negação: ponha a negação no começo ('-bingo (jogos OR azar)') ou divida a busca. Se uma busca "
                "simples também falhar, o bloqueio não é do texto."
            )
        return r0.text[:TRECHO]

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo total que o site informa.

        Args:
            r0: Resposta da página 1.

        Returns:
            int: Número de páginas (0 sem resultados).

        Raises:
            APIError: Se o site responder sem a contagem.
        """
        try:
            total = int(exigir_json(r0, self.nome_buscador)['hits']['total']['value'])
        except (KeyError, TypeError, ValueError) as e:
            raise APIError(
                f"{self._metodo}: resposta do site sem a contagem de resultados ('hits.total.value')",
                status_code=r0.status_code,
                response_text=r0.text,
            ) from e
        self._total_esperado = min(total, self.MAX_RESULTADOS)
        return self._paginas_para(total, self.ITENS_POR_PAGINA, self.MAX_RESULTADOS, "por período, ano ou tipo")

    def _avisar_se_parcial(self, corpo: dict[str, Any]) -> None:
        """Avisa se a busca do site estourou o tempo ou falhou em parte da base."""
        if corpo.get('timed_out') or (corpo.get('_shards') or {}).get('failed'):
            warnings.warn(
                f"{self._metodo}: o site avisou que não procurou na base inteira, e o resultado pode estar "
                "incompleto. Rode a busca de novo.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página da busca, uma proposição por linha.

        Args:
            path: Caminho do arquivo JSON salvo.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            ScraperError: Se nenhuma proposição da página puder ser lida.

        Warns:
            UserWarning: Se parte das proposições não puder ser lida (ver :meth:`_conferir_itens`).
        """
        registros: list[dict[str, Any]] = []
        erros: list[Exception] = []
        for item in ler_json(path)['hits']['hits']:
            try:
                registros.append(self._ler_item(item))
            except (AttributeError, KeyError, TypeError, ValueError) as e:
                self.logger.warning(f"Erro ao processar proposição em {path}: {e!r}")
                erros.append(e)
        self._conferir_itens(path, erros, len(registros))
        return pd.DataFrame(registros, columns=self.colunas).astype({'em_tramitacao': 'boolean'})

    @staticmethod
    def _ler_item(item: dict[str, Any]) -> dict[str, Any]:
        """Uma proposição da resposta, com os nomes de coluna do schema.

        O site omite os campos que a proposição não tem; os lidos com colchetes, que a identificam, são obrigatórios.
        """
        fonte = item['_source']
        destaque = item.get('highlight') or {}
        campos = {campo.split(".")[0] for campo in destaque}
        # "inteiroTeor.exact", o destaque do termo sem flexão, repete as passagens com outro corte.
        trechos = destaque.get('inteiroTeor') or destaque.get('inteiroTeor.exact') or []
        return {
            'id': int(fonte['id']),
            'uri': f"{API_CAMARA}/proposicoes/{fonte['id']}",
            'sigla_tipo': fonte['siglaProposicao'],
            'cod_tipo': fonte['codTipoProposicao'],
            'numero': fonte['numero'],
            'ano': fonte['ano'],
            'ementa': fonte['ementa'],
            'data_apresentacao': _minuto(fonte['dataApresentacao']),
            'titulo': fonte['titulo'],
            'explicacao_ementa': (fonte.get('explicacaoEmenta') or "").strip() or None,
            'palavras_chave': (fonte.get('indexacao') or "").strip() or None,
            'temas': fonte.get('temaPortal') or [],
            'situacao': fonte.get('situacaoAtual') or None,
            'tipo_situacao': fonte.get('tipoSituacaoProposicao') or None,
            'em_tramitacao': _SIM_NAO.get(fonte.get('emTramitacao')),
            'data_ultima_tramitacao': _minuto(fonte.get('dataDaUltimaTramitacao')),
            'apreciacao': fonte.get('txtApreciacao') or None,
            'regime': fonte.get('txtRegime') or None,
            'autores': [
                {
                    'id': autor.get('ideCadastro'),
                    'nome': autor['nome'],
                    'tipo': autor.get('tipoAutor'),
                    'sigla_partido': autor.get('siglaPartido'),
                    'sigla_uf': autor.get('siglaUF'),
                }
                for autor in fonte.get('autores') or []
            ],
            'relatores': [
                {
                    'id': relator.get('ideCadastro'),
                    'nome': relator['nomeRelator'],
                    'sigla_partido': relator.get('partidoRelator'),
                    'sigla_uf': relator.get('ufRelator'),
                    'comissao': relator.get('siglaComissaoRelator'),
                    'data_inicio': _minuto(relator.get('dataInicioRelator')),
                }
                for relator in fonte.get('relatores') or []
            ],
            'encontrado_em': [nome for campo, nome in _CAMPOS_DO_DESTAQUE.items() if campo in campos],
            'trechos': [re.sub(r"</?span[^>]*>", "", trecho) for trecho in trechos],
            'url_inteiro_teor': (
                f"https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor={fonte['codArquivoTeor']}"
                if fonte.get('codArquivoTeor') else None
            ),
        }
