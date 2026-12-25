import copy
import inspect
import os
import re
import time
from datetime import datetime
from typing import Any

import pandas as pd
import requests
from bs4 import BeautifulSoup as bs
from bs4 import Tag

from raspe.exceptions import ValidationError

# Raízes das APIs de Dados Abertos (re-exportadas por ``api_scraper``). Ficam aqui porque
# os schemas usam a da Câmara nos exemplos, e ``api_scraper`` importa os schemas (via
# ``base_scraper``): importá-la de lá nos schemas criaria um ciclo. As do Senado acompanham.
API_CAMARA = "https://dadosabertos.camara.leg.br/api/v2"
API_SENADO = "https://legis.senado.leg.br/dadosabertos"
# API de Dados Abertos Administrativos do Senado (gastos e benefícios dos senadores, servidores, contratos).
# A raiz para antes da versão: quase tudo está em /v1, mas a lista de senadores com links (HATEOAS), em /v2.
API_SENADO_ADM = "https://adm.senado.gov.br/adm-dadosabertos/api"
# Arquivos anuais da Câmara (``raspe.camara_arquivos()``); a cota parlamentar fica em outro endereço.
ARQUIVOS_CAMARA = "https://dadosabertos.camara.leg.br/arquivos"
COTAS_CAMARA = "https://www.camara.leg.br/cotas"

# Diretório do pacote ``raspe``, com separador no fim para que um pacote vizinho
# de nome parecido (``raspe_extra``) não seja confundido com ele.
_DIRETORIO_PACOTE = os.path.dirname(os.path.abspath(__file__)) + os.sep


def nivel_de_pilha_fora_do_pacote() -> int:
    """Calcula o ``stacklevel`` que atribui um warning ao código de quem usa o raspe.

    O Python só mostra ``DeprecationWarning`` por padrão quando o warning é
    atribuído ao módulo ``__main__`` (ou à célula do notebook). Atribuído a um
    arquivo interno do raspe, ele sumiria. A pilha até aqui varia (``raspar``,
    ``scrape``, raspadores com navegador), por isso o nível é contado subindo
    os frames até o primeiro fora do pacote, como faz o ``skip_file_prefixes``
    do Python 3.12.

    Returns:
        Valor de ``stacklevel`` para o ``warnings.warn`` chamado pela função que
        chamou esta.
    """
    frame = inspect.currentframe()
    # O primeiro frame é o desta função; o seguinte é o de quem vai chamar warn.
    frame = frame.f_back if frame is not None else None
    nivel = 1
    while frame is not None and frame.f_code.co_filename.startswith(_DIRETORIO_PACOTE):
        frame = frame.f_back
        nivel += 1
    return nivel


def expand(expression: str) -> list[str]:
    """
    Transforms a complex search expression with logical operators into a list
    of all possible combinations that, when searched together, are equivalent
    to the original expression.

    Handles nested parentheses, AND (E) and OR (OU) operators.
    Supports multi-line expressions and flexible spacing.

    Args:
        expression: A search expression string with operators "E" (AND) and "OU" (OR)
                   and parentheses for grouping. Can include newlines and extra spaces.

    Returns:
        List of strings representing all possible term combinations

    Example:
        >>> expr = "(((doença OU doenças) E (rara OU raras)) OU ((medicamento) E (órfão)))"
        >>> expand(expr)
        ['doença rara', 'doença raras', 'doenças rara', 'doenças raras', 'medicamento órfão']

        Multi-line example:
        >>> expr_multiline = '''
        ... (((doença OU síndrome) E (rara OU ultrarrara)) OU (medicamento E órfão))
        ... '''
        >>> expand(expr_multiline)
        ['doença rara', 'doença ultrarrara', 'medicamento órfão', 'síndrome rara', 'síndrome ultrarrara']
    """
    # Normaliza a expressão: remove quebras de linha e normaliza espaços
    expression = re.sub(r'\s+', ' ', expression)

    # Valida parênteses
    if '()' in expression:
        raise ValueError("Parênteses vazios não permitidos")
    if expression.count('(') != expression.count(')'):
        raise ValueError("Parênteses desequilibrados na expressão")

    # Normalize the expression: convert to standard symbols
    expr = expression.replace(" E ", " AND ").replace(" OU ", " OR ")

    def tokenize(expression: str) -> list[str]:
        """Convert expression to a list of tokens (terms, operators, parentheses)"""
        # First, insert spaces around parentheses to make them separate tokens
        expr_with_spaces = re.sub(r'([()])', r' \1 ', expression)
        # Split by whitespace and filter out empty strings
        tokens = [token for token in expr_with_spaces.split() if token]
        return tokens

    def parse_expression(tokens: list[str]) -> list[str]:
        """Parse expression using a recursive descent parser"""
        def parse_or() -> list[str]:
            left = parse_and()
            while i[0] < len(tokens) and tokens[i[0]] == "OR":
                i[0] += 1  # Consume "OR"
                right = parse_and()
                left = left + right  # Union of sets for OR operation
            return left

        def parse_and() -> list[str]:
            left = parse_primary()
            while i[0] < len(tokens) and tokens[i[0]] == "AND":
                i[0] += 1  # Consume "AND"
                right = parse_primary()
                # Cartesian product for AND operation
                product_result = []
                for left_term in left:
                    for right_term in right:
                        product_result.append(f"{left_term} {right_term}")
                left = product_result
            return left

        def parse_primary() -> list[str]:
            if i[0] >= len(tokens):
                return []

            if tokens[i[0]] == "(":
                i[0] += 1  # Consume "("
                result = parse_or()
                if i[0] < len(tokens) and tokens[i[0]] == ")":
                    i[0] += 1  # Consume ")"
                return result
            else:
                # It's a term (a word)
                term = tokens[i[0]]
                i[0] += 1
                return [term]

        # Use a mutable index
        i = [0]
        return parse_or()

    # Clean up the tokens
    tokens = tokenize(expr)

    # Parse the expression
    result = parse_expression(tokens)

    # Remove duplicates and sort
    return sorted(list(set(result)))


