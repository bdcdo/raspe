import copy
import inspect
import os
import re
import time
import warnings
from collections.abc import Callable
from datetime import datetime
from typing import Any

import pandas as pd
import pydantic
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
# Serviços de dados abertos do Banco Central (juros, expectativas, PTAX, Pix...), um por caminho.
API_OLINDA = "https://olinda.bcb.gov.br/olinda/servico"
# Arquivos anuais da Câmara (``camara.arquivos()``); a cota parlamentar fica em outro endereço.
ARQUIVOS_CAMARA = "https://dadosabertos.camara.leg.br/arquivos"
COTAS_CAMARA = "https://www.camara.leg.br/cotas"

# Diretório do pacote ``raspe``, com separador no fim para que um pacote vizinho
# de nome parecido (``raspe_extra``) não seja confundido com ele.
_DIRETORIO_PACOTE = os.path.dirname(os.path.abspath(__file__)) + os.sep
# O pydantic fica no meio da pilha quando o aviso sai de um validador de schema.
_DIRETORIOS_INTERNOS = (_DIRETORIO_PACOTE, os.path.dirname(os.path.abspath(pydantic.__file__)) + os.sep)


def nivel_de_pilha_fora_do_pacote() -> int:
    """Calcula o ``stacklevel`` que atribui um warning ao código de quem usa o raspe.

    O Python só mostra ``DeprecationWarning`` por padrão quando o warning é
    atribuído ao módulo ``__main__`` (ou à célula do notebook). Atribuído a um
    arquivo interno do raspe, ele sumiria. A pilha até aqui varia (``raspar``,
    ``scrape``, raspadores com navegador), por isso o nível é contado subindo
    os frames até o primeiro fora do pacote e do pydantic, como faz o ``skip_file_prefixes``
    do Python 3.12.

    Returns:
        Valor de ``stacklevel`` para o ``warnings.warn`` chamado pela função que
        chamou esta.
    """
    frame = inspect.currentframe()
    # O primeiro frame é o desta função; o seguinte é o de quem vai chamar warn.
    frame = frame.f_back if frame is not None else None
    nivel = 1
    while frame is not None and frame.f_code.co_filename.startswith(_DIRETORIOS_INTERNOS):
        frame = frame.f_back
        nivel += 1
    return nivel


# O trecho entre aspas (retas ou curvas) é um pedaço só, mesmo com espaço, parêntese ou operador
# dentro. Aspa reta depois de letra ou número (5") não abre trecho; a que abre e não fecha sai como
# token à parte, que expand recusa.
_TOKEN_DE_BUSCA = re.compile(r'''[()]|(?:(?<!\w)"[^"]*"|“[^”]*”|(?<=\w)"|[^\s()"“])+|["“]''')
# "AND" e "OR" já eram aceitos, embora só "E" e "OU" estejam documentados.
_OPERADORES_E = ("E", "AND")
_OPERADORES_OU = ("OU", "OR")


