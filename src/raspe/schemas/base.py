"""Bases dos schemas pydantic e as funções que ligam os schemas a ``raspar()``.

Cada raspador declara dois schemas:

- **Input** (subclasse de :class:`InputBase`): os parâmetros públicos de
  ``raspar()``. ``extra="forbid"`` faz um kwarg desconhecido virar erro, em vez
  de ser ignorado em silêncio e a busca rodar sem o filtro que o usuário pediu.
- **Output** (subclasse de :class:`OutputBase` ou, nas tabelas das APIs sem
  busca por termo, de :class:`OutputRaiz`): as colunas do DataFrame que
  ``raspar()`` devolve, uma linha por registro.

Os campos com nome canônico (``pesquisa``, ``data_inicio``, ``data_fim``,
``paginas``, ``ano`` e ``termo_busca``) moram nos mixins deste módulo, para que
o tipo e a descrição tenham uma fonte só. ``tests/schemas/test_canonical_types.py``
reprova schema concreto que declare um desses nomes com outro tipo.
"""

import difflib
import re
import types
import unicodedata
import warnings
from collections.abc import Callable, Iterable, Mapping
from datetime import date
from typing import Annotated, Any, ClassVar, Literal, Union, get_args, get_origin

import pandas as pd
from pandas.api.types import infer_dtype
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints
from pydantic import ValidationError as PydanticValidationError
from pydantic import field_validator, model_validator
from pydantic_core import ErrorDetails, PydanticUndefined

from raspe.exceptions import ValidationError
from raspe.utils import avaliar_busca, ler_busca, ler_dia, nivel_de_pilha_fora_do_pacote

# Filtro de texto sem os espaços das pontas: em branco, vale como ausente. Um autor em branco
# dá erro 500 na API da Câmara.
TextoAparado = Annotated[str, StringConstraints(strip_whitespace=True)]
# Sigla que a API escreve em maiúsculas. Parte das rotas do Senado diferencia a caixa (`sigla=pec` volta vazia);
# nas demais, as variações viram um valor só (uma consulta, e a coluna do id pedido sempre em maiúsculas).
TextoMaiusculo = Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True)]


