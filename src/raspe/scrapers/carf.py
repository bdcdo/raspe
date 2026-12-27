"""Acórdãos do CARF (Conselho Administrativo de Recursos Fiscais) e o inteiro teor deles.

Consulta a API JSON que o próprio portal (``https://acordaos.economia.gov.br``) usa. A base
cobre também os antigos Conselhos de Contribuintes e a Câmara Superior de Recursos Fiscais.

Exemplo:
    >>> import raspe
    >>> df = raspe.carf().raspar(pesquisa='"stock options"', data_fim="2023-04-20")
    >>> pdfs = raspe.carf_inteiro_teor().raspar(arquivo_pdf=list(df["arquivo_pdf"].dropna()))
"""

import struct
import warnings
from typing import Any, Literal

import pandas as pd
import requests

from ..api_scraper import APIScraper, Rota
from ..base_scraper import BaseScraper
from ..corpo_json import TRECHO, exigir_json, ler_json
from ..exceptions import APIError, ValidationError
from ..schemas.base import sem_caixa_nem_acento
from ..schemas.carf import InputCarf, InputCarfInteiroTeor, OutputCarf, OutputCarfInteiroTeor
from ..utils import montar_busca, nivel_de_pilha_fora_do_pacote

URL_PORTAL = "https://acordaos.economia.gov.br"

_SIM_NAO = {"S": True, "N": False}


def _periodo(inicio: str | None, fim: str | None) -> dict[str, str]:
    """O filtro de data da API, só com as pontas que vieram."""
    return {ponta: dia for ponta, dia in (('de', inicio), ('ate', fim)) if dia and dia.strip()}


def _aparado(texto: str | None) -> str | None:
    """O texto sem espaço nas pontas; o vazio vira nulo."""
    return (texto or "").strip() or None


class _RecusaDoCarf(BaseScraper):
    """A leitura do erro da API do portal, igual na busca e nos PDFs."""

    def _motivo_da_recusa(self, r0: requests.Response) -> str:
        """O motivo, que a API do CARF dá em ``erro``; fora desse formato, o começo do corpo.

        Args:
            r0: Resposta de erro.

        Returns:
            str: O motivo.
        """
        try:
            erro = r0.json()['erro']
            detalhes = [f"{d['campo']}: {d['motivo']}" for d in erro.get('detalhes') or []]
            return "; ".join([erro['mensagem'], *detalhes])
        except (ValueError, KeyError, TypeError, AttributeError):
            return r0.text[:TRECHO]


