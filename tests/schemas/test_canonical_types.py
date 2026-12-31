"""Nomes e tipos canônicos dos schemas.

Os parâmetros comuns a vários raspadores (pesquisa, páginas, período, ano)
têm nome, tipo e validação definidos uma vez, nos mixins de
:mod:`raspe.schemas.base`. Este módulo reprova o schema concreto que declara
um desses campos sem herdar o mixin, que muda o tipo ao redeclarar, ou que usa
um sinônimo no lugar do nome canônico. Confere também a forma dos nomes, o
``extra="forbid"``, a presença de descrição e exemplo em todo campo, e que as
linhas das amostras passam no schema de saída.
"""

import inspect
import itertools
import math
import re
from typing import Literal, get_args, get_origin

import pandas as pd
import pytest
from pydantic import TypeAdapter

from raspe.olinda_scraper import OlindaAPIScraper
from raspe.schemas import (
    AnoMixin,
    IntervaloDatasMixin,
    OutputBase,
    PaginasMixin,
    PesquisaNavegadorMixin,
    PesquisaObrigatoriaMixin,
    PesquisaOpcionalMixin,
)
from raspe.schemas.base import FRASE_DA_LISTA_DE_IDS, FRASE_DA_LISTA_NUMA_CONSULTA
from tests.schemas.test_output_parity import acrescentadas, extrair
from tests.schemas.test_schema_coverage import ENTRADAS, ESPERADOS

# Campo canônico para os mixins que o declaram. O tipo aceito sai do próprio
# mixin, para que mudar a anotação no mixin não exija mexer aqui.
MIXINS_CANONICOS = {
    "pesquisa": (PesquisaObrigatoriaMixin, PesquisaOpcionalMixin, PesquisaNavegadorMixin),
    "paginas": (PaginasMixin,),
    "data_inicio": (IntervaloDatasMixin,),
    "data_fim": (IntervaloDatasMixin,),
    "ano": (AnoMixin,),
}

# Nomes que os raspadores usavam, ou que um raspador novo tenderia a usar, no
# lugar dos canônicos. Podem aparecer como alias deprecado, nunca como campo.
# "assunto" ao lado de ``pesquisa`` é outro filtro (o assunto do ato), e não sinônimo dela. Também não é
# sinônimo na fonte sem busca por termo que tem a coluna ``assunto`` (``COM_COLUNA_ASSUNTO``).
SINONIMOS = {
    "texto", "termo", "assunto", "q", "query", "busca", "keyword",
    "pagina", "page", "pages",
    "data_inicial", "data_final", "inicio", "fim", "begin_date", "end_date",
    "year",
}

COM_COLUNA_ASSUNTO = {
    classe.schema_entrada for classe, registro in ESPERADOS.items() if "assunto" in registro.saida.model_fields
}

_SNAKE_CASE_ASCII = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")

_ENTRADAS = sorted(set(ENTRADAS.values()), key=lambda schema: schema.__name__)
_SAIDAS = sorted({registro.saida for registro in ESPERADOS.values()}, key=lambda schema: schema.__name__)
_TODOS = _ENTRADAS + _SAIDAS


def _ids(schema):
    return schema.__name__


@pytest.mark.parametrize("schema", _ENTRADAS, ids=_ids)
def test_campo_canonico_vem_do_mixin_com_o_mesmo_tipo(schema):
    for campo, mixins in MIXINS_CANONICOS.items():
        if campo not in schema.model_fields:
            continue
        donos = [mixin for mixin in mixins if issubclass(schema, mixin)]
        assert donos, f"{schema.__name__}.{campo} declarado sem herdar {[m.__name__ for m in mixins]}"
        esperado = donos[0].model_fields[campo].annotation
        assert schema.model_fields[campo].annotation == esperado, (
            f"{schema.__name__}.{campo} mudou o tipo canônico {esperado}"
        )


@pytest.mark.parametrize("classe", list(ENTRADAS), ids=lambda classe: classe.__name__)
def test_pesquisa_na_entrada_se_e_so_se_termo_busca_na_saida(classe):
    """Sem 'pesquisa' o raspador não ganharia a coluna termo_busca; sem busca por termo, a coluna seria vazia.

    As tabelas das APIs sem busca por termo (schema de saída direto de ``OutputRaiz``)
    não têm nenhuma das duas: a coluna do id pedido diz de onde veio cada linha.
    """
    com_termo = classe._com_termo_busca()
    assert ("pesquisa" in ENTRADAS[classe].model_fields) == com_termo


def _lista_de_ids(anotacao) -> bool:
    """Diz se o campo aceita lista de ids: ``X | list[X]``, com ``X`` que não é ``Literal`` (opção, e não id)."""
    listas = [parte for parte in get_args(anotacao) if get_origin(parte) is list]
    return any(get_origin(get_args(lista)[0]) is not Literal for lista in listas)