def sem_caixa_nem_acento(texto: str) -> str:
    """Apara o texto e tira dele a caixa e os acentos, para comparar grafias.

    Args:
        texto: O texto a comparar.

    Returns:
        str: O texto aparado, em minúsculas e sem acentos.

    Examples:
        >>> sem_caixa_nem_acento(" Lei Ordinária ")
        'lei ordinaria'
    """
    if texto.isascii():
        return texto.strip().lower()
    decomposto = unicodedata.normalize("NFKD", texto.strip().casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def grafias_do_portal(opcoes: Iterable[str]) -> dict[str, str]:
    """Liga cada opção de um filtro de portal, sem caixa nem acentos, à grafia do portal.

    Args:
        opcoes: As opções do filtro, na grafia do portal.

    Returns:
        dict[str, str]: A opção em :func:`sem_caixa_nem_acento` para a opção na grafia do portal.
    """
    return {sem_caixa_nem_acento(opcao): opcao for opcao in opcoes}


def sugestao_parecida(nome: str, candidatos: Mapping[str, str]) -> str:
    """Sugere o candidato mais parecido com um valor desconhecido, para a mensagem de erro.

    Args:
        nome: O valor desconhecido, como as chaves de ``candidatos``.
        candidatos: A chave comparada para o valor a sugerir.

    Returns:
        str: `` (você quis dizer '...'?)``, ou vazio se nenhum candidato é parecido.
    """
    parecidos = difflib.get_close_matches(nome, list(candidatos), n=1, cutoff=0.7)
    return f" (você quis dizer '{candidatos[parecidos[0]]}'?)" if parecidos else ""


def na_grafia_do_portal(opcoes: Any) -> Callable[[object], object]:
    """Validador que troca o texto pela opção do ``Literal`` de mesma grafia, sem contar caixa e acentos.

    Para os filtros de formulário de portal que diferenciam a caixa e não avisam do valor que não
    conhecem. Usado como ``BeforeValidator`` diante do ``Literal`` com as opções do formulário: o texto
    que casa com uma opção vai ao portal na grafia dela, e o que não casa passa como veio, para o
    ``Literal`` recusá-lo com a lista. Diferente dos ``Literal`` estritos das APIs.

    Args:
        opcoes: O ``Literal`` com as opções do formulário, na grafia do portal.

    Returns:
        Callable[[object], object]: O validador.

    Examples:
        >>> na_grafia_do_portal(Literal["", "Lei Ordinária"])(" lei ordinaria ")
        'Lei Ordinária'
    """
    canonicas = grafias_do_portal(get_args(opcoes))

    def validar(valor: object) -> object:
        if isinstance(valor, str):
            return canonicas.get(sem_caixa_nem_acento(valor), valor)
        return valor

    return validar


def _normalizar_dia(dia: str | date) -> str | date:
    """Passa o dia para YYYY-MM-DD (aceita também DD/MM/YYYY e YYYYMMDD) e recusa dia impossível.

    O texto em branco passa como veio: quem chama decide se ele vale como ausente
    (os raspadores HTML) ou se é recusado (a base das APIs).

    Args:
        dia: O dia recebido, em texto ou ``date``.

    Returns:
        str | date: O dia em YYYY-MM-DD, ou o texto em branco como veio.

    Raises:
        ValueError: Se o dia estiver noutro formato ou não existir (ver :func:`raspe.utils.ler_dia`).
    """
    return ler_dia(str(dia)) or dia


# Dia de um filtro de entrada: aceita ``date`` ou texto em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD e sai em
# YYYY-MM-DD. As tabelas das APIs mandam cada campo ``Dia`` no formato de data da rota (``Rota.formato_data``).
Dia = Annotated[str | date, AfterValidator(_normalizar_dia)]


def _traz_dia(metadados: Any) -> bool:
    """Diz se os metadados de um ``Annotated`` (ou de um campo) trazem o validador de :data:`Dia`."""
    return any(getattr(meta, "func", None) is _normalizar_dia for meta in metadados)


def _e_dia(anotacao: Any) -> bool:
    """Diz se a anotação é :data:`Dia` ou o traz numa união (``Dia | None``).

    Args:
        anotacao: Anotação de tipo do campo.

    Returns:
        bool: ``True`` se a anotação traz :data:`Dia`.
    """
    if get_origin(anotacao) is Annotated:
        return _traz_dia(anotacao.__metadata__)
    return any(_e_dia(parte) for parte in get_args(anotacao))


def campos_de_dia(schema: type[BaseModel]) -> frozenset[str]:
    """Os campos do schema declarados com :data:`Dia`.

    Args:
        schema: Schema de entrada.

    Returns:
        frozenset[str]: Os nomes dos campos.
    """
    # Sem None, o pydantic tira o Annotated de Dia da anotação e põe o validador em campo.metadata.
    return frozenset(
        nome for nome, campo in schema.model_fields.items() if _e_dia(campo.annotation) or _traz_dia(campo.metadata)
    )


_DESCRICAO_PESQUISA = (
    "Termo de busca. Uma lista dispara uma busca por item, e a coluna "
    "`termo_busca` diz de qual item veio cada linha."
)


def _recusar_pesquisa_vazia(pesquisa: str | list[str]) -> None:
    """Levanta ``ValueError`` se não há termo ou se algum é vazio ou só espaços.

    Args:
        pesquisa: Termo ou lista de termos recebidos em ``pesquisa``.

    Raises:
        ValueError: Se não há termo ou se algum está em branco.
    """
    termos = [pesquisa] if isinstance(pesquisa, str) else pesquisa
    if not termos or any(not termo.strip() for termo in termos):
        raise ValueError("'pesquisa' é obrigatória e não pode ser vazia.")


# Frase que `campo_de_ids` põe no fim da descrição; o teste de tipos canônicos a procura nos ids.
FRASE_DA_LISTA_DE_IDS = " Uma lista faz uma consulta por item."
# A mesma, onde a API aceita vários valores de uma vez (o ``or`` do Olinda, do Banco Central).
FRASE_DA_LISTA_NUMA_CONSULTA = " Uma lista vai numa consulta só."


def campo_de_ids(
    descricao: str, exemplo: Any, *, obrigatorio: bool = False, numa_consulta: bool = False
) -> Any:
    """Campo de id que aceita valor ou lista, para as tabelas das APIs de Dados Abertos.

    Args:
        descricao: O que o id identifica; a frase sobre a lista vai depois.
        exemplo: Um id real, que vira os exemplos ``exemplo`` e ``[exemplo]``.
        obrigatorio: Se o campo é obrigatório (sem ele, o padrão é ``None``).
        numa_consulta: Se a lista vai numa consulta só, e não numa por item.

    Returns:
        O ``Field`` do pydantic.
    """
    return Field(
        PydanticUndefined if obrigatorio else None,
        description=descricao + (FRASE_DA_LISTA_NUMA_CONSULTA if numa_consulta else FRASE_DA_LISTA_DE_IDS),
        examples=[exemplo, [exemplo]],
    )


class InputBase(BaseModel):
    """Base de todo schema de entrada de ``raspar()``.

    Atributos de classe:
        aliases_deprecados: Nomes antigos de parâmetro aceitos por um ciclo de
            versão, mapeados para o nome canônico. O uso emite
            ``DeprecationWarning`` (ver :func:`validar_entrada`).
        filtros_locais: Campos que o raspador aplica depois da coleta, sobre o resultado inteiro. A
            lista neles vai como veio, e não vira uma busca por item.
    """

    # ``arbitrary_types_allowed`` é exigido por ``paginas``, que aceita ``range``,
    # tipo que o pydantic não valida nativamente. ``coerce_numbers_to_str`` mantém
    # chamadas como ``raspar(numero=2350)``, que antes dos schemas iam ao portal como texto.
    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True, coerce_numbers_to_str=True)

    aliases_deprecados: ClassVar[dict[str, str]] = {}
    filtros_locais: ClassVar[frozenset[str]] = frozenset()

    def _recusar_invertido(self, inicio: str, fim: str) -> None:
        """Levanta ``ValueError`` se o campo ``inicio`` passa do campo ``fim``; ponta ausente ou em branco não conta.

        Args:
            inicio: Nome do campo do começo do intervalo.
            fim: Nome do campo do fim.

        Raises:
            ValueError: Se o intervalo estiver invertido.
        """
        pontas = (getattr(self, inicio), getattr(self, fim))
        de, ate = (ponta.strip() if isinstance(ponta, str) else ponta for ponta in pontas)
        if de and ate and de > ate:
            raise ValueError(f"'{inicio}' ({de}) não pode ser posterior a '{fim}' ({ate}).")


