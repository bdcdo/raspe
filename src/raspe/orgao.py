"""Base dos objetos públicos do raspe: um objeto por órgão ou fonte, um método por coleta.

Um órgão mora em ``raspe/orgaos/<nome>.py`` e declara cada coleta com :func:`coleta`::

    class Camara(Orgao):
        '''Câmara dos Deputados.'''

        @coleta(scrapers.ScraperCamaraVotos)
        def votos(self):
            '''Votos dos deputados nas votações nominais da Câmara.'''

O método não tem corpo: o decorador o troca por um que chama ``raspar()`` do raspador, e tira do
``schema_entrada`` dele a assinatura e a seção ``Args`` da docstring.
"""

import functools
import inspect
from collections.abc import Callable
from types import FunctionType
from typing import Any, get_type_hints

import pandas as pd

from raspe.abstract_scraper import AbstractScraper
from raspe.schemas.base import InputBase

_EXEMPLOS = "\n\nExamples:\n"


def _assinatura(entrada: type[InputBase] | None) -> inspect.Signature:
    """Monta a assinatura de uma coleta: ``self`` e, só por nome, os campos do schema de entrada."""
    parametros = [inspect.Parameter("self", inspect.Parameter.POSITIONAL_OR_KEYWORD)]
    # get_type_hints tira os validadores dos tipos (``Annotated``), que só atrapalham a leitura.
    tipos = get_type_hints(entrada) if entrada is not None else {}
    for nome, campo in (entrada.model_fields if entrada is not None else {}).items():
        parametros.append(inspect.Parameter(
            nome,
            inspect.Parameter.KEYWORD_ONLY,
            default=inspect.Parameter.empty if campo.is_required() else campo.get_default(call_default_factory=True),
            annotation=tipos[nome],
        ))
    return inspect.Signature(parametros, return_annotation=pd.DataFrame)


def _documentacao(docstring: str | None, entrada: type[InputBase] | None) -> str:
    """Completa a docstring de uma coleta com ``Args`` e ``Returns``, antes dos exemplos."""
    texto, exemplos, resto = inspect.cleandoc(docstring or "").partition(_EXEMPLOS)
    campos = entrada.model_fields if entrada is not None else {}
    if campos:
        texto += "\n\nArgs:\n" + "\n".join(
            f"    {nome}: {' '.join((campo.description or '').split())}" for nome, campo in campos.items()
        )
    texto += "\n\nReturns:\n    pd.DataFrame: Uma tabela com as colunas descritas em ``docs/colunas.md``."
    return texto + exemplos + resto


def coleta(classe: type[AbstractScraper]) -> Callable[[FunctionType], Callable[..., pd.DataFrame]]:
    """Faz de um método de :class:`Orgao` a coleta de um raspador.

    Args:
        classe: Raspador que faz a coleta.

    Returns:
        Decorador que recebe o método, só com a docstring, e devolve o que coleta.
    """

    def decorar(metodo: FunctionType) -> Callable[..., pd.DataFrame]:
        nome = metodo.__name__

        @functools.wraps(metodo)
        def coletar(self: "Orgao", **kwargs: Any) -> pd.DataFrame:
            return self._raspador(nome).raspar(**kwargs)  # pylint: disable=protected-access

        coletar.__doc__ = _documentacao(metodo.__doc__, classe.schema_entrada)
        vars(coletar).update(raspador=classe, __signature__=_assinatura(classe.schema_entrada))
        return coletar

    return decorar


class Orgao:
    """Órgão ou fonte de dados, com um método por coleta. Criado por ``raspe.scraper("<nome>")``.

    Args:
        debug: Se True, mostra cada passo da coleta e guarda as páginas baixadas.
        download_path: Pasta das páginas baixadas. ``None`` usa uma pasta temporária por coleta.
        timeout: Limites de conexão e de leitura de cada pedido, em segundos. ``None`` mantém os de cada
            coleta; as que usam navegador não o leem.
        **opcoes: As opções próprias do órgão: o que mais o construtor de algum raspador dele aceitar, como
            ``headless`` nas fontes com navegador.

    Raises:
        TypeError: Se nenhuma coleta do órgão aceitar uma das opções.
    """

    def __init__(
        self,
        *,
        debug: bool = True,
        download_path: str | None = None,
        timeout: tuple[int, int] | None = None,
        **opcoes: Any,
    ) -> None:
        aceitas = {nome for classe in self.coletas().values() for nome in inspect.signature(classe).parameters}
        if desconhecidas := sorted(set(opcoes) - aceitas):
            validas = sorted({'debug', 'download_path', 'timeout'} | aceitas)
            raise TypeError(
                f"{type(self).__name__} não aceita {', '.join(desconhecidas)}. Opções: {', '.join(validas)}."
            )
        self._opcoes: dict[str, Any] = {'debug': debug, **opcoes}
        self._atributos = {
            nome: valor for nome, valor in (('download_path', download_path), ('timeout', timeout)) if valor is not None
        }
        self._raspadores: dict[str, AbstractScraper] = {}

    @classmethod
    def coletas(cls) -> dict[str, type[AbstractScraper]]:
        """Lista as coletas do órgão.

        Returns:
            Nome do método para a classe do raspador que ele usa, na ordem em que estão declarados.
        """
        return {
            nome: membro.raspador
            for classe in reversed(cls.__mro__)
            for nome, membro in vars(classe).items()
            if hasattr(membro, 'raspador')
        }

    def _raspador(self, nome: str) -> AbstractScraper:
        """Devolve o raspador de uma coleta, o mesmo em todas as chamadas do objeto.

        Reaproveitar a instância mantém a sessão, os cookies e o intervalo entre pedidos de uma chamada
        para a outra.

        Args:
            nome: Nome do método da coleta.

        Returns:
            AbstractScraper: O raspador, criado na primeira chamada.
        """
        if nome not in self._raspadores:
            classe = self.coletas()[nome]
            aceitos = inspect.signature(classe).parameters
            raspador = classe(**{opcao: valor for opcao, valor in self._opcoes.items() if opcao in aceitos})
            raspador.metodo_publico = f"{type(self).__module__.rpartition('.')[2]}.{nome}()"
            for atributo, valor in self._atributos.items():
                setattr(raspador, atributo, valor)
            self._raspadores[nome] = raspador
        return self._raspadores[nome]