class ScraperCarf(_RecusaDoCarf):
    """Raspador dos acórdãos do CARF.

    Regras da API, vistas ao vivo em 2026-12-27, com 590.562 acórdãos na base:

    - ``pesquisa`` procura no inteiro teor, na ementa e nos demais campos, e segue os operadores
      do portal. ``OR`` funciona, só em maiúsculas: até 20/04/2023, ``"stock options"`` dá 152
      acórdãos, ``"opção de compra de ações"`` dá 224, os dois juntos dão 129, e um ``OR`` outro,
      247 (152 + 224 - 129). Em minúsculas, ``or`` é uma palavra a mais, que o acórdão precisa ter.
    - Palavras soltas têm de aparecer todas. Aspas curvas não valem como aspas: ``“compra de ações”``
      dá 47.096 acórdãos, contra 1.320 com aspas retas; o raspador as troca. Aspas ou parênteses sem
      fechar e operador sem termo são descartados sem erro (``stock AND`` busca só ``stock``), e o
      raspador os recusa.
    - ``AND`` e ``OR`` misturados sem parênteses perdem um lado do ``OR``: ``stock AND options OR
      drawback`` dá 260 acórdãos, e só ``stock AND options``, 257. O raspador põe os parênteses.
    - ``texto_decisao`` segue as mesmas regras: em 2021, ``“negar provimento”`` dá 16.538 acórdãos com
      aspas curvas e 13.757 com retas.
    - Dos 590.562 acórdãos, 48.933 não têm data de publicação plausível (de 1927 até hoje), e 33.806,
      data de sessão. O filtro de data, ano ou mês os deixa de fora, e o raspador avisa.
    - A página tem no máximo 100 acórdãos (284 KB, 0,4 s), e a busca entrega os 20 mil primeiros.
    - A ordem das páginas é estável também sem texto: 595 acórdãos em 6 páginas, nenhum repetido.
    - A exportação devolve até 100 mil num pedido só (acima disso, o portal recusa e diz a contagem),
      com os mesmos valores (conferidos em 100 acórdãos), mas sem o ``id`` e sem o nome do PDF, e
      exige o período da sessão. Cerca de 34 mil
      acórdãos têm data de sessão errada ou ausente e ficam fora dela em qualquer período plausível.
      Por isso ela é opcional (``exportacao=True``), e não o caminho padrão. O raspador a pede
      em JSON: no CSV, a ementa e a decisão perdem as quebras de linha.
    - O filtro de câmara, turma e relator é exato, e o mesmo nome aparece em várias grafias (quatro
      para Maria Helena Cotta Cardozo, uma delas com espaço no fim). O raspador acha todas nas
      sugestões do portal, num pedido a mais por filtro, e busca por todas. As sugestões param em
      20 nomes, o que só corta pedidos genéricos (``maria``).
    """

    schema_entrada = InputCarf
    schema_saida = OutputCarf

    # O máximo da API.
    ITENS_POR_PAGINA = 100
    MAX_RESULTADOS = 20_000
    MAX_SUGESTOES = 20
    # Um ano inteiro (35.696 acórdãos) levou 18 s, contra 0,4 s de uma página.
    TIMEOUT_DA_EXPORTACAO = (10, 120)

    def __init__(self, debug: bool = True):
        super().__init__("CARF", debug)
        self.session.headers.update({"Accept": "application/json"})
        self._api_base = f"{URL_PORTAL}/api/busca"
        self._type = 'JSON'
        self._query_page_name = 'pagina'
        self._api_method = 'POST'
        # Sugestões já pedidas, por campo e nome.
        self._sugestoes: dict[tuple[str, str], list[str]] = {}
        # Acórdãos que a busca em curso deve trazer, de _find_n_pags.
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

    def _grafias_do_portal(self, campo: str, valor: str) -> list[str]:
        """Acha, nas sugestões do portal, todas as grafias de uma câmara, turma ou relator.

        Args:
            campo: ``camara``, ``turma`` ou ``relator``, o nome do parâmetro e do campo na API.
            valor: Nome pedido; vazio não filtra.

        Returns:
            list[str]: As grafias do portal que só diferem em caixa, acentos e espaço nas pontas.

        Warns:
            UserWarning: Se o portal cortou a lista de sugestões, em que podem faltar grafias.

        Raises:
            ValidationError: Se o portal não tiver o nome, com as sugestões dele.
            APIError: Se o portal recusar o pedido ou responder sem as sugestões.
            RateLimitError: Se o rate limit (429) persistir após todas as tentativas.
            requests.RequestException: Se a requisição falhar com erro de rede.
        """
        if not valor:
            return []
        if (campo, valor) not in self._sugestoes:
            resposta = self._com_retry(lambda: self.session.post(
                f"{URL_PORTAL}/api/sugestoes", json={'campo': campo, 'termo': valor}, timeout=self.timeout
            ))
            self._levantar_se_recusada(resposta)
            corpo = exigir_json(resposta, self.nome_buscador)
            try:
                self._sugestoes[campo, valor] = [item['valor'] for item in corpo['sugestoes']]
            except (KeyError, TypeError) as e:
                raise APIError(
                    f"{self.nome_buscador}: a resposta do portal não traz as sugestões de '{campo}'",
                    status_code=resposta.status_code,
                    response_text=resposta.text,
                ) from e
        sugestoes = self._sugestoes[campo, valor]
        cortada = len(sugestoes) >= self.MAX_SUGESTOES
        procurado = sem_caixa_nem_acento(valor)
        grafias = [s for s in sugestoes if sem_caixa_nem_acento(s) == procurado]
        if not grafias:
            problema = f"não está entre os {len(sugestoes)} nomes que o portal do CARF sugere" if cortada else (
                "não existe no portal do CARF"
            )
            dica = f" Nomes parecidos: {sugestoes[:5]}." if sugestoes else ""
            raise ValidationError(
                f"{type(self).__name__}.raspar(): '{campo}' {valor!r} {problema}; "
                f"o filtro pede o nome inteiro.{dica}"
            )
        if cortada:
            warnings.warn(
                f"{self.nome_buscador}: o portal só sugere {self.MAX_SUGESTOES} nomes, e pode haver outras grafias de "
                f"'{campo}' {valor!r} fora da busca, que usou {grafias}.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return grafias

    def _set_query_base(self, **kwargs) -> dict[str, Any]:
        """Monta o corpo da consulta à API.

        Args:
            **kwargs: Parâmetros já validados; as datas chegam em YYYY-MM-DD.

        Returns:
            dict: Corpo comum a todas as páginas. ``formato`` só vai na exportação.

        Raises:
            ValidationError: Se a câmara, a turma ou o relator não existir no portal.
        """
        filtros = {
            'processo': [kwargs['processo']],
            'decisao': [kwargs['acordao']],
            'secao': [kwargs['secao']],
            'camara': self._grafias_do_portal('camara', kwargs['camara']),
            'turma': self._grafias_do_portal('turma', kwargs['turma']),
            'relator': self._grafias_do_portal('relator', kwargs['relator']),
            'decisao_texto': [montar_busca(kwargs['texto_decisao'])],
            'ano_sessao': [str(kwargs['ano_sessao'] or '')],
            'ano_publicacao': [str(kwargs['ano_publicacao'] or '')],
            'anomes_publicacao': [kwargs['mes_publicacao']],
        }
        datas = {
            'dt_publicacao': _periodo(kwargs['data_inicio'], kwargs['data_fim']),
            'dt_sessao': _periodo(kwargs['data_sessao_inicio'], kwargs['data_sessao_fim']),
        }
        exportacao = kwargs['exportacao']
        corpo = {
            'texto': montar_busca(kwargs['pesquisa']),
            'filtros': {campo: valores for campo, valores in filtros.items() if any(valores)},
            'datas': {campo: periodo for campo, periodo in datas.items() if periodo},
            'formato': 'json' if exportacao else None,
            'tamanho': None if exportacao else self.ITENS_POR_PAGINA,
        }
        return {campo: valor for campo, valor in corpo.items() if valor}

    def _set_query_atual(self, query_real: dict[str, Any], pag: int) -> dict[str, Any]:
        """Põe o número da página, que a exportação não tem.

        Args:
            query_real: Corpo de :meth:`_set_query_base`.
            pag: Página, a partir de 1.

        Returns:
            dict: O corpo da requisição.
        """
        return dict(query_real) if 'formato' in query_real else super()._set_query_atual(query_real, pag)

    def _set_r(self, query_atual: dict[str, Any]) -> requests.Response:
        """Envia a consulta como JSON, à busca ou à exportação.

        Args:
            query_atual: Corpo da consulta.

        Returns:
            requests.Response: Resposta da API.
        """
        if 'formato' in query_atual:
            return self.session.post(
                f"{URL_PORTAL}/api/exportar", json=query_atual, timeout=self.TIMEOUT_DA_EXPORTACAO
            )
        return self.session.post(self.api_base, json=query_atual, timeout=self.timeout)

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Conta as páginas pelo total que a API informa; a exportação é uma só.

        Args:
            r0: Resposta da página 1, ou da exportação.

        Returns:
            int: Número de páginas (0 sem resultados).

        Raises:
            APIError: Se a API recusar a consulta ou responder sem a contagem.
        """
        self._levantar_se_recusada(r0)
        corpo = exigir_json(r0, self.nome_buscador)
        total = corpo.get('total') if isinstance(corpo, dict) else None
        if not isinstance(total, int):
            raise APIError(
                f"{self.nome_buscador}: resposta da API sem a contagem de resultados ('total')",
                status_code=r0.status_code,
                response_text=r0.text,
            )
        if not total:
            self._avisar_se_parcial(corpo)
        if 'pagina' not in corpo:
            self._esperados = total
            return min(total, 1)
        self._esperados = min(total, self.MAX_RESULTADOS)
        return self._paginas_para(
            total, self.ITENS_POR_PAGINA, self.MAX_RESULTADOS, "por período, ou use exportacao=True"
        )

    def _avisar_se_parcial(self, corpo: dict[str, Any]) -> None:
        """Avisa se a API marcou a resposta como parcial."""
        if corpo.get('parcial'):
            warnings.warn(
                f"{self.nome_buscador}: o portal avisou que a resposta é parcial, e o resultado pode estar "
                "incompleto. Rode a busca de novo.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> Any:
        """Grava a página, e avisa se a API a marcou como parcial."""
        corpo = super()._gravar_pagina(r, arquivo)
        self._avisar_se_parcial(corpo)
        return corpo

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Coleta a busca, tira o acórdão que voltou noutra página e confere a contagem.

        Args:
            **kwargs: Parâmetros já validados, com um termo só.

        Returns:
            pd.DataFrame: Um acórdão por linha.

        Warns:
            UserWarning: Se a busca inteira trouxer mais ou menos acórdãos do que o portal informou:
                a base mudou durante a coleta, e as páginas se deslocaram.
        """
        df = super()._coletar(**kwargs)
        if not kwargs['exportacao']:
            # Fora de coluna_id, porque o id é nulo em todas as linhas da exportação.
            df = df.drop_duplicates(subset='id', ignore_index=True)
        if kwargs['paginas'] is None and len(df) != self._esperados:
            warnings.warn(
                f"{self.nome_buscador}: o portal informou {self._esperados} acórdãos, e vieram {len(df)}. A base "
                "pode ter mudado durante a coleta, ou uma página não pôde ser lida; rode de novo para conferir.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
        return df

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa que o filtro de data deixa de fora os acórdãos sem a data, que o portal não conta.

        Args:
            resultado: O que :meth:`raspar` vai devolver.
            parametros: Os parâmetros validados.
        """
        filtros = {
            "publicação": ('data_inicio', 'data_fim', 'ano_publicacao', 'mes_publicacao'),
            "sessão": ('data_sessao_inicio', 'data_sessao_fim', 'ano_sessao'),
        }
        datas = [data for data, nomes in filtros.items() if any(str(parametros[nome] or '').strip() for nome in nomes)]
        if datas:
            warnings.warn(
                f"{self.nome_buscador}: a busca filtra pela data de {' e pela de '.join(datas)}, e os acórdãos que o "
                "portal cadastrou sem ela, ou com ela errada, ficaram de fora (em dezembro de 2026, 8% da base sem a "
                "de publicação e 6% sem a de sessão). Para achá-los, busque sem o filtro de data e veja as linhas "
                "com 'data_publicacao' ou 'data_sessao' nula ou de um ano impossível.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _parse_page(self, path: str) -> pd.DataFrame:
        """Lê uma página da busca, ou a exportação, um acórdão por linha.

        Args:
            path: Caminho do arquivo JSON salvo.

        Returns:
            pd.DataFrame: DataFrame com as colunas de ``self.colunas``.

        Raises:
            KeyError: Se um acórdão vier sem um campo esperado. A API mudou de formato,
                e :meth:`_parse_data` leva o erro a quem chamou.
        """
        registros = []
        for item in ler_json(path)['resultados']:
            # Só a exportação vem sem o id e o nome do PDF.
            arquivo = item['arquivo_pdf'] if 'id' in item else None
            registros.append({
                'id': item.get('id'),
                'processo': item['processo'],
                'acordao': item['decisao'],
                'secao': _aparado(item['secao']),
                'camara': _aparado(item['camara']),
                'turma': _aparado(item['turma']),
                'relator': _aparado(item['relator']),
                'data_sessao': item['dt_sessao'],
                'data_publicacao': item['dt_publicacao'],
                'ementa': _aparado(item['ementa']),
                'decisao': _aparado(item['decisao_texto']),
                'texto_indexado': _SIM_NAO.get(item['arquivo_indexado']),
                'sem_conteudo': _SIM_NAO.get(item['sem_conteudo']),
                'arquivo_pdf': arquivo,
                'url_pdf': f"{URL_PORTAL}/documentos/{arquivo}" if arquivo else None,
            })
        df = pd.DataFrame(registros, columns=self.colunas)
        return df.astype({'texto_indexado': 'boolean', 'sem_conteudo': 'boolean'})


# Início de um arquivo do COPY binário do PostgreSQL.
_ASSINATURA_PGCOPY = b"PGCOPY\n\xff\r\n\x00"


def _tirar_do_pgcopy(corpo: bytes) -> bytes:
    """Tira o PDF do COPY binário do PostgreSQL em que o portal o entrega.

    O arquivo tem a assinatura, 4 bytes de opções, 4 com o tamanho da extensão, a extensão, e uma
    linha de uma coluna: 2 bytes com o número de colunas, 4 com o tamanho do valor e o valor.

    Args:
        corpo: Corpo da resposta.

    Returns:
        bytes: O valor da coluna; o corpo como veio, se não estiver nesse formato; vazio, se vier cortado.
    """
    if not corpo.startswith(_ASSINATURA_PGCOPY):
        return corpo
    extensao = len(_ASSINATURA_PGCOPY) + 4
    try:
        inicio = extensao + 4 + struct.unpack_from(">I", corpo, extensao)[0]
        _, tamanho = struct.unpack_from(">hi", corpo, inicio)
    except struct.error:
        return b""
    valor = corpo[inicio + 6:inicio + 6 + tamanho]
    return valor if len(valor) == tamanho else b""


class ScraperCarfInteiroTeor(_RecusaDoCarf, APIScraper):
    """PDF do inteiro teor de acórdãos do CARF (``/documentos/{arquivo}``), uma linha por arquivo.

    Regras do portal, vistas ao vivo em 2026-12-27:

    - O arquivo vem como o COPY binário do PostgreSQL, com o PDF dentro, e não como PDF, embora o
      ``Content-Type`` diga PDF (4 de 4, de acórdãos de 2005 a 2024). ``conteudo`` traz só o PDF.
    - O arquivo que não existe responde 404, e a linha sai com ``conteudo`` nulo e um aviso.
    """

    nome = "CARF_INTEIRO_TEOR"
    api_raiz = URL_PORTAL
    schema_entrada = InputCarfInteiroTeor
    schema_saida = OutputCarfInteiroTeor
    rotas = {'arquivo_pdf': Rota("/documentos/{id}")}

    def __init__(self, debug: bool = True):
        super().__init__(debug)
        self.session.headers.update({"Accept": "application/pdf"})
        self.sleep_time = 1

    @property
    def type(self) -> Literal['JSON', 'HTML']:
        # A resposta não é JSON: a página vai gravada como .html, o outro tipo que a base conhece.
        return 'HTML'

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Um arquivo, ou nenhum se o portal não o tiver (404).

        Args:
            r0: Resposta do portal.

        Returns:
            int: 1 ou 0.

        Raises:
            APIError: Se o portal recusar o pedido ou responder com algo que não é o PDF.
        """
        if r0.status_code == 404:
            return 0
        self._levantar_se_recusada(r0)
        # Os leitores de PDF aceitam o cabeçalho em qualquer ponto dos primeiros 1.024 bytes.
        if b"%PDF-" not in _tirar_do_pgcopy(r0.content)[:1024]:
            raise APIError(
                f"{self.nome_buscador}: a resposta de {self._url} não é um PDF inteiro ({len(r0.content)} bytes), "
                f"e a coleta parou. Começo do corpo: {r0.content[:60]!r}",
                status_code=r0.status_code,
            )
        return 1

    def _coletar(self, **kwargs: Any) -> pd.DataFrame:
        """Coleta um PDF; o que o portal não tem dá a linha com ``conteudo`` nulo.

        Args:
            **kwargs: Parâmetros já validados, com um arquivo só.

        Returns:
            pd.DataFrame: Uma linha.
        """
        df = super()._coletar(**kwargs)
        if not df.empty:
            return df
        return self._com_ids(pd.DataFrame([dict.fromkeys(self.colunas)]), kwargs)

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa dos arquivos que o portal não tem.

        Args:
            resultado: O resultado, já conferido.
            parametros: Os parâmetros validados.

        Warns:
            UserWarning: Se algum arquivo respondeu 404.
        """
        faltando = resultado.loc[resultado['conteudo'].isna(), 'arquivo_pdf'].tolist()
        if faltando:
            warnings.warn(
                f"{self.nome_buscador}: o portal não tem {len(faltando)} de {len(resultado)} arquivos, que saem com "
                f"'conteudo' nulo: {faltando[:5]}{'...' if len(faltando) > 5 else ''}",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava os bytes da resposta, sem decodificar."""
        with open(arquivo, "wb") as pagina:
            pagina.write(r.content)

    def _parse_page(self, path: str) -> pd.DataFrame:
        """O PDF inteiro numa linha, fora do invólucro."""
        with open(path, "rb") as arquivo:
            conteudo = _tirar_do_pgcopy(arquivo.read())
        return pd.DataFrame({'conteudo': [conteudo]}, columns=self.colunas)
