"""Listas de comissões por tipo e as composições prontas da API oficial de Dados Abertos do Senado.

Sete tabelas, uma linha por colegiado, que se cruzam com as de :mod:`raspe.scrapers.senado_comissoes`
pelo código do colegiado:

- ``raspe.senado_comissoes_tipo()``: as comissões do Senado em atividade, por tipo;
- ``raspe.senado_comissoes_mistas()``: as comissões mistas permanentes, com a composição;
- ``raspe.senado_comissoes_mistas_composicao()``: a composição atual de uma comissão mista, por
  dono da vaga (partido, bloco ou liderança), com as observações de cada vaga;
- ``raspe.senado_composicoes()``: a composição das comissões do Senado, por tipo, com as subcomissões;
- ``raspe.senado_composicoes_congresso()``: a composição dos colegiados do Congresso, por tipo;
- ``raspe.senado_mesa_senado()`` e ``raspe.senado_mesa_congresso()``: as mesas diretoras.

Regras da API, vistas ao vivo em 2026-12-26:

- Todas trazem só o que está em atividade hoje, sem período. O conteúdo repete, noutro recorte, o de
  ``senado_comissoes()``, ``senado_comissoes_detalhes()`` e ``senado_comissoes_membros()``. A
  composição por tipo traz a mais as vagas vazias, a data de nascimento e a foto dos senadores e, na
  das comissões permanentes, as subcomissões com os membros.
- ``/comissao/lista/{tipo}``: 16 permanentes, 2 CPIs, 3 temporárias e nenhum ``orgaos``. O ``id`` da
  resposta é igual ao ``CodigoColegiado`` em todos os registros e fica de fora.
- ``/composicao/lista/{tipo}`` responde em dois formatos: ``permanente`` (16), ``cpi`` (2) e
  ``temporaria`` (5) no do Senado; ``orgaos`` (7 conselhos e representações) e ``cpmi`` (nenhuma hoje) no
  do Congresso. Por isso os dois últimos estão em ``senado_composicoes_congresso(tipo_geral=...)``.
- ``/composicao/lista/cn/{tipo}``: ``permanente`` (5), ``mpv`` (23) e ``mesa`` (1); ``cpmi``, ``veto``,
  ``mistaEspecial``, ``trabalhoCCS`` e ``representativa`` responderam só com os metadados, e a tabela
  sai vazia.
- ``/composicao/comissao/atual/mista/{codigo}`` responde ao código inexistente só com os metadados.
- As datas vêm em AAAA-MM-DD numas rotas e em DD/MM/AAAA noutras, como a API as escreve.

Exemplo:
    >>> import raspe
    >>> permanentes = raspe.senado_composicoes().raspar(tipo="permanente")
    >>> mesa = raspe.senado_mesa_senado().raspar()
"""

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_composicoes import (
    InputSenadoComissoesMistas,
    InputSenadoComissoesMistasComposicao,
    InputSenadoComissoesTipo,
    InputSenadoComposicoes,
    InputSenadoComposicoesCongresso,
    InputSenadoMesaCongresso,
    InputSenadoMesaSenado,
    OutputSenadoComissoesMistas,
    OutputSenadoComissoesMistasComposicao,
    OutputSenadoComissoesTipo,
    OutputSenadoComposicoes,
    OutputSenadoComposicoesCongresso,
    OutputSenadoMesaCongresso,
    OutputSenadoMesaSenado,
)
from .senado_comissoes import COLEGIADOS, ScraperSenadoComissoesDetalhes


class ScraperSenadoComissoesTipo(SenadoAPIScraper):
    """Comissões do Senado em atividade, por tipo (``/comissao/lista/{tipo}``)."""

    nome = "SENADO_COMISSOES_TIPO"
    schema_entrada = InputSenadoComissoesTipo
    schema_saida = OutputSenadoComissoesTipo
    # A lista vem duas vezes embrulhada: {"colegiados": [{"colegiado": [...]}]}.
    registros = ("*", "colegiado", "colegiados")
    explodir = ("colegiado", None)
    rotas = {'tipo': Rota("/comissao/lista/{id}")}


# As coleções de um colegiado do Congresso nas rotas que escrevem as chaves com "_".
_LISTAS_DA_MESA = {
    "Cargos": "Cargo", "Membros_bloco_sf": "PartidoBloco", "Membros_bloco_sf.Membros_sf": "Membro",
    "Membros_bloco_cd": "Membro", "Membros_bloco_cd.Membros_cd": "Membro",
}
_LISTAS_DA_MISTA = {
    **_LISTAS_DA_MESA, "Membros_bloco_sf.PartidosBloco": "Partidos", "Eventos": "Evento",
    "EventosProrrogacao": "Prorrogacao", "EventosProrrogacao.Eventos": "Evento", "ObservacoesVaga": "ObservacaoVaga",
}


