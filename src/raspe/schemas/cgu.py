"""Schemas das tabelas da CGU com os pedidos de acesso à informação (``raspe.cgu_*()``)."""

from datetime import date

from pydantic import Field, model_validator

from .base import Dia, IntervaloDatasMixin, OutputRaiz, TextoAparado


class InputCGU(IntervaloDatasMixin):
    """Parâmetros de ``raspar()`` nas tabelas da CGU: o período, com ``data_inicio`` obrigatória, e o órgão."""

    data_inicio: Dia | None = Field(
        default=None,
        description=(
            "Primeiro dia do período, pela data de registro, em YYYY-MM-DD, DD/MM/YYYY ou YYYYMMDD. Obrigatória."
        ),
        examples=["2012-01-01"],
    )
    data_fim: Dia | None = Field(
        default=None,
        description="Último dia do período, nos mesmos formatos; sem ela, vai até hoje.",
        examples=["2016-12-31"],
    )
    orgao: TextoAparado = Field(
        default="",
        description=(
            "Parte da sigla ou do nome do órgão que recebeu o pedido, sem contar caixa e acentos; vazio não filtra."
        ),
        examples=["inss", "ministério da saúde"],
    )

    @model_validator(mode="after")
    def _exigir_inicio(self) -> "InputCGU":
        """Recusa a busca sem ``data_inicio``, que baixaria todos os anos, e a que começa no futuro."""
        inicio = str(self.data_inicio or "").strip()
        if not inicio:
            raise ValueError("informe 'data_inicio': cada ano do período é um arquivo a baixar.")
        if inicio > date.today().isoformat():
            raise ValueError(f"'data_inicio' ({inicio}) está no futuro.")
        return self


class _PedidoCGU(OutputRaiz):
    """O que as duas tabelas de pedidos trazem."""

    id_pedido: int = Field(description="Identificador do pedido no Fala.BR.", examples=[1000001])
    protocolo_pedido: str = Field(description="Número de protocolo do pedido.", examples=["00000000000000001"])
    esfera: str | None = Field(
        description="Esfera do órgão. Desde 2020 há também órgãos estaduais e municipais, entre outros.",
        examples=["Federal"],
    )
    orgao_destinatario: str | None = Field(
        description="Órgão que recebeu o pedido, com a sigla.", examples=["INSS – Instituto Nacional do Seguro Social"]
    )
    situacao: str | None = Field(description="Situação do pedido.", examples=["Concluída"])
    data_registro: str = Field(description="Data do pedido, em YYYY-MM-DD.", examples=["2025-03-01"])
    prazo_atendimento: str | None = Field(description="Prazo da resposta, em YYYY-MM-DD.", examples=["2025-03-11"])
    foi_prorrogado: str | None = Field(description="Se o prazo foi prorrogado: Sim ou Não.", examples=["Não"])
    foi_reencaminhado: str | None = Field(
        description="Se o pedido foi reencaminhado a outro órgão: Sim ou Não.", examples=["Não"]
    )
    forma_resposta: str | None = Field(
        description="Como o solicitante quis receber a resposta.", examples=["Pelo sistema (com avisos por email)"]
    )
    origem_solicitacao: str | None = Field(description="Canal do pedido.", examples=["Internet"])
    id_solicitante: int | None = Field(
        description="Código do solicitante, sem o nome; 0 quando ele não é identificado.", examples=[0]
    )
    assunto_pedido: str | None = Field(description="Assunto do pedido.", examples=["Assunto fictício"])
    sub_assunto_pedido: str | None = Field(description="Subassunto do pedido.", examples=["Subassunto fictício"])
    tag: str | None = Field(description="Marcadores do pedido.", examples=["Tag fictícia"])
    data_resposta: str | None = Field(description="Data da resposta, em YYYY-MM-DD.", examples=["2025-03-06"])
    decisao: str | None = Field(description="Decisão do órgão.", examples=["Acesso Negado", "Acesso Concedido"])
    especificacao_decisao: str | None = Field(
        description="Detalhe da decisão. Nos pedidos negados, traz o motivo em todos os anos.",
        examples=["Dados pessoais (art. 31 da Lei nº 12527/2011)"],
    )
    detalhamento_decisao: str | None = Field(
        description="Complemento da especificação; só aparece a partir dos arquivos de 2025.",
        examples=["Detalhamento fictício"],
    )
    motivo_negativa_acesso: str | None = Field(
        description=(
            "Justificativa da negativa, em texto livre. Só aparece em parte dos negados desde abril de 2025; para o "
            "motivo, use `especificacao_decisao`."
        ),
        examples=["Motivo fictício"],
    )
    prazo_restricao_acesso: int | None = Field(
        description="Prazo da restrição de acesso, em anos, quando informado.", examples=[100]
    )


