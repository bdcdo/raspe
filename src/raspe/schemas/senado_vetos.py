"""Schemas dos vetos presidenciais na API de Dados Abertos do Senado (Congresso Nacional).

Servem a ``raspe.senado_vetos()`` (os vetos de um ano ou de uma situação), a
``raspe.senado_vetos_dispositivos()`` (os dispositivos de um veto, com o resultado) e a
``raspe.senado_vetos_votacoes()`` (a votação nominal de um dispositivo, com os votos da
Câmara e do Senado). Cruzam pelo código do veto (``codigo`` nos vetos, ``id_veto`` nos
dispositivos) e pelo código do dispositivo (``codigo`` nos dispositivos,
``id_dispositivo`` nas votações).

As três são XML convertido e mandam os números como texto (``"17011"``), que o raspador
converte nas colunas declaradas ``int``. Os demais valores vêm como a API os escreve,
inclusive ``"Sim"``/``"Não"`` e as datas em AAAA-MM-DD.
"""

from typing import Any, Literal

from pydantic import Field

from .base import AnoMixin, InputBase, OutputRaiz, campo_de_ids

_SIM_NAO = "Sim ou Não."
_VETO = "Código do veto, como `codigo` de `raspe.senado_vetos()`."

#: Situações de ``/materia/vetos/<situação>``.
SituacaoDoVeto = Literal["encerrados", "aposrcn", "antesrcn"]

# ---------------------------------------------------------------- entradas


class InputSenadoVetos(AnoMixin):
    """Parâmetros de ``ScraperSenadoVetos.raspar()``: um id por vez, obrigatório."""

    ano: int | None = Field(
        default=None,
        description=(
            "Ano do veto, um por vez. A série começa em 1994; o ano fora dela levanta `APIError`, e o ano sem vetos "
            "(1996, 1997) sai vazio."
        ),
        examples=[2024],
    )
    situacao: SituacaoDoVeto | list[SituacaoDoVeto] | None = campo_de_ids(
        "Situação: `encerrados` (tramitação encerrada), `aposrcn` (em tramitação, posteriores à Resolução 1/2013-CN) "
        "ou `antesrcn` (em tramitação, anteriores a ela).",
        "aposrcn",
    )


class InputSenadoVetosDispositivos(InputBase):
    """Parâmetros de ``ScraperSenadoVetosDispositivos.raspar()``: um id por vez, obrigatório."""

    id_veto: int | list[int] | None = campo_de_ids(_VETO, 17011)
    codigo_materia: int | list[int] | None = campo_de_ids(
        "Código da matéria do veto (VET), como `materia_codigo` de `raspe.senado_vetos()`.", 166968
    )


