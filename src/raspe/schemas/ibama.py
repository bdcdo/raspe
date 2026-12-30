"""Schemas de ``ibama.autos()``: autos de infração do IBAMA."""

import re
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field, field_validator, model_validator

from .base import (
    IntervaloDatasMixin,
    OutputBase,
    PaginasMixin,
    PesquisaOpcionalMixin,
    TextoAparado,
    TextoMaiusculo,
    na_grafia_do_portal,
)

# Os tipos que a base traz (cerca de 40% dos autos vêm sem tipo).
TipoInfracao = Literal[
    "",
    "Administração Ambiental",
    "Cadastro Técnico Federal",
    "Controle Ambiental",
    "Fauna",
    "Flora",
    "Licenciamento",
    "Ord. Urbano e Patr. Cultural",
    "Org. Gen. Modific. e Biopirataria",
    "Outras",
    "Pesca",
    "Qualidade Ambiental",
    "Unidade de Conservação",
]
Uf = Literal[
    "", "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE", "PI", "PR",
    "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO",
]
TipoPessoa = Literal["", "PF", "PJ"]


class InputIbamaAutos(PaginasMixin, IntervaloDatasMixin, PesquisaOpcionalMixin):
    """Parâmetros de ``ScraperIbamaAutos.raspar()``.

    ``pesquisa`` é um trecho da descrição do auto, e ``data_inicio`` e ``data_fim`` filtram pela data do auto.
    """

    uf: Annotated[Uf, BeforeValidator(na_grafia_do_portal(Uf))] = Field(
        default="", description="Sigla do estado da infração; vazio não filtra.", examples=["BA"]
    )
    municipio: TextoAparado = Field(
        default="",
        description=(
            "Nome do município da infração, inteiro, sem diferenciar maiúsculas nem acentos. Há nomes que se repetem "
            "em mais de um estado: use com `uf`. Vazio não filtra."
        ),
        examples=["Canavieiras"],
    )
    auto: TextoMaiusculo = Field(
        default="",
        description="Número do auto, sem a série; o mesmo número pode existir em várias séries. Vazio não filtra.",
        examples=["ABC12345"],
    )
    processo: TextoAparado = Field(
        default="",
        description="Número do processo administrativo, inteiro, com ou sem pontuação; vazio não filtra.",
        examples=["02006.000665/2018-00"],
    )
    tipo_infracao: Annotated[TipoInfracao, BeforeValidator(na_grafia_do_portal(TipoInfracao))] = Field(
        default="",
        description="Tipo da infração; deixa de fora os autos sem tipo, cerca de 40% da base. Vazio não filtra.",
        examples=["Flora"],
    )
    tipo_pessoa: Annotated[TipoPessoa, BeforeValidator(na_grafia_do_portal(TipoPessoa))] = Field(
        default="",
        description="Autuados pessoa física (`PF`) ou jurídica (`PJ`); vazio não filtra. Sozinho, não basta à busca.",
        examples=["PJ"],
    )
    cancelado: bool | None = Field(
        default=None,
        description="Só os autos cancelados (`True`) ou só os demais (`False`). Sozinho, não basta à busca.",
        examples=[False],
    )
    base_inteira: bool = Field(
        default=False,
        description=(
            "Autoriza a busca sem filtro, que baixa a base inteira: mais de 700 mil autos, em cerca de 360 pedidos."
        ),
        examples=[True],
    )

    @field_validator("processo")
    @classmethod
    def _processo_em_digitos(cls, processo: str) -> str:
        """Tira a pontuação, que a base não guarda, e recusa o que não é número de processo."""
        if processo and not re.fullmatch(r"[\d./\-\s]*\d[\d./\-\s]*", processo):
            raise ValueError(f"'processo' só leva números e pontuação (ex.: 02006.000665/2018-00); veio {processo!r}.")
        return re.sub(r"\D", "", processo)

    @model_validator(mode="after")
    def _conferir_busca(self) -> "InputIbamaAutos":
        """Recusa a busca que baixaria a base quase toda sem que se pedisse isso."""
        if not self.base_inteira:
            self._exigir_criterio(
                "sem filtro, seriam mais de 700 mil autos. Para baixar a base inteira, use base_inteira=True "
                "('tipo_pessoa' e 'cancelado' não bastam sozinhos).",
                "base_inteira", "tipo_pessoa", "cancelado",
            )
        return self


