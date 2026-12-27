"""Raspador dos atos decisórios da Receita Federal: acórdãos das DRJ e outros.

Consulta a pesquisa de ementas de ``https://atosdecisorios.receita.fazenda.gov.br``, com os
acórdãos das Delegacias de Julgamento (DRJ), das câmaras e turmas recursais e do CEJUL, as
decisões e as soluções de consulta e de divergência.

Exemplo:
    >>> import raspe
    >>> df = raspe.drj().raspar(pesquisa='"stock options"', data_fim="2023-04-18")
    >>> df[["unidade", "numero", "data_ato", "ementa"]].head()
"""

import re
import warnings
from typing import Any, Literal

import pandas as pd
import requests
from bs4 import BeautifulSoup, Tag

from ..base_scraper import BaseScraper
from ..corpo_json import TRECHO
from ..exceptions import APIError, RateLimitError, ScraperError, ValidationError
from ..html_scraper import HTMLScraper
from ..schemas.base import sem_caixa_nem_acento, sugestao_parecida
from ..schemas.drj import InputDRJ, OutputDRJ
from ..utils import montar_busca, nivel_de_pilha_fora_do_pacote, texto_exibido
from .receita import _data_do_portal, _data_iso

_FORM = "formPrincipal"
_LISTA = f"{_FORM}:list"
_BOTAO = f"{_FORM}:btnPesq"
_PAINEL_CAPTCHA = f"{_FORM}:captchaPanel"

# A resposta parcial do JSF traz cada pedaço da página num <update>, com o HTML num CDATA.
_UPDATE = re.compile(r'<update id="([^"]*)"><!\[CDATA\[(.*?)\]\]></update>', re.DOTALL)
_TOTAL = re.compile(r'"totalRecords":\s*(\d+)')


class _SessaoVencida(ScraperError):
    """O portal descartou a sessão do formulário; abrir outro resolve."""


def _pedacos(resposta: str) -> dict[str, str]:
    """Os pedaços de HTML de uma resposta parcial do JSF, pelo id do elemento."""
    return dict(_UPDATE.findall(resposta))


