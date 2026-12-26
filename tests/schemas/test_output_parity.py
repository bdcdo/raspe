"""Paridade entre o schema de saída e o que o parser extrai das amostras.

Duas conferências por raspador registrado em ``ESPERADOS``:

- as colunas que ``_parse_page`` tira da amostra ``typical`` são as de
  ``Output.colunas()`` sem as que ``raspar()`` acrescenta depois do parser
  (``termo_busca`` ou, nas tabelas das APIs, as colunas de id), na mesma ordem;
- cada exemplo declarado no schema aparece nos valores extraídos das
  amostras, para que a documentação gerada não mostre valor inventado. As
  colunas acrescentadas ficam de fora, porque o valor delas vem de quem chama.
"""

import functools
from pathlib import Path

import pandas as pd
import pytest

from raspe.api_scraper import APIScraper, achatar
from raspe.corpo_json import ler_json
from raspe.utils import normalizar_quebras_de_linha
from tests.schemas.test_schema_coverage import ESPERADOS, Registro

_TESTES = Path(__file__).resolve().parents[1]


def extrair(registro: Registro, amostra: str) -> pd.DataFrame:
    """Roda o parser do raspador sobre uma amostra versionada (uma vez por par, com cache)."""
    return _extrair(registro, amostra).copy()


def _caminho(registro: Registro, amostra: str) -> str:
    """Caminho de uma amostra versionada do raspador."""
    return str(_TESTES / registro.pasta / "samples" / amostra)


@functools.cache
def _extrair(registro: Registro, amostra: str) -> pd.DataFrame:
    # Com as quebras de linha como ``raspar()`` as devolve, que é o que a documentação mostra.
    pagina = registro.construir()._parse_page(_caminho(registro, amostra))  # pylint: disable=protected-access
    return normalizar_quebras_de_linha(pagina)


def acrescentadas(registro: Registro) -> list[str]:
    """Colunas que ``raspar()`` põe depois do parser: as do schema que ``colunas`` não tem."""
    colunas = registro.construir().colunas
    return [coluna for coluna in registro.saida.colunas() if coluna not in colunas]


def _aparece(exemplo: object, valores: list[object]) -> bool:
    """Igualdade, ou recorte: o exemplo de um campo longo pode ser trecho do texto ou parte da lista."""
    for valor in valores:
        if valor == exemplo:
            return True
        if type(exemplo) is type(valor) and isinstance(exemplo, (str, bytes)) and exemplo in valor:
            return True
        if isinstance(exemplo, list) and exemplo and isinstance(valor, list) and all(x in valor for x in exemplo):
            return True
    return False


@pytest.mark.parametrize("classe", list(ESPERADOS), ids=lambda classe: classe.__name__)
def test_colunas_da_amostra_typical_sao_as_do_schema(classe):
    registro = ESPERADOS[classe]
    df = extrair(registro, registro.amostras[0])
    assert len(df) > 0, "a amostra typical precisa ter linhas para a paridade dizer algo"
    fora = acrescentadas(registro)
    assert fora == (["termo_busca"] if "termo_busca" in registro.saida.model_fields else fora)
    assert list(df.columns) == [coluna for coluna in registro.saida.colunas() if coluna not in fora]


# Agrupado por schema: ANS e ANVISA dividem o OutputDatalegis, e o exemplo de
# URL de cada portal só aparece na saída do raspador daquele portal.
_SCHEMAS_DE_SAIDA = sorted({registro.saida for registro in ESPERADOS.values()}, key=lambda schema: schema.__name__)


@pytest.mark.parametrize("schema", _SCHEMAS_DE_SAIDA, ids=lambda schema: schema.__name__)
def test_exemplos_do_schema_saem_das_amostras(schema):
    registros = [registro for registro in ESPERADOS.values() if registro.saida is schema]
    df = pd.concat(
        [extrair(registro, amostra) for registro in registros for amostra in registro.amostras], ignore_index=True
    )
    fora = {coluna for registro in registros for coluna in acrescentadas(registro)}
    ausentes = []
    for coluna, campo in schema.model_fields.items():
        if coluna in fora:
            continue
        assert campo.examples, f"{schema.__name__}.{coluna} sem exemplo"
        # Inteiro nulo (Int64) vem como pd.NA, que não se compara com ``==``.
        valores = [valor for valor in df[coluna].tolist() if valor is not pd.NA]
        ausentes.extend(f"{coluna}={exemplo!r}" for exemplo in campo.examples if not _aparece(exemplo, valores))
    assert not ausentes, f"exemplos de {schema.__name__} que nenhuma amostra contém: {ausentes}"


_APIS = [classe for classe, registro in ESPERADOS.items() if issubclass(classe, APIScraper)]


@pytest.mark.parametrize("classe", _APIS, ids=lambda classe: classe.__name__)
def test_coluna_de_id_que_a_api_tambem_manda_so_em_tabela_de_uma_rota(classe):
    """A coluna de id ecoa o valor pedido no lugar do campo da API de mesmo nome.

    Na tabela de uma rota só, o eco é o valor que a API mandaria (``ano`` do CEAPS,
    ``id_legislatura`` da mesa). Com outra rota, as linhas dela teriam a coluna nula, e
    o valor que a API manda se perderia em silêncio.
    """
    registro = ESPERADOS[classe]
    raspador = registro.construir()
    corpos = [ler_json(_caminho(registro, amostra)) for amostra in registro.amostras if amostra.endswith(".json")]
    itens = [item for corpo in corpos for item in raspador._itens(corpo)]  # pylint: disable=protected-access
    chaves = {chave for item in itens for chave in achatar(item)}
    ecoadas = set(classe.parametros_de_id()) & chaves
    assert not ecoadas or classe.rotas.keys() == ecoadas, f"{sorted(ecoadas)} vem da API e de outra rota"
