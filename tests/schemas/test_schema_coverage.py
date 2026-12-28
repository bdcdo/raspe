"""Cobertura dos schemas: todo raspador público tem Input e Output.

Este módulo é o registro que os outros testes de ``tests/schemas/`` leem.
Raspador novo em ``src/raspe/scrapers/`` reprova aqui até entrar em
``_REGISTROS`` (com os schemas e as amostras). A descoberta varre os módulos de :mod:`raspe.scrapers` e é
conferida contra as fábricas de :mod:`raspe`, para que um raspador exposto
por fábrica não escape à varredura.
"""

import importlib
import inspect
import pkgutil
from dataclasses import dataclass, field
from typing import Any

import pytest

from raspe import schemas, scrapers
from raspe.abstract_scraper import AbstractScraper
from raspe.schemas.documentacao import descobrir_raspadores, fabricas_por_raspador


@dataclass(frozen=True)
class Registro:
    """O que a suíte anti-drift sabe de um raspador ligado a schema.

    Atributos:
        raspador: Classe do raspador.
        entrada: Schema dos parâmetros de ``raspar()``.
        saida: Schema das colunas do DataFrame.
        pasta: Pasta do raspador em ``tests/``, onde ficam as amostras.
        amostras: Caminhos dentro de ``samples/``. A primeira é a ``typical``,
            que o parser lê no teste de paridade de colunas; todas servem à
            conferência dos exemplos dos schemas.
        argumentos: O que o construtor exige (o NYT exige chave, mesmo falsa).
    """

    raspador: type[AbstractScraper]
    entrada: type[schemas.InputBase]
    saida: type[schemas.OutputRaiz]
    pasta: str
    amostras: tuple[str, ...]
    argumentos: dict[str, Any] = field(default_factory=dict, hash=False)

    def construir(self) -> AbstractScraper:
        """Cria o raspador, sem tocar a rede."""
        return self.raspador(**self.argumentos)


_PAGINAS_HTML = ("raspar/page_01.html", "raspar/page_02.html", "raspar/single_page.html")
_PAGINAS_JSON = ("raspar/page_01.json", "raspar/page_02.json", "raspar/single_page.json")
_PARSE_HTML = ("parse/typical.html",)
# Cada ZIP traz todas as tabelas do ativo.
_INPI_PATENTES = ("raspar/badepiv12_ptn.zip",)
_INPI_MARCAS = ("raspar/badepiv12_mrc.zip",)
# A API do Senado não pagina: as amostras são as consultas de uma busca dividida por período.
_JANELAS_JSON = ("raspar/janela_01.json", "raspar/janela_02.json", "raspar/single_page.json")
# Tabelas das APIs de Dados Abertos: uma pasta por área, uma subpasta de samples por fábrica.
_VOTACOES_CAMARA = tuple(
    f"camara_votacoes/{arquivo}.json"
    for arquivo in ("page_01", "page_02", "single_page", "proposicao", "evento")
)


def _amostras(fabrica: str, *arquivos: str) -> tuple[str, ...]:
    return tuple(f"{fabrica}/{arquivo}.json" for arquivo in arquivos)


_POR_VOTACAO = ("votacao_01", "votacao_02")
_POR_DEPUTADO = ("deputado_01", "deputado_02")
_POR_PROPOSICAO = ("proposicao_01", "proposicao_02")


