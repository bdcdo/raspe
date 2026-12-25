"""
Módulo com a classe abstrata base para todos os scrapers.

Este módulo fornece a classe AbstractScraper, que define a interface comum
e funcionalidades compartilhadas entre scrapers HTTP (BaseScraper) e
scrapers baseados em Selenium (SeleniumScraper).
"""

import glob
import logging
import os
import shutil
import sys
import tempfile
import warnings
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, ClassVar, Literal

import pandas as pd
from tqdm import tqdm

from raspe.exceptions import ScraperError
from raspe.schemas.base import InputBase, OutputRaiz, conferir_saida, validar_entrada
from raspe.utils import nivel_de_pilha_fora_do_pacote, normalizar_quebras_de_linha, validar_intervalo_datas

# Como dividir uma busca que passa do teto da fonte, no aviso de _avisar_teto.
_DICA_PADRAO = "por período, por exemplo"

# Parâmetros que trazem o termo buscado, para a coluna termo_busca (vale o primeiro dos kwargs).
_PARAMETROS_DO_TERMO = ('pesquisa', 'assunto', 'termo', 'q', 'query')

# Fora da classe porque, dentro dela, o nome 'type' é a propriedade abstrata
# declarada mais abaixo, e o pylint lê 'type[...]' como uso antes da definição.
_SchemaEntrada = type[InputBase] | None
_SchemaSaida = type[OutputRaiz] | None


class _HandlerRaspe(logging.StreamHandler):
    """Handler de console do raspe, no logger pai ``raspe``.

    Escreve sempre no ``sys.stderr`` do momento (como o ``logging.lastResort``),
    para a saída acompanhar trocas do ``stderr`` feitas depois da importação,
    como as do Jupyter e do ``capsys`` do pytest.
    """

    def __init__(self) -> None:
        super().__init__()
        self.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    def emit(self, record: logging.LogRecord) -> None:
        self.stream = sys.stderr
        super().emit(record)


def _configurar_logger_raspe() -> None:
    """Põe o handler de console no logger ``raspe``. Roda uma vez, na importação.

    O logger ``raspe`` não propaga para o root (evita linhas duplicadas quando o
    usuário configura o ``logging``) e começa em DEBUG, para o filtro ficar com
    cada instância (ver ``_LoggerDaInstancia``). Depois disso o raspe não mexe
    mais nele: ``logging.getLogger("raspe").setLevel(logging.WARNING)`` silencia
    todas as fontes, e outras mudanças do usuário também ficam.
    """
    raiz = logging.getLogger("raspe")
    raiz.addHandler(_HandlerRaspe())
    raiz.propagate = False
    if raiz.level == logging.NOTSET:
        raiz.setLevel(logging.DEBUG)


_configurar_logger_raspe()


class _LoggerDaInstancia(logging.LoggerAdapter[logging.Logger]):
    """Logger de uma instância de raspador, com nível próprio.

    As instâncias de uma fonte compartilham o logger ``raspe.<FONTE>``. O nível
    (DEBUG com ``debug=True``, INFO sem) fica no adaptador, então criar uma nova
    instância não muda o que as anteriores mostram. O resto da API de
    ``logging.Logger`` (``addHandler``, ``handlers``...) vai para o logger da fonte.

    Args:
        logger: Logger ``raspe.<FONTE>``, compartilhado pelas instâncias da fonte.
        nivel: Nível mínimo das mensagens desta instância.
    """

    def __init__(self, logger: logging.Logger, nivel: int):
        super().__init__(logger, {})
        self.level = nivel

    def __getattr__(self, nome: str) -> Any:
        return getattr(self.logger, nome)

    def isEnabledFor(self, level: int) -> bool:
        """Diz se uma mensagem de nível ``level`` sai por esta instância.

        Args:
            level: Nível da mensagem.

        Returns:
            bool: True se passa pelo nível da instância e pelo dos loggers pais.
        """
        return level >= self.level and self.logger.isEnabledFor(level)

    def getEffectiveLevel(self) -> int:
        """Nível efetivo: o mais alto entre o da instância e o dos loggers pais.

        Returns:
            int: Nível efetivo.
        """
        efetivo: int = self.logger.getEffectiveLevel()
        return max(self.level, efetivo)

    def setLevel(self, level: int | str) -> None:
        """Muda o nível só desta instância (o ``LoggerAdapter`` mudaria o logger compartilhado).

        Args:
            level: Nível, como ``logging.WARNING`` ou ``"WARNING"``.

        Raises:
            ValueError: Se ``level`` for um nome de nível desconhecido.
        """
        if isinstance(level, str):
            niveis = logging.getLevelNamesMapping()
            if level not in niveis:
                raise ValueError(f"Nível de log desconhecido: {level!r}")
            level = niveis[level]
        self.level = level