def remove_duplicates(df: pd.DataFrame):
    df_copy = df.copy()

    # Identificar linhas duplicadas pela coluna 'link'
    duplicatas = df_copy[df_copy.duplicated(subset='link', keep=False)]

    # First, create the aggregation dictionary
    agg_dict = {'termo_busca': ', '.join}
    # Add other columns with 'first' aggregation
    agg_dict.update({col: 'first' for col in duplicatas.columns if col not in ['link', 'termo_busca']})

    # Now use the aggregation dictionary
    duplicatas_agrupadas = duplicatas.groupby('link').agg(agg_dict).reset_index()

    # Excluir as duplicatas do DataFrame original
    df_sem_duplicatas = df_copy.drop_duplicates(subset='link', keep=False)

    # Concatenar o DataFrame original com as duplicatas agrupadas
    novo_df = pd.concat([df_sem_duplicatas, duplicatas_agrupadas], ignore_index=True)

    return novo_df


def start_session():
    session = requests.Session()
    session.headers.update({
            "Accept-Language": "pt-BR,en-US;q=0.7,en;q=0.3",
            "Connection": "keep-alive",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:139.0) Gecko/20100101 Firefox/139.0",
        })

    return session


def extract(df, col):
    session = start_session()

    lista_infos = []
    n_items = len(df)
    i = 1

    for link in df[col]:
        try:
            # Verifica se é um link do tipo file://
            if link.startswith('file://'):
                print(f'Pulando link de arquivo local: {link}')
                lista_infos.append('')  # Adiciona string vazia para manter o alinhamento dos dados
            else:
                requisicao = session.get(url=link)
                lista_infos.append(bs(requisicao.content).text.strip())

            time.sleep(1)
            print(f'{i}/{n_items}')
            i += 1
        except Exception as e:
            print(f'Erro ao processar link {link}: {str(e)}')
            lista_infos.append('')  # Adiciona string vazia em caso de erro

    df[f'{col}_content'] = lista_infos

    return df


def check(df):
    df_count = df.copy()

    set_of_words = set(' '.join(df_count.termo_busca.unique()).split())

    for word in set_of_words:
        # Regex melhorado para garantir que a palavra seja encontrada como palavra completa
        # Usa lookahead e lookbehind negativos para garantir que não há caracteres alfanuméricos antes ou depois
        pattern = r'(?<!\w)' + re.escape(word) + r'(?!\w)'
        df_count[word] = df_count.apply(
            lambda row, _pattern=pattern: len(re.findall(_pattern, row['link_content'].lower())),
            axis=1,
        )

    return df_count