_REGISTROS = (
    Registro(
        scrapers.ScraperPresidencia, schemas.InputPresidencia, schemas.OutputPresidencia,
        "presidencia", _PAGINAS_HTML,
    ),
    Registro(scrapers.ScraperIpea, schemas.InputIpea, schemas.OutputIpea, "ipea", _PAGINAS_HTML),
    Registro(scrapers.ScraperCapes, schemas.InputCapes, schemas.OutputCapes, "capes", _PAGINAS_HTML),
    Registro(scrapers.ScraperCFM, schemas.InputCFM, schemas.OutputCFM, "cfm", _PAGINAS_HTML),
    Registro(scrapers.ScraperFolha, schemas.InputFolha, schemas.OutputFolha, "folha", _PAGINAS_HTML),
    Registro(
        scrapers.ScraperNYT, schemas.InputNYT, schemas.OutputNYT,
        "nyt", _PAGINAS_JSON, {"api_key": "chave-de-teste"},
    ),
    Registro(scrapers.ScraperCamaraDeputados, schemas.InputCamara, schemas.OutputCamara, "camara", _PAGINAS_HTML),
    Registro(scrapers.ScraperSenadoFederal, schemas.InputSenado, schemas.OutputSenado, "senado", _PAGINAS_HTML),
    Registro(
        scrapers.ScraperCamaraProposicoes, schemas.InputCamaraProposicoes, schemas.OutputCamaraProposicoes,
        "camara_proposicoes", _PAGINAS_JSON,
    ),
    Registro(
        scrapers.ScraperSenadoProcessos, schemas.InputSenadoProcessos, schemas.OutputSenadoProcessos,
        "senado_processos", _JANELAS_JSON,
    ),
    Registro(
        scrapers.ScraperSenadoProcessosDetalhes,
        schemas.InputSenadoProcessosDetalhes, schemas.OutputSenadoProcessosDetalhes,
        "senado_processos_detalhes", _amostras(
            "senado_processos_detalhes", "8294609", "8713398", "579583", "8779887", "1392559", "1433284",
            "2518574", "3197143", "2627587", "2906866", "7919597", "4900674", "9160843",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoDocumentos, schemas.InputSenadoDocumentos, schemas.OutputSenadoDocumentos,
        "senado_processos_detalhes", _amostras("senado_documentos", "processo", "autor", "colegiado"),
    ),
    Registro(
        scrapers.ScraperSenadoEmendas, schemas.InputSenadoEmendas, schemas.OutputSenadoEmendas,
        "senado_processos_detalhes", _amostras("senado_emendas", "processo", "subemendas", "autor", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoRelatorias, schemas.InputSenadoRelatorias, schemas.OutputSenadoRelatorias,
        "senado_processos_detalhes",
        _amostras("senado_relatorias", "processo", "colegiado_extinto", "senador", "referencia", "hoje"),
    ),
    Registro(
        scrapers.ScraperSenadoPrazos, schemas.InputSenadoPrazos, schemas.OutputSenadoPrazos,
        "senado_processos_detalhes", _amostras("senado_prazos", "processo", "referencia", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoBlocos, schemas.InputSenadoBlocos, schemas.OutputSenadoBlocos,
        "senado_blocos", _amostras("senado_blocos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoBlocosDetalhes, schemas.InputSenadoBlocosDetalhes, schemas.OutputSenadoBlocosDetalhes,
        "senado_blocos", _amostras("senado_blocos_detalhes", "346", "335", "337", "239"),
    ),
    Registro(
        scrapers.ScraperSenadoLiderancas, schemas.InputSenadoLiderancas, schemas.OutputSenadoLiderancas,
        "senado_blocos", _amostras("senado_liderancas", "vigentes_sf", "cn_s", "cn_n", "5012", "5350", "bloco_346"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoes, schemas.InputSenadoComissoes, schemas.OutputSenadoComissoes,
        "senado_comissoes", _amostras("senado_comissoes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesDetalhes, schemas.InputSenadoPorColegiado, schemas.OutputSenadoComissoesDetalhes,
        "senado_comissoes", _amostras("senado_comissoes_detalhes", "34", "449", "2805", "1664", "2245"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMembros, schemas.InputSenadoPorColegiado, schemas.OutputSenadoComissoesMembros,
        "senado_comissoes", _amostras("senado_comissoes_membros", "34", "38", "2805", "1363"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMistasMembros,
        schemas.InputSenadoComissoesMistasMembros, schemas.OutputSenadoComissoesMistasMembros,
        "senado_comissoes", _amostras("senado_comissoes_mistas_membros", "449", "1664"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesTipo, schemas.InputSenadoComissoesTipo, schemas.OutputSenadoComissoesTipo,
        "senado_composicoes", _amostras("senado_comissoes_tipo", "permanente", "cpi", "temporaria"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMistas, schemas.InputSenadoComissoesMistas, schemas.OutputSenadoComissoesMistas,
        "senado_composicoes", _amostras("senado_comissoes_mistas", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoComissoesMistasComposicao,
        schemas.InputSenadoComissoesMistasComposicao, schemas.OutputSenadoComissoesMistasComposicao,
        "senado_composicoes", _amostras("senado_comissoes_mistas_composicao", "1664", "449"),
    ),
    Registro(
        scrapers.ScraperSenadoComposicoes, schemas.InputSenadoComposicoes, schemas.OutputSenadoComposicoes,
        "senado_composicoes", _amostras("senado_composicoes", "permanente", "cpi", "temporaria"),
    ),
    Registro(
        scrapers.ScraperSenadoComposicoesCongresso,
        schemas.InputSenadoComposicoesCongresso, schemas.OutputSenadoComposicoesCongresso,
        "senado_composicoes", _amostras("senado_composicoes_congresso", "permanente", "orgaos", "mpv"),
    ),
    Registro(
        scrapers.ScraperSenadoMesaSenado, schemas.InputSenadoMesaSenado, schemas.OutputSenadoMesaSenado,
        "senado_composicoes", _amostras("senado_mesa_senado", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoMesaCongresso, schemas.InputSenadoMesaCongresso, schemas.OutputSenadoMesaCongresso,
        "senado_composicoes", _amostras("senado_mesa_congresso", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoReunioesDocumentos,
        schemas.InputSenadoReunioesDocumentos, schemas.OutputSenadoReunioesDocumentos,
        "senado_reunioes", _amostras("senado_reunioes_documentos", "CCJ", "CAE"),
    ),
    Registro(
        scrapers.ScraperSenadoReunioes, schemas.InputSenadoReunioes, schemas.OutputSenadoReunioes,
        "senado_reunioes", _amostras(
            "senado_reunioes", "janela_01", "janela_02", "single_page", "12437", "13159", "8508", "8524", "10815",
            "14601", "4050", "4100",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoReferencias, schemas.InputSenadoReferencias, schemas.OutputSenadoReferencias,
        "senado_referencias", _amostras(
            "senado_referencias", "destinos", "tipos_colegiado", "partidos", "classes_legislacao", "tipos_norma",
            "legislaturas", "tipos_sessao", "assuntos", "classes_processo", "tipos_documento", "entes",
            "tipos_atualizacao", "tipos_uso_palavra",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoSessoes, schemas.InputSenadoSessoes, schemas.OutputSenadoSessoes,
        "senado_sessoes",
        _amostras("senado_sessoes", "janela_01", "single_page", "oradores", "comunicado", "requerimentos"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesPauta, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesPauta,
        "senado_sessoes", _amostras("senado_sessoes_pauta", "273718", "162023", "151303", "3869", "166454"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesDetalhes, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesDetalhes,
        "senado_sessoes", _amostras(
            "senado_sessoes_detalhes", "83239", "69472", "3469", "585268", "465190", "550528", "70961", "273718",
            "550743", "39183", "70643",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesResultados,
        schemas.InputSenadoSessoesResultados, schemas.OutputSenadoSessoesResultados,
        "senado_sessoes", _amostras("senado_sessoes_resultados", "janela_01", "single_page", "datas_iso"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesCongresso,
        schemas.InputSenadoSessoesCongresso, schemas.OutputSenadoSessoesCongresso,
        "senado_sessoes",
        _amostras("senado_sessoes_congresso", "typical", "oradores", "requerimentos", "feriado", "sem_evento"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesResultadosCongresso,
        schemas.InputSenadoSessoesResultadosCongresso, schemas.OutputSenadoSessoesResultadosCongresso,
        "senado_sessoes", _amostras(
            "senado_sessoes_resultados_congresso", "single_page", "pautas", "cedulas", "continuacao",
            "lista_presenca", "intervalo", "sem_codigo",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoLegislaturas, schemas.InputSenadoLegislaturas, schemas.OutputSenadoLegislaturas,
        "senado_sessoes", _amostras("senado_legislaturas", "atual", "antiga"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesResumo, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesResumo,
        "senado_sessoes", _amostras("senado_sessoes_resumo", "449578", "550743", "83239", "69472"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesRealizadas, schemas.InputSenadoPorSessao, schemas.OutputSenadoSessoesRealizadas,
        "senado_sessoes", _amostras("senado_sessoes_realizadas", "449578", "83239", "448189", "70961"),
    ),
    Registro(
        scrapers.ScraperSenadoSessoesProximas, schemas.InputSenadoSessoesProximas, schemas.OutputSenadoSessoesProximas,
        "senado_sessoes", ("senado_sessoes_proximas/typical.ics",),
    ),
    Registro(
        scrapers.ScraperSenadoAutores, schemas.InputSenadoAutores, schemas.OutputSenadoAutores,
        "senado_tramitacao", _amostras("senado_autores", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoProcessosEmTramitacao,
        schemas.InputSenadoProcessosEmTramitacao, schemas.OutputSenadoProcessosEmTramitacao,
        "senado_tramitacao", _amostras("senado_processos_em_tramitacao", "typical", "single_page", "filtros"),
    ),
    Registro(
        scrapers.ScraperSenadoDistribuicaoAutoria,
        schemas.InputSenadoDistribuicaoAutoria, schemas.OutputSenadoDistribuicaoAutoria,
        "senado_tramitacao", _amostras("senado_distribuicao_autoria", "typical", "senador"),
    ),
    Registro(
        scrapers.ScraperSenadoDistribuicaoRelatoria,
        schemas.InputSenadoDistribuicaoRelatoria, schemas.OutputSenadoDistribuicaoRelatoria,
        "senado_tramitacao", _amostras("senado_distribuicao_relatoria", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoVetos, schemas.InputSenadoVetos, schemas.OutputSenadoVetos,
        "senado_vetos", _amostras(
            "senado_vetos", "typical", "single_page", "milhar", "no_results", "encerrados", "aposrcn", "antesrcn"
        ),
    ),
    Registro(
        scrapers.ScraperSenadoVetosDispositivos,
        schemas.InputSenadoVetosDispositivos, schemas.OutputSenadoVetosDispositivos,
        "senado_vetos", _amostras("senado_vetos_dispositivos", "typical", "veto_total", "materia"),
    ),
    Registro(
        scrapers.ScraperSenadoVetosVotacoes, schemas.InputSenadoVetosVotacoes, schemas.OutputSenadoVetosVotacoes,
        "senado_vetos", _amostras("senado_vetos_votacoes", "typical", "cedula", "sem_votos"),
    ),
    Registro(
        scrapers.ScraperSenadoNormas, schemas.InputSenadoNormas, schemas.OutputSenadoNormas,
        "senado_normas", _amostras("senado_normas", "typical", "single_page", "data", "sem_numero", "no_results"),
    ),
    Registro(
        scrapers.ScraperSenadoNormasDetalhes, schemas.InputSenadoNormasDetalhes, schemas.OutputSenadoNormasDetalhes,
        "senado_normas", _amostras(
            "senado_normas_detalhes", "identificacao", "typical", "urn", "sem_numero", "observacao", "no_results",
            "urn_inexistente", "identificacao_inexistente",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoTermos, schemas.InputSenadoTermos, schemas.OutputSenadoTermos,
        "senado_normas", _amostras("senado_termos", "typical", "tipo", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperSenadoOrcamentoLotes, schemas.InputSenadoOrcamentoLotes, schemas.OutputSenadoOrcamentoLotes,
        "senado_orcamento", _amostras("senado_orcamento_lotes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoOrcamentoOficios,
        schemas.InputSenadoOrcamentoOficios, schemas.OutputSenadoOrcamentoOficios,
        "senado_orcamento", _amostras("senado_orcamento_oficios", "typical", "single_page", "codigo"),
    ),
    Registro(
        scrapers.ScraperSenadoNotasTaquigraficas,
        schemas.InputSenadoTaquigrafia, schemas.OutputSenadoNotasTaquigraficas,
        "senado_taquigrafia", _amostras("senado_notas_taquigraficas", "sessao", "reuniao", "quarto_unico"),
    ),
    Registro(
        scrapers.ScraperSenadoVideos, schemas.InputSenadoTaquigrafia, schemas.OutputSenadoVideos,
        "senado_taquigrafia", _amostras("senado_videos", "sessao", "reuniao"),
    ),
    Registro(
        scrapers.ScraperSenadoReunioesNotas, schemas.InputSenadoReunioesNotas, schemas.OutputSenadoReunioesNotas,
        "senado_taquigrafia", _amostras("senado_reunioes_notas", "com_notas", "sem_notas"),
    ),
    Registro(
        scrapers.ScraperSenadoCeaps, schemas.InputSenadoCeaps, schemas.OutputSenadoCeaps,
        "senado_adm", _amostras("senado_ceaps", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoRecursosUtilizados,
        schemas.InputSenadoRecursosUtilizados, schemas.OutputSenadoRecursosUtilizados,
        "senado_adm", _amostras("senado_recursos_utilizados", "typical", "ano_corrente"),
    ),
    Registro(
        scrapers.ScraperSenadoAuxilioMoradia, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoAuxilioMoradia,
        "senado_adm", _amostras("senado_auxilio_moradia", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoEscritoriosApoio, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoEscritoriosApoio,
        "senado_adm", _amostras("senado_escritorios_apoio", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresAposentados,
        schemas.InputSenadoSenadoresAposentados, schemas.OutputSenadoSenadoresAposentados,
        "senado_aposentados", _amostras("senado_senadores_aposentados", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresAposentadosRegime,
        schemas.InputSenadoSenadoresAposentadosRegime, schemas.OutputSenadoSenadoresAposentadosRegime,
        "senado_aposentados", _amostras("senado_senadores_aposentados_regime", "ipc", "pssc"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresPensionistas,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoSenadoresPensionistas,
        "senado_aposentados", _amostras("senado_senadores_pensionistas", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidores, schemas.InputSenadoServidores, schemas.OutputSenadoServidores,
        "senado_servidores", _amostras("senado_servidores", "typical", "ativos", "filtrado"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresAtivos, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoServidoresAtivos,
        "senado_servidores", _amostras("senado_servidores_ativos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresAposentados,
        schemas.InputSenadoServidoresAposentados, schemas.OutputSenadoServidoresAposentados,
        "senado_servidores", _amostras(
            "senado_servidores_aposentados", "efetivos", "comissionados", "matricula_efetivo", "matricula_comissionado",
        ),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresCedidosAoSenado,
        schemas.InputSenadoServidoresCedidosAoSenado, schemas.OutputSenadoServidoresCedidosAoSenado,
        "senado_servidores", _amostras("senado_servidores_cedidos_ao_senado", "para_senado", "infraero"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresCedidosPeloSenado,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoServidoresCedidosPeloSenado,
        "senado_servidores", _amostras("senado_servidores_cedidos_pelo_senado", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresExonerados,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoServidoresExonerados,
        "senado_servidores", _amostras("senado_servidores_exonerados", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresPensionistas,
        schemas.InputSenadoServidoresPensionistas, schemas.OutputSenadoServidoresPensionistas,
        "senado_servidores", _amostras("senado_servidores_pensionistas", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoServidoresReferencias,
        schemas.InputSenadoServidoresReferencias, schemas.OutputSenadoServidoresReferencias,
        "senado_servidores", _amostras("senado_servidores_referencias", "lotacoes", "cargos"),
    ),
    Registro(
        scrapers.ScraperSenadoEstagiarios, schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoEstagiarios,
        "senado_servidores", _amostras("senado_estagiarios", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoGabinetes, schemas.InputSenadoGabinetes, schemas.OutputSenadoGabinetes,
        "senado_adm", _amostras("senado_gabinetes", "typical", "single_page", "hal"),
    ),
    Registro(
        scrapers.ScraperSenadoQuantitativosSenadores,
        schemas.InputSenadoAdmSoFormato, schemas.OutputSenadoQuantitativosSenadores,
        "senado_adm", _amostras("senado_quantitativos_senadores", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridos, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridos,
        "senado_supridos", _amostras("senado_supridos", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosAtos, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosAtos,
        "senado_supridos", _amostras("senado_supridos_atos", "typical", "antigo", "sem_empenhos"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosEmpenhos, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosEmpenhos,
        "senado_supridos", _amostras("senado_supridos_empenhos", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosTransacoes, schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosTransacoes,
        "senado_supridos", _amostras("senado_supridos_transacoes", "typical", "sem_objetos"),
    ),
    Registro(
        scrapers.ScraperSenadoSupridosMovimentacoes,
        schemas.InputSenadoSupridos, schemas.OutputSenadoSupridosMovimentacoes,
        "senado_supridos", _amostras("senado_supridos_movimentacoes", "typical", "antigo"),
    ),
    Registro(
        scrapers.ScraperSenadoContratos, schemas.InputSenadoContratos, schemas.OutputSenadoContratos,
        "senado_contratacoes", _amostras("senado_contratos", "typical", "em_renovacao", "encerrado"),
    ),
    Registro(
        scrapers.ScraperSenadoAtasRegistroPreco, schemas.InputSenadoAtasNotas, schemas.OutputSenadoAtasNotas,
        "senado_contratacoes", _amostras("senado_atas_registro_preco", "typical", "vigente"),
    ),
    Registro(
        scrapers.ScraperSenadoNotasEmpenho, schemas.InputSenadoAtasNotas, schemas.OutputSenadoAtasNotas,
        "senado_contratacoes", _amostras("senado_notas_empenho", "typical", "vigente"),
    ),
    Registro(
        scrapers.ScraperSenadoEmpresasContratadas,
        schemas.InputSenadoEmpresasContratadas, schemas.OutputSenadoEmpresasContratadas,
        "senado_contratacoes", _amostras("senado_empresas_contratadas", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoes, schemas.InputSenadoLicitacoes, schemas.OutputSenadoLicitacoes,
        "senado_contratacoes", _amostras("senado_licitacoes", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesDiretas,
        schemas.InputSenadoContratacoesDiretas, schemas.OutputSenadoContratacoesDiretas,
        "senado_contratacoes", _amostras("senado_contratacoes_diretas", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoesConvocacoes,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoLicitacoesConvocacoes,
        "senado_contratacoes", _amostras("senado_licitacoes_convocacoes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoesCredenciamentos,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoLicitacoesCredenciamentos,
        "senado_contratacoes", _amostras("senado_licitacoes_credenciamentos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoRemuneracoes, schemas.InputSenadoRemuneracoes, schemas.OutputSenadoRemuneracoes,
        "senado_remuneracoes", _amostras("senado_remuneracoes", "typical", "single_page", "pensionistas"),
    ),
    Registro(
        scrapers.ScraperSenadoHorasExtras, schemas.InputSenadoHorasExtras, schemas.OutputSenadoHorasExtras,
        "senado_remuneracoes", _amostras("senado_horas_extras", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoQuantitativosPessoal,
        schemas.InputSenadoQuantitativos, schemas.OutputSenadoQuantitativosPessoal,
        "senado_gestao", _amostras("senado_quantitativos_pessoal", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuantitativosCargosFuncoes,
        schemas.InputSenadoQuantitativos, schemas.OutputSenadoQuantitativosCargosFuncoes,
        "senado_gestao", _amostras("senado_quantitativos_cargos_funcoes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoPrevisaoAposentadoria,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoPrevisaoAposentadoria,
        "senado_gestao", _amostras("senado_previsao_aposentadoria", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroEstabilidade,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroEstabilidade,
        "senado_gestao", _amostras("senado_quadro_estabilidade", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoDiretoresCoordenadores,
        schemas.InputSenadoDiretoresCoordenadores, schemas.OutputSenadoDiretoresCoordenadores,
        "senado_gestao", _amostras("senado_diretores_coordenadores", "typical", "agrupado"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroCargosEfetivos,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroCargosEfetivos,
        "senado_gestao", _amostras("senado_quadro_cargos_efetivos", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroCargosEfetivosCategorias,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroCargosEfetivosCategorias,
        "senado_gestao", _amostras("senado_quadro_cargos_efetivos_categorias", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoQuadroFuncoesComissionadas,
        schemas.InputSenadoAdmSemFiltro, schemas.OutputSenadoQuadroFuncoesComissionadas,
        "senado_gestao", _amostras("senado_quadro_funcoes_comissionadas", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesItens,
        schemas.InputSenadoPorContratacao, schemas.OutputSenadoContratacoesItens,
        "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_itens", "typical", "ata", "nota_empenho", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesGarantias,
        schemas.InputSenadoPorContratacao, schemas.OutputSenadoContratacoesGarantias,
        "senado_contratacoes_detalhes", _amostras("senado_contratacoes_garantias", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesPagamentos,
        schemas.InputSenadoContratacoesPagamentos, schemas.OutputSenadoContratacoesPagamentos,
        "senado_contratacoes_detalhes", _amostras("senado_contratacoes_pagamentos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesPagamentosDocumentos,
        schemas.InputSenadoPorPagamento, schemas.OutputSenadoContratacoesPagamentosDocumentos,
        "senado_contratacoes_detalhes",
        _amostras("senado_contratacoes_pagamentos_documentos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratacoesPagamentosEmpenhos,
        schemas.InputSenadoPorPagamento, schemas.OutputSenadoContratacoesPagamentosEmpenhos,
        "senado_contratacoes_detalhes", _amostras("senado_contratacoes_pagamentos_empenhos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoContratosAditivos,
        schemas.InputSenadoContratosAditivos, schemas.OutputSenadoContratosAditivos,
        "senado_contratacoes_detalhes", _amostras("senado_contratos_aditivos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoAtasAcionamentos,
        schemas.InputSenadoAtasAcionamentos, schemas.OutputSenadoAtasAcionamentos,
        "senado_contratacoes_detalhes", _amostras("senado_atas_acionamentos", "typical", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoLicitacoesDetalhamentos,
        schemas.InputSenadoLicitacoesDetalhamentos, schemas.OutputSenadoLicitacoesDetalhamentos,
        "senado_contratacoes_detalhes",
        _amostras("senado_licitacoes_detalhamentos", "typical", "single_page", "detalhamento"),
    ),
    Registro(
        scrapers.ScraperSenadoTerceirizados, schemas.InputSenadoTerceirizados, schemas.OutputSenadoTerceirizados,
        "senado_contratacoes_detalhes", _amostras("senado_terceirizados", "typical", "contrato"),
    ),
    Registro(
        scrapers.ScraperSenadoMenoresAprendizes, schemas.InputSenadoAdmSoFormato, schemas.OutputSenadoMenoresAprendizes,
        "senado_contratacoes_detalhes", _amostras("senado_menores_aprendizes", "typical"),
    ),
    Registro(
        scrapers.ScraperSenadoDiscursosArquivo, schemas.InputSenadoDiscursosTexto, schemas.OutputSenadoDiscursosArquivo,
        "senado_discursos", ("senado_discursos_arquivo/510287.docx", "senado_discursos_arquivo/188633.rtf"),
    ),
    Registro(
        scrapers.ScraperSenadoDiscursos, schemas.InputSenadoDiscursos, schemas.OutputSenadoDiscursos,
        "senado_discursos", _amostras("senado_discursos", "typical", "deputado", "sem_resumo", "congresso"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresDiscursos,
        schemas.InputSenadoSenadoresDiscursos, schemas.OutputSenadoSenadoresDiscursos,
        "senado_discursos", _amostras("senado_senadores_discursos", "typical", "aparteantes_lista", "sem_sessao"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresApartes,
        schemas.InputSenadoSenadoresDiscursos, schemas.OutputSenadoSenadoresApartes,
        "senado_discursos", _amostras("senado_senadores_apartes", "typical", "sem_orador", "carreira"),
    ),
    Registro(
        scrapers.ScraperSenadoDiscursosTexto, schemas.InputSenadoDiscursosTexto, schemas.OutputSenadoDiscursosTexto,
        "senado_discursos", ("senado_discursos_texto/510287.txt", "senado_discursos_texto/452027.txt"),
    ),
    Registro(
        scrapers.ScraperCarf, schemas.InputCarf, schemas.OutputCarf,
        "carf", (*_PAGINAS_JSON, "raspar/exportacao.json"),
    ),
    Registro(
        scrapers.ScraperCarfInteiroTeor, schemas.InputCarfInteiroTeor, schemas.OutputCarfInteiroTeor,
        "carf", ("carf_inteiro_teor/10925723207201149_6489966.pdf",),
    ),
    Registro(scrapers.ScraperReceita, schemas.InputReceita, schemas.OutputReceita, "receita", _PAGINAS_JSON),
    Registro(
        scrapers.ScraperDRJ, schemas.InputDRJ, schemas.OutputDRJ,
        "drj", ("raspar/page_01.xml", "raspar/page_02.xml", "raspar/single_page.xml"),
    ),
    Registro(
        scrapers.ScraperReceitaTextos, schemas.InputReceitaPorAto, schemas.OutputReceitaTextos,
        "receita_atos", _amostras("receita_textos", "ato_01", "ato_02", "anexo_html", "so_original"),
    ),
    Registro(
        scrapers.ScraperReceitaRelacoes, schemas.InputReceitaPorAto, schemas.OutputReceitaRelacoes,
        "receita_atos", _amostras("receita_relacoes", "ato_01", "ato_02"),
    ),
    Registro(
        scrapers.ScraperCamaraVotacoes, schemas.InputCamaraVotacoes, schemas.OutputCamaraVotacoes,
        "camara_votacoes", _VOTACOES_CAMARA,
    ),
    Registro(
        scrapers.ScraperCamaraVotacoesDetalhes, schemas.InputCamaraPorVotacao, schemas.OutputCamaraVotacoesDetalhes,
        "camara_votacoes", _amostras("camara_votacoes_detalhes", *_POR_VOTACAO),
    ),
    Registro(
        scrapers.ScraperCamaraVotos, schemas.InputCamaraPorVotacao, schemas.OutputCamaraVotos,
        "camara_votacoes", _amostras("camara_votos", *_POR_VOTACAO),
    ),
    Registro(
        scrapers.ScraperCamaraOrientacoes, schemas.InputCamaraPorVotacao, schemas.OutputCamaraOrientacoes,
        "camara_votacoes", _amostras("camara_orientacoes", *_POR_VOTACAO),
    ),
    Registro(
        scrapers.ScraperCamaraListaDeputados, schemas.InputCamaraDeputados, schemas.OutputCamaraDeputados,
        "camara_deputados", _amostras("camara_deputados", "page_01", "page_02", "single_page"),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosDetalhes, schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosDetalhes,
        "camara_deputados", _amostras("camara_deputados_detalhes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDespesas, schemas.InputCamaraDespesas, schemas.OutputCamaraDespesas,
        "camara_deputados", _amostras("camara_despesas", "page_01", "page_02", "single_page"),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosOrgaos, schemas.InputCamaraDeputadosOrgaos, schemas.OutputCamaraDeputadosOrgaos,
        "camara_deputados", _amostras("camara_deputados_orgaos", "page_01", "page_02", "single_page"),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosFrentes, schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosFrentes,
        "camara_deputados", _amostras("camara_deputados_frentes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosHistorico,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosHistorico,
        "camara_deputados", _amostras("camara_deputados_historico", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosMandatosExternos,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosMandatosExternos,
        "camara_deputados", _amostras("camara_deputados_mandatos_externos", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosOcupacoes,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosOcupacoes,
        "camara_deputados", _amostras("camara_deputados_ocupacoes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperCamaraDeputadosProfissoes,
        schemas.InputCamaraPorDeputado, schemas.OutputCamaraDeputadosProfissoes,
        "camara_deputados", _amostras("camara_deputados_profissoes", *_POR_DEPUTADO),
    ),
    Registro(
        scrapers.ScraperSenadoVotacoes, schemas.InputSenadoVotacoes, schemas.OutputSenadoVotacoes,
        "senado_votacoes", _amostras("senado_votacoes", "single_page", "processo", "sessao", "senador"),
    ),
    Registro(
        scrapers.ScraperSenadoVotacoesComissao,
        schemas.InputSenadoVotacoesComissao, schemas.OutputSenadoVotacoesComissao,
        "senado_votacoes", _amostras("senado_votacoes_comissao", "comissao", "voto_unico", "senador", "materia"),
    ),
    Registro(
        scrapers.ScraperSenadoOrientacoes, schemas.InputSenadoOrientacoes, schemas.OutputSenadoOrientacoes,
        "senado_votacoes", ("senado_orientacoes/typical.json", "senado_orientacoes/single_page.json"),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesDetalhes,
        schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesDetalhes,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_detalhes", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesAutores,
        schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesAutores,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_autores", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesRelacionadas,
        schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesRelacionadas,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_relacionadas", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesTemas, schemas.InputCamaraPorProposicao, schemas.OutputCamaraProposicoesTemas,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_temas", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraProposicoesTramitacoes,
        schemas.InputCamaraTramitacoes, schemas.OutputCamaraProposicoesTramitacoes,
        "camara_proposicoes_detalhes", _amostras("camara_proposicoes_tramitacoes", *_POR_PROPOSICAO),
    ),
    Registro(
        scrapers.ScraperCamaraOrgaos, schemas.InputCamaraOrgaos, schemas.OutputCamaraOrgaos,
        "camara_orgaos", _amostras("camara_orgaos", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraOrgaosDetalhes, schemas.InputCamaraPorOrgao, schemas.OutputCamaraOrgaosDetalhes,
        "camara_orgaos", _amostras("camara_orgaos_detalhes", "orgao_01", "orgao_02"),
    ),
    Registro(
        scrapers.ScraperCamaraOrgaosMembros, schemas.InputCamaraOrgaosMembros, schemas.OutputCamaraOrgaosMembros,
        "camara_orgaos", _amostras("camara_orgaos_membros", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraDiscursos, schemas.InputCamaraDiscursos, schemas.OutputCamaraDiscursos,
        "camara_discursos", _amostras("camara_discursos", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidos, schemas.InputCamaraPartidos, schemas.OutputCamaraPartidos,
        "camara_partidos", _amostras("camara_partidos", "single_page", "atual", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidosDetalhes, schemas.InputCamaraPorPartido, schemas.OutputCamaraPartidosDetalhes,
        "camara_partidos", _amostras("camara_partidos_detalhes", "partido_01", "partido_02"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidosMembros, schemas.InputCamaraPorPartido, schemas.OutputCamaraPartidosMembros,
        "camara_partidos", _amostras("camara_partidos_membros", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraPartidosLideres, schemas.InputCamaraPorPartido, schemas.OutputCamaraPartidosLideres,
        "camara_partidos", _amostras("camara_partidos_lideres", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraBlocos, schemas.InputCamaraBlocos, schemas.OutputCamaraBlocos,
        "camara_partidos", _amostras("camara_blocos", "legislatura", "atual", "bloco", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraBlocosPartidos, schemas.InputCamaraPorBloco, schemas.OutputCamaraBlocosPartidos,
        "camara_partidos", _amostras("camara_blocos_partidos", "bloco", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraLegislaturas, schemas.InputCamaraLegislaturas, schemas.OutputCamaraLegislaturas,
        "camara_legislaturas", _amostras("camara_legislaturas", "single_page", "data", "legislatura", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraLideres, schemas.InputCamaraPorLegislatura, schemas.OutputCamaraLideres,
        "camara_legislaturas",
        _amostras("camara_lideres", "page_01", "page_02", "page_03", "page_04", "page_05", "page_06", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraMesa, schemas.InputCamaraPorLegislatura, schemas.OutputCamaraMesa,
        "camara_legislaturas", _amostras("camara_mesa", "legislatura_01", "legislatura_02", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraFrentes, schemas.InputCamaraFrentes, schemas.OutputCamaraFrentes,
        "camara_frentes", _amostras("camara_frentes", "page_01", "page_02", "single_page", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraFrentesDetalhes, schemas.InputCamaraPorFrente, schemas.OutputCamaraFrentesDetalhes,
        "camara_frentes", _amostras("camara_frentes_detalhes", "frente_01", "frente_02"),
    ),
    Registro(
        scrapers.ScraperCamaraFrentesMembros, schemas.InputCamaraPorFrente, schemas.OutputCamaraFrentesMembros,
        "camara_frentes", _amostras("camara_frentes_membros", "frente_01", "frente_02"),
    ),
    Registro(
        scrapers.ScraperCamaraGrupos, schemas.InputCamaraGrupos, schemas.OutputCamaraGrupos,
        "camara_grupos", _amostras("camara_grupos", "page_01", "page_02"),
    ),
    Registro(
        scrapers.ScraperCamaraGruposDetalhes, schemas.InputCamaraPorGrupo, schemas.OutputCamaraGruposDetalhes,
        "camara_grupos", _amostras("camara_grupos_detalhes", "grupo_01", "grupo_02"),
    ),
    Registro(
        scrapers.ScraperCamaraGruposHistorico, schemas.InputCamaraPorGrupo, schemas.OutputCamaraGruposHistorico,
        "camara_grupos", _amostras("camara_grupos_historico", "grupo", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraGruposMembros, schemas.InputCamaraGruposMembros, schemas.OutputCamaraGruposMembros,
        "camara_grupos", _amostras("camara_grupos_membros", "single_page", "periodo", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraReferencias, schemas.InputCamaraReferencias, schemas.OutputCamaraReferencias,
        "camara_referencias", _amostras(
            "camara_referencias", "tipos_evento", "situacoes_deputado", "uf", "area_deputados", "area_proposicoes"
        ),
    ),
    Registro(
        scrapers.ScraperCamaraEventos, schemas.InputCamaraEventos, schemas.OutputCamaraEventos,
        "camara_eventos", _amostras("camara_eventos", "page_01", "page_02", "orgao", "deputado", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosDetalhes, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosDetalhes,
        "camara_eventos", _amostras("camara_eventos_detalhes", "evento_01", "evento_02"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosDeputados, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosDeputados,
        "camara_eventos", _amostras("camara_eventos_deputados", "evento", "no_results"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosOrgaos, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosOrgaos,
        "camara_eventos", _amostras("camara_eventos_orgaos", "evento_01", "evento_02"),
    ),
    Registro(
        scrapers.ScraperCamaraEventosPauta, schemas.InputCamaraPorEvento, schemas.OutputCamaraEventosPauta,
        "camara_eventos", _amostras("camara_eventos_pauta", "evento", "no_results"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadores, schemas.InputSenadoSenadores, schemas.OutputSenadoSenadores,
        "senado_senadores", _amostras("senado_senadores", "single_page", "uf", "suplentes"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresAfastados, schemas.InputSenadoSenadoresAfastados, schemas.OutputSenadoSenadores,
        "senado_senadores", _amostras("senado_senadores_afastados", "single_page"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresLegislatura,
        schemas.InputSenadoSenadoresLegislatura, schemas.OutputSenadoSenadoresLegislatura,
        "senado_senadores", _amostras("senado_senadores_legislatura", "single_page", "leg_56", "leg_57", "intervalo"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresDetalhes, schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresDetalhes,
        "senado_senadores", _amostras("senado_senadores_detalhes", "5672", "5012", "4981", "5666"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresProfissoes,
        schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresProfissoes,
        "senado_senadores", _amostras("senado_senadores_profissoes", "4981", "5012"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresMandatos, schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresMandatos,
        "senado_senadores", _amostras("senado_senadores_mandatos", "4981", "5672", "6358"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresLicencas,
        schemas.InputSenadoSenadoresLicencas, schemas.OutputSenadoSenadoresLicencas,
        "senado_senadores", _amostras("senado_senadores_licencas", "5672", "4981_2020"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresHistoricoAcademico,
        schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresHistoricoAcademico,
        "senado_senadores", _amostras("senado_senadores_historico_academico", "5012", "35"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresFiliacoes, schemas.InputSenadoPorSenador, schemas.OutputSenadoSenadoresFiliacoes,
        "senado_senadores", _amostras("senado_senadores_filiacoes", "5672", "4981", "1451", "1569"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresComissoes,
        schemas.InputSenadoSenadoresComissoes, schemas.OutputSenadoSenadoresComissoes,
        "senado_senadores", _amostras("senado_senadores_comissoes", "ativas", "ccj"),
    ),
    Registro(
        scrapers.ScraperSenadoSenadoresCargos,
        schemas.InputSenadoSenadoresComissoes, schemas.OutputSenadoSenadoresCargos,
        "senado_senadores", _amostras("senado_senadores_cargos", "5672", "5012"),
    ),
    Registro(scrapers.ScraperSaudeLegis, schemas.InputSaudeLegis, schemas.OutputSaudeLegis, "saudelegis", _PARSE_HTML),
    Registro(scrapers.ScraperANS, schemas.InputDatalegis, schemas.OutputDatalegis, "datalegis", _PARSE_HTML),
    Registro(
        scrapers.ScraperCGUPedidos, schemas.InputCGU, schemas.OutputCGUPedidos, "cgu",
        ("raspar/Pedidos_csv_2024.zip", "raspar/Pedidos_csv_2025.zip"),
    ),
    Registro(
        scrapers.ScraperCGURecursos, schemas.InputCGU, schemas.OutputCGURecursos, "cgu",
        ("raspar/Recursos_Reclamacoes_csv_2025.zip", "raspar/Recursos_Reclamacoes_csv_2026.zip"),
    ),
    Registro(
        scrapers.ScraperCGUPedidosTextos, schemas.InputCGU, schemas.OutputCGUPedidosTextos, "cgu",
        ("raspar/Arquivos_csv_2025.zip", "raspar/Arquivos_csv_2015.zip"),
    ),
    Registro(
        scrapers.ScraperCGURecursosTextos, schemas.InputCGU, schemas.OutputCGURecursosTextos, "cgu",
        ("raspar/Arquivos_csv_2025.zip", "raspar/Arquivos_csv_2015.zip"),
    ),
    Registro(
        scrapers.ScraperCapesDocentes, schemas.InputCapesDocentes, schemas.OutputCapesDocentes, "capes_docentes",
        ("raspar/2016.csv", "raspar/2024.csv"),
    ),
    Registro(
        scrapers.ScraperANSNip, schemas.InputANSNip, schemas.OutputANSNip, "ans_nip",
        ("raspar/2011.csv", "raspar/2012.csv", "raspar/2014.csv"),
    ),
    Registro(
        scrapers.ScraperINPIPatentes, schemas.InputINPIDepositos, schemas.OutputINPIPatentes, "inpi", _INPI_PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesDepositantes, schemas.InputINPIPessoas,
        schemas.OutputINPIDepositantes, "inpi", _INPI_PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesInventores, schemas.InputINPIPessoas,
        schemas.OutputINPIInventores, "inpi", _INPI_PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesDespachos, schemas.InputINPIDespachos,
        schemas.OutputINPIPatentesDespachos, "inpi", _INPI_PATENTES,
    ),
    Registro(
        scrapers.ScraperINPIPatentesIPC, schemas.InputINPIPatentesIPC,
        schemas.OutputINPIPatentesIPC, "inpi", _INPI_PATENTES,
    ),
    Registro(scrapers.ScraperINPIPatentesPCT, schemas.InputINPI, schemas.OutputINPIPatentesPCT, "inpi", _INPI_PATENTES),
    Registro(
        scrapers.ScraperINPIPatentesPrioridades, schemas.InputINPI,
        schemas.OutputINPIPatentesPrioridades, "inpi", _INPI_PATENTES,
    ),
    Registro(scrapers.ScraperINPIMarcas, schemas.InputINPIDepositos, schemas.OutputINPIMarcas, "inpi", _INPI_MARCAS),
    Registro(
        scrapers.ScraperINPIMarcasDepositantes, schemas.InputINPIPessoas,
        schemas.OutputINPIDepositantes, "inpi", _INPI_MARCAS,
    ),
    Registro(
        scrapers.ScraperINPIMarcasDespachos, schemas.InputINPIDespachos,
        schemas.OutputINPIMarcasDespachos, "inpi", _INPI_MARCAS,
    ),
    Registro(
        scrapers.ScraperINPIMarcasClasses, schemas.InputINPIMarcasClasses,
        schemas.OutputINPIMarcasClasses, "inpi", _INPI_MARCAS,
    ),
    Registro(scrapers.ScraperANVISA, schemas.InputDatalegis, schemas.OutputDatalegis, "datalegis", _PARSE_HTML),
)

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
    scrapers.ScraperDatalegis: "Base de ScraperANS e ScraperANVISA, sem fábrica pública; os schemas são os das filhas.",
}

_FABRICAS = fabricas_por_raspador()


def _fabricas(classe: type[AbstractScraper]) -> list[str]:
    return _FABRICAS.get(classe.__name__, [])


def test_todo_raspador_esta_registrado():
    """Raspador fora das duas listas reprova, com o nome dele na mensagem."""
    fora = [
        f"{classe.__name__} (fábricas: {_fabricas(classe) or 'nenhuma'})"
        for classe in descobrir_raspadores()
        if classe not in ESPERADOS and classe not in BASES_INTERMEDIARIAS and classe not in SEM_SCHEMA_DE_SAIDA
    ]
    assert not fora, (
        "Raspadores sem schema registrado em tests/schemas/test_schema_coverage.py: "
        f"{fora}. Declare schema_entrada e schema_saida e inclua o raspador em _REGISTROS."
    )


def test_listas_apontam_para_raspadores_que_existem():
    """Entrada velha nas listas reprova, para o registro não acumular nome morto."""
    descobertos = set(descobrir_raspadores())
    assert len(ESPERADOS) == len(_REGISTROS), "Raspador registrado duas vezes em _REGISTROS."
    assert set(ESPERADOS) <= descobertos
    assert set(BASES_INTERMEDIARIAS) <= descobertos
    assert set(SEM_SCHEMA_DE_SAIDA) <= descobertos
    assert not set(ESPERADOS) & set(BASES_INTERMEDIARIAS)
    assert not set(SEM_SCHEMA_DE_SAIDA) & (set(ESPERADOS) | set(BASES_INTERMEDIARIAS))


@pytest.mark.parametrize("classe", list(SEM_SCHEMA_DE_SAIDA), ids=lambda classe: classe.__name__)
def test_sem_schema_de_saida_tem_entrada_e_fabrica(classe):
    """A exceção é só a saída: a entrada continua validada, e a fábrica pública existe."""
    assert classe.schema_saida is None and classe.schema_entrada is not None
    assert _fabricas(classe), f"{classe.__name__} não tem fábrica pública"


def test_toda_fabrica_publica_devolve_raspador_descoberto():
    """Rede de segurança da descoberta: a fábrica não pode devolver classe que a varredura não viu."""
    nomes_descobertos = {classe.__name__ for classe in descobrir_raspadores()}
    assert set(_FABRICAS) <= nomes_descobertos


@pytest.mark.parametrize("classe", list(ESPERADOS), ids=lambda classe: classe.__name__)
def test_esperado_declara_os_schemas_registrados(classe):
    registro = ESPERADOS[classe]
    assert classe.schema_entrada is registro.entrada
    assert classe.schema_saida is registro.saida
    assert _fabricas(classe), f"{classe.__name__} tem schema mas nenhuma fábrica pública o devolve"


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