class PesquisaObrigatoriaMixin(InputBase):
    """``pesquisa`` obrigatória, para fontes que só buscam por termo."""

    pesquisa: str | list[str] = Field(
        description=_DESCRICAO_PESQUISA,
        examples=["natjus", ["natjus", "saude"]],
    )

    @field_validator("pesquisa")
    @classmethod
    def _validar_pesquisa(cls, pesquisa: str | list[str]) -> str | list[str]:
        """Recusa termo vazio, que viraria uma busca sem filtro baixando todas as páginas."""
        _recusar_pesquisa_vazia(pesquisa)
        return pesquisa


class PesquisaOpcionalMixin(InputBase):
    """``pesquisa`` opcional, para fontes que também buscam só por filtros."""

    pesquisa: str | list[str] = Field(
        default="",
        description=_DESCRICAO_PESQUISA + " Vazio busca só pelos demais filtros.",
        examples=["doenças raras", ["doenças raras", "medicamentos órfãos"]],
    )

    def _exigir_criterio(self, motivo: str, *opcoes: str) -> None:
        """Levanta ``ValueError`` se algum termo está em branco e nenhum filtro veio.

        Args:
            motivo: O que a fonte faz com a busca sem critério, para a mensagem.
            *opcoes: Campos que não bastam como critério: os que, como ``paginas``, dizem como coletar, e os
                filtros que sozinhos trariam quase a base toda.

        Raises:
            ValueError: Se a busca não tem critério nenhum.
        """
        termos = [self.pesquisa] if isinstance(self.pesquisa, str) else self.pesquisa
        filtros = self.model_dump(exclude={"pesquisa", "paginas", *opcoes}).values()
        if any(not termo.strip() for termo in termos) and not any(str(filtro or "").strip() for filtro in filtros):
            raise ValueError(f"informe 'pesquisa' ou ao menos um filtro: {motivo}")


