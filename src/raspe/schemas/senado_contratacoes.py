"""Schemas das listas de contratações do Senado (API de Dados Abertos Administrativos).

Servem a ``raspe.senado_contratos()``, ``raspe.senado_atas_registro_preco()`` e
``raspe.senado_notas_empenho()`` (as duas últimas com os mesmos campos),
``raspe.senado_empresas_contratadas()``, ``raspe.senado_licitacoes()``,
``raspe.senado_contratacoes_diretas()``, ``raspe.senado_licitacoes_convocacoes()`` e
``raspe.senado_licitacoes_credenciamentos()``.

O ``id`` de contratos, atas e notas é o que os sub-recursos da API (itens, pagamentos)
pedem, mas cada lista tem a sua numeração: o mesmo número é um contrato numa lista e
outra coisa na outra.
"""

import re
from typing import Any, Literal

from pydantic import Field, field_validator

from .base import AnoMixin, FormatoCsvMixin, InputBase, OutputRaiz, TextoAparado, TextoMaiusculo, campo_de_ids

#: Situações de um contrato. Sem o filtro, a API devolve só as duas primeiras.
StatusContrato = Literal["VIGENTE", "EM_RENOVACAO", "ENCERRADO"]
#: Situações de uma ata, de uma nota de empenho ou das contratações de uma empresa.
StatusContratacao = Literal["VIGENTE", "ENCERRADO"]

# ---------------------------------------------------------------- entradas


class _CnpjCpf(InputBase):
    """Filtro pelo CNPJ ou CPF do fornecedor, que a API só acha inteiro e sem a pontuação."""

    cnpj_cpf: str | None = Field(
        default=None,
        description=(
            "CNPJ ou CPF completo do fornecedor, em texto, com ou sem pontuação. O fornecedor estrangeiro, sem um "
            "nem outro, se busca pelo nome."
        ),
        examples=["33.736.327/0001-85", "33736327000185"],
    )

    @field_validator("cnpj_cpf", mode="before")
    @classmethod
    def _sem_pontuacao(cls, cnpj_cpf: Any) -> str | None:
        """Tira a pontuação e recusa o que a API responderia com uma busca vazia.

        São o CPF mascarado das saídas, a raiz do CNPJ e o número que perdeu os zeros
        à esquerda. O CNPJ pode ter letras, no formato de julho de 2026.
        """
        if cnpj_cpf is None:
            return None
        limpo = re.sub(r"[.\-/\s]", "", cnpj_cpf).upper() if isinstance(cnpj_cpf, str) else ""
        if not re.fullmatch(r"[0-9]{11}|[0-9A-Z]{12}[0-9]{2}", limpo):
            raise ValueError(
                "'cnpj_cpf' precisa do CNPJ (14 caracteres) ou do CPF (11 dígitos) completo, em texto e sem "
                f"asteriscos; veio {cnpj_cpf!r}."
            )
        return limpo


class _InputContratacoes(_CnpjCpf, AnoMixin, FormatoCsvMixin):
    """Filtros comuns a contratos, atas de registro de preços e notas de empenho."""

    ano: int | None = Field(
        default=None,
        description="Ano da numeração da contratação, que pode não ser o da assinatura.",
        examples=[2024],
    )
    objeto: TextoAparado | None = Field(
        default=None,
        description="Parte do objeto. A API diferencia maiúsculas, minúsculas e acentos.",
        examples=["medicamentos"],
    )
    obra_engenharia: bool | None = Field(
        default=None, description="Só as obras e serviços de engenharia (`True`) ou só as demais.", examples=[True]
    )