class OutputIbamaAutos(OutputBase):
    """Autos de infração do IBAMA, um por linha, sem o nome e o CPF de pessoas físicas."""

    id: int | None = Field(
        description="Identificador do auto na base (`seq_auto_infracao`); falta em cerca de 1% dela.",
        examples=[900665],
    )
    auto: str | None = Field(description="Número do auto.", examples=["900665"])
    serie: str | None = Field(
        description="Série do auto; nula nos mais recentes.", examples=["E"]
    )
    processo: str | None = Field(
        description="Número do processo administrativo.", examples=["02006.000665/2018-00"]
    )
    situacao: str | None = Field(description="Situação do formulário do auto.", examples=["Lavrado"])
    cancelado: bool | None = Field(description="Se o auto foi cancelado.", examples=[False])
    tipo: str | None = Field(description="Multa simples, multa diária ou advertência.", examples=["Multa simples"])
    tipo_multa: str | None = Field(
        description="Multa aberta ou fechada, como a base traz (há códigos soltos, como `4`).", examples=["Fechada"]
    )
    valor: float | None = Field(
        description="Valor do auto, como foi lançado: os antigos podem estar na moeda da época.", examples=[5500.0]
    )
    gravidade: str | None = Field(description="Gravidade da infração; só nos autos recentes.", examples=["Baixa"])
    descricao: str | None = Field(
        description=(
            "Descrição da infração. O nome do autuado pessoa física e os CPFs saem trocados por `[nome omitido]` e "
            "`[CPF omitido]`; nomes de outras pessoas podem ter ficado."
        ),
        examples=[
            "Descrição fictícia da infração, por EMPRESA FICTICIA LTDA, CPF 000.000.000-00 ou 00000000000."
        ],
    )
    codigo_infracao: str | None = Field(description="Código da infração.", examples=["409999"])
    infracao: str | None = Field(
        description="Nome da infração.", examples=["Infração da Flora(Não Classificada-Móvel)"]
    )
    tipo_infracao: str | None = Field(description="Tipo da infração.", examples=["Flora"])
    enquadramento_administrativo: str | None = Field(
        description="Dispositivos do enquadramento administrativo.", examples=[
            "Art. 70 1°, Art. 72 II - Lei 9605/98, Art. 3 II - Decreto 6514/2008."
        ]
    )
    enquadramento_nao_administrativo: str | None = Field(
        description="Dispositivos do enquadramento que a base chama de não administrativo.",
        examples=["Art. 50 § 1 - Decreto 6514/2008."],
    )
    enquadramento_complementar: str | None = Field(
        description="Outros dispositivos.", examples=["60II 6514/2008."]
    )
    data_auto: str | None = Field(
        description="Data e hora do auto, no horário de Brasília; meia-noite nos que só têm o dia.",
        examples=["2018-05-17 15:01:00"],
    )
    data_fato: str | None = Field(description="Data do fato, em YYYY-MM-DD.", examples=["2023-12-05"])
    data_ciencia: str | None = Field(
        description="Data em que o autuado teve ciência, em YYYY-MM-DD.", examples=["2018-05-17"]
    )
    tipo_pessoa: str | None = Field(
        description="Autuado pessoa física (`PF`) ou jurídica (`PJ`); nulo se a base não diz.", examples=["PJ"]
    )
    nome_infrator: str | None = Field(
        description="Nome do autuado pessoa jurídica; nulo nos demais.", examples=["EMPRESA FICTICIA LTDA"]
    )
    cnpj_infrator: str | None = Field(
        description="CNPJ do autuado pessoa jurídica; nulo nos demais.", examples=["00.000.000/0000-00"]
    )
    uf: str | None = Field(description="Estado da infração.", examples=["BA"])
    codigo_municipio: int | None = Field(description="Código do município no IBGE.", examples=[2906303])
    municipio: str | None = Field(
        description="Município da infração, na grafia da base, que varia.", examples=["CANAVIEIRAS"]
    )
    latitude: float | None = Field(description="Latitude; há zeros nos autos antigos.", examples=[-15.7])
    longitude: float | None = Field(description="Longitude; há zeros nos autos antigos.", examples=[-39.0])
    biomas: str | None = Field(description="Biomas atingidos.", examples=["Mata Atlantica"])
    unidade_conservacao: str | None = Field(
        description="Unidade de conservação; quase sempre nula.", examples=["RESEX do Alto Juruá"]
    )
    operacao: str | None = Field(description="Operação de fiscalização.", examples=["INOPNUS BIODIVERSIDADE"])
    termos_apreensao: str | None = Field(description="Termos de apreensão ligados ao auto.", examples=["TERMO1"])
    termos_embargo: str | None = Field(description="Termos de embargo ligados ao auto.", examples=["TERMO2"])
    atualizado_em: str | None = Field(
        description="Quando o IBAMA atualizou a base, no horário de Brasília.", examples=["2026-12-29 18:15:15"]
    )