class InputSenadoVetosVotacoes(InputBase):
    """Parâmetros de ``ScraperSenadoVetosVotacoes.raspar()``."""

    id_dispositivo: int | list[int] = campo_de_ids(
        "Código do dispositivo, como `codigo` de `raspe.senado_vetos_dispositivos()`.", 32549, obrigatorio=True
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoVetos(OutputRaiz):
    """Vetos presidenciais (``/materia/vetos``), um por linha."""

    ano: int | None = Field(description="Ano pedido em `ano`, ou nulo.", examples=[2024])
    situacao: str | None = Field(description="Situação pedida em `situacao`, ou nulo.", examples=["aposrcn"])
    codigo: int = Field(description="Código do veto.", examples=[248])
    materia_codigo: int = Field(description="Código da matéria do veto (VET).", examples=[113311])
    materia_sigla_casa: str | None = Field(default=None, description="Casa da matéria do veto (CN).", examples=["CN"])
    materia_nome_casa: str | None = Field(default=None, description="Nome da casa.", examples=["Congresso Nacional"])
    materia_sigla: str | None = Field(default=None, description="Sigla da matéria (VET).", examples=["VET"])
    materia_numero: int | None = Field(default=None, description="Número do veto.", examples=[21])
    materia_ano: int | None = Field(default=None, description="Ano do veto.", examples=[2013])
    materia_em_tramitacao: str | None = Field(default=None, description=_SIM_NAO, examples=["Sim"])
    materia_ementa: str | None = Field(
        default=None,
        description="Ementa do veto.",
        examples=[
            'Veto parcial aposto ao Projeto de Lei nº 7.686 de 2017 (PLS nº 487/2015, no Senado Federal), que "Regula'
            ' o exercício da profissão de geofísico".'
        ],
    )
    materia_url_movimentacoes: str | None = Field(
        default=None,
        description="Movimentações do veto na API.",
        examples=["https://legis.senado.leg.br/dadosabertos/materia/movimentacoes/113311"],
    )
    materia_vetada_codigo: int | None = Field(default=None, description="Código do projeto vetado.", examples=[112691])
    materia_vetada_sigla_casa: str | None = Field(default=None, description="Casa do projeto vetado.", examples=["CN"])
    materia_vetada_nome_casa: str | None = Field(
        default=None, description="Nome da casa.", examples=["Congresso Nacional"]
    )
    materia_vetada_sigla: str | None = Field(
        default=None, description="Sigla do projeto (PL, PLP...).", examples=["PL"]
    )
    materia_vetada_numero: int | None = Field(default=None, description="Número do projeto.", examples=[10])
    materia_vetada_ano: int | None = Field(default=None, description="Ano do projeto.", examples=[2013])
    materia_vetada_descricao_objetivo_processo: str | None = Field(
        default=None, description="Papel do Senado no projeto (Iniciadora, Revisora).", examples=["Iniciadora"]
    )
    materia_vetada_em_tramitacao: str | None = Field(default=None, description=_SIM_NAO, examples=["Sim"])
    materia_vetada_ementa: str | None = Field(
        default=None,
        description="Ementa do projeto.",
        examples=["Dispõe sobre a investigação criminal conduzida pelo delegado de polícia."],
    )
    materia_vetada_url_movimentacoes: str | None = Field(
        default=None,
        description="Movimentações do projeto na API.",
        examples=["https://legis.senado.leg.br/dadosabertos/materia/movimentacoes/112691"],
    )
    materia_vetada_url_relatorias: str | None = Field(
        default=None,
        description="Relatorias do projeto na API.",
        examples=["https://legis.senado.leg.br/dadosabertos/materia/relatorias/112691"],
    )
    materia_vetada_norma_gerada_nome_norma: str | None = Field(
        default=None,
        description="Norma que o projeto gerou; vazio se não gerou.",
        examples=["Lei nº 12.833 de 20/06/2013"],
    )
    materia_vetada_norma_gerada_url_norma: str | None = Field(
        default=None, description="Página da norma.", examples=["https://legis.senado.leg.br/norma/591281"]
    )
    materia_vetada_norma_gerada_codigo_norma: int | None = Field(
        default=None, description="Código da norma.", examples=[591281]
    )
    materia_vetada_norma_gerada_sigla_tipo_norma: str | None = Field(
        default=None, description="Sigla do tipo de norma.", examples=["LEI-n"]
    )
    materia_vetada_norma_gerada_descricao_tipo_norma: str | None = Field(
        default=None, description="Tipo de norma.", examples=["Lei Numerada"]
    )
    materia_vetada_norma_gerada_numero_norma: int | None = Field(
        default=None, description="Número da norma.", examples=[12833]
    )
    materia_vetada_norma_gerada_ano_norma: int | None = Field(
        default=None, description="Ano da norma.", examples=[2013]
    )
    materia_vetada_norma_gerada_data_assinatura: str | None = Field(
        default=None, description="Assinatura da norma.", examples=["2013-06-20"]
    )
    materia_vetada_norma_gerada_data_publicacao: str | None = Field(
        default=None, description="Publicação da norma.", examples=["2013-06-21"]
    )
    materia_vetada_norma_gerada_sigla_veiculo_publicacao: str | None = Field(
        default=None, description="Veículo da publicação (DOU).", examples=["DOUE"]
    )
    materia_vetada_norma_gerada_descricao_veiculo_publicacao: str | None = Field(
        default=None,
        description="Publicação, com página e coluna.",
        examples=["[Diário Oficial da União  de 21/06/2013] (p. 2, col. 3)"],
    )
    materia_vetada_norma_gerada_observacao: str | None = Field(
        default=None,
        description="Observação sobre a norma.",
        examples=["AUTOR: PRESIDENTE DA REPÚBLICA - MPV 600 DE 2012 PLV 10 DE 2013."],
    )
    mensagem_sigla: str | None = Field(default=None, description="Sigla da mensagem do veto (MSG).", examples=["MSG"])
    mensagem_numero: int | None = Field(
        default=None, description="Número da mensagem (sem o ponto de milhar que a API às vezes põe).", examples=[255]
    )
    mensagem_ano: int | None = Field(default=None, description="Ano da mensagem.", examples=[2013])
    mensagem_url_planalto: str | None = Field(
        default=None,
        description="Mensagem no portal do Planalto.",
        examples=["https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/Msg/VEP-255.htm"],
    )
    total: str | None = Field(default=None, description="Sim no veto total, Não no parcial.", examples=["Não"])
    assunto: str | None = Field(default=None, description="Assunto do veto.", examples=["Reabertura de prazo do Refis"])
    comentario: str | None = Field(
        default=None,
        description="Resumo do que o veto atinge.",
        examples=[
            "O projeto de lei, vetado em sua integralidade, dispõe sobre a criação da Universidade Federal da "
            "Fronteira Norte (Unifron) por meio da transformação do campus da Universidade Federal do Amapá (Unifap),"
            " sediado no Município de Oiapoque (AP)."
        ],
    )
    data_recebimento_congresso: str | None = Field(
        default=None, description="Recebimento no Congresso.", examples=["2026-12-17"]
    )
    data_publicacao: str | None = Field(default=None, description="Publicação do veto.", examples=["2026-12-15"])
    data_sobrestacao_pauta: str | None = Field(
        default=None, description="Dia em que o veto passa a trancar a pauta.", examples=["2027-02-26"]
    )
    sobrestando_pauta: str | None = Field(default=None, description=f"{_SIM_NAO} Se tranca a pauta.", examples=["Não"])
    quantidade_dispositivos: int | None = Field(default=None, description="Dispositivos vetados.", examples=[32])
    url_dispositivos: str | None = Field(
        default=None,
        description="Resultado dos dispositivos no portal do Congresso.",
        examples=["https://www.congressonacional.leg.br/dados/plenario/resultado/veto/materia/277"],
    )


class OutputSenadoVetosDispositivos(OutputRaiz):
    """Dispositivos de um veto, com o resultado (``/plenario/resultado/veto``), um por linha."""

    id_veto: int | None = Field(description="Veto pedido em `id_veto`, ou nulo.", examples=[17011])
    codigo_materia: int | None = Field(description="Matéria pedida em `codigo_materia`, ou nulo.", examples=[166968])
    codigo: int | None = Field(
        default=None, description="Código do dispositivo; vazio no veto total.", examples=[45256]
    )
    identificador: str = Field(description="Número do dispositivo (veto.ano.item).", examples=["50.24.001"])
    descricao: str | None = Field(default=None, description="Dispositivo vetado.", examples=["Veto total"])
    conteudo: str | None = Field(
        default=None,
        description="Texto do dispositivo.",
        examples=[
            "Para fins de incidência tributária, ficam os Créditos de Descarbonização previstos no inciso V do "
            '"caput" do art. 5º desta Lei equiparados aos valores mobiliários previstos na Lei nº 6.385, de 7 de '
            "dezembro de 1976."
        ],
    )
    assunto: str | None = Field(
        default=None,
        description="Assunto do dispositivo.",
        examples=["Equiparação tributária dos Créditos de Descarbonização aos valores mobiliários"],
    )
    origem: str | None = Field(
        default=None,
        description="De onde veio o dispositivo no projeto.",
        examples=["Parecer de Plenário na Câmara dos Deputados (Deputado Benes Leocádio – UNIÃO/RN)"],
    )
    justificativa: str | None = Field(
        default=None,
        description="Justificativa do dispositivo.",
        examples=[
            "O dispositivo em tela equipara os Créditos de Descarbonização aos valores mobiliários previstos na Lei "
            "nº 6.385, de 7 de dezembro de 1976, para fins de incidência tributária."
        ],
    )
    razao_veto: str | None = Field(
        default=None,
        description="Razão do veto.",
        examples=[
            "A propositura legislativa, ao dispor sobre prorrogação de benefício fiscal, cria despesas obrigatórias "
            "ao Poder Executivo, sem que se tenha indicado a respectiva fonte de custeio, ausentes ainda os "
            "demonstrativos dos respectivos impactos orçamentários e financeiros, violando assim as regras do art. "
            "113 do ADCT, bem como do art. 14 da Lei de Responsabilidade Fiscal e ainda do art. 114 e 116 da Lei de "
            "Diretrizes Orçamentárias para 2019 (Lei nº 13.707, de 2018)."
        ],
    )
    situacao: str | None = Field(
        default=None, description="Resultado (Mantido, Rejeitado...).", examples=["Não Apreciado"]
    )
    possui_votos: str | None = Field(
        default=None, description=f"{_SIM_NAO} Se houve votação nominal.", examples=["Não"]
    )
    tipo_votacao: str | None = Field(default=None, description="Forma da votação (Painel...).", examples=["Painel"])
    data_sessao: str | None = Field(default=None, description="Sessão da votação.", examples=["2020-08-12"])


class OutputSenadoVetosVotacoes(OutputRaiz):
    """Votação nominal de um dispositivo de veto (``/plenario/resultado/veto/dispositivo``), uma por linha."""

    id_dispositivo: int = Field(description="Dispositivo pedido em `id_dispositivo`.", examples=[32549])
    parte_vetada: str | None = Field(default=None, description="Dispositivo vetado.", examples=["§ 1º do art. 2º"])
    tipo_votacao: str | None = Field(default=None, description="Forma da votação (Painel...).", examples=["Cédula"])
    sessao: str | None = Field(
        default=None,
        description="Sessão conjunta da votação.",
        examples=["03/03/2020 - 3ª Sessão Conjunta da 2ª Sessão Legislativa Ordinária da 56ª Legislatura"],
    )
    camara: list[dict[str, Any]] = Field(
        description="Votos dos deputados, com nome, partido, UF e voto; lista vazia sem votação na Câmara.",
        examples=[
            [
                {
                    "NomeParlamentar": "Abílio Santana",
                    "PartidoParlamentar": "PL",
                    "UfParlamentar": "BA",
                    "TipoVoto": "Sim",
                }
            ]
        ],
    )
    senado: list[dict[str, Any]] = Field(
        description="Votos dos senadores, com nome, partido, UF e voto; lista vazia sem votação no Senado.",
        examples=[
            [
                {
                    "NomeParlamentar": "Alessandro Vieira",
                    "PartidoParlamentar": "CIDADANIA",
                    "UfParlamentar": "SE",
                    "TipoVoto": "Sim",
                }
            ]
        ],
    )