class InputSenadoContratos(_InputContratacoes):
    """Parâmetros de ``ScraperSenadoContratos.raspar()``; sem filtro, todos os contratos."""

    status: StatusContrato | list[StatusContrato] | None = campo_de_ids(
        "Situação do contrato. Sem ela, vêm as três, uma consulta cada, porque a API, sem o filtro, deixa de fora os "
        "encerrados.",
        "VIGENTE",
    )
    fornecedor: TextoMaiusculo | None = Field(
        default=None,
        description=(
            "Parte do nome do fornecedor. A API passa o termo para maiúsculas, e não acha os poucos nomes que o "
            "cadastro traz em minúsculas."
        ),
        examples=["TIM"],
    )
    numero: TextoAparado | None = Field(
        default=None,
        description="Parte do número, que é o ano e a sequência juntos (`20240001`).",
        examples=["20240001"],
    )
    sub_especie: TextoMaiusculo | None = Field(
        default=None,
        description="Sigla da subespécie, como na coluna `sub_especie_sigla` (`CT` contrato, `RP` ata, `AC` acordo).",
        examples=["CT"],
    )
    mao_de_obra: bool | None = Field(
        default=None, description="Só os contratos com mão de obra terceirizada (`True`) ou só os demais.",
        examples=[True],
    )


class InputSenadoAtasNotas(_InputContratacoes):
    """Parâmetros de ``raspar()`` nas atas de registro de preços e nas notas de empenho; sem filtro, todas."""

    status: StatusContratacao | list[StatusContratacao] | None = campo_de_ids(
        "Situação. Sem ela, vêm as duas, uma consulta cada.", "VIGENTE"
    )
    fornecedor: TextoAparado | None = Field(
        default=None,
        description="Parte do nome do fornecedor, como no cadastro: em maiúsculas, salvo raras exceções.",
        examples=["CONSTRUTORA"],
    )
    numero: TextoAparado | None = Field(
        default=None,
        description="Número inteiro da ata (`20170009`) ou da nota de empenho (`020001000012016NE800433`).",
        examples=["20170009", "020001000012016NE800433"],
    )