class PesquisaComOperadoresMixin(PesquisaOpcionalMixin):
    """``pesquisa`` opcional, para portais com ``AND``, ``OR``, aspas e parênteses."""

    @field_validator("pesquisa")
    @classmethod
    def _conferir_operadores(cls, pesquisa: str | list[str]) -> str | list[str]:
        """Recusa a busca malformada, que o portal responde sem acusar o erro."""
        for termo in [pesquisa] if isinstance(pesquisa, str) else pesquisa:
            cls._conferir_termo(termo)
        return pesquisa

    @classmethod
    def _conferir_termo(cls, termo: str) -> None:
        """Levanta ``ValueError`` se o portal não entende o termo; o schema da fonte acrescenta as regras dela."""
        ler_busca(termo)


class PesquisaLocalMixin(PesquisaComOperadoresMixin):
    """``pesquisa`` das fontes que entregam tudo e em que o raspe filtra, com ``avaliar_busca``."""

    @classmethod
    def _conferir_termo(cls, termo: str) -> None:
        """Recusa também o termo sem letra nem número, que casaria com qualquer registro."""

        def conferir(pedaco: str) -> bool:
            if not re.search(r"[^\W_]", pedaco):
                raise ValueError(f"o termo {pedaco!r} da busca {termo!r} não tem letra nem número.")
            return True

        avaliar_busca(termo, conferir)
        # Os sinais soltos ("-") não são termos: uma busca só com eles traria tudo.
        if termo.strip() and not ler_busca(termo):
            conferir(termo)


class PesquisaNavegadorMixin(InputBase):
    """``pesquisa`` obrigatória e de texto único, para os raspadores com navegador.

    Os raspadores com Playwright preenchem um campo de formulário e não
    percorrem listas, por isso o tipo não aceita ``list[str]``. O termo vazio
    é recusado aqui, antes de abrir o navegador, como em
    :class:`PesquisaObrigatoriaMixin`.
    """

    pesquisa: str = Field(
        description="Termo de busca digitado no formulário do portal. Não aceita lista.",
        examples=["doença rara"],
    )

    @field_validator("pesquisa")
    @classmethod
    def _validar_pesquisa(cls, pesquisa: str) -> str:
        """Recusa termo vazio, que só seria percebido depois de abrir o navegador."""
        _recusar_pesquisa_vazia(pesquisa)
        return pesquisa


class PaginasMixin(InputBase):
    """Seleção das páginas de resultado a baixar."""

    # Sem ``examples``: o pydantic serializa os exemplos para JSON ao montar o
    # schema, e ``range`` não tem forma JSON. O exemplo vai na descrição.
    paginas: range | None = Field(
        default=None,
        description=(
            "Páginas de resultado a baixar, como `range`; a primeira página é 1, e "
            "`range(1, 3)` baixa as duas primeiras. Sem valor, baixa todas."
        ),
    )

    @field_validator("paginas")
    @classmethod
    def _validar_paginas(cls, paginas: range | None) -> range | None:
        """Recusa seleções que o paginador não sabe percorrer.

        ``BaseScraper._set_paginas`` corta o ``stop`` no total de páginas, mas
        aceitaria página 0 ou negativa e as mandaria ao servidor como posição
        inválida.
        """
        if paginas is None:
            return paginas
        if paginas.step <= 0:
            raise ValueError("'paginas' não aceita range decrescente.")
        if not paginas:
            raise ValueError("'paginas' não pode ser uma seleção vazia.")
        if paginas.start < 1:
            raise ValueError("'paginas' começa em 1; a página 0 não existe.")
        return paginas


class IntervaloDatasMixin(InputBase):
    """Filtro por período, com os dias em ``YYYY-MM-DD`` (:data:`Dia`), o início até o fim."""

    data_inicio: Dia | None = Field(
        default=None,
        description="Data inicial do período, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.",
        examples=["2024-01-01"],
    )
    data_fim: Dia | None = Field(
        default=None,
        description="Data final do período, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD.",
        examples=["2024-12-31"],
    )

    @model_validator(mode="after")
    def _inicio_ate_o_fim(self) -> "IntervaloDatasMixin":
        """Recusa o período invertido; o dia em branco, que :data:`Dia` deixa passar, não entra na conta."""
        self._recusar_invertido("data_inicio", "data_fim")
        return self