def expand(expression: str) -> list[str]:
    """Abre uma expressão de busca com operadores nas combinações de termos equivalentes a ela.

    Aceita parênteses aninhados, quebras de linha e espaços a mais. Palavras seguidas, sem
    operador entre elas, formam um termo só. Os operadores são ``E`` e ``OU``, em maiúsculas;
    dentro de aspas, eles e os parênteses fazem parte do termo.

    Args:
        expression: Expressão de busca com ``E``, ``OU`` e parênteses.

    Returns:
        Lista das combinações, sem repetição e em ordem alfabética.

    Raises:
        ValueError: Se a expressão não puder ser lida inteira: parênteses vazios ou
            desequilibrados, aspas que não fecham, operador sem termo de um dos lados, ou
            termo e parêntese sem operador entre eles.

    Examples:
        >>> expr = "(((doença OU doenças) E (rara OU raras)) OU ((medicamento) E (órfão)))"
        >>> expand(expr)
        ['doença rara', 'doença raras', 'doenças rara', 'doenças raras', 'medicamento órfão']

        >>> expand("(inteligência artificial OU IA) E saúde")
        ['IA saúde', 'inteligência artificial saúde']

        Em várias linhas:

        >>> expr_multiline = '''
        ... (((doença OU síndrome) E (rara OU ultrarrara)) OU (medicamento E órfão))
        ... '''
        >>> expand(expr_multiline)
        ['doença rara', 'doença ultrarrara', 'medicamento órfão', 'síndrome rara', 'síndrome ultrarrara']
    """
    tokens: list[str] = _TOKEN_DE_BUSCA.findall(re.sub(r'\s+', ' ', expression))
    if ("(", ")") in zip(tokens, tokens[1:]):
        raise ValueError("Parênteses vazios não permitidos")
    if tokens.count("(") != tokens.count(")"):
        raise ValueError("Parênteses desequilibrados na expressão")
    if '"' in tokens or "“" in tokens:
        raise ValueError("Aspas sem fechamento na expressão")

    posicao = 0

    def atual() -> str | None:
        return tokens[posicao] if posicao < len(tokens) else None

    def erro(problema: str) -> ValueError:
        onde = f"antes de {' '.join(tokens[posicao:])!r}" if posicao < len(tokens) else "no fim"
        return ValueError(f"Expressão de busca inválida: {problema} {onde}")

    def ler_ou() -> list[str]:
        nonlocal posicao
        termos = ler_e()
        while atual() in _OPERADORES_OU:
            posicao += 1
            termos = termos + ler_e()
        return termos

    def ler_e() -> list[str]:
        nonlocal posicao
        termos = ler_termo()
        while atual() in _OPERADORES_E:
            posicao += 1
            direita = ler_termo()
            termos = [f"{termo} {outro}" for termo in termos for outro in direita]
        return termos

    def ler_termo() -> list[str]:
        nonlocal posicao
        if atual() == "(":
            posicao += 1
            termos = ler_ou()
            if atual() != ")":
                raise erro("falta um operador (E ou OU)")
            posicao += 1
            return termos
        inicio = posicao
        while atual() not in (None, "(", ")", *_OPERADORES_E, *_OPERADORES_OU):
            posicao += 1
        if posicao == inicio:
            raise erro("falta um termo")
        return [" ".join(tokens[inicio:posicao])]

    combinacoes = ler_ou()
    if atual() is not None:
        raise erro("falta um operador (E ou OU)")
    return sorted(set(combinacoes))


# Os operadores dos portais que buscam com o Solr. NOT nega o termo seguinte, como o - colado nele.
_LIGAM_COM_E = ("AND", "&&")
_LIGAM_COM_OU = ("OR", "||")
_LIGAM_TERMOS = _LIGAM_COM_E + _LIGAM_COM_OU
_PEDACO_DE_BUSCA = re.compile(r'[-+]?\(|\)|\|\||&&|(?:"[^"]*"|(?!\|\||&&)[^\s()"])+')
_SINAIS_SOLTOS = ("-", "–", "—", "+", "&", "|", "/", ",", ";", ".")


def ler_busca(texto: str) -> list[str]:
    """Separa uma busca com ``AND``, ``OR``, ``NOT``, aspas e parênteses nos seus pedaços.

    O portal não acusa a busca malformada: responde zero, ou descarta o pedaço que não entendeu.
    As aspas curvas (as do Word) saem retas, as únicas que ele lê como frase exata.

    Args:
        texto: Texto da busca, em branco ou não.

    Returns:
        list[str]: Os termos, as frases entre aspas (com elas), os operadores e os parênteses.

    Raises:
        ValueError: Se as aspas ou os parênteses não fecharem, ou se um operador ficar sem termo.

    Examples:
        >>> ler_busca('("stock options" OR ações) AND renda')
        ['(', '"stock options"', 'OR', 'ações', ')', 'AND', 'renda']
    """
    texto = re.sub("[“”]", '"', texto)
    if texto.count('"') % 2:
        raise ValueError(f"as aspas da busca {texto!r} não fecham.")
    # O traço solto de um título colado ("IRPF - ganho de capital") não é termo nem negação.
    pedacos: list[str] = [pedaco for pedaco in _PEDACO_DE_BUSCA.findall(texto) if pedaco not in _SINAIS_SOLTOS]
    abertos = 0
    for pedaco in pedacos:
        abertos += pedaco.endswith("(") - (pedaco == ")")
        if abertos < 0:
            break
    if abertos:
        raise ValueError(f"os parênteses da busca {texto!r} não fecham.")
    # Os parênteses em volta fazem o começo e o fim da busca valerem como os de um grupo.
    cercados = ["(", *pedacos, ")"] if pedacos else []
    for antes, depois in zip(cercados, cercados[1:]):
        if antes in ("(", "-(", "+(", "NOT", *_LIGAM_TERMOS) and depois in (")", *_LIGAM_TERMOS):
            raise ValueError(f"falta um termo entre {antes!r} e {depois!r} na busca {texto!r}.")
    return pedacos