class InputSenadoEmpresasContratadas(_CnpjCpf, FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoEmpresasContratadas.raspar()``; sem filtro, todas as empresas."""

    nome: TextoAparado | None = Field(
        default=None,
        description=(
            "Parte do nome da empresa. A API passa o termo para maiúsculas, e não acha os poucos nomes que o "
            "cadastro traz em minúsculas."
        ),
        examples=["dell"],
    )
    status: StatusContratacao | None = Field(
        default=None,
        description="Só as empresas com contratação nessa situação; a mesma empresa pode estar nas duas.",
        examples=["VIGENTE"],
    )
    mao_de_obra: bool | None = Field(
        default=None, description="Só as empresas com contratação de mão de obra terceirizada (`True`) ou de outras.",
        examples=[True],
    )


class InputSenadoLicitacoes(FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoLicitacoes.raspar()``; sem filtro, todas as licitações."""

    numero: TextoAparado | None = Field(
        default=None,
        description="Número da licitação com o ano; cada modalidade tem a sua numeração.",
        examples=["16/2018"],
    )
    objeto: TextoAparado | None = Field(
        default=None,
        description="Parte do objeto. A API diferencia maiúsculas, minúsculas e acentos.",
        examples=["vidros"],
    )


class InputSenadoContratacoesDiretas(AnoMixin):
    """Parâmetros de ``ScraperSenadoContratacoesDiretas.raspar()``; sem filtro, todas as contratações diretas."""

    ano: int | None = Field(default=None, description="Ano da numeração da contratação.", examples=[2024])
    vigentes: bool | None = Field(
        default=None,
        description="Só as vigentes e em renovação (`True`) ou só as encerradas (`False`).",
        examples=[True],
    )


# ---------------------------------------------------------------- saídas

_CPF_MASCARADO = "ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`)"
_LINKS = "Endereços no portal da transparência (`rel`, o que é, e `href`)"


class _Contratacao(OutputRaiz):
    """Campos comuns às listas de contratos, atas e notas; os exemplos são de uma ata, que está também nos contratos."""

    status: str = Field(description="Situação pedida em `status`.", examples=["VIGENTE"])
    id: int = Field(description="Código, o dos sub-recursos do mesmo tipo na API.", examples=[423])
    numero: str = Field(
        description=(
            "Número da ata (ano e sequência juntos; só o código, na que não tem data de assinatura) ou da nota "
            "de empenho, que repete em algumas notas diferentes."
        ),
        examples=["20170009", "020001000012016NE800433"],
    )
    empresa_nome: str = Field(
        description="Nome do fornecedor ou do parceiro.",
        examples=["REDE BRASIL EMPREENDIMENTOS FARMACEUTICOS LTDA - ME"],
    )
    empresa_cpf_cnpj: str | None = Field(
        default=None,
        description=(
            f"CNPJ do fornecedor, {_CPF_MASCARADO}. O estrangeiro vem com outro número ou sem nenhum. Nulo no CSV."
        ),
        examples=["03.359.898/0001-87"],
    )
    objeto: str | None = Field(
        default=None,
        description="Objeto.",
        examples=[
            "Contratação  de  empresa especializada  para  o  fornecimento  de  medicamentos  para  uso  no  Serviço  "
            "Médico  de Emergência do Senado Federal."
        ],
    )
    licitacao_numero: str | None = Field(
        default=None, description="Número da licitação, com o ano no fim e sem a barra.", examples=["0000012017"]
    )
    licitacao_modalidade: str | None = Field(
        default=None, description="Modalidade da licitação. Nulo no CSV.", examples=["Pregão SRP - SF"]
    )
    sub_especie_sigla: str | None = Field(
        default=None, description="Sigla da subespécie. Nulo no CSV.", examples=["RP"]
    )
    sub_especie_nome: str = Field(description="Nome da subespécie.", examples=["Ata de Registro de Preços"])
    data_assinatura: str | None = Field(
        default=None, description="Dia da assinatura (AAAA-MM-DD).", examples=["2017-03-09"]
    )
    data_publicacao: str | None = Field(default=None, description="Dia da publicação.", examples=["2017-03-13"])
    data_inicio_vigencia: str | None = Field(
        default=None, description="Primeiro dia da vigência.", examples=["2017-03-09"]
    )
    data_fim_vigencia: str | None = Field(default=None, description="Último dia da vigência.", examples=["2018-03-08"])
    fundamentacao_legal: str | None = Field(
        default=None,
        description="Fundamento legal da contratação.",
        examples=[
            "Lei 10520/02, art 11º - As compras e contratações de bens e serviços comuns efetuadas pelo SRP poderão "
            "adotar a modalidade de pregão, conforme regulamento específico."
        ],
    )
    processo_principal: str | None = Field(
        default=None,
        description="Número do processo administrativo, sem pontuação. Nulo no CSV.",
        examples=["002000033642016"],
    )
    ind_mao_de_obra: bool = Field(description="Se contrata mão de obra terceirizada.", examples=[False])
    data_ultima_atualizacao: str = Field(description="Dia da última atualização do registro.", examples=["2017-03-10"])


class OutputSenadoContratos(_Contratacao):
    """Contratos, acordos, credenciamentos e atas do Senado (``/contratacoes/contratos``), um por linha."""

    id: int = Field(
        description=(
            "Código do contrato, o dos sub-recursos de `contratos` na API. Na ata que também está em "
            "`senado_atas_registro_preco`, é o `id` de lá mais 10.000.000."
        ),
        examples=[5826, 10000423],
    )
    numero: str = Field(
        description="Ano e sequência juntos; repete entre as subespécies (ver `numero_formatado`).",
        examples=["20210108"],
    )
    numero_formatado: str = Field(
        description="Número com as siglas da espécie e da subespécie; ainda repete em alguns contratos (use o `id`).",
        examples=["CT-CT/20210108"],
    )
    unidade_gestora_sigla: str | None = Field(
        default=None, description="Sigla da unidade gestora. Nulo no CSV.", examples=["SF"]
    )
    unidade_gestora_nome: str = Field(description="Nome da unidade gestora.", examples=["Senado Federal"])
    orgaos_gestores: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Órgãos gestores (`sigla`, `nome`, `tipo_gestao`); o `id` de cada um repete o do contrato. Nulo no CSV."
        ),
        examples=[
            [
                {
                    "id": 541,
                    "sigla": "COPEGE",
                    "nome": "COMISSÃO PERMANENTE DE GESTÃO DE CONTRATOS - SECOM",
                    "tipo_gestao": "Comissão",
                }
            ]
        ],
    )