class AbstractScraper(ABC):
    """Classe abstrata base para todos os tipos de scrapers.

    Fornece funcionalidades comuns como logging, validação de parâmetros,
    gerenciamento de diretórios de download e parsing de dados.

    Subclasses:
        - BaseScraper: Para scrapers baseados em requisições HTTP (requests)
        - SeleniumScraper: Para scrapers baseados em automação de navegador

    Args:
        nome_buscador: Identificador único para a instância do scraper.
        debug: Se True, ativa logs de depuração e mantém arquivos baixados.

    Atributos:
        nome_buscador: Nome identificador do scraper.
        download_path: Diretório base para arquivos temporários. Por padrão, uma
            pasta do ``tempfile.mkdtemp()``, criada na primeira busca.
        debug: Flag para modo de depuração.
        exclude_cols_from_dedup: Colunas a excluir na deduplicação.
        logger: Logger da instância (``logging.LoggerAdapter`` sobre ``raspe.<nome_buscador>``),
            com nível próprio.

    Atributos de classe:
        colunas: Colunas do DataFrame que o scraper devolve. Uma busca sem
            resultados devolve um DataFrame vazio com estas colunas.
        schema_entrada: Schema pydantic dos parâmetros de ``raspar()``. Com ele,
            kwarg desconhecido levanta ``ValidationError`` e alias deprecado
            emite ``DeprecationWarning``. ``None`` mantém o comportamento antigo,
            sem validação dos nomes.
        schema_saida: Schema pydantic das colunas do DataFrame de ``raspar()``,
            conferido no fim de :meth:`raspar`. Com ele, ``colunas`` sai do
            schema (``OutputXx.colunas_da_fonte()``) e não precisa ser declarado.
    """

    colunas: ClassVar[list[str]] = []
    schema_entrada: ClassVar[_SchemaEntrada] = None
    schema_saida: ClassVar[_SchemaSaida] = None

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Tira ``colunas`` do ``schema_saida``, quando a subclasse não as declara."""
        super().__init_subclass__(**kwargs)
        if cls.schema_saida is not None and 'colunas' not in cls.__dict__:
            cls.colunas = cls.schema_saida.colunas_da_fonte()

    def __init__(self, nome_buscador: str, debug: bool = True):
        """Inicializa o AbstractScraper com configuração comum."""
        self.nome_buscador: str = nome_buscador
        self._download_path: str | None = None
        self._raiz_temporaria: str | None = None
        self.debug: bool = debug
        self.exclude_cols_from_dedup: list[str] = []

        self._start_logger()

    @property
    @abstractmethod
    def type(self) -> Literal['JSON', 'HTML', 'CSV']:
        """Tipo de arquivo de dados baixados ('JSON', 'HTML' ou 'CSV')."""
        ...

    def _start_logger(self) -> None:
        """Configura o logger para o scraper.

        As mensagens vão para o logger ``raspe.<nome_buscador>``, filho de
        ``raspe``, que tem o handler de console. O nível é de cada instância
        (ver ``_LoggerDaInstancia``). Para silenciar o raspe inteiro, use
        ``logging.getLogger("raspe").setLevel(logging.WARNING)``.
        """
        self.logger = _LoggerDaInstancia(
            logging.getLogger(f"raspe.{self.nome_buscador}"),
            logging.DEBUG if self.debug else logging.INFO,
        )

    def _validar_parametros(self, **kwargs) -> dict[str, Any]:
        """Valida e normaliza parâmetros de busca antes da raspagem.

        Com ``schema_entrada`` definido, os kwargs passam primeiro pelo schema
        (alias deprecado, kwarg desconhecido, tipo e valor permitido) e saem com
        todos os campos preenchidos. Depois, as datas comuns são normalizadas
        para ``YYYY-MM-DD``. Subclasses podem sobrescrever para adicionar
        validações específicas, mas devem chamar
        super()._validar_parametros(**kwargs) para manter as validações base.

        Args:
            **kwargs: Parâmetros de busca a serem validados.

        Returns:
            dict: Parâmetros validados e normalizados.

        Raises:
            ValidationError: Se algum parâmetro for inválido.
        """
        params = dict(kwargs)
        if self.schema_entrada is not None:
            params = validar_entrada(self.schema_entrada, params, metodo=f"{type(self).__name__}.raspar()")

        # Valida parâmetros de data comuns
        # Detecta automaticamente parâmetros que parecem ser datas
        data_params = [
            ('data_inicio', 'data_fim'),
            ('data_inicial', 'data_final'),
            ('inicio', 'fim'),
            ('begin_date', 'end_date'),
        ]

        for inicio_key, fim_key in data_params:
            if inicio_key in params or fim_key in params:
                data_inicio = params.get(inicio_key)
                data_fim = params.get(fim_key)

                inicio_norm, fim_norm = validar_intervalo_datas(
                    data_inicio, data_fim,
                    nome_inicio=inicio_key,
                    nome_fim=fim_key
                )

                if inicio_norm:
                    params[inicio_key] = inicio_norm
                if fim_norm:
                    params[fim_key] = fim_norm

        return params

    def _create_download_dir(self) -> str:
        """Cria um diretório novo para os arquivos baixados de uma busca.

        O diretório fica em ``{download_path}/{nome_buscador}/`` e tem o nome
        ``{AAAAMMDDHHMMSS}_{sufixo}``. O timestamp, com resolução de segundo,
        ordena as buscas e ajuda a achar a pasta à mão. O sufixo aleatório,
        gerado por ``tempfile.mkdtemp``, garante que cada chamada receba um
        diretório próprio, mesmo quando várias caem no mesmo segundo, como os
        termos de uma busca por lista.

        Returns:
            str: Caminho do diretório criado.
        """
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        pai = os.path.join(self.download_path, self.nome_buscador)
        # O pai é compartilhado entre as buscas; a unicidade vem do mkdtemp.
        os.makedirs(pai, exist_ok=True)
        path = tempfile.mkdtemp(prefix=f"{timestamp}_", dir=pai)
        self.logger.debug(f"Criando diretório de download em {path}")
        return path

    @property
    def download_path(self) -> str:
        """Diretório base dos arquivos baixados (por padrão, criado com ``tempfile.mkdtemp()``)."""
        if self._download_path is None:
            self._download_path = self._raiz_temporaria = tempfile.mkdtemp()
        return self._download_path

    @download_path.setter
    def download_path(self, valor: str) -> None:
        self._download_path = valor

    def _limpar_download(self, path: str) -> None:
        """Apaga a pasta de uma busca e, se for a do raspe, a raiz temporária vazia.

        Remove ``path`` (``{download_path}/{nome_buscador}/{timestamp}_{sufixo}``). Se o
        ``download_path`` é a raiz criada pelo ``mkdtemp()``, remove também a
        pasta da fonte e a raiz, quando ficam vazias. Numa pasta escolhida pelo
        usuário, só a pasta da busca sai.

        Args:
            path: Pasta criada por ``_create_download_dir``.
        """
        shutil.rmtree(path)
        raiz = self._raiz_temporaria
        if raiz is None or self._download_path != raiz:
            return
        for pasta in (os.path.dirname(path), raiz):
            try:
                os.rmdir(pasta)
            except OSError:
                break

    def _paginas_para(
        self, total: int, por_pagina: int, max_resultados: int | None = None, dica: str = _DICA_PADRAO
    ) -> int:
        """Calcula quantas páginas cobrem ``total`` resultados, com ``por_pagina`` por página.

        Se a fonte só entrega os ``max_resultados`` primeiros, conta só as
        páginas deles e avisa com :meth:`_avisar_teto`.

        Args:
            total: Total de resultados que a fonte informa.
            por_pagina: Resultados por página.
            max_resultados: Quantos resultados a fonte entrega, no máximo. ``None``
                sem teto.
            dica: Como dividir a busca, para o aviso.

        Returns:
            int: Número de páginas (0 sem resultados).

        Warns:
            UserWarning: Se ``total`` passa de ``max_resultados``.
        """
        if not total:
            return 0
        if max_resultados is not None and total > max_resultados:
            self._avisar_teto(total, max_resultados, dica=dica)
            total = max_resultados
        return (total + por_pagina - 1) // por_pagina

    def _avisar_teto(
        self, total: int, maximo: int, unidade: str = "resultados", dica: str = _DICA_PADRAO
    ) -> None:
        """Avisa que a busca passou do teto que a fonte (ou o raspador) coleta.

        Args:
            total: Total que a fonte informa, em ``unidade``.
            maximo: Quanto pode ser coletado, no máximo, em ``unidade``.
            unidade: "resultados" ou "páginas de resultados".
            dica: Como dividir a busca.

        Warns:
            UserWarning: Sempre.
        """
        warnings.warn(
            f"{self.nome_buscador}: a busca deu {total:,} {unidade}, mas o limite é {maximo:,}; o resultado "
            f"pode ficar incompleto. Divida a busca ({dica}) para coletar o restante.",
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )

    def _apagar_sem_debug(self, path: str) -> None:
        """Apaga a pasta da busca, a não ser com ``debug=True``.

        Args:
            path: Pasta criada por ``_create_download_dir``.
        """
        if not self.debug:
            self._limpar_download(path)

    def _ler_e_limpar(self, path: str) -> pd.DataFrame:
        """Lê a pasta da busca com :meth:`_parse_data` e depois, sem ``debug``, a apaga.

        A pasta sai também quando a leitura levanta erro.

        Args:
            path: Pasta criada por ``_create_download_dir``.

        Returns:
            pd.DataFrame: O resultado de :meth:`_parse_data`.
        """
        try:
            return self._parse_data(path)
        finally:
            self._apagar_sem_debug(path)

    def _onde_ficam_os_arquivos(self, path: str) -> str:
        """Diz, para uma mensagem de erro, onde ver as páginas baixadas.

        Args:
            path: Pasta criada por ``_create_download_dir``.

        Returns:
            str: A pasta, com ``debug=True``; sem ele, a pasta é apagada, e a
            frase sugere ``debug=True``.
        """
        if self.debug:
            return f"Os arquivos ficam em {path}."
        return "Rode com debug=True para guardar os arquivos baixados."

    def _parse_data(self, path: str) -> pd.DataFrame:
        """Analisa os dados de um arquivo ou diretório e os consolida em um DataFrame.

        Se 'path' for um arquivo, ele será processado diretamente. Se for um diretório,
        todos os arquivos correspondentes a 'self.type' dentro do diretório (recursivamente)
        serão processados.

        A mensagem do erro e a do aviso trazem, para cada página sem linhas, a
        exceção que :meth:`_parse_page` levantou, se houve uma.

        Args:
            path: Caminho para o arquivo ou diretório contendo os dados a serem analisados.

        Returns:
            pd.DataFrame: DataFrame consolidado com todos os dados analisados. Sem
                arquivos, um DataFrame vazio com as colunas de ``self.colunas``.

        Raises:
            ScraperError: Se havia arquivos e nenhum rendeu linhas. Só se baixam
                páginas quando a contagem diz que há resultados, então isso indica
                layout novo ou páginas de bloqueio, não busca vazia.

        Warns:
            UserWarning: Se parte das páginas não rendeu linhas (erro de leitura ou
                página vazia), porque o resultado pode estar incompleto.
        """
        self.logger.debug(f"Analisando dados de: {path}")

        result = []
        # Página sem linhas -> o erro que a leitura levantou ("" se só veio vazia). Guarda o
        # texto, não a exceção, cujo traceback seguraria a página inteira na memória.
        sem_linhas: dict[str, str] = {}
        primeiro_erro: Exception | None = None
        arquivos = glob.glob(f"{path}/**/*.{self.type.lower()}", recursive=True)
        arquivos = sorted(f for f in arquivos if os.path.isfile(f))
        if not arquivos:
            return pd.DataFrame(columns=self.colunas)

        for file in tqdm(arquivos, desc="Processando documentos"):
            try:
                single_result = self._parse_page(file)
            except Exception as e:
                self.logger.error(f"Erro ao processar {file}: {e!r}")
                sem_linhas[file] = f" ({type(e).__name__}: {e})"
                primeiro_erro = primeiro_erro or e
                continue

            # A anotação promete DataFrame, mas uma subclasse de fora pode devolver None.
            if single_result is None or single_result.empty:  # ty: ignore[redundant-condition-strict]
                sem_linhas[file] = ""
            else:
                result.append(single_result)

        # A mensagem leva o erro de cada página, para não ficar só no log, até um limite
        # que não afogue o traceback numa busca longa.
        limite = 5
        paginas = "; ".join(os.path.basename(f) + erro for f, erro in list(sem_linhas.items())[:limite])
        if len(sem_linhas) > limite:
            paginas += f"; e mais {len(sem_linhas) - limite}"
        if not result:
            raise ScraperError(
                f"{self.nome_buscador}: nenhuma das {len(arquivos)} páginas baixadas rendeu resultados, "
                "embora a contagem indicasse que havia. O site pode ter mudado de layout ou devolvido "
                f"páginas de bloqueio. Páginas: {paginas}. {self._onde_ficam_os_arquivos(path)}"
            ) from primeiro_erro
        if sem_linhas:
            warnings.warn(
                f"{self.nome_buscador}: {len(sem_linhas)} de {len(arquivos)} páginas baixadas não renderam "
                "resultados (erro de leitura, página de bloqueio ou layout novo), e o resultado pode estar "
                f"incompleto. Páginas: {paginas}.",
                stacklevel=nivel_de_pilha_fora_do_pacote(),
            )

        return pd.concat(result, ignore_index=True)

    def _conferir_itens(self, path: str, erros: list[Exception], lidos: int) -> None:
        """Leva a quem chamou o erro dos itens que :meth:`_parse_page` pulou.

        Cada ``_parse_page`` lê os itens de uma página num ``try`` próprio, para um
        item quebrado não derrubar os demais. Sem esta conferência, o erro ficaria
        só no log, e uma página com todos os itens quebrados apareceria como página
        sem linhas, sem a causa.

        Args:
            path: Página lida.
            erros: Exceções dos itens pulados, na ordem da página.
            lidos: Quantos itens da página viraram linha.

        Raises:
            ScraperError: Se havia erro e nenhum item virou linha. A primeira
                exceção vira ``__cause__``, e :meth:`_parse_data` a leva à mensagem.

        Warns:
            UserWarning: Se parte dos itens ficou fora do resultado.
        """
        if not erros:
            return
        primeiro = erros[0]
        resumo = (
            f"{len(erros)} de {len(erros) + lidos} itens não puderam ser lidos "
            f"(o primeiro: {type(primeiro).__name__}: {primeiro})"
        )
        if not lidos:
            # _parse_data põe o nome da página e o da fonte na mensagem.
            raise ScraperError(resumo) from primeiro
        warnings.warn(
            f"{self.nome_buscador}: em {os.path.basename(path)}, {resumo} e ficaram fora do resultado, que pode "
            "estar incompleto.",
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )

    @abstractmethod
    def _parse_page(self, path: str) -> pd.DataFrame:
        """Analisa uma única página de dados baixados.

        Este método deve ser implementado pelas subclasses para definir como
        converter os dados baixados em um DataFrame do pandas.

        Args:
            path: Caminho para o arquivo baixado a ser analisado.

        Returns:
            pd.DataFrame: Dados analisados como um DataFrame.
        """
        ...

    def raspar(self, **kwargs) -> pd.DataFrame:
        """Método principal para executar o processo de raspagem de dados.

        É o caminho único de todos os raspadores: valida os parâmetros com
        ``schema_entrada``, coleta com :meth:`_raspar`, põe as quebras de linha
        como LF (ver :func:`raspe.utils.normalizar_quebras_de_linha`) e confere
        o resultado com ``schema_saida`` (ver :func:`raspe.schemas.base.conferir_saida`
        para o que acontece com DataFrame vazio e com colunas divergentes).

        A validação roda antes de qualquer requisição ou navegador. Nos
        raspadores com Playwright, roda também antes do ``asyncio.run``, para o
        ``DeprecationWarning`` de alias sair de uma pilha que ainda passa pelo
        código de quem chamou (dentro do loop do asyncio, ele seria atribuído ao
        próprio asyncio e não apareceria).

        Args:
            **kwargs: Parâmetros de busca para o raspador. Nos raspadores HTTP,
                uma lista em ``pesquisa`` (ou, sem ``schema_entrada``, em outro
                parâmetro) dispara uma busca por item, e ``paginas`` aceita um
                ``range`` com as páginas a baixar.

        Returns:
            pd.DataFrame: DataFrame com os dados raspados.

        Raises:
            ValidationError: Se algum parâmetro for inválido ou desconhecido
                pelo ``schema_entrada`` do raspador.
            ValueError: Se mais de um parâmetro vier como lista, nos raspadores
                HTTP sem ``schema_entrada``.
            RateLimitError: Nos raspadores HTTP, se alguma requisição esbarrar em
                rate limit (429) persistente.
            APIError: Nos raspadores HTTP, se alguma requisição esbarrar em erro de
                servidor (5xx) persistente.
            requests.RequestException: Nos raspadores HTTP, se uma página falhar
                com outro erro HTTP ou de rede.
            ScraperError: Se a resposta inicial não for uma página de resultados
                (manutenção ou verificação anti-robô, nos raspadores que detectam isso),
                se nenhuma página baixada render resultados ou, nos raspadores com
                navegador, se uma das páginas da contagem não abrir.

        Warns:
            UserWarning: Se parte das páginas baixadas não render linhas. Nos
                raspadores HTTP, também no modo lista, quando parte dos valores
                falha: os que deram certo voltam no resultado; se todos falharem,
                o primeiro erro sobe.
        """
        kwargs = self._validar_parametros(**kwargs)
        resultado = normalizar_quebras_de_linha(self._raspar(**kwargs))
        if self.schema_saida is not None:
            resultado = conferir_saida(resultado, self.schema_saida, metodo=f"{type(self).__name__}.raspar()")
        self._avisar_sobre(resultado, kwargs)
        return resultado

    def _avisar_sobre(self, resultado: pd.DataFrame, parametros: dict[str, Any]) -> None:
        """Avisa sobre o resultado inteiro, uma vez por busca, também na busca por lista. Aqui, nada.

        O raspador sobrescreve para o que só se vê no fim (a API repetiu registros, o formato veio
        sem linhas). Não muda o resultado.

        Args:
            resultado: O que :meth:`raspar` vai devolver, já conferido.
            parametros: Os parâmetros validados; o que veio como lista continua lista.
        """

    @classmethod
    def _com_termo_busca(cls) -> bool:
        """Diz se o DataFrame do raspador leva a coluna ``termo_busca``.

        Leva quando há busca por termo: sem schema de entrada, ou com ``pesquisa`` nele. As
        tabelas das APIs (:mod:`raspe.api_scraper`) e os arquivos da Câmara não buscam por
        termo: nelas, a coluna do id, do ano ou da legislatura pedida diz de onde veio cada linha.
        ``tests/schemas/test_canonical_types.py`` confere que o schema de saída declara a coluna
        se e só se o de entrada declara ``pesquisa``.

        Returns:
            bool: True se ``termo_busca`` faz parte do resultado.
        """
        return cls.schema_entrada is None or 'pesquisa' in cls.schema_entrada.model_fields

    def _raspar(self, **kwargs) -> pd.DataFrame:
        """Coleta os dados com os parâmetros já validados por :meth:`raspar`.

        Baixa e lê as páginas com :meth:`_coletar` e, se um parâmetro traz o termo buscado, põe a
        coluna ``termo_busca``. Com ``schema_entrada``, :meth:`_validar_parametros`
        devolve sempre ``pesquisa`` (canônico, com default), e a coluna sai em
        todo raspador ligado a schema; os outros nomes valem para raspador sem schema.

        Args:
            **kwargs: Parâmetros de busca validados e normalizados.

        Returns:
            pd.DataFrame: Dados raspados, antes da conferência com ``schema_saida``.
        """
        result = self._coletar(**kwargs)

        termo_param = next((k for k in kwargs if k in _PARAMETROS_DO_TERMO), None)
        if termo_param and self._com_termo_busca():
            termo_busca = str(kwargs[termo_param])
            result = result.assign(termo_busca=termo_busca)
            self.logger.debug(f"Adicionada coluna termo_busca={termo_busca} aos resultados")

        self.logger.info(f"Raspagem concluída: {len(result)} registros")
        return result

    def _coletar(self, **kwargs) -> pd.DataFrame:
        """Baixa uma busca com :meth:`_download_data` e a lê com :meth:`_ler_e_limpar`.

        Args:
            **kwargs: Parâmetros de busca validados e normalizados.

        Returns:
            pd.DataFrame: As linhas da busca, ainda sem a coluna ``termo_busca``.
        """
        return self._ler_e_limpar(self._download_data(**kwargs))

    @abstractmethod
    def _download_data(self, **kwargs) -> str:
        """Baixa as páginas de resultado de uma busca numa pasta nova.

        A pasta vem de :meth:`_create_download_dir`. Em erro, a implementação a
        apaga sem ``debug`` (:meth:`_apagar_sem_debug`) antes de relançar.

        Args:
            **kwargs: Parâmetros de busca validados e normalizados.

        Returns:
            str: Pasta com as páginas baixadas, que :meth:`_raspar` lê com
            :meth:`_parse_data`.
        """
        ...

    def scrape(self, **kwargs) -> pd.DataFrame:
        """Alias para raspar() mantido para retrocompatibilidade.

        Este método existe apenas para manter compatibilidade com código antigo.
        Use raspar() em novos projetos.
        """
        return self.raspar(**kwargs)