def montar_busca(texto: str, *, so_negacao: bool = True, ligacao: str = " AND ") -> str:
    """Escreve a busca com todos os ``AND`` e parênteses que os portais com Solr deixam subentendidos.

    Palavras soltas têm de aparecer todas, e o ``AND`` vale antes do ``OR``. Sem isso, o portal pode
    trazer qualquer uma das palavras, ou descartar um dos lados do ``OR``.

    Args:
        texto: Texto da busca, em branco ou não.
        so_negacao: Se o portal entende a busca, ou o grupo dela, que só tem negação (``-stock``).
        ligacao: O que vai entre os termos que têm de aparecer todos; um espaço, no portal em que ele já é um ``AND``.

    Returns:
        str: A busca por extenso; a de um termo só sai como veio, com aspas retas.

    Raises:
        ValueError: Os erros de :func:`ler_busca`, e a negação sozinha com ``so_negacao=False``.

    Examples:
        >>> montar_busca("imposto de renda")
        'imposto AND de AND renda'
        >>> montar_busca("stock options OR drawback")
        '(stock AND options) OR drawback'
        >>> montar_busca('(ações OR quotas) "ganho de capital" -renda')
        '(ações OR quotas) AND "ganho de capital" AND -renda'
    """
    pedacos = iter(ler_busca(texto))

    def ler_termo(pedaco: str) -> str:
        """O termo que começa em ``pedaco``, com o grupo ou o ``NOT`` dele."""
        if pedaco == "NOT":
            return f"NOT {ler_termo(next(pedacos))}"
        return f"{pedaco}{ler_grupo()})" if pedaco.endswith("(") else pedaco

    def ler_grupo() -> str:
        alternativas: list[list[str]] = [[]]
        for pedaco in pedacos:
            if pedaco == ")":
                break
            if pedaco in _LIGAM_COM_OU:
                alternativas.append([])
            elif pedaco not in _LIGAM_COM_E:
                alternativas[-1].append(ler_termo(pedaco))
        escritas = []
        for termos in alternativas:
            negada = bool(termos) and all(termo.startswith(("-", "NOT ")) for termo in termos)
            if negada and not so_negacao:
                raise ValueError(f"a busca {texto!r} tem uma parte só com negação, e o portal responde zero a ela.")
            escrita = ligacao.join(termos)
            escritas.append(f"({escrita})" if len(alternativas) > 1 and (negada or len(termos) > 1) else escrita)
        return " OR ".join(escritas)

    return ler_grupo()


def avaliar_busca(texto: str, aparece: Callable[[str], bool]) -> bool:
    """Diz se um registro atende à busca, para as fontes que entregam tudo e deixam o filtro para nós.

    Lê a busca com as regras de :func:`montar_busca`: palavras soltas têm de aparecer todas, e o
    ``AND`` vale antes do ``OR``.

    Args:
        texto: Texto da busca; em branco, todo registro atende.
        aparece: Diz se um termo, ou uma frase com as aspas, está no registro.

    Returns:
        bool: Se o registro atende.

    Raises:
        ValueError: Os erros de :func:`ler_busca`.

    Examples:
        >>> avaliar_busca("(armas OR drogas) -prisão", {"drogas", "pena"}.__contains__)
        True
    """
    pedacos = iter(ler_busca(texto))

    def avaliar_termo(pedaco: str) -> bool:
        if pedaco == "NOT":
            return not avaliar_termo(next(pedacos))
        achou = avaliar_grupo() if pedaco.endswith("(") else aparece(pedaco.lstrip("+-"))
        return achou != pedaco.startswith("-")

    def avaliar_grupo() -> bool:
        alternativas = [True]
        for pedaco in pedacos:
            if pedaco == ")":
                break
            if pedaco in _LIGAM_COM_OU:
                alternativas.append(True)
            elif pedaco not in _LIGAM_COM_E:
                # O termo é lido mesmo com o resultado já decidido: ele consome os pedaços do grupo.
                alternativas[-1] = avaliar_termo(pedaco) and alternativas[-1]
        return any(alternativas)

    return avaliar_grupo()