class OutputSenadoAtasNotas(_Contratacao):
    """Atas de registro de preços (``/contratacoes/atas_registro_preco``) ou notas de empenho, uma por linha.

    As notas vêm sem data de publicação e raramente com o fim da vigência.
    """

    orgaos_gestores: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Órgãos gestores (`sigla`, `nome`, `tipo_gestao`). Nulo no CSV, que traz só as siglas, em texto."
        ),
        examples=[
            [
                {
                    "id": 120,
                    "sigla": "COPEGE",
                    "nome": "COMISSÃO PERMANENTE DE GESTÃO DE CONTRATOS - SECOM",
                    "tipo_gestao": "Comissão",
                }
            ]
        ],
    )


class OutputSenadoEmpresasContratadas(OutputRaiz):
    """Empresas contratadas pelo Senado (``/contratacoes/empresas``), uma por linha."""

    id: int = Field(description="Código da empresa.", examples=[1401])
    nome: str = Field(description="Nome da empresa.", examples=["ZURICH MINAS BRASIL S.A."])
    cpf_cnpj: str | None = Field(
        default=None,
        description=f"CNPJ da empresa, {_CPF_MASCARADO}. A empresa estrangeira pode não ter.",
        examples=["17.197.385/0001-21"],
    )
    contratos: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Contratos e atas da empresa, de qualquer situação, com os campos de `senado_contratos` e o mesmo `id`; "
            "as notas de `senado_notas_empenho` ficam de fora. Nulo no CSV."
        ),
        examples=[[]],
    )


class OutputSenadoLicitacoes(OutputRaiz):
    """Licitações do Senado (``/contratacoes/licitacoes``), uma por linha."""

    id: int = Field(description="Código da licitação.", examples=[202])
    numero: str = Field(description="Número e ano, por modalidade.", examples=["16/2018"])
    objeto: str = Field(
        description="Objeto.",
        examples=["Contratação de empresa especializada para prestação de serviços de instalação e reparação"],
    )
    abertura: str = Field(description="Dia da abertura (AAAA-MM-DD).", examples=["2018-03-06"])
    situacao: str | None = Field(
        default=None, description="Situação; nula em mais da metade das licitações.", examples=["HOMOLOGADA"]
    )
    edital: str = Field(
        description="Endereço do edital.",
        examples=["https://www6g.senado.gov.br/transparencia/licitacoes-e-contratos/licitacoes/202/edital"],
    )
    detalhamentos: list[dict[str, Any]] | None = Field(
        default=None,
        description=(
            "Avisos e documentos da licitação (`tipo`, `criacao`, `descricao`, `link`), cada um com uma cópia da "
            "licitação em `licitacao`. Nulo no CSV."
        ),
        examples=[[]],
    )
    modalidade: str = Field(description="Modalidade.", examples=["Pregão"])
    registro_preco: bool = Field(description="Se é para registro de preços.", examples=[True, False])
    orgao_origem: str = Field(description="Órgão que licitou.", examples=["Senado Federal"])


