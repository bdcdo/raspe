"""Schemas das votações do Senado na API de Dados Abertos.

Servem a ``raspe.senado_votacoes()``, ``raspe.senado_votacoes_comissao()`` e
``raspe.senado_orientacoes()``. As tabelas não têm busca por termo: a coluna do
id pedido diz de onde veio cada linha.
"""

from typing import Any

from pydantic import Field

from .base import AnoMixin, IntervaloDatasMixin, OutputRaiz

_VOTO_ALAN_RICK = {
    "codigoParlamentar": 5672, "descricaoVotoParlamentar": None, "nomeParlamentar": "Alan Rick",
    "sexoParlamentar": "M", "siglaPartidoParlamentar": "UNIÃO", "siglaUFParlamentar": "AC",
    "siglaVotoParlamentar": "Sim",
}


def _ids(descricao: str, exemplo: Any) -> Any:
    """Campo de id que aceita valor ou lista, opcional."""
    return Field(
        default=None, description=f"{descricao} Uma lista faz uma consulta por item.", examples=[exemplo, [exemplo]]
    )


class InputSenadoVotacoes(AnoMixin, IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoVotacoes.raspar()``.

    ``data_inicio`` e ``data_fim`` filtram pelo dia da sessão. Sem ``id_senador``,
    ``id_processo``, ``codigo_sessao``, ``codigo_materia``, ``numero`` ou ``ano``, a busca
    precisa de ``data_inicio`` (sem ``data_fim``, vai até hoje) e sai em janelas de 12 meses.
    """

    id_senador: int | list[int] | None = _ids(
        "Código do senador (`codigo_parlamentar` nas listas de senadores). Cada votação traz só o voto dele "
        "em `votos`.",
        5672,
    )
    id_processo: int | list[int] | None = _ids(
        "Processo votado (o `id` de `raspe.senado_processos()`).", 8503515
    )
    codigo_sessao: int | list[int] | None = _ids("Sessão do Plenário em que as votações ocorreram.", 412080)
    codigo_materia: int | None = Field(
        default=None, description="Código da matéria votada no sistema anterior do Senado (MATE).", examples=[136886]
    )
    sigla_tipo: str | None = Field(
        default=None, description="Sigla do tipo da proposição votada, como o Senado a escreve.", examples=["PEC"]
    )
    numero: int | None = Field(
        default=None, ge=1, description="Número da proposição votada (o 45 de PEC 45/2019).", examples=[45]
    )
    ano: int | None = Field(
        default=None,
        description="Ano da proposição votada (o 2019 de PEC 45/2019), e não o da votação, com quatro dígitos.",
        examples=[2019],
    )


class InputSenadoVotacoesComissao(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoVotacoesComissao.raspar()``.

    Um filtro de id por vez, obrigatório. ``data_inicio`` e ``data_fim`` filtram pelo
    início da reunião; sem elas, vem o histórico inteiro.
    """

    id_senador: int | list[int] | None = _ids("Código do senador votante.", 5672)
    sigla_comissao: str | list[str] | None = _ids("Sigla da comissão (CCJ, CAE, CAS...).", "CCJ")
    materia: str | list[str] | None = _ids(
        "Matéria votada, como `SIGLA NÚMERO/ANO` (a `identificacao` de `raspe.senado_processos()`).", "PEC 45/2019"
    )


class InputSenadoOrientacoes(IntervaloDatasMixin):
    """Parâmetros de ``ScraperSenadoOrientacoes.raspar()``: o período, obrigatório a partir de ``data_inicio``.

    Sem ``data_fim``, vai até hoje. A série da API começa em outubro de 2018.
    """


class OutputSenadoVotacoes(OutputRaiz):
    """Votações nominais do Plenário do Senado (``/votacao``), uma linha por votação."""

    id_senador: int | None = Field(description="Senador pedido em `id_senador`, ou nulo.", examples=[5672])
    ano: int = Field(description="Ano da proposição votada.", examples=[2019])
    casa_sessao: str = Field(description="Casa da sessão: `SF` (Senado) ou `CN` (Congresso).", examples=["SF"])
    codigo_materia: int = Field(description="Código da matéria no sistema anterior do Senado (MATE).",
                                examples=[158930])
    codigo_sessao: int = Field(description="Código da sessão do Plenário.", examples=[368878])
    codigo_sessao_legislativa: int = Field(description="Código da sessão legislativa (o ano legislativo).",
                                           examples=[868])
    codigo_sessao_votacao: int = Field(description="Código da votação na sessão.", examples=[6773])
    data_apresentacao: str = Field(description="Dia de apresentação da proposição, em YYYY-MM-DD.",
                                   examples=["2023-08-03"])
    data_sessao: str = Field(description="Dia da sessão, em YYYY-MM-DD.", examples=["2023-11-08"])
    descricao_votacao: str = Field(
        description="O que foi votado, como o Senado descreve.",
        examples=["Votação nominal da Emenda nº 803 (Substitutivo)"],
    )
    ementa: str = Field(description="Ementa da proposição votada.", examples=["Altera o Sistema Tributário Nacional."])
    id_processo: int = Field(description="Processo votado (o `id` de `raspe.senado_processos()`).",
                             examples=[8503515])
    identificacao: str = Field(description="Sigla, número e ano da proposição.", examples=["PEC 45/2019"])
    informe_legislativo_casa_colegiado: str | None = Field(
        description="Casa do colegiado do informe legislativo da votação, ou nulo.", examples=["SF"]
    )
    informe_legislativo_casa_ente_adm: str | None = Field(
        description="Casa do órgão que registrou o informe, ou nulo.", examples=["SF"]
    )
    informe_legislativo_codigo_colegiado: int | None = Field(
        description="Código do colegiado do informe, ou nulo.", examples=[1998]
    )
    informe_legislativo_data: str | None = Field(description="Dia do informe, em YYYY-MM-DD, ou nulo.",
                                                 examples=["2023-11-08"])
    informe_legislativo_id: int | None = Field(description="Identificador do informe, ou nulo.", examples=[2169461])
    informe_legislativo_id_ente_adm: int | None = Field(
        description="Identificador do órgão que registrou o informe, ou nulo.", examples=[13594]
    )
    informe_legislativo_id_evento: int | None = Field(
        description="Identificador do evento do informe, ou nulo.", examples=[10622002]
    )
    informe_legislativo_nome_colegiado: str | None = Field(
        description="Nome do colegiado do informe, ou nulo.", examples=["Plenário do Senado Federal"]
    )
    informe_legislativo_nome_ente_adm: str | None = Field(
        description="Nome do órgão que registrou o informe, ou nulo.", examples=["Secretaria de Atas e Diários"]
    )
    informe_legislativo_numero_autuacao: int | None = Field(
        description="Número da autuação do processo no informe, ou nulo.", examples=[1]
    )
    informe_legislativo_sigla_colegiado: str | None = Field(
        description="Sigla do colegiado do informe, ou nulo.", examples=["PLEN"]
    )
    informe_legislativo_sigla_ente_adm: str | None = Field(
        description="Sigla do órgão que registrou o informe, ou nulo.", examples=["SEADI"]
    )
    informe_legislativo_texto: str | None = Field(
        description="Texto do informe legislativo (o resultado da votação, por extenso), ou nulo.",
        examples=["(Sessão Deliberativa Ordinária, realizada em 08/11/2023)"],
    )
    numero: str = Field(description="Número da proposição, como texto.", examples=["45"])
    numero_sessao: int = Field(description="Número da sessão.", examples=[169])
    resultado_votacao: str = Field(description="Resultado: `A` (aprovada) ou `R` (rejeitada).", examples=["A", "R"])
    sequencial_sessao: int = Field(description="Sequencial da sessão no dia.", examples=[1])
    sequencial_votacao: int | None = Field(description="Sequencial da votação, ou nulo.", examples=[4092])
    sigla: str = Field(description="Sigla do tipo da proposição.", examples=["PEC"])
    sigla_tipo_sessao: str = Field(description="Sigla do tipo de sessão (`DOR`, deliberativa ordinária).",
                                   examples=["DOR"])
    total_votos_abstencao: int | None = Field(
        description="Total de abstenções, só nas votações secretas; nulo nas nominais (conte em `votos`).",
        examples=[1],
    )
    total_votos_nao: int | None = Field(description="Total de votos não, só nas votações secretas, ou nulo.",
                                        examples=[2])
    total_votos_sim: int | None = Field(description="Total de votos sim, só nas votações secretas, ou nulo.",
                                        examples=[62])
    votacao_secreta: str = Field(description="`S` se a votação foi secreta, `N` se não.", examples=["N"])
    votos: list[dict[str, Any]] = Field(
        description=(
            "Um dicionário por senador, com `codigoParlamentar`, `nomeParlamentar`, `sexoParlamentar`, "
            "`siglaPartidoParlamentar`, `siglaUFParlamentar`, `siglaVotoParlamentar` (`Sim`, `Não`, `AP`, `LS`, "
            "`Votou` na secreta...) e `descricaoVotoParlamentar`. Com `id_senador`, só o voto dele. Use "
            "`df.explode('votos')` para uma linha por voto."
        ),
        examples=[[_VOTO_ALAN_RICK]],
    )


class OutputSenadoVotacoesComissao(OutputRaiz):
    """Votações nas comissões do Senado e do Congresso (``/votacaoComissao``), uma linha por votação.

    As três primeiras colunas trazem o id pedido no filtro de mesmo nome e ficam
    nulas quando a busca não usou aquele filtro.
    """

    id_senador: int | None = Field(description="Senador pedido em `id_senador`, ou nulo.", examples=[5672])
    sigla_comissao: str | None = Field(description="Comissão pedida em `sigla_comissao`, ou nulo.",
                                       examples=["CCJ"])
    materia: str | None = Field(description="Matéria pedida em `materia`, ou nulo.", examples=["PEC 45/2019"])
    codigo_votacao: int = Field(description="Código da votação.", examples=[42401])
    sigla_casa_colegiado: str = Field(description="Casa da comissão: `SF` ou `CN`.", examples=["SF"])
    codigo_reuniao: int = Field(description="Código da reunião da comissão.", examples=[15077])
    data_hora_inicio_reuniao: str = Field(
        description="Data e hora de início da reunião, em ISO 8601 sem fuso.", examples=["2026-11-25T09:05:00"]
    )
    numero_reuniao_colegiado: int = Field(description="Número da reunião na comissão.", examples=[20])
    tipo_reuniao: str = Field(description="Tipo da reunião.", examples=["Extraordinária"])
    codigo_colegiado: int = Field(description="Código da comissão.", examples=[34])
    sigla_colegiado: str = Field(description="Sigla da comissão.", examples=["CCJ"])
    nome_colegiado: str = Field(description="Nome da comissão.",
                                examples=["Comissão de Constituição, Justiça e Cidadania"])
    codigo_parlamentar_presidente: int = Field(description="Código do senador que presidia a reunião.",
                                               examples=[5899])
    nome_parlamentar_presidente: str = Field(description="Nome do senador que presidia a reunião.",
                                             examples=["Vanderlan Cardoso"])
    identificacao_materia: str | None = Field(
        description="Sigla, número e ano da matéria votada, ou nulo (votação sem matéria).", examples=["PL 1229/2024"]
    )
    descricao_identificacao_materia: str | None = Field(
        description="A matéria votada por extenso, ou nulo.", examples=["Projeto de Lei n° 1229, de 2024"]
    )
    descricao_votacao: str = Field(description="O que foi votado.", examples=["PL 1229/2024 (nos termos do Parecer)"])
    votos: list[dict[str, Any]] = Field(
        description=(
            "Um dicionário por senador, com `CodigoParlamentar`, `NomeParlamentar`, `SiglaPartidoParlamentar`, "
            "`SiglaCasaParlamentar`, `QualidadeVoto` (`S` sim, `N` não, `A` abstenção) e `VotoPresidente` "
            "(`true` ou `false`), todos como texto, como a API os manda."
        ),
        examples=[[{
            "CodigoParlamentar": "5988", "NomeParlamentar": "Soraya Thronicke", "SiglaPartidoParlamentar": "PSB",
            "SiglaCasaParlamentar": "SF", "QualidadeVoto": "S", "VotoPresidente": "false",
        }]],
    )
    total_votos_sim: int = Field(description="Total de votos sim.", examples=[16])
    total_votos_nao: int = Field(description="Total de votos não.", examples=[2])
    total_votos_abstencao: int = Field(description="Total de abstenções.", examples=[0])


class OutputSenadoOrientacoes(OutputRaiz):
    """Votações do Plenário com a orientação das lideranças (``/plenario/votacao/orientacaoBancada``)."""

    codigo_votacao_sve: int = Field(description="Código da votação no sistema eletrônico de votação.",
                                    examples=[10646])
    sequencial_votacao: int = Field(description="Sequencial da votação (o `sequencial_votacao` de "
                                    "`raspe.senado_votacoes()`).", examples=[4199])
    descricao_votacao: str | None = Field(
        description="O que foi votado, ou nulo.", examples=["Escolha da Senhora GILDA MOTTA SANTOS NEVES"]
    )
    data_inicio_votacao: str = Field(description="Data e hora de abertura da votação, em ISO 8601 sem fuso.",
                                     examples=["2024-12-10T16:39:46"])
    data_termino_votacao: str = Field(description="Data e hora de encerramento da votação.",
                                      examples=["2024-12-10T16:52:13"])
    sigla_tipo_materia: str = Field(description="Sigla do tipo da matéria votada.", examples=["MSF"])
    descricao_materia: str = Field(description="A matéria votada por extenso.",
                                   examples=["Mensagem nº 32, de 2024 - Gilda Motta Santos Neves (Turquia)"])
    numero_materia: int = Field(description="Número da matéria.", examples=[32])
    ano_materia: int = Field(description="Ano da matéria.", examples=[2024])
    dispositivo: str | None = Field(description="Dispositivo destacado em votação separada, ou nulo.",
                                    examples=["Art. 21"])
    descricao_sessao: str = Field(description="Descrição da sessão.",
                                  examples=["Sessão Deliberativa Ordinária, às 14 horas"])
    tipo_sessao: str = Field(description="Tipo da sessão.", examples=["Deliberativa Ordinária"])
    numero_sessao: int = Field(description="Número da sessão.", examples=[179])
    presidente_sessao: str = Field(description="Quem presidia a sessão.", examples=["Rodrigo Pacheco"])
    qtd_votos_sim: int = Field(description="Votos sim.", examples=[39])
    qtd_votos_nao: int = Field(description="Votos não.", examples=[1])
    qtd_votos_abstencao: int = Field(description="Abstenções.", examples=[1])
    qtd_obstrucoes: int = Field(description="Obstruções.", examples=[0])
    quorum_inicial: int = Field(description="Quórum na abertura da votação.", examples=[64])
    quorum_final: int = Field(description="Quórum no encerramento da votação.", examples=[65])
    orientacoes_lideranca: list[dict[str, Any]] = Field(
        description=(
            "Um dicionário por liderança que orientou, com `partido` (partido, bloco ou liderança como Governo e "
            "Oposição), `voto` (`SIM`, `NÃO`, `LIVRE` ou nulo) e `dataHora`. Vazia quando ninguém orientou."
        ),
        examples=[[{"dataHora": "2024-12-12T14:06:59", "partido": "PL", "voto": "SIM"}]],
    )
    votos_parlamentar: list[dict[str, Any]] = Field(
        description=(
            "Um dicionário por senador, com `nomeParlamentar`, `partido`, `uf` e `voto` (`SIM`, `NÃO`, "
            "`ABSTENÇÃO`, `SECRETO` na votação secreta)."
        ),
        examples=[[{"nomeParlamentar": "Ivete da Silveira ", "partido": "MDB", "voto": "SECRETO", "uf": "SC"}]],
    )
    votos_lideranca: list[dict[str, Any]] = Field(
        description="Votos das lideranças, como a API os manda; vazia em todas as votações vistas.", examples=[[]]
    )