# Começo do arquivo -> formato. O DOC é um contêiner OLE2, e o DOCX, um ZIP.
_COMECOS_DE_ARQUIVO = {b"%PDF-": "pdf", b"PK\x03\x04": "zip", b"\xd0\xcf\x11\xe0": "doc", b"{\\rtf": "rtf"}
FORMATOS_DE_ARQUIVO = (*_COMECOS_DE_ARQUIVO.values(), "docx")


def formato_do_arquivo(corpo: bytes) -> str | None:
    """O formato de um arquivo, visto no conteúdo.

    Args:
        corpo: O arquivo inteiro.

    Returns:
        str | None: Um de ``FORMATOS_DE_ARQUIVO``; ``None`` se não é nenhum deles.
    """
    formato = next((nome for comeco, nome in _COMECOS_DE_ARQUIVO.items() if corpo.startswith(comeco)), None)
    if formato == "zip" and b"word/document" in corpo:  # Parte do Word 365 grava word/document2.xml.
        return "docx"
    # Os leitores de PDF aceitam o cabeçalho em qualquer ponto dos primeiros 1.024 bytes.
    return formato or ("pdf" if b"%PDF-" in corpo[:1024] else None)


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Junta as linhas de mesmo ``link`` numa só, com os termos de busca separados por vírgula.

    Nas demais colunas fica o primeiro valor não nulo. Linhas sem link (nulo ou vazio) ficam
    todas: sem ele, não dá para saber se são o mesmo resultado.

    Args:
        df: DataFrame com as colunas ``link`` e ``termo_busca``.

    Returns:
        Novo DataFrame, com as linhas que não se repetem antes das que foram juntadas.
    """
    sem_link = df['link'].isna() | (df['link'] == '')
    repetidas = df.duplicated(subset='link', keep=False) & ~sem_link

    # First, create the aggregation dictionary
    agg_dict = {'termo_busca': ', '.join}
    # Add other columns with 'first' aggregation
    agg_dict.update({col: 'first' for col in df.columns if col not in ['link', 'termo_busca']})

    # Now use the aggregation dictionary
    duplicatas_agrupadas = df[repetidas].groupby('link').agg(agg_dict).reset_index()

    # Concatenar as linhas sem repetição com as duplicatas agrupadas
    novo_df: pd.DataFrame = pd.concat([df[~repetidas], duplicatas_agrupadas], ignore_index=True)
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


# (conexão, leitura) em segundos, como o padrão do BaseScraper.
_TIMEOUT_EXTRACT = (10, 30)
_TIPO_DE_TEXTO = re.compile(r'text/(?!rtf).+|application/(.+\+)?(json|xml)')


def _baixar_texto(session: requests.Session, link: Any) -> str:
    """Baixa um link e devolve o texto da página.

    Raises:
        ValueError: Se não houver link, se ele for de arquivo local ou se a resposta não for texto.
        requests.RequestException: Se a requisição falhar ou voltar com status de erro.
    """
    if pd.isna(link) or not link:
        raise ValueError("linha sem link")
    if link.startswith('file://'):
        raise ValueError("arquivo local, que não é baixado")
    try:
        resposta = session.get(url=link, timeout=_TIMEOUT_EXTRACT)
    finally:
        time.sleep(1)
    resposta.raise_for_status()
    tipo = resposta.headers.get('Content-Type', '').split(';')[0].strip().lower()
    # O BeautifulSoup "lê" um PDF ou uma imagem e devolve os bytes como se fossem texto.
    if tipo and not _TIPO_DE_TEXTO.fullmatch(tipo):
        raise ValueError(f"a resposta não é uma página de texto ({tipo})")
    return bs(resposta.content).text.strip()


def extract(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Baixa o texto da página de cada link de uma coluna.

    O link que falha não interrompe a coleta: a linha fica com texto vazio e entra no aviso do
    fim. Contam como falha o erro de conexão, a resposta com status de erro (404, 503), a que
    não é texto (um PDF, por exemplo), o link ``file://`` e a linha sem link.

    Args:
        df: DataFrame com os links, alterado no lugar.
        col: Nome da coluna dos links.

    Returns:
        O mesmo ``df``, com o texto de cada página na coluna ``{col}_content``.

    Warns:
        UserWarning: Se algum link falhou, com a quantidade, os links e os motivos.
    """
    session = start_session()

    lista_infos = []
    falhas = []
    n_items = len(df)

    for i, link in enumerate(df[col], start=1):
        try:
            lista_infos.append(_baixar_texto(session, link))
        except Exception as e:
            falhas.append(f"{link!r} ({type(e).__name__}: {e})")
            lista_infos.append('')  # Adiciona string vazia para manter o alinhamento dos dados

        print(f'{i}/{n_items}')

    df[f'{col}_content'] = lista_infos

    if falhas:
        warnings.warn(
            f"extract: {len(falhas)} de {n_items} links falharam e ficaram com texto vazio em "
            f"'{col}_content': " + "; ".join(falhas),
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )

    return df