class OutputSenadoContratacoesDiretas(OutputRaiz):
    """Contratações sem licitação do Senado (``/contratacoes/contratacoes-diretas``), uma por linha."""

    id_contratacao: int = Field(
        description=(
            "Código da contratação: o `id` de `senado_contratos` ou o de `senado_notas_empenho`, conforme o endereço "
            "em `links` (`/contratos/` ou `/notas-de-empenho/`)."
        ),
        examples=[7985],
    )
    numero_contratacao: str = Field(description="Subespécie, número e ano.", examples=["TA 0017/2024"])
    status: str = Field(
        description="Situação (`Vigente`, `Em Renovação`, `Encerrado`).", examples=["Vigente", "Encerrado"]
    )
    cnpj_cpf_fornecedor: str | None = Field(
        default=None, description=f"CNPJ do fornecedor, {_CPF_MASCARADO}.", examples=["33.683.111/0002-80"]
    )
    nome_fornecedor: str = Field(
        description="Nome do fornecedor.", examples=["SERVIÇO FEDERAL DE PROCESSAMENTO DE DADOS - SERPRO."]
    )
    inicio_vigencia: str | None = Field(
        default=None, description="Primeiro dia da vigência (DD/MM/AAAA).", examples=["14/11/2025"]
    )
    termino_vigencia: str | None = Field(
        default=None, description="Último dia da vigência (DD/MM/AAAA).", examples=["13/11/2027"]
    )
    modalidade: str = Field(
        description="Dispensa ou inexigibilidade de licitação.", examples=["Dispensa de Licitação", "Inexigibilidade"]
    )
    fundamentacao_legal: str | None = Field(
        default=None, description="Fundamento legal da contratação.", examples=["Lei nº 14.133/2021"]
    )
    especie_valor: str | None = Field(
        default=None, description="O que o valor é (`Total`, `Global`, `Estimado`, `Unitário`).", examples=["Global"]
    )
    valor: float | None = Field(
        default=None,
        description="Valor na moeda de `moeda`: em reais, salvo raras contratações. Nulo na que não o informa.",
        examples=[16277.1],
    )
    moeda: str | None = Field(
        default=None, description="Moeda de `valor` (`BRL`, `USD` ou `EUR`).", examples=["BRL"]
    )
    objeto: str = Field(description="Objeto.", examples=["certificados digitais ICP-Brasil"])
    links: list[dict[str, Any]] = Field(
        description=f"{_LINKS}: a página da contratação.",
        examples=[
            [
                {
                    "rel": "detalhes",
                    "href": "https://www6g.senado.leg.br/transparencia/licitacoes-e-contratos/contratos/7985",
                }
            ]
        ],
    )


class OutputSenadoLicitacoesConvocacoes(OutputRaiz):
    """Chamamentos, audiências públicas e manifestações de interesse (``/licitacoes/convocacoes``)."""

    id: int = Field(description="Código da convocação.", examples=[7])
    tipo: str = Field(description="Tipo de convocação.", examples=["Chamamento Público"])
    numero: str = Field(description="Número e ano.", examples=["4/2025"])
    objeto: str = Field(description="Objeto.", examples=["REFORMAS PREDIAIS no Senado Federal."])
    data_convocacao: str = Field(description="Dia da convocação (DD/MM/AAAA).", examples=["03/12/2025"])
    links: list[dict[str, Any]] = Field(
        description=f"{_LINKS}: a página e o edital.",
        examples=[
            [
                {
                    "rel": "edital",
                    "href": (
                        "https://www6g.senado.leg.br/transparencia/licitacoes-e-contratos/sadcon/"
                        "convocacoes-publicas/7/edital"
                    ),
                }
            ]
        ],
    )


class OutputSenadoLicitacoesCredenciamentos(OutputRaiz):
    """Editais de credenciamento de fornecedores (``/licitacoes/credenciamentos``), um por linha."""

    id: int = Field(description="Código do credenciamento.", examples=[41])
    numero: str = Field(description="Número e ano.", examples=["0001/2026"])
    situacao: str = Field(description="Situação.", examples=["EM ANDAMENTO"])
    objeto: str = Field(description="Objeto.", examples=["Credenciamento, a qualquer tempo"])
    data_credenciamento: str = Field(description="Dia do credenciamento (DD/MM/AAAA).", examples=["24/06/2026"])
    retificado: bool = Field(description="Se o edital foi retificado.", examples=[False])
    links: list[dict[str, Any]] = Field(
        description=f"{_LINKS}: a página e o edital.",
        examples=[
            [
                {
                    "rel": "edital",
                    "href": (
                        "https://www6g.senado.leg.br/transparencia/licitacoes-e-contratos/sadcon/"
                        "credenciamentos/41/edital"
                    ),
                }
            ]
        ],
    )