class PeriodoDeArquivosAnuaisMixin(IntervaloDatasMixin):
    """Período nas fontes com um arquivo por ano (``ArquivosAnuaisScraper``): ``data_inicio`` é obrigatória."""

    data_fim: Dia | None = Field(
        default=None,
        description="Último dia do período, nos mesmos formatos; sem ela, vai até hoje.",
        examples=["2016-12-31"],
    )

    @field_validator("data_fim")
    @classmethod
    def _fim_em_branco(cls, fim: Any) -> Any:
        """Lê o texto em branco como sem ``data_fim``."""
        return str(fim or "").strip() or None

    @model_validator(mode="after")
    def _exigir_inicio(self) -> "PeriodoDeArquivosAnuaisMixin":
        """Recusa a busca sem ``data_inicio``, que baixaria todos os anos, e a que começa no futuro."""
        inicio = str(self.data_inicio or "").strip()
        if not inicio:
            raise ValueError("informe 'data_inicio': cada ano do período é um arquivo a baixar.")
        if inicio > date.today().isoformat():
            raise ValueError(f"'data_inicio' ({inicio}) está no futuro.")
        return self


class AnoMixin(InputBase):
    """Filtro por ano. Schemas concretos redeclaram o campo para dizer o que o ano filtra."""

    ano: int | None = Field(default=None, description="Ano, com quatro dígitos.", examples=[2024])

    @field_validator("ano", mode="before")
    @classmethod
    def _ano_vazio_e_nulo(cls, ano: Any) -> Any:
        """Aceita ``ano=""``, o default antigo de CFM e NYT, como sem filtro."""
        return None if ano == "" else ano

    @field_validator("ano")
    @classmethod
    def _ano_com_quatro_digitos(cls, ano: int | None) -> int | None:
        """Recusa ano fora de 1000 a 9999, que nenhuma fonte entende como ano."""
        if ano is not None and not 1000 <= ano <= 9999:
            raise ValueError(f"'ano' precisa ter quatro dígitos (ex.: 2024); veio {ano}.")
        return ano


class FormatoCsvMixin(InputBase):
    """Escolha entre o JSON e o CSV que a API publica da mesma consulta (``Rota.formatos``)."""

    formato: Literal["json", "csv"] = Field(
        default="json",
        description=(
            "Formato em que a API entrega a consulta: `json` ou `csv`. As linhas são as mesmas; no CSV, as colunas "
            "que ele não traz saem nulas."
        ),
        examples=["csv"],
    )


class AutoriaMixin(InputBase):
    """Filtros por número e autor das APIs de proposições da Câmara e de processos do Senado.

    Fica fora dos nomes canônicos: outras fontes têm ``numero`` de norma, que é texto.
    """

    numero: int | None = Field(
        default=None, ge=1, description="Número da identificação (o 696 de PL 696/2020).", examples=[696]
    )
    autor: TextoAparado = Field(
        default="",
        description="Nome do autor ou parte dele; vazio não filtra.",
        examples=["Adriana Ventura", "Humberto Costa"],
    )
    id_autor: int | None = Field(
        default=None,
        ge=1,
        description=(
            "Código do parlamentar autor nos Dados Abertos da casa consultada: o `id` do deputado na Câmara, "
            "o código do parlamentar no Senado."
        ),
        examples=[204528, 5008],
    )


class OutputRaiz(BaseModel):
    """Raiz de todo schema de saída: uma linha do DataFrame de ``raspar()``.

    As tabelas das APIs de Dados Abertos sem busca por termo herdam daqui
    direto, sem ``termo_busca``: nelas, a coluna do id pedido (``id_votacao``,
    ``id_proposicao``...) diz de onde veio cada linha. As demais herdam de
    :class:`OutputBase`.
    """

    model_config = ConfigDict(extra="forbid")

    @classmethod
    def colunas(cls) -> list[str]:
        """Ordem das colunas no DataFrame: a ordem em que o schema as declara.

        Returns:
            Lista com o nome das colunas, na ordem em que ``raspar()`` as devolve.
        """
        return list(cls.model_fields)

    @classmethod
    def colunas_da_fonte(cls) -> list[str]:
        """Colunas que o parser do raspador extrai; aqui, todas as do schema.

        É o valor do atributo de classe ``colunas`` dos raspadores com schema. Os
        raspadores de :mod:`raspe.api_scraper` tiram dele as colunas de id, que
        acrescentam depois do parser.

        Returns:
            Lista com o nome das colunas, na ordem declarada.
        """
        return cls.colunas()