# Pontuação em volta das palavras de ``termo_busca`` que não faz parte delas: a vírgula com que
# remove_duplicates junta os termos e as aspas da busca, por exemplo.
_PONTUACAO_DO_TERMO = '.,:;?![]"\'“”‘’'


def _sem_pontuacao_em_volta(palavra: str) -> str:
    """Tira de uma palavra a pontuação e os parênteses da busca, sem mexer nos dela (``município(s)``)."""
    palavra = palavra.lstrip(_PONTUACAO_DO_TERMO + '(').rstrip(_PONTUACAO_DO_TERMO)
    while palavra.endswith(')') and palavra.count(')') > palavra.count('('):
        palavra = palavra[:-1].rstrip(_PONTUACAO_DO_TERMO)
    return palavra


def check(df: pd.DataFrame) -> pd.DataFrame:
    """Conta, em cada texto de ``link_content``, as ocorrências de cada palavra buscada.

    Só conta a palavra inteira, sem distinguir maiúsculas de minúsculas. O texto vazio dá 0, também
    quando ele está vazio porque o link falhou em :func:`extract`.

    Args:
        df: DataFrame com as colunas ``termo_busca`` e ``link_content``.

    Returns:
        Cópia de ``df`` com uma coluna de contagem por palavra de ``termo_busca``.

    Warns:
        UserWarning: Se uma palavra buscada tem o nome de uma coluna de ``df``, que a contagem
            substitui no resultado.
    """
    df_count = df.copy()

    palavras = {_sem_pontuacao_em_volta(palavra) for palavra in ' '.join(df['termo_busca'].unique()).split()}
    palavras.discard('')

    substituidas = sorted(palavras & set(df.columns))
    if substituidas:
        warnings.warn(
            f"check: as palavras {substituidas} têm o nome de colunas do DataFrame, e a contagem ficou no lugar "
            "delas no resultado. Para manter as duas, renomeie as colunas antes de chamar check().",
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )

    textos = [texto.lower() for texto in df['link_content']]
    for palavra in palavras:
        # Usa lookahead e lookbehind negativos para garantir que não há caracteres alfanuméricos antes ou depois
        padrao = re.compile(r'(?<!\w)' + re.escape(palavra.lower()) + r'(?!\w)')
        df_count[palavra] = [len(padrao.findall(texto)) for texto in textos]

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


def verificadores_de_cpf_conferem(cpf: str) -> bool:
    """Confere os dois dígitos verificadores de um CPF.

    Args:
        cpf: Os 11 dígitos, com ou sem pontuação.

    Returns:
        bool: Se os verificadores fecham.

    Examples:
        >>> verificadores_de_cpf_conferem("123.456.789-09")
        True
    """
    digitos = [int(d) for d in cpf if d.isdigit()]
    return len(digitos) == 11 and all(
        sum(d * peso for d, peso in zip(digitos, range(n + 1, 1, -1))) * 10 % 11 % 10 == digitos[n] for n in (9, 10)
    )


def verificadores_de_cnpj_conferem(cnpj: str) -> bool:
    """Confere os dois dígitos verificadores de um CNPJ, inclusive o alfanumérico.

    Args:
        cnpj: Os 14 caracteres, sem pontuação e com as letras em maiúsculas.

    Returns:
        bool: Se os verificadores fecham.

    Examples:
        >>> verificadores_de_cnpj_conferem("00360305000104")
        True
        >>> verificadores_de_cnpj_conferem("12ABC34501DE35")
        True
    """
    # A letra vale o código ASCII menos 48, como o dígito. Os pesos vão de 2 a 9, da direita para a esquerda.
    valores = [ord(caractere) - 48 for caractere in cnpj]
    return len(valores) == 14 and all(
        sum(v * (2 + i % 8) for i, v in enumerate(reversed(valores[:n]))) * 10 % 11 % 10 == valores[n] for n in (12, 13)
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
