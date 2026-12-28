"""Schemas de ``raspe.ans_nip().raspar()``: demandas de consumidores tratadas pela NIP da ANS."""

from datetime import date

from pydantic import Field, model_validator

from .base import Dia, IntervaloDatasMixin, OutputRaiz, TextoAparado


class InputANSNip(IntervaloDatasMixin):
    """Parâmetros de ``ScraperANSNip.raspar()``.

    ``data_inicio`` é obrigatória: os arquivos de todos os anos somam mais de 1 GB.
    """

    data_inicio: Dia | None = Field(
        default=None,
        description=(
            "Primeiro dia do período, pela data de abertura da demanda, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD. "
            "Obrigatória."
        ),
        examples=["2013-01-01"],
    )
    data_fim: Dia | None = Field(
        default=None,
        description="Último dia do período, nos mesmos formatos; sem ela, vai até hoje.",
        examples=["2018-10-31"],
    )
    operadora: TextoAparado = Field(
        default="",
        description=(
            "Registro da operadora na ANS, só com dígitos, ou parte da razão social, sem contar caixa e acentos; "
            "vazio não filtra."
        ),
        examples=["326305", "unimed"],
    )
    assunto: TextoAparado = Field(
        default="",
        description=(
            "Parte do assunto, sem contar caixa e acentos: o eixo, o tema ou o subtema da árvore da ANS; vazio não "
            "filtra."
        ),
        examples=["reembolso", "Mensalidades e Reajustes"],
    )

    @model_validator(mode="after")
    def _exigir_inicio(self) -> "InputANSNip":
        """Recusa a busca sem ``data_inicio``, que baixaria todos os anos, e a que começa no futuro."""
        inicio = str(self.data_inicio or "").strip()
        if not inicio:
            raise ValueError("informe 'data_inicio': os arquivos de todos os anos somam mais de 1 GB.")
        if inicio > date.today().isoformat():
            raise ValueError(f"'data_inicio' ({inicio}) está no futuro.")
        return self


class OutputANSNip(OutputRaiz):
    """Demandas NIP dos dados abertos da ANS, uma por linha."""

    nr_demanda: int = Field(description="Identificador da demanda na ANS.", examples=[1000001])
    dt_abertura_demanda: str = Field(
        description="Data em que a demanda foi registrada, em YYYY-MM-DD.", examples=["2012-07-17"]
    )
    ano_referencia: int = Field(description="Ano do registro da demanda.", examples=[2012])
    mes_referencia: int = Field(description="Mês do registro da demanda.", examples=[7])
    situacao_demanda: str | None = Field(description="Último evento da demanda.", examples=["Arquivamento"])
    forma_contato_ans: str | None = Field(description="Meio do registro da demanda.", examples=["Telefone"])
    assunto: str | None = Field(
        description="Eixo, tema e subtema da demanda, separados por `>>`.",
        examples=["Produto ou Plano >> Cobertura >> Reembolso"],
    )
    registro_operadora: str | None = Field(
        description="Registro da operadora na ANS, em geral com seis dígitos (há poucos com cinco).",
        examples=["005711"],
    )
    razao_social_operadora: str | None = Field(
        description="Razão social da operadora.", examples=["BRADESCO SAÚDE S.A."]
    )
    modalidade_operadora: str | None = Field(
        description="Modalidade da operadora.", examples=["Seguradora Especializada em Saúde"]
    )
    tipo_plano_contratado: str | None = Field(
        description="Tipo de contratação do plano.", examples=["Coletivo Empresarial"]
    )
    epoca_adesao_plano: str | None = Field(
        description="Se o plano é anterior ou posterior a 1999; `-` ou `NÃO INFORMADO` quando a ANS não informa.",
        examples=["POSTERIOR A 1999"],
    )
    tipos_coberturas_contratadas: str | None = Field(
        description="Segmentação do plano.",
        examples=["Ambulatorial + Hospitalar c/ Obstetrícia (A) + (H) + (OB)"],
    )
    idade_beneficiario: int | None = Field(
        description="Idade do beneficiário, como a ANS a publica: há valores negativos e acima de 110.", examples=[40]
    )
    sexo_beneficiario: str | None = Field(description="Sexo do beneficiário: F, M e, raro, S.", examples=["F"])
    uf_beneficiario: str | None = Field(description="UF do beneficiário.", examples=["SP"])
    municipio_beneficiario: str | None = Field(
        description="Município do beneficiário, em maiúsculas e sem acentos.", examples=["SAO PAULO"]
    )
    uf_local_atendimento: str | None = Field(description="UF do local de atendimento.", examples=["SP"])
    municipio_local_atendimento: str | None = Field(
        description="Município do local de atendimento.", examples=["SAO PAULO"]
    )
    cd_municipio_local_atendimento: str | None = Field(
        description="Código do município do local de atendimento, como a ANS o publica.", examples=["355030"]
    )
    classificacao_nip: str | None = Field(
        description="Classificação da NIP, como `INATIVA`, `NÚCLEO`, `NP` ou `RVE`.", examples=["INATIVA"]
    )
    natureza_nip: str | None = Field(
        description="`Assistencial` (cobertura) ou `Não Assistencial`; nula até 2013 e em parte de 2014.",
        examples=["Assistencial"],
    )
    situacao_nip: str | None = Field(
        description="Situação da NIP.", examples=["Demanda NIP Finalizada - Inativa"]
    )
    dt_auto: str | None = Field(description="Data do auto de infração, em YYYY-MM-DD.", examples=["2013-12-04"])
    status_auto: str | None = Field(description="Situação do auto de infração.", examples=["Finalizado"])
    nr_processo: str | None = Field(
        description="Número do processo administrativo na ANS, só com dígitos.", examples=["00000000000000000"]
    )
    resposta_beneficiario: str | None = Field(
        description=(
            "Resposta do beneficiário: `Sim, resolvido`, `Não resolvido`, `Cobertura dentro do prazo`, `Cobertura "
            "fora do prazo` ou `Ausência de resposta`. A falta de resposta também vem nula."
        ),
        examples=["Sim, resolvido", "Não resolvido"],
    )