class ScraperSenadoComissoesMistas(SenadoAPIScraper):
    """Comissões mistas permanentes, com cargos e composição (``/comissao/lista/mistas``)."""

    nome = "SENADO_COMISSOES_MISTAS"
    schema_entrada = InputSenadoComissoesMistas
    schema_saida = OutputSenadoComissoesMistas
    registros = COLEGIADOS
    listas = {
        "Sub_comissao": "Colegiado",
        **_LISTAS_DA_MISTA,
        **{f"Sub_comissao.{caminho}": chave for caminho, chave in _LISTAS_DA_MISTA.items()},
    }
    rotas = {None: Rota("/comissao/lista/mistas")}


class ScraperSenadoMesaCongresso(SenadoAPIScraper):
    """Mesa do Congresso, com cargos e membros (``/composicao/mesaCN``)."""

    nome = "SENADO_MESA_CONGRESSO"
    schema_entrada = InputSenadoMesaCongresso
    schema_saida = OutputSenadoMesaCongresso
    registros = COLEGIADOS
    listas = _LISTAS_DA_MESA
    rotas = {None: Rota("/composicao/mesaCN")}


class ScraperSenadoComissoesMistasComposicao(SenadoAPIScraper):
    """Composição atual de comissões mistas, por dono da vaga (``/composicao/comissao/atual/mista/{codigo}``).

    ``ObservacoesColegiado`` e as ``ObservacoesProprietario`` vieram vazias em todas as respostas
    vistas: a primeira fica de fora, e as segundas, como a API as manda.
    """

    nome = "SENADO_COMISSOES_MISTAS_COMPOSICAO"
    schema_entrada = InputSenadoComissoesMistasComposicao
    schema_saida = OutputSenadoComissoesMistasComposicao
    registros = ("*", "ComissaoMista")
    sem_prefixo = ("IdentificacaoComissao",)
    listas = {
        "Eventos": "Evento", "Cargos": "Cargo",
        **{
            caminho: chave
            for casa in ("MembrosSenadores", "MembrosDeputados")
            for caminho, chave in {
                casa: "Proprietario", f"{casa}.Membros": "Membro",
                f"{casa}.Membros.Vaga.ObservacoesVaga": "ObservacaoVaga",
            }.items()
        },
    }
    rotas = {'id_colegiado': Rota("/composicao/comissao/atual/mista/{id}")}


# As coleções de uma comissão do Senado, iguais nas subcomissões.
_LISTAS_DO_SENADO = {
    "Requerimentos": "Requerimento", "Cargos": "Cargo", "Eventos": "Evento", "MembrosBloco": "MembroBloco",
    "MembrosBloco.PartidosBloco": "Partido", "MembrosBloco.Membros": "Parlamentar", "Observacoes": "Observacao",
    "Observacoes.Publicacoes": "Publicacao", "ObservacoesColegiado": "Observacao",
}


class ScraperSenadoComposicoes(SenadoAPIScraper):
    """Composição das comissões do Senado, por tipo (``/composicao/lista/{tipo}``)."""

    nome = "SENADO_COMPOSICOES"
    schema_entrada = InputSenadoComposicoes
    schema_saida = OutputSenadoComposicoes
    registros = COLEGIADOS
    listas = {
        "SubColegiados": "SubColegiado",
        **_LISTAS_DO_SENADO,
        **{f"SubColegiados.{caminho}": chave for caminho, chave in _LISTAS_DO_SENADO.items()},
    }
    rotas = {'tipo': Rota("/composicao/lista/{id}")}


class ScraperSenadoMesaSenado(SenadoAPIScraper):
    """Mesa do Senado, a Comissão Diretora, com os cargos (``/composicao/mesaSF``)."""

    nome = "SENADO_MESA_SENADO"
    schema_entrada = InputSenadoMesaSenado
    schema_saida = OutputSenadoMesaSenado
    registros = COLEGIADOS
    listas = {"Cargos": "Cargo"}
    rotas = {None: Rota("/composicao/mesaSF")}


class ScraperSenadoComposicoesCongresso(SenadoAPIScraper):
    """Composição dos colegiados do Congresso, por tipo (``/composicao/lista/cn/{tipo}``).

    Com ``tipo_geral``, os tipos que a rota geral (``/composicao/lista/{tipo}``) responde neste mesmo
    formato: os conselhos e órgãos (``orgaos``) e as CPMIs (``cpmi``).
    """

    nome = "SENADO_COMPOSICOES_CONGRESSO"
    schema_entrada = InputSenadoComposicoesCongresso
    schema_saida = OutputSenadoComposicoesCongresso
    registros = COLEGIADOS
    listas = {**ScraperSenadoComissoesDetalhes.listas, "ObservacoesVaga.Publicacoes": "Publicacao"}
    rotas = {'tipo': Rota("/composicao/lista/cn/{id}"), 'tipo_geral': Rota("/composicao/lista/{id}")}