@pytest.mark.parametrize("schema", _ENTRADAS, ids=_ids)
def test_id_que_aceita_lista_sai_de_campo_de_ids(schema):
    """O id montado à mão diverge na frase sobre a lista, nos exemplos e no default; ``campo_de_ids`` os fixa."""
    for nome, campo in schema.model_fields.items():
        if nome == "pesquisa" or nome in schema.filtros_locais:
            continue
        if not _lista_de_ids(campo.annotation):
            continue
        exemplo = campo.examples[0] if campo.examples else None
        assert (
            (campo.description or "").endswith((FRASE_DA_LISTA_DE_IDS, FRASE_DA_LISTA_NUMA_CONSULTA))
            and campo.examples == [exemplo, [exemplo]]
            and (campo.is_required() or (campo.default is None and campo.default_factory is None))
        ), f"{schema.__name__}.{nome} montado sem campo_de_ids"


@pytest.mark.parametrize("classe", ENTRADAS, ids=lambda classe: classe.__name__)
def test_frase_da_lista_diz_o_que_o_raspador_faz(classe):
    """Só o filtro das tabelas do Olinda leva a lista inteira numa consulta; o id no caminho faz uma por item."""
    filtros = set().union(*(rota.filtros for rota in classe.rotas.values())) if issubclass(
        classe, OlindaAPIScraper) else set()
    for nome, campo in ENTRADAS[classe].model_fields.items():
        outra = FRASE_DA_LISTA_DE_IDS if nome in filtros else FRASE_DA_LISTA_NUMA_CONSULTA
        assert not (campo.description or "").endswith(outra), nome


# Campos com exemplo em maiúsculas que vão à fonte como o usuário os escreve, e o motivo.
ESCRITOS_COMO_VIERAM = {
    "InputCamaraDeputados.sigla_partido": "a API tem PCdoB",
    "InputCamaraProposicoes.sigla_partido_autor": "a API tem PCdoB",
    "InputCamaraOrgaos.sigla": "a API tem CN-Covid19 e Corpi-CeDI",
    "InputCamaraPartidos.sigla": "a API tem PCdoB",
    "InputSenadoDocumentos.sigla_colegiado": "a API tem Mesa e CEsp, e a rota diferencia a caixa",
    "InputSenadoReunioesDocumentos.sigla_comissao": "a API tem CEsp, e a rota diferencia a caixa",
    "InputSenadoNormas.tipo": "a API tem ADCon",
    "InputSenadoAtasNotas.fornecedor": "a API diferencia a caixa, e 12 nomes das notas têm minúsculas",
}


def _texto_em_maiusculas(campo) -> bool:
    """Diz se os exemplos do campo são todos texto em maiúsculas, com alguma letra (``PEC``, ``PEC 45/2019``)."""
    exemplos = [
        item for exemplo in campo.examples or [] for item in (exemplo if isinstance(exemplo, list) else [exemplo])
    ]
    return bool(exemplos) and all(
        isinstance(item, str) and item == item.upper() and any(letra.isalpha() for letra in item) for item in exemplos
    )


@pytest.mark.parametrize("schema", _ENTRADAS, ids=_ids)
def test_codigo_em_maiusculas_vai_maiusculo_a_fonte(schema):
    """Parte das rotas do Senado diferencia a caixa: ``sigla=pec`` volta vazia, sem aviso.

    O campo cujos exemplos são códigos em maiúsculas usa ``TextoMaiusculo``, salvo em
    ``ESCRITOS_COMO_VIERAM``; ``Literal`` já fixa a caixa.
    """
    for nome, campo in schema.model_fields.items():
        if nome == "pesquisa" or f"{schema.__name__}.{nome}" in ESCRITOS_COMO_VIERAM:
            continue
        if not _texto_em_maiusculas(campo):
            continue
        partes = (campo.annotation, *get_args(campo.annotation))
        # O Annotated é o do Literal que na_grafia_do_portal lê sem caixa, numa união.
        if any(Literal in (get_origin(parte), get_origin(getattr(parte, "__origin__", None))) for parte in partes):
            continue
        adaptador = TypeAdapter(campo.rebuild_annotation())
        assert adaptador.validate_python(" pec ") == "PEC", f"{schema.__name__}.{nome} sem TextoMaiusculo"


@pytest.mark.parametrize("chave", ESCRITOS_COMO_VIERAM)
def test_excecao_de_maiusculas_aponta_para_campo(chave):
    nome_schema, nome = chave.split(".")
    schema = next(schema for schema in _ENTRADAS if schema.__name__ == nome_schema)
    assert _texto_em_maiusculas(schema.model_fields[nome]), f"{chave} não precisa mais da exceção"


@pytest.mark.parametrize("schema", _ENTRADAS, ids=_ids)
def test_sinonimo_nao_vira_campo(schema):
    campos = set(schema.model_fields)
    outro_filtro = "pesquisa" in campos or schema in COM_COLUNA_ASSUNTO
    assert not campos & (SINONIMOS - {"assunto"} if outro_filtro else SINONIMOS)


@pytest.mark.parametrize("schema", _ENTRADAS, ids=_ids)
def test_alias_deprecado_aponta_para_campo_e_nao_e_campo(schema):
    for antigo, canonico in schema.aliases_deprecados.items():
        assert canonico in schema.model_fields, f"alias '{antigo}' aponta para '{canonico}', que não é campo"
        assert antigo not in schema.model_fields