def validar_data(data: str | None, nome_param: str = "data") -> str | None:
    """Valida e normaliza uma string de data.

    Aceita datas nos formatos:
    - YYYY-MM-DD (ISO 8601)
    - DD/MM/YYYY (brasileiro)
    - YYYYMMDD (compacto)

    Args:
        data: String de data a ser validada, ou None.
        nome_param: Nome do parâmetro para mensagens de erro.

    Returns:
        Data normalizada no formato YYYY-MM-DD, ou None se input for None.

    Raises:
        ValidationError: Se a data estiver em formato inválido ou for uma data impossível.

    Examples:
        >>> validar_data("2024-01-15")
        '2024-01-15'
        >>> validar_data("15/01/2024")
        '2024-01-15'
        >>> validar_data("20240115")
        '2024-01-15'
        >>> validar_data(None)
        None
    """
    try:
        return ler_dia(data)
    except ValueError as erro:
        raise ValidationError(f"'{nome_param}' {erro}") from erro


# Formatos de dia aceitos na entrada, cada um com a expressão que o reconhece.
_FORMATOS_DE_DIA = (
    ("%Y-%m-%d", r"^\d{4}-\d{2}-\d{2}$"),      # ISO 8601
    ("%d/%m/%Y", r"^\d{2}/\d{2}/\d{4}$"),      # Brasileiro
    ("%Y%m%d", r"^\d{8}$"),                     # Compacto
)


def ler_dia(data: str | None) -> str | None:
    """Normaliza um dia para YYYY-MM-DD, sem o nome do parâmetro na mensagem de erro.

    É a leitura de :func:`validar_data`, para quem põe o nome do parâmetro na mensagem
    por conta própria (o tipo ``Dia`` dos schemas de entrada).

    Args:
        data: Dia em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD, ou None.

    Returns:
        O dia em YYYY-MM-DD, ou None se vier None ou texto em branco.

    Raises:
        ValueError: Se o dia estiver noutro formato ou não existir.
    """
    if data is None:
        return None
    data = str(data).strip()
    if not data:
        return None
    for formato, regex in _FORMATOS_DE_DIA:
        if re.match(regex, data):
            try:
                return datetime.strptime(data, formato).strftime("%Y-%m-%d")
            except ValueError as exc:
                raise ValueError(
                    f"contém uma data impossível: '{data}'. Verifique se dia/mês/ano estão corretos."
                ) from exc
    raise ValueError(f"está em formato inválido: '{data}'. Use um dos formatos: YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.")


def validar_intervalo_datas(
    data_inicio: str | None,
    data_fim: str | None,
    nome_inicio: str = "data_inicio",
    nome_fim: str = "data_fim"
) -> tuple[str | None, str | None]:
    """Valida um intervalo de datas.

    Verifica se as datas estão em formato válido e se data_inicio <= data_fim.

    Args:
        data_inicio: Data de início do intervalo.
        data_fim: Data de fim do intervalo.
        nome_inicio: Nome do parâmetro de início para mensagens de erro.
        nome_fim: Nome do parâmetro de fim para mensagens de erro.

    Returns:
        Tupla com (data_inicio, data_fim) normalizadas no formato YYYY-MM-DD.

    Raises:
        ValidationError: Se alguma data for inválida ou data_inicio > data_fim.
    """
    inicio_norm = validar_data(data_inicio, nome_inicio)
    fim_norm = validar_data(data_fim, nome_fim)

    if inicio_norm and fim_norm:
        if inicio_norm > fim_norm:
            raise ValidationError(
                f"'{nome_inicio}' ({inicio_norm}) não pode ser posterior a "
                f"'{nome_fim}' ({fim_norm})."
            )

    return inicio_norm, fim_norm


def dividir_periodo(data_inicio: str, data_fim: str, meses: int) -> list[tuple[str, str]]:
    """Divide um período em janelas seguidas, cada uma um dia mais curta que ``meses`` meses.

    Serve às fontes que limitam o período de uma consulta. As janelas não se
    sobrepõem: cada uma começa no dia seguinte ao fim da anterior, e a última
    termina em ``data_fim``.

    Args:
        data_inicio: Primeiro dia do período, em YYYY-MM-DD.
        data_fim: Último dia do período, em YYYY-MM-DD.
        meses: Tamanho da janela, a partir de 1; cada uma vai até a véspera de completar ``meses`` meses.

    Returns:
        Lista de pares ``(início, fim)`` em YYYY-MM-DD. Vazia se ``data_inicio``
        for posterior a ``data_fim``.

    Raises:
        ValueError: Se ``meses`` for menor que 1.

    Examples:
        >>> dividir_periodo("2020-01-01", "2020-07-15", meses=3)
        [('2020-01-01', '2020-03-31'), ('2020-04-01', '2020-06-30'), ('2020-07-01', '2020-07-15')]
    """
    if meses < 1:
        raise ValueError(f"'meses' precisa ser pelo menos 1; veio {meses}.")
    ultimo = pd.Timestamp(data_fim)
    janelas: list[tuple[str, str]] = []
    inicio = pd.Timestamp(data_inicio)
    while inicio <= ultimo:
        proximo = inicio + pd.DateOffset(months=meses)
        fim = min(proximo - pd.Timedelta(days=1), ultimo)
        janelas.append((inicio.date().isoformat(), fim.date().isoformat()))
        inicio = proximo
    return janelas