class OutputBase(OutputRaiz):
    """Base dos schemas de saída com ``termo_busca``: uma linha do DataFrame de ``raspar()``."""

    termo_busca: str = Field(
        description=(
            "Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa "
            "busca com lista, o item da lista."
        ),
        examples=["natjus"],
    )

    @classmethod
    def colunas(cls) -> list[str]:
        """Ordem das colunas no DataFrame: as próprias do raspador, depois as da base.

        A ordem dos campos no pydantic põe os da base primeiro; o DataFrame põe
        ``termo_busca`` por último, porque ela é acrescentada depois do parser.

        Returns:
            Lista com o nome das colunas, na ordem em que ``raspar()`` as devolve.
        """
        return cls.colunas_da_fonte() + list(OutputBase.model_fields)

    @classmethod
    def colunas_da_fonte(cls) -> list[str]:
        """Colunas que o parser do raspador extrai, sem as que ``raspar()`` acrescenta.

        É o valor do atributo de classe ``colunas`` dos raspadores com schema.

        Returns:
            Lista com o nome das colunas próprias do schema, na ordem declarada.
        """
        return [nome for nome in cls.model_fields if nome not in OutputBase.model_fields]


def _resolver_aliases(schema: type[InputBase], parametros: dict[str, Any]) -> dict[str, Any]:
    """Troca nomes deprecados pelo canônico, avisando com ``DeprecationWarning``.

    Args:
        schema: Schema de entrada com o mapa ``aliases_deprecados``.
        parametros: Kwargs recebidos por ``raspar()``.

    Returns:
        Cópia dos kwargs com os nomes canônicos.

    Raises:
        ValidationError: Se o nome antigo e o canônico vierem juntos.
    """
    resolvidos = dict(parametros)
    for antigo, canonico in schema.aliases_deprecados.items():
        if antigo not in resolvidos:
            continue
        if canonico in resolvidos:
            raise ValidationError(
                f"Não é possível passar '{canonico}' e '{antigo}' ao mesmo tempo. "
                f"Use apenas '{canonico}'."
            )
        resolvidos[canonico] = resolvidos.pop(antigo)
        warnings.warn(
            f"O parâmetro '{antigo}' está descontinuado e será removido. Use '{canonico}'.",
            DeprecationWarning,
            stacklevel=nivel_de_pilha_fora_do_pacote(),
        )
    return resolvidos


def descrever_tipo(anotacao: Any) -> str:
    """Descreve em português o tipo declarado num campo de schema.

    Serve às mensagens de erro de :func:`validar_entrada` e à tabela de tipos
    de ``docs/colunas.md``.

    Args:
        anotacao: Anotação de tipo do campo (``FieldInfo.annotation``).

    Returns:
        Descrição curta, por exemplo ``"texto ou nulo"``.

    Examples:
        >>> descrever_tipo(str | None)
        'texto ou nulo'
    """
    nomes = {
        str: "texto",
        bytes: "bytes",
        int: "inteiro",
        float: "número",
        bool: "booleano",
        date: "data",
        range: "range",
        type(None): "nulo",
    }
    if anotacao in nomes:
        return nomes[anotacao]
    origem = get_origin(anotacao)
    if origem is Annotated:
        return descrever_tipo(get_args(anotacao)[0])
    if origem is Literal:
        return "um de " + ", ".join(repr(valor) for valor in get_args(anotacao))
    if origem in (list, frozenset):
        (item,) = get_args(anotacao)
        return f"lista de {descrever_tipo(item)}s"
    if anotacao is dict or origem is dict:
        return "objeto"
    if origem in (Union, types.UnionType):
        return " ou ".join(descrever_tipo(parte) for parte in get_args(anotacao))
    return str(anotacao)


def _sugestao(nome: str, schema: type[InputBase]) -> str:
    """Sugere o parâmetro válido mais parecido com um nome desconhecido."""
    candidatos = {campo: campo for campo in schema.model_fields}
    candidatos.update(schema.aliases_deprecados)
    return sugestao_parecida(nome, candidatos)