@pytest.mark.parametrize("schema", _TODOS, ids=_ids)
def test_nomes_em_snake_case_ascii(schema):
    fora = [nome for nome in schema.model_fields if not _SNAKE_CASE_ASCII.match(nome)]
    assert not fora


@pytest.mark.parametrize("schema", _TODOS, ids=_ids)
def test_schema_recusa_campo_extra(schema):
    assert schema.model_config.get("extra") == "forbid"


@pytest.mark.parametrize("schema", _TODOS, ids=_ids)
def test_todo_campo_tem_descricao_e_exemplo_valido(schema):
    for nome, campo in schema.model_fields.items():
        assert campo.description, f"{schema.__name__}.{nome} sem descrição"
        if nome == "paginas":
            # range não tem forma JSON; o exemplo está na descrição do mixin.
            continue
        assert campo.examples, f"{schema.__name__}.{nome} sem exemplo"
        adaptador = TypeAdapter(campo.annotation)
        for exemplo in campo.examples:
            adaptador.validate_python(exemplo, strict=True)


@pytest.mark.parametrize("classe", list(ESPERADOS), ids=lambda classe: classe.__name__)
def test_linhas_da_amostra_passam_no_schema_de_saida(classe):
    """Tipo de coluna errado (número como texto, booleano como texto) reprova aqui."""
    registro = ESPERADOS[classe]
    # As colunas que raspar() acrescenta depois do parser recebem o primeiro exemplo do schema.
    df = extrair(registro, registro.amostras[0]).assign(
        **{coluna: registro.saida.model_fields[coluna].examples[0] for coluna in acrescentadas(registro)}
    )
    for linha in df.to_dict(orient="records"):
        # O pandas guarda texto ausente como NaN e inteiro ausente (Int64) como NA; o schema os declara como None.
        normalizada = {
            coluna: None if valor is pd.NA or (isinstance(valor, float) and math.isnan(valor)) else valor
            for coluna, valor in linha.items()
        }
        registro.saida.model_validate(normalizada, strict=True)


# Campos iguais (nome, tipo e descrição) que dois schemas de saída podem declarar cada um no próprio corpo.
# Acima disso, a repetição sai de uma base comum (``_Norma``, ``_Votacao``, ``_Proposicao``...).
LIMITE_DE_CAMPOS_COPIADOS = 4
# Pares acima do limite que não cabem numa base, e o motivo.
COPIAS_SEM_BASE = {
    ("OutputBcbEntidades", "OutputBcbEntidadesCooperativas"): (
        "as entidades intercalam o tipo e a esfera pública entre a natureza jurídica e os nomes: a base mudaria a "
        "ordem da API"
    ),
    ("OutputCamaraDeputados", "OutputCamaraDeputadosHistorico"): (
        "o histórico intercala `nome_eleitoral` e troca a ordem de `email` e `url_foto`: a base mudaria a ordem da API"
    ),
    ("OutputCamaraMesa", "OutputCamaraPartidosLideres"): (
        "`cod_titulo` e `data_fim` não têm valor comum nas amostras das duas tabelas para servir de exemplo"
    ),
    ("OutputSenadoSessoesDetalhes", "OutputSenadoSessoesResumo"): (
        "o resumo põe `local` logo depois de `data_prevista` e troca a ordem de `tipo_sessao_sigla` e "
        "`tipo_sessao_tipo_deliberativa`: a base mudaria a ordem da API"
    ),
    ("OutputSenadoSupridosMovimentacoes", "OutputSenadoSupridosTransacoes"): (
        "as transações intercalam `tipo_inscricao_temp` e trocam a ordem de `valor`, `numero` e `rubricas`: a base "
        "mudaria a ordem da API"
    ),
}


def _proprios(schema) -> dict[str, tuple]:
    """Campos que o schema declara no próprio corpo, sem os herdados: nome -> (tipo, descrição)."""
    return {
        nome: (schema.model_fields[nome].annotation, schema.model_fields[nome].description)
        for nome in inspect.get_annotations(schema)
        if nome in schema.model_fields
    }


def test_schemas_de_saida_tiram_os_campos_repetidos_de_uma_base():
    proprios = {schema: _proprios(schema) for schema in _SAIDAS}
    acima = {}
    for primeiro, segundo in itertools.combinations(_SAIDAS, 2):
        copiados = [nome for nome, campo in proprios[primeiro].items() if proprios[segundo].get(nome) == campo]
        if len(copiados) > LIMITE_DE_CAMPOS_COPIADOS:
            acima[primeiro.__name__, segundo.__name__] = copiados
    assert set(acima) == set(COPIAS_SEM_BASE), {par: acima.get(par) for par in set(acima) ^ set(COPIAS_SEM_BASE)}


def test_colunas_poe_termo_busca_por_ultimo():
    """A ordem de colunas() é a do DataFrame: campos do raspador, depois os da base."""

    class Exemplo(OutputBase):
        primeira: str
        segunda: int

    assert Exemplo.colunas() == ["primeira", "segunda", "termo_busca"]
