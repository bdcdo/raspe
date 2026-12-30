"""Inteiro teor das proposições da Câmara dos Deputados, em arquivo.

Baixa o arquivo do endereço que a API de Dados Abertos dá em ``url_inteiro_teor``.

Exemplo:
    >>> import raspe
    >>> camara = raspe.scraper("camara", pasta="textos")
    >>> textos = camara.proposicoes_inteiro_teor(id_proposicao=[2239462, 2190788])
    >>> textos[["id_proposicao", "situacao", "formato"]]
"""

import html
import os
import re
import warnings
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from ..api_scraper import DocumentoPorId, Rota
from ..corpo_json import exigir_json
from ..exceptions import APIError
from ..schemas.camara_proposicoes_inteiro_teor import (
    InputCamaraProposicoesInteiroTeor,
    OutputCamaraProposicoesInteiroTeor,
)
from ..utils import API_CAMARA, nivel_de_pilha_fora_do_pacote

# Começo do arquivo -> formato. O DOC é um contêiner OLE2.
_FORMATOS = {b"%PDF-": "pdf", b"PK\x03\x04": "zip", b"\xd0\xcf\x11\xe0": "doc", b"{\\rtf": "rtf"}
_REDIRECIONA_AO_DIARIO = re.compile(
    rb"""http-equiv=["']?refresh["']?[^>]*?url=(https?://imagem\.camara\.(?:gov|leg)\.br/[^"'>]+)""", re.IGNORECASE
)
_NAO_ENCONTRADO = "Inteiro teor não encontrado".encode()


def _formato(corpo: bytes) -> str | None:
    """O formato do arquivo, pelos primeiros bytes; ``None`` se não é um dos conhecidos."""
    formato = next((nome for comeco, nome in _FORMATOS.items() if corpo.startswith(comeco)), None)
    if formato == "zip" and b"word/document.xml" in corpo:
        return "docx"
    # Os leitores de PDF aceitam o cabeçalho em qualquer ponto dos primeiros 1.024 bytes.
    return formato or ("pdf" if b"%PDF-" in corpo[:1024] else None)


def _ler_resposta(corpo: bytes) -> dict[str, Any] | None:
    """A linha do que o site respondeu; ``None`` se não é nenhuma das respostas conhecidas."""
    if formato := _formato(corpo):
        return {'situacao': 'arquivo', 'formato': formato, 'conteudo': corpo}
    if diario := _REDIRECIONA_AO_DIARIO.search(corpo):
        return {'situacao': 'diario', 'url_diario': html.unescape(diario[1].decode("utf-8", "replace"))}
    return {'situacao': 'nao_encontrado'} if _NAO_ENCONTRADO in corpo else None