def _motivo_do_validador(erro: ErrorDetails) -> str:
    """O texto do ``ValueError`` de um validador, sem o ``Value error,`` que o pydantic põe na frente."""
    return str(erro["ctx"]["error"]) if erro["type"] == "value_error" else erro["msg"]


def _mensagem_de_erro(exc: PydanticValidationError, schema: type[InputBase], metodo: str) -> str:
    """Traduz os erros do pydantic para uma mensagem em português, um parâmetro por linha.

    Um campo com união de tipos (``str | list[str]``) gera um erro por variante;
    as linhas se agrupam pelo nome do parâmetro para que ele apareça uma vez. O erro
    do validador do modelo inteiro, que não tem campo, vem por último, só com o motivo.
    """
    por_campo: dict[str, list[ErrorDetails]] = {}
    do_modelo = []
    for erro in exc.errors():
        if erro["loc"]:
            por_campo.setdefault(str(erro["loc"][0]), []).append(erro)
        else:
            do_modelo.append(f"  - {_motivo_do_validador(erro)}")

    linhas = []
    for campo, erros in por_campo.items():
        tipos = {erro["type"] for erro in erros}
        if "extra_forbidden" in tipos:
            motivo = "parâmetro desconhecido" + _sugestao(campo, schema)
        elif "missing" in tipos:
            motivo = "parâmetro obrigatório ausente"
        elif "value_error" in tipos:
            motivo = _motivo_do_validador(next(erro for erro in erros if erro["type"] == "value_error"))
        elif erros[0]["type"] == "greater_than_equal":
            motivo = f"valor {erros[0]['input']!r} inválido; o mínimo é {erros[0]['ctx']['ge']}"
        elif erros[0]["type"] == "less_than_equal":
            motivo = f"valor {erros[0]['input']!r} inválido; o máximo é {erros[0]['ctx']['le']}"
        else:
            esperado = descrever_tipo(schema.model_fields[campo].annotation)
            motivo = f"valor {erros[0]['input']!r} inválido; esperado {esperado}"
        linhas.append(f"  - '{campo}': {motivo}")
    linhas += do_modelo

    aceitos = ", ".join(schema.model_fields)
    return f"{metodo} recebeu parâmetros inválidos:\n" + "\n".join(linhas) + f"\nParâmetros aceitos: {aceitos}."


def validar_entrada(schema: type[InputBase], parametros: dict[str, Any], metodo: str) -> dict[str, Any]:
    """Valida os kwargs de ``raspar()`` contra o schema de entrada.

    A ordem importa: os aliases deprecados são trocados antes da validação,
    porque ``extra="forbid"`` recusaria o nome antigo.

    Args:
        schema: Schema de entrada do raspador.
        parametros: Kwargs recebidos por ``raspar()``.
        metodo: Nome do método para a mensagem de erro (ex.: ``"ScraperCFM.raspar()"``).

    Returns:
        Todos os campos do schema, com os valores validados e os defaults
        preenchidos. ``pesquisa`` sempre aparece, o que dá a todo raspador a
        coluna ``termo_busca``.

    Raises:
        ValidationError: Se houver parâmetro desconhecido, obrigatório ausente
            ou valor de tipo errado.
    """
    resolvidos = _resolver_aliases(schema, parametros)
    try:
        modelo = schema.model_validate(resolvidos)
    except PydanticValidationError as exc:
        raise ValidationError(_mensagem_de_erro(exc, schema, metodo)) from exc
    return modelo.model_dump()


def _aceita_nulo(anotacao: Any) -> bool:
    """Diz se a anotação é uma união com ``None`` (``int | None``)."""
    return get_origin(anotacao) in (Union, types.UnionType) and type(None) in get_args(anotacao)


def _tipos(anotacao: Any) -> set[Any]:
    """Os tipos que a anotação aceita, fora o ``None``: ``int | None`` -> ``{int}``."""
    return set(get_args(anotacao)) - {type(None)} if _aceita_nulo(anotacao) else {anotacao}