class ScraperDRJ(HTMLScraper, BaseScraper):
    """Raspador dos atos decisórios da Receita Federal.

    Regras do portal (um formulário JSF com PrimeFaces), vistas ao vivo em 2026-12-27:

    - A página do formulário traz o estado da sessão (``ViewState``) e as opções dos filtros, e serve
      a várias buscas da mesma sessão. O raspador envia o formulário como o navegador faz, e não
      precisa de navegador.
    - Sem ``charset=UTF-8`` no cabeçalho, o portal lê o acento errado e responde zero atos, sem erro:
      ``"previdência privada"`` tem 13.651.
    - Com um campo inválido (``numero="36.883"``), o portal manda uma mensagem e repete a lista da
      busca anterior da sessão. Por isso qualquer mensagem vira ``ScraperError``.
    - Para o portal, palavras soltas se somam (OU): ``stock options`` dá 237 atos, os mesmos de
      ``stock``, e ``imposto de renda``, 1.380.881, contra 622.560 com ``AND``. O raspador liga as
      palavras com ``AND``, como a maioria dos portais; quem quer qualquer uma escreve ``OR``.
    - ``AND`` e ``OR`` misturados sem parênteses perdem um lado do ``OR``: ``stock AND options OR
      drawback`` dá 234, e só ``drawback``, 1.293. O raspador põe os parênteses.
    - A busca que o portal não entende dá zero atos, sem erro: aspas ou parênteses sem fechar,
      operador sem termo e ``: [ ] { }`` fora das aspas. A parte só com negação dá zero (``-stock``)
      ou é descartada (``stock OR (NOT options)`` dá os 237 de ``stock``). O raspador recusa todas.
    - As aspas curvas não valem como aspas, e o raspador as troca por retas.
    - Os acentos e as maiúsculas não mudam o resultado.
    - A tabela do site tem 100 atos por página, com a ementa inteira, mas o pedido de página aceita
      outro tamanho: 1.000 atos vieram em 0,3 s (1,5 MB). O raspador junta o clique em pesquisar e o
      pedido da página 1 num envio só, e a busca de até 1.000 atos sai em dois pedidos.
    - O começo da página tem de ser múltiplo do tamanho dela. Fora disso, o portal pula atos sem
      avisar: do ato 100 em diante, em páginas de 1.000, 697 atos viraram 597.
    - Abrir um ato da lista pede captcha ("Informe um valor para o captcha."). O raspador não o
      abre, e o inteiro teor fica de fora. A lista não pediu captcha em nenhuma das buscas; se
      passar a pedir, a coleta para com ``RateLimitError``.
    - ``"stock options"`` até 18/04/2023 dá 168 atos com aspas e 171 sem.
    - Os dígitos do texto pesquisado também procuram o número do ato, mesmo entre aspas ou colados a
      letras: ``termoinexistentexyz123`` trouxe os 126 atos de número 123.
    """

    schema_entrada = InputDRJ
    schema_saida = OutputDRJ
    coluna_id = 'id'

    ATOS_POR_PAGINA = 1000
    # Com ``paginas``, a página é a do site: o tamanho dela faz parte do que o usuário pede.
    ATOS_POR_PAGINA_PEDIDA = 100

    def __init__(self, debug: bool = True):
        super().__init__("DRJ", debug)
        self._api_base = "https://atosdecisorios.receita.fazenda.gov.br/consultaweb/index.jsf"
        self._type = 'HTML'
        self._query_page_name = f"{_LISTA}_first"
        self._api_method = 'POST'
        self._por_pagina = self.ATOS_POR_PAGINA
        # Página do formulário da sessão em curso, com o estado dela e as opções dos filtros.
        self._formulario: BeautifulSoup | None = None
        # Atos que a busca em curso deve trazer, de _find_n_pags.
        self._esperados = 0

    @property
    def api_base(self) -> str:
        return self._api_base

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        return self._type

    @property
    def query_page_name(self) -> str:
        return self._query_page_name

    @property
    def api_method(self) -> Literal['GET', 'POST']:
        return self._api_method

    def _abrir_formulario(self) -> BeautifulSoup:
        """Baixa a página do formulário, com o estado da sessão e as opções dos filtros.

        Returns:
            BeautifulSoup: A página.

        Raises:
            ScraperError: Se a página não for a do formulário (manutenção, acesso recusado).
            requests.RequestException: Se a requisição falhar com erro de rede.
        """
        resposta = self._com_retry(lambda: self.session.get(self.api_base, timeout=self.timeout))
        soup = self.soup_it(resposta.text)
        if resposta.status_code >= 400 or soup.find('input', attrs={'name': 'javax.faces.ViewState'}) is None:
            raise APIError(
                f"{self.nome_buscador}: o portal não abriu o formulário de pesquisa (HTTP {resposta.status_code}). "
                f"Começo do corpo: {resposta.text[:TRECHO]!r}",
                status_code=resposta.status_code,
                response_text=resposta.text,
            )
        return soup

    def _valor_da_opcao(self, formulario: BeautifulSoup, filtro: str, campo: str, pedido: str) -> str:
        """Acha o valor que o formulário manda para uma opção de filtro, pelo nome ou pela sigla.

        A sigla vem antes do nome nas unidades (``DRJ08 - Delegacia...``) e depois dele nos
        assuntos (``Imposto sobre a Renda de Pessoa Física - IRPF``).

        Args:
            formulario: Página do formulário.
            filtro: Nome do parâmetro de ``raspar()``.
            campo: Nome do campo no formulário, sem o prefixo.
            pedido: Nome ou sigla, sem diferenciar maiúsculas nem acentos; vazio não filtra.

        Returns:
            str: O valor da opção; vazio sem ``pedido``.

        Raises:
            ValidationError: Se nenhuma opção tiver o nome ou a sigla, ou se mais de uma tiver.
        """
        if not pedido:
            return ""
        nomes: dict[str, str] = {}
        valores: dict[str, set[str]] = {}
        for opcao in formulario.find_all('input', attrs={'name': f"{_FORM}:{campo}"}):
            rotulo = opcao.find_next('label')
            nome = rotulo.get_text(strip=True) if rotulo else ""
            for chave in (nome, nome.split(" - ")[0], nome.split(" - ")[-1]):
                nomes.setdefault(sem_caixa_nem_acento(chave), chave)
                valores.setdefault(sem_caixa_nem_acento(chave), set()).add(str(opcao['value']))
        procurado = sem_caixa_nem_acento(pedido)
        achados = valores.get(procurado, set())
        if len(achados) != 1:
            problema = "serve a mais de uma opção do portal" if achados else "não existe no portal"
            raise ValidationError(
                f"{type(self).__name__}.raspar(): '{filtro}' {pedido!r} {problema}"
                f"{'' if achados else sugestao_parecida(procurado, nomes)}. "
                f"As opções estão no formulário de {self.api_base}"
            )
        return achados.pop()

    def _pedir_pagina_1(self, **kwargs) -> tuple[dict[str, Any], requests.Response, int]:
        """Faz a busca com o formulário já aberto e, se a sessão dele venceu, abre outro e a repete.

        Args:
            **kwargs: Parâmetros já validados, com um termo só.

        Returns:
            tuple: O que :meth:`BaseScraper._pedir_pagina_1` devolve.

        Raises:
            ScraperError: Os erros de :meth:`_set_query_base` e de :meth:`_find_n_pags`.
            requests.RequestException: Se a requisição falhar com erro de rede.
        """
        reaproveitado = self._formulario is not None
        try:
            return super()._pedir_pagina_1(**kwargs)
        except _SessaoVencida:
            if not reaproveitado:
                raise
            self.logger.debug("Sessão vencida, abrindo outro formulário")
            self._formulario = None
            return super()._pedir_pagina_1(**kwargs)

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Preenche o formulário, que é aberto na primeira busca e serve às seguintes.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            dict: Campos do formulário, comuns a todas as páginas.

        Raises:
            ValidationError: Se o tipo, a unidade ou o assunto não existir no portal.
            ScraperError: Os erros de :meth:`_abrir_formulario`.
            requests.RequestException: Idem.
        """
        self._por_pagina = self.ATOS_POR_PAGINA if kwargs['paginas'] is None else self.ATOS_POR_PAGINA_PEDIDA
        if self._formulario is None:
            self._formulario = self._abrir_formulario()
        campos = {
            'inpTextoPesquisavel': montar_busca(kwargs['pesquisa'], so_negacao=False),
            'numeroAto': kwargs['numero'],
            'dataAtoInicial_input': _data_do_portal(kwargs['data_inicio']),
            'dataAtoFinal_input': _data_do_portal(kwargs['data_fim']),
            'anoAto': str(kwargs['ano'] or ''),
            'selectTipoAto': self._valor_da_opcao(self._formulario, 'tipo', 'selectTipoAto', kwargs['tipo']),
            'selectUnidade': self._valor_da_opcao(self._formulario, 'unidade', 'selectUnidade', kwargs['unidade']),
            'selectAssunto': self._valor_da_opcao(self._formulario, 'assunto', 'selectAssunto', kwargs['assunto']),
        }
        return {
            _FORM: _FORM,
            **{f"{_FORM}:{campo}": valor for campo, valor in campos.items() if valor},
            'javax.faces.partial.ajax': 'true',
            'javax.faces.ViewState': self._formulario.select('input[name="javax.faces.ViewState"]')[0]['value'],
        }

    def _set_query_atual(self, query_real: dict[str, Any], pag: int) -> dict[str, Any]:
        """Pede uma página da tabela; a página 1 leva também o clique em pesquisar, que faz a busca.

        Args:
            query_real: Campos de :meth:`_set_query_base`.
            pag: Página, a partir de 1.

        Returns:
            dict: Os campos da requisição.
        """
        campos = {
            **query_real,
            # O portal conta pelo primeiro ato da página: 0, 1000, 2000...
            self.query_page_name: str((pag - 1) * self._por_pagina),
            'javax.faces.source': _LISTA,
            'javax.faces.partial.execute': _LISTA,
            'javax.faces.partial.render': f"{_LISTA} {_PAINEL_CAPTCHA}",
            'javax.faces.behavior.event': 'page',
            'javax.faces.partial.event': 'page',
            _LISTA: _LISTA,
            f"{_LISTA}_pagination": 'true',
            f"{_LISTA}_rows": str(self._por_pagina),
            f"{_LISTA}_encodeFeature": 'true',
        }
        if pag == 1:
            campos.update({'javax.faces.partial.execute': '@all', _BOTAO: _BOTAO})
        return campos

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Envia o formulário em UTF-8, como pedido parcial, que devolve só os pedaços que mudam.

        Args:
            query_atual: Campos da requisição.

        Returns:
            requests.Response: Resposta do portal.
        """
        return self.session.post(
            self.api_base, data=query_atual, timeout=self.timeout,
            headers={
                'Faces-Request': 'partial/ajax',
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            },
        )

    def _lista(self, resposta: requests.Response) -> str:
        """O HTML da tabela de atos de uma resposta, depois de conferir que ela veio.

        Args:
            resposta: Resposta da busca ou do pedido de página.

        Returns:
            str: As linhas da tabela.

        Raises:
            RateLimitError: Se o portal pedir captcha: a busca com vários termos para ali.
            ScraperError: Se o portal recusar a busca com uma mensagem.
            APIError: Se a resposta for de erro ou não trouxer a tabela (manutenção, por exemplo).
        """
        pedacos = _pedacos(resposta.text) if resposta.status_code < 400 else {}
        mensagens = self.soup_it(pedacos.get(f"{_FORM}:messages", "")).get_text(" ", strip=True)
        painel = self.soup_it(pedacos.get(_PAINEL_CAPTCHA, "")).find(id=_PAINEL_CAPTCHA)
        if "captcha" in mensagens.lower() or (isinstance(painel, Tag) and painel.contents):
            raise RateLimitError(
                f"{self.nome_buscador}: o portal pediu captcha, que o raspe não resolve, e a coleta parou. "
                "Espere antes de tentar de novo."
            )
        if mensagens:
            erro = _SessaoVencida if "sessão expirada" in mensagens.lower() else ScraperError
            raise erro(f"{self.nome_buscador}: o portal recusou a busca: {mensagens}")
        if _LISTA not in pedacos:
            if "ViewExpiredException" in resposta.text:
                raise _SessaoVencida(f"{self.nome_buscador}: o portal descartou a sessão do formulário.")
            raise APIError(
                f"{self.nome_buscador}: a resposta do portal não traz a lista de atos (HTTP {resposta.status_code}). "
                f"Começo do corpo: {resposta.text[:TRECHO]!r}",
                status_code=resposta.status_code,
                response_text=resposta.text,
            )
        return pedacos[_LISTA]

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo total de atos, que o portal manda no fim da resposta.

        Args:
            r0: Resposta da busca.

        Returns:
            int: Número de páginas (0 sem resultados).

        Raises:
            ScraperError: Se o portal pedir captcha ou a resposta não trouxer a contagem.
        """
        self._lista(r0)
        total = _TOTAL.search(r0.text)
        if total is None:
            raise ScraperError(f"{self.nome_buscador}: a resposta do portal não traz a contagem de atos.")
        self._esperados = int(total[1])
        return self._paginas_para(self._esperados, self._por_pagina)

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava a página, depois de conferir que ela traz a tabela."""
        self._lista(r)
        super()._gravar_pagina(r, arquivo)

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a busca e confere se vieram todos os atos que o portal contou.

        Args:
            **kwargs: Parâmetros já validados, com um termo só.

        Returns:
            pd.DataFrame: Um ato por linha.

        Warns:
            UserWarning: Se a busca inteira trouxer mais ou menos atos do que o portal informou.
        """
        df = super()._coletar(**kwargs)
        if kwargs['paginas'] is None and len(df) != self._esperados:
            warnings.warn(
                f"{self.nome_buscador}: o portal informou {self._esperados} atos, e vieram {len(df)}. A base pode "
                "ter mudado durante a coleta; rode a busca de novo para conferir.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return df

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página de resultados, um ato por linha.

        Args:
            path: Caminho da resposta parcial salva.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            ScraperError: Se nenhum ato da página puder ser lido.

        Warns:
            UserWarning: Se parte dos atos não puder ser lida.
        """
        with open(path, encoding="utf-8") as arquivo:
            lista = _pedacos(arquivo.read())[_LISTA]
        # O portal escreve a quebra de linha das ementas novas como </br>, que o parser descartaria.
        soup = self.soup_it(lista.replace("</br>", "<br>"))
        registros: list[dict[str, Any]] = []
        erros: list[Exception] = []
        for linha in soup.select('tr[data-rk]'):
            try:
                registros.append(self._parse_ato(linha))
            except Exception as e:
                self.logger.warning(f"Erro ao ler um ato em {path}: {e}")
                erros.append(e)
        self._conferir_itens(path, erros, len(registros))
        return pd.DataFrame(registros, columns=self.colunas)

    def _parse_ato(self, linha: Tag) -> dict[str, Any]:
        """Lê uma linha da tabela.

        Args:
            linha: O ``<tr>`` do ato.

        Returns:
            dict: As colunas do ato.

        Raises:
            ValueError: Se a linha não tiver as cinco colunas ou a data não estiver em DD/MM/YYYY.
        """
        # recursive=False: a ementa pode ter uma tabela dentro.
        tipo, unidade, numero, data, ementa = [texto_exibido(td) for td in linha.find_all('td', recursive=False)]
        return {
            'id': int(str(linha['data-rk'])),
            'tipo': tipo,
            'unidade': unidade,
            'numero': numero,
            'data_ato': _data_iso(data),
            'ementa': ementa,
        }
