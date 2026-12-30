"""Cobertura dos schemas: todo raspador público tem Input e Output.

Este módulo junta os registros que os outros testes de ``tests/schemas/`` leem: a tupla
``REGISTROS`` do ``registro.py`` de cada pasta de ``tests/``. Raspador novo em
``src/raspe/scrapers/`` reprova aqui até ter o dele (com os schemas e as amostras). A
descoberta varre os módulos de :mod:`raspe.scrapers` e é conferida contra os métodos de
:mod:`raspe.orgaos`, para que um raspador exposto por um órgão não escape à varredura.
"""

import importlib
import inspect
import pkgutil
from pathlib import Path

import pytest

from raspe import schemas, scrapers
from raspe.abstract_scraper import AbstractScraper
from raspe.schemas.documentacao import descobrir_raspadores, metodos_por_raspador
from tests.schemas.registro import Registro

_PASTAS = sorted(
    arquivo.parent.name for arquivo in Path(__file__).parents[1].glob("*/registro.py")
    if arquivo.parent != Path(__file__).parent
)
_REGISTROS: list[Registro] = [
    registro for pasta in _PASTAS for registro in importlib.import_module(f"tests.{pasta}.registro").REGISTROS
]
ESPERADOS: dict[type[AbstractScraper], Registro] = {registro.raspador: registro for registro in _REGISTROS}

# Schema de entrada de cada raspador, incluídas as bases intermediárias.
ENTRADAS: dict[type[AbstractScraper], type[schemas.InputBase]] = {
    classe: classe.schema_entrada for classe in descobrir_raspadores() if classe.schema_entrada is not None
}

# Raspadores sem schema de saída -> motivo e onde fica a guarda equivalente. Só a exceção aprovada na #29.
SEM_SCHEMA_DE_SAIDA: dict[type[AbstractScraper], str] = {
    scrapers.ScraperCamaraArquivos: (
        "Cada arquivo da Câmara tem colunas próprias, que ela muda sem aviso. As colunas saem do cabeçalho do "
        "CSV; os contratos de tests/camara_arquivos/ as conferem por igualdade, e o catálogo de arquivos "
        "(raspe.schemas.camara_arquivos.ARQUIVOS) é conferido contra a página da Câmara no teste integration."
    ),
}

BASES_INTERMEDIARIAS: dict[type[AbstractScraper], str] = {
    scrapers.ScraperDatalegis: "Base de ScraperANS e ScraperANVISA, sem método público; os schemas são os das filhas.",
}

_METODOS = metodos_por_raspador()


def test_todo_raspador_esta_registrado():
    """Raspador fora das duas listas reprova, com o nome dele na mensagem."""
    fora = [
        f"{classe.__name__} (métodos: {_METODOS.get(classe) or 'nenhum'})"
        for classe in descobrir_raspadores()
        if classe not in ESPERADOS and classe not in BASES_INTERMEDIARIAS and classe not in SEM_SCHEMA_DE_SAIDA
    ]
    assert not fora, (
        f"Raspadores sem registro: {fora}. Declare schema_entrada e schema_saida e inclua o raspador em REGISTROS, "
        "no registro.py da pasta dele em tests/."
    )


def test_listas_apontam_para_raspadores_que_existem():
    """Entrada velha nas listas reprova, para o registro não acumular nome morto."""
    descobertos = set(descobrir_raspadores())
    assert len(ESPERADOS) == len(_REGISTROS), "Raspador registrado duas vezes em REGISTROS."
    assert set(ESPERADOS) <= descobertos
    assert set(BASES_INTERMEDIARIAS) <= descobertos
    assert set(SEM_SCHEMA_DE_SAIDA) <= descobertos
    assert not set(ESPERADOS) & set(BASES_INTERMEDIARIAS)
    assert not set(SEM_SCHEMA_DE_SAIDA) & (set(ESPERADOS) | set(BASES_INTERMEDIARIAS))


@pytest.mark.parametrize("classe", list(SEM_SCHEMA_DE_SAIDA), ids=lambda classe: classe.__name__)
def test_sem_schema_de_saida_tem_entrada_e_metodo(classe):
    """A exceção é só a saída: a entrada continua validada, e o método público existe."""
    assert classe.schema_saida is None and classe.schema_entrada is not None
    assert _METODOS.get(classe), f"{classe.__name__} não tem método em raspe.orgaos"


def test_todo_metodo_publico_usa_raspador_descoberto():
    """Rede de segurança da descoberta: o órgão não pode usar classe que a varredura não viu."""
    assert set(_METODOS) <= set(descobrir_raspadores())


def test_registro_aponta_para_a_propria_pasta():
    for pasta in _PASTAS:
        assert {registro.pasta for registro in importlib.import_module(f"tests.{pasta}.registro").REGISTROS} == {pasta}


@pytest.mark.parametrize("classe", list(ESPERADOS), ids=lambda classe: classe.__name__)
def test_esperado_declara_os_schemas_registrados(classe):
    registro = ESPERADOS[classe]
    assert classe.schema_entrada is registro.entrada
    assert classe.schema_saida is registro.saida
    assert _METODOS.get(classe), f"{classe.__name__} tem schema, mas nenhum método de raspe.orgaos o usa"


def test_base_intermediaria_tem_os_schemas_das_filhas():
    for base in BASES_INTERMEDIARIAS:
        filhas = [classe for classe in ESPERADOS if issubclass(classe, base)]
        assert filhas, f"{base.__name__} não tem filha registrada"
        for filha in filhas:
            assert filha.schema_entrada is base.schema_entrada
            assert filha.schema_saida is base.schema_saida


def _schemas_definidos(base: type) -> set[type]:
    """Subclasses de ``base`` definidas nos módulos de raspe.schemas, fora de raspe.schemas.base.

    As bases e os mixins moram em ``raspe.schemas.base``; os schemas concretos,
    nos módulos por raspador. A base privada de um módulo (``_Evento``, que outro
    schema do módulo herda) não conta. A varredura lê os módulos, e não ``__all__``,
    para pegar também o schema que alguém esqueceu de exportar.
    """
    encontrados: set[type] = set()
    for info in pkgutil.iter_modules(schemas.__path__):
        modulo = importlib.import_module(f"raspe.schemas.{info.name}")
        classes = [
            classe for _, classe in inspect.getmembers(modulo, inspect.isclass)
            if issubclass(classe, base) and classe.__module__ == modulo.__name__ != "raspe.schemas.base"
        ]
        bases_privadas = {
            mae for classe in classes for mae in classe.__mro__[1:]
            if mae.__name__.startswith("_") and mae.__module__ == modulo.__name__
        }
        encontrados.update(classe for classe in classes if classe not in bases_privadas)
    return encontrados


def test_todo_schema_do_pacote_tem_raspador():
    """Schema concreto sem raspador é código morto que a documentação mostraria."""
    assert _schemas_definidos(schemas.InputBase) == set(ENTRADAS.values())
    assert _schemas_definidos(schemas.OutputRaiz) == {registro.saida for registro in ESPERADOS.values()}