def _dtype(anotacao: Any) -> str | None:
    """Dtype do pandas que guarda a coluna sem perder o tipo: inteiro com nulo vira ``Int64``.

    O ``float`` vira ``float64`` mesmo quando a página só traz números redondos, que o JSON
    manda sem a parte decimal e o pandas leria como inteiros.
    """
    tipos = _tipos(anotacao)
    if tipos == {int}:
        return "Int64"
    if tipos == {float}:
        return "float64"
    if tipos == {bool}:
        return "boolean"
    return None


def _so_texto(serie: pd.Series) -> bool:
    """Diz se a coluna só traz texto ou nulo: ``object`` de texto e nulo, ou toda nula (também ``float64`` de NaN)."""
    return serie.isna().all() or (serie.dtype == object and infer_dtype(serie, skipna=True) == "string")


def _com_dtype_de_texto(df: pd.DataFrame, schema: type[OutputRaiz]) -> pd.DataFrame:
    """Dá o dtype de texto à coluna ``str`` que o pandas deixou sem ele, se ela só traz texto ou nulo.

    O pandas só infere o dtype de texto de valores: a coluna sem nenhum (o resultado vazio, a coluna
    toda nula) fica ``object`` ou ``float64``, e a busca por lista que junta uma dessas a uma de texto
    também sai ``object``. A coluna com valor de outro tipo fica como veio. No pandas 2, o dtype de
    texto é ``object``, e só a coluna ``float64`` toda nula muda.

    Args:
        df: DataFrame com as colunas do schema.
        schema: Schema de saída.

    Returns:
        pd.DataFrame: O DataFrame, com o dtype de texto nessas colunas.
    """
    texto = pd.Series(["texto"]).dtype
    colunas = [
        coluna for coluna, campo in schema.model_fields.items()
        if _tipos(campo.annotation) == {str} and df[coluna].dtype != texto and _so_texto(df[coluna])
    ]
    return df.astype(dict.fromkeys(colunas, texto)) if colunas else df


def conferir_saida(df: pd.DataFrame, schema: type[OutputRaiz], metodo: str) -> pd.DataFrame:
    """Confere as colunas do DataFrame de ``raspar()`` contra o schema de saída.

    - Sem linhas: devolve um DataFrame vazio com as colunas do schema, para que
      a busca sem resultado tenha a mesma forma da busca com resultado. A coluna que
      já veio guarda o dtype (o ``Int64`` das tabelas das APIs); a que falta sai ``object``, ou
      com o dtype de texto, se for ``str``.
    - Com linhas e as colunas do schema: devolve as colunas na ordem do schema.
    - Com ou sem linhas, a coluna de texto sai com o dtype de texto, também a toda nula
      (ver :func:`_com_dtype_de_texto`).
    - Com linhas e colunas divergentes: emite ``UserWarning`` e devolve os dados
      como vieram. A divergência é defeito do raspe, que a suíte anti-drift
      (``tests/schemas/``) existe para pegar antes do merge; levantar exceção
      aqui jogaria fora uma coleta que pode ter levado horas.

    Args:
        df: DataFrame montado por ``raspar()``.
        schema: Schema de saída do raspador.
        metodo: Nome do método para a mensagem do warning.

    Returns:
        DataFrame conferido.
    """
    colunas = schema.colunas()
    if len(df) == 0:
        # Sem linhas, a coluna repetida não tem dado a perder; o reindex recusaria o nome repetido.
        unicas: pd.DataFrame = df.loc[:, ~df.columns.duplicated()]
        novas = {coluna: object for coluna in colunas if coluna not in unicas.columns}
        df = unicas.reindex(columns=colunas).astype(novas).reset_index(drop=True)
    elif list(df.columns) != colunas and set(df.columns) == set(colunas) and df.columns.is_unique:
        df = df.reindex(columns=colunas)
    if list(df.columns) == colunas:
        return _com_dtype_de_texto(df, schema)
    faltando = [coluna for coluna in colunas if coluna not in df.columns]
    sobrando = [coluna for coluna in df.columns if coluna not in colunas]
    warnings.warn(
        f"{metodo} devolveu colunas fora do schema {schema.__name__} "
        f"(faltando: {faltando}; sobrando: {sobrando}). Isso é defeito do raspe; "
        "os dados foram mantidos como vieram.",
        UserWarning,
        stacklevel=nivel_de_pilha_fora_do_pacote(),
    )
    return df