# Elementos que o navegador exibe em bloco: os que aparecem nas fontes
# que usam :func:`texto_exibido`. Antes e depois de cada um ele quebra a linha, mesmo sem
# espaço no HTML.
_ELEMENTOS_DE_BLOCO = ['blockquote', 'div', 'li', 'p']


def texto_exibido(elemento: Tag) -> str:
    """Extrai o texto de um elemento como o navegador o exibe.

    O portal da CAPES, por exemplo, destaca o termo buscado com ``<b>``, e o
    espaço em volta do destaque vem do HTML: em ``E-<b>NATJUS</b> NA`` há
    espaço só depois do ``<b>``. Entre nós inline, o navegador emenda o texto
    como está e reduz cada sequência de espaço em branco (quebra de linha e
    recuo incluídos) a um espaço. Juntar os nós sem separador e depois
    normalizar o espaço reproduz isso. ``get_text(strip=True)`` corta o espaço
    de cada nó e cola as palavras (``E-NATJUSNA``); ``get_text(' ', strip=True)``
    põe espaço em toda fronteira de nó, inclusive onde o HTML não tem
    (``E- NATJUS``).

    ``<br>`` e os elementos de ``_ELEMENTOS_DE_BLOCO`` são a exceção: neles o
    navegador quebra a linha mesmo sem espaço no HTML (``Color</p><p>Book.``
    aparece em duas linhas), e as palavras dos dois lados colariam. Por isso
    cada um recebe um espaço antes e outro depois, que a normalização reduz a
    um só. A inserção é feita numa cópia para não alterar a árvore de origem.

    Args:
        elemento: Tag cujo texto será extraído.

    Returns:
        Texto com o espaço em branco normalizado e sem espaço nas pontas.
    """
    copia = copy.copy(elemento)
    for fronteira in copia.find_all(['br', *_ELEMENTOS_DE_BLOCO]):
        fronteira.insert_before(' ')
        fronteira.insert_after(' ')
    return ' '.join(copia.get_text().split())


def _quebras_como_lf(valor: Any) -> Any:
    r"""Troca ``\r\n`` e ``\r`` por ``\n`` num texto, também dentro de listas e dicionários."""
    if isinstance(valor, str):
        return valor.replace('\r\n', '\n').replace('\r', '\n') if '\r' in valor else valor
    if isinstance(valor, list):
        return [_quebras_como_lf(item) for item in valor]
    if isinstance(valor, dict):
        return {chave: _quebras_como_lf(item) for chave, item in valor.items()}
    return valor


def normalizar_quebras_de_linha(df: pd.DataFrame) -> pd.DataFrame:
    r"""Põe toda quebra de linha do resultado como ``\n`` (LF).

    A API da Câmara e parte das rotas do Senado mandam as quebras como ``\r\n``, e o
    resto das fontes como ``\n``: sem isso, quem junta as tabelas ou procura ``\n``
    recebe quebras diferentes. Vale para os textos das colunas ``object`` ou ``string``,
    também dentro de listas e dicionários; o tipo de cada coluna fica.

    Args:
        df: DataFrame montado por ``raspar()``, alterado no lugar.

    Returns:
        pd.DataFrame: O mesmo ``df``, com as quebras de linha como ``\n``.
    """
    # Por posição: com nome repetido, df[coluna] daria um DataFrame, e o erro de colunas
    # fora do schema, que conferir_saida dá, viraria um AttributeError daqui.
    for posicao, dtype in enumerate(df.dtypes):
        coluna = df.iloc[:, posicao]
        if isinstance(dtype, pd.StringDtype):
            # Só texto: vetorizado, e só reescreve a coluna que tem \r.
            if coluna.str.contains('\r', regex=False, na=False).any():
                df.isetitem(posicao, coluna.str.replace('\r\n', '\n', regex=False).str.replace('\r', '\n', regex=False))
        elif dtype == object:
            # Pode ter listas e dicionários, que o acessor .str poria como nulo.
            df.isetitem(posicao, pd.Series([_quebras_como_lf(valor) for valor in coluna], index=df.index, dtype=dtype))
    return df