class OutputCGUPedidos(_PedidoCGU):
    """Pedidos de acesso à informação do Fala.BR, um por linha."""

    uf: str | None = Field(description="UF do órgão, só nos estaduais e municipais.", examples=["UF fictícia"])
    municipio: str | None = Field(
        description="Município do órgão, só nos estaduais e municipais.", examples=["Município fictício"]
    )


class OutputCGUPedidosTextos(_PedidoCGU):
    """Pedidos publicados na Busca LAI, com o texto do pedido e da resposta."""

    resumo_solicitacao: str | None = Field(description="Resumo do pedido.", examples=["Resumo fictício"])
    detalhamento_solicitacao: str | None = Field(description="Texto do pedido.", examples=['"Pedido" fictício'])
    resposta: str | None = Field(description="Texto da resposta do órgão.", examples=["Resposta fictícia"])


class _RecursoCGU(OutputRaiz):
    """O que as duas tabelas de recursos trazem."""

    id_recurso: int = Field(
        description=(
            "Identificador do recurso. Repete-se em alguns recursos à CGU, um por linha de resposta (38 dos de 2020)."
        ),
        examples=[2000001],
    )
    id_recurso_precedente: int | None = Field(description="Recurso da instância anterior.", examples=[2000001])
    id_pedido: int = Field(description="Pedido de que se recorre.", examples=[1000001])
    id_solicitante: int | None = Field(
        description="Código do solicitante, sem o nome; 0 quando ele não é identificado.", examples=[0]
    )
    protocolo_pedido: str = Field(description="Número de protocolo do pedido.", examples=["00000000000000001"])
    orgao_pedido: str | None = Field(
        description="Órgão que recebeu o pedido, com a sigla.", examples=["INSS – Instituto Nacional do Seguro Social"]
    )
    orgao_destinatario: str | None = Field(
        description="Órgão que julga o recurso: na terceira instância, a CGU.",
        examples=["INSS – Instituto Nacional do Seguro Social"],
    )
    instancia: str | None = Field(
        description="Instância: Primeira, Segunda, CGU, CMRI, Reclamação ou Pedido de Revisão, entre outras.",
        examples=["Primeira Instância", "CGU"],
    )
    situacao: str | None = Field(description="Situação do recurso.", examples=["Respondido"])
    data_registro: str = Field(description="Data do recurso, em YYYY-MM-DD.", examples=["2025-03-01"])
    prazo_atendimento: str | None = Field(description="Prazo da resposta, em YYYY-MM-DD.", examples=["2025-03-11"])
    origem_solicitacao: str | None = Field(description="Canal do recurso.", examples=["Internet"])
    tipo_recurso: str | None = Field(description="Razão do recurso.", examples=["Informação incompleta"])
    data_resposta: str | None = Field(description="Data da resposta, em YYYY-MM-DD.", examples=["2025-03-06"])
    tipo_resposta: str | None = Field(description="Resultado do recurso.", examples=["Indeferido"])
    especificacao_recurso: str | None = Field(
        description="Fundamento da resposta; vem nula nos arquivos antigos.",
        examples=["Pedido genérico"],
    )
    detalhamento_recurso: str | None = Field(
        description="Complemento do fundamento; vem nulo nos arquivos antigos.", examples=["Detalhamento fictício"]
    )
    informacao_concedida: str | None = Field(
        description="Se a resposta deu acesso à informação; vem nula nos arquivos antigos.",
        examples=["Não foi concedido acesso à informação."],
    )


class OutputCGURecursos(_RecursoCGU):
    """Recursos e reclamações do Fala.BR, um por linha."""

    esfera: str | None = Field(description="Esfera do órgão.", examples=["Federal"])
    uf: str | None = Field(description="UF do órgão, só nos estaduais e municipais.", examples=["UF fictícia"])
    municipio: str | None = Field(
        description="Município do órgão, só nos estaduais e municipais.", examples=["Município fictício"]
    )


class OutputCGURecursosTextos(_RecursoCGU):
    """Recursos publicados na Busca LAI, com o texto do recurso e da resposta."""

    desc_recurso: str | None = Field(description="Texto do recurso.", examples=["Recurso fictício"])
    resposta_recurso: str | None = Field(description="Texto da resposta.", examples=["Resposta fictícia"])