class ScraperCamaraProposicoesInteiroTeor(DocumentoPorId):
    """Arquivo do inteiro teor das proposições, uma linha por proposição ou endereço.

    Regras do site, vistas ao vivo em 2026-12-27:

    - Até o começo de abril de 2002, o endereço não leva ao arquivo, e sim, com status 200, a um HTML de
      1,2 KB que redireciona ao Diário digitalizado, em ``imagem.camara.gov.br``. De 18/04/2002 em
      diante, 40 de 40 endereços levaram ao arquivo: 39 PDFs e um DOC, de 2006. A linha do Diário traz o
      endereço da página dele, que o raspador não baixa: o PDF é o da edição inteira do dia.
    - Com um segundo entre os pedidos, 32 arquivos seguidos (68 KB em média) vieram em 37 s, sem recusa.
    - O arquivo que o site não tem responde 200, com uma página que diz "Inteiro teor não encontrado".

    Args:
        pasta: Onde guardar as respostas, com o código do arquivo no nome (``1867127.pdf``), e o endereço de cada
            proposição pedida por id (``proposicao_2239462.txt``). O que já está nela não é pedido de novo, o que
            permite retomar uma coleta. Sem ela, nada é guardado entre chamadas.
        debug: Se True, ativa logs de depuração e mantém arquivos baixados.
    """

    nome = "CAMARA_PROPOSICOES_INTEIRO_TEOR"
    api_raiz = "https://www.camara.leg.br"
    schema_entrada = InputCamaraProposicoesInteiroTeor
    schema_saida = OutputCamaraProposicoesInteiroTeor
    rotas = {
        # Só declara o parâmetro: :meth:`_coletar` troca o id pelo endereço, que segue pela outra rota.
        'id_proposicao': Rota("/proposicoes/{id}"),
        'url_inteiro_teor': Rota(
            "/proposicoesWeb/prop_mostrarintegra?codteor={codteor}",
            padrao_id=r"https?://www\.camara\.(?:leg|gov)\.br/proposicoesWeb/prop_mostrarintegra[^?]*"
            r"\?(?:.*&)?codteor=(?P<codteor>\d+)(?:&.*)?",
        ),
    }

    def __init__(self, pasta: str | os.PathLike[str] | None = None, debug: bool = True):
        super().__init__(debug)
        self.session.headers.update({"Accept": "*/*"})
        self.sleep_time = 1
        self.pasta = None if pasta is None else Path(pasta).expanduser()

    def _coletar(self, **kwargs: Any) -> pd.DataFrame:
        """Coleta um inteiro teor, da pasta ou do site.

        Args:
            **kwargs: Parâmetros já validados, com um id ou um endereço só.

        Returns:
            pd.DataFrame: Uma linha.

        Raises:
            ScraperError: Se a API ou o site recusar o pedido, ou se a resposta não for um arquivo conhecido.
            requests.RequestException: Se o pedido falhar com erro de rede.
        """
        id_proposicao, url = kwargs['id_proposicao'], kwargs['url_inteiro_teor']
        if id_proposicao is not None:
            url = self._endereco(id_proposicao)
        if url is None:
            df = pd.DataFrame([{'situacao': 'sem_endereco'}], columns=self.colunas)
        elif (guardado := self._guardado(url)) is not None:
            df = guardado
        else:
            df = super()._coletar(id_proposicao=None, url_inteiro_teor=url)
        return self._com_ids(df, {'id_proposicao': id_proposicao, 'url_inteiro_teor': url})

    def _endereco(self, id_proposicao: int) -> str | None:
        """O endereço do inteiro teor, da pasta ou dos detalhes da proposição na API; ``None`` se ela não o dá."""
        nome = f"proposicao_{id_proposicao}.txt"
        if self.pasta is not None and (self.pasta / nome).is_file():
            guardado = (self.pasta / nome).read_text(encoding="utf-8").strip()
            if self.rotas['url_inteiro_teor'].casar_id(guardado):
                return guardado
        resposta = self._com_retry(lambda: self.session.get(
            f"{API_CAMARA}/proposicoes/{id_proposicao}", headers={"Accept": "application/json"}, timeout=self.timeout
        ))
        self._levantar_se_recusada(resposta)
        try:
            url = exigir_json(resposta, self.nome_buscador)['dados']['urlInteiroTeor']
        except (KeyError, TypeError) as e:
            raise APIError(
                f"{self._metodo}: os detalhes da proposição {id_proposicao} vieram sem 'urlInteiroTeor'",
                status_code=resposta.status_code,
                response_text=resposta.text,
            ) from e
        if not url:
            return None
        self._codteor(url)  # recusa o endereço desconhecido antes de guardá-lo
        self._guardar(nome, url.encode())
        return str(url)

    def _codteor(self, url: str) -> str:
        """O código do arquivo no endereço.

        Raises:
            APIError: Se o endereço, que veio da API, não é o do inteiro teor.
        """
        grupos = self.rotas['url_inteiro_teor'].casar_id(url)
        if grupos is None:
            raise APIError(f"{self._metodo}: a API deu um endereço de inteiro teor desconhecido: {url!r}")
        return str(grupos['codteor'])

    def _guardado(self, url: str) -> pd.DataFrame | None:
        """A linha do que já está em ``pasta`` para o endereço; ``None`` se falta ou não pode ser lido."""
        if self.pasta is None:
            return None
        for formato in (*_FORMATOS.values(), "docx", "html"):
            caminho = self.pasta / f"{self._codteor(url)}.{formato}"
            if not caminho.is_file():
                continue
            try:
                return self._parse_page(str(caminho))
            except ValueError as e:
                self.logger.warning(f"{caminho} não pôde ser lido ({e}); pedindo de novo ao site")
        return None

    def _guardar(self, nome: str, corpo: bytes) -> None:
        """Grava um arquivo em ``pasta``, se há uma."""
        if self.pasta is None:
            return
        self.pasta.mkdir(parents=True, exist_ok=True)
        # A gravação interrompida não pode deixar um arquivo cortado com o nome final; o número do processo separa
        # duas coletas na mesma pasta.
        parcial = self.pasta / f"{nome}.{os.getpid()}.parcial"
        parcial.write_bytes(corpo)
        parcial.replace(self.pasta / nome)

    def _set_r(self, query_atual: Any) -> requests.Response:
        """Pede o arquivo e confere o tamanho, que o urllib3 1.x não confere: o corpo cortado passaria por inteiro.

        Raises:
            requests.exceptions.ChunkedEncodingError: Se o corpo veio de tamanho diferente do ``Content-Length``, o
                que leva a pedir de novo.
        """
        r = super()._set_r(query_atual)
        anunciado = r.headers.get("Content-Length")
        # Com Content-Encoding, o Content-Length conta o corpo comprimido.
        if anunciado and not r.headers.get("Content-Encoding") and len(r.content) != int(anunciado):
            raise requests.exceptions.ChunkedEncodingError(f"vieram {len(r.content)} de {anunciado} bytes")
        return r

    def _find_n_pags(self, r0: requests.Response) -> int:
        """Uma página: o arquivo, o redirecionamento ao Diário ou o aviso de que o arquivo não existe.

        Args:
            r0: Resposta do site.

        Returns:
            int: 1.

        Raises:
            APIError: Se o site recusar o pedido ou responder outra coisa (uma página de manutenção).
        """
        self._levantar_se_recusada(r0)
        corpo = r0.content
        if _ler_resposta(corpo) is None:
            raise APIError(
                f"{self._metodo}: a resposta de {self._url} não é um arquivo conhecido nem leva ao Diário "
                f"({len(corpo)} bytes). Começo do corpo: {corpo[:60]!r}",
                status_code=r0.status_code,
            )
        return 1

    def _gravar_pagina(self, r: requests.Response, arquivo: str) -> None:
        """Grava os bytes da resposta e, com ``pasta``, guarda-os nela; o que o site não achou não é guardado."""
        super()._gravar_pagina(r, arquivo)
        linha = _ler_resposta(r.content)
        if linha and linha['situacao'] != 'nao_encontrado':
            self._guardar(f"{self._codteor(self._url)}.{linha.get('formato', 'html')}", r.content)

    def _parse_page(self, path: str) -> pd.DataFrame:
        """A linha do inteiro teor, conforme o que o site respondeu.

        Raises:
            ValueError: Se a página não é nenhuma das respostas de :meth:`_find_n_pags`.
        """
        corpo = Path(path).read_bytes()
        linha = _ler_resposta(corpo)
        if linha is None:
            raise ValueError(f"a página não é um arquivo conhecido, nem leva ao Diário: {corpo[:60]!r}")
        return pd.DataFrame([linha], columns=self.colunas)

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa quantas linhas vieram sem o arquivo, e por quê.

        Args:
            resultado: O resultado, já conferido.
            parametros: Os parâmetros validados.

        Warns:
            UserWarning: Se alguma linha veio sem o arquivo.
        """
        faltando = resultado.loc[resultado['situacao'] != 'arquivo', 'situacao'].value_counts()
        if not faltando.empty:
            motivos = ", ".join(f"{quantos} {situacao!r}" for situacao, quantos in faltando.items())
            warnings.warn(
                f"{self._metodo}: {faltando.sum()} de {len(resultado)} linhas vieram sem o arquivo ({motivos}, "
                "na coluna 'situacao'). Os textos anteriores a abril de 2002 costumam estar só no Diário digitalizado, "
                "no endereço de 'url_diario'.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )
