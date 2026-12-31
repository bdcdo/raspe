"""Schemas das tabelas do INPI com os microdados de patentes e marcas (``raspe.scraper("inpi")``)."""

import re
from typing import Annotated

from pydantic import AfterValidator, BeforeValidator, Field, model_validator

from .base import InputBase, IntervaloDatasMixin, OutputRaiz, TextoAparado, TextoMaiusculo, na_grafia_do_portal
from .capes_docentes import UF


def _na_grafia_do_inpi(pedido: str) -> str:
    """Tira do número impresso (``BR 10 2012 000290 3``) o que a base não traz: país, separadores e verificador."""
    numero = re.sub(r"[\s.-]", "", pedido).removeprefix("BR")
    return re.sub(r"^(\d{12}|[A-Z]{2}\d{7})\d$", r"\1", numero)


_Pedido = Annotated[TextoMaiusculo, AfterValidator(_na_grafia_do_inpi)]
_Classe = Annotated[int, Field(ge=1, le=45)]


class InputINPI(InputBase):
    """Parâmetros das tabelas do INPI que só se filtram pelo pedido; sem ele, vem a tabela inteira."""

    no_pedido: _Pedido | frozenset[_Pedido] | None = Field(
        default=None,
        description=(
            "Número do pedido, ou uma lista deles, lida de uma vez. Vale também o número impresso, com `BR`, espaços e "
            "dígito verificador (`BR 10 2012 000290 3`); a tabela traz `102012000290`."
        ),
        examples=["PI0300001"],
    )


class _ComFiltro(InputINPI):
    """As tabelas grandes, em que a busca sem filtro traria milhões de linhas."""

    @model_validator(mode="after")
    def _exigir_filtro(self) -> "_ComFiltro":
        """Recusa a busca sem nenhum filtro; a lista vazia é filtro."""
        if all(valor is None or not str(valor).strip() for valor in self.model_dump().values()):
            raise ValueError(
                f"informe ao menos um filtro ({', '.join(type(self).model_fields)}): a tabela inteira pode não caber "
                "na memória."
            )
        return self


class InputINPIDepositos(_ComFiltro):
    """Parâmetros de ``inpi.patentes()`` e ``inpi.marcas()``."""

    ano_inicio: int | None = Field(
        default=None, ge=2000,
        description="Primeiro ano de entrada do pedido no INPI. A base só tem pedidos de 2000 em diante.",
        examples=[2010],
    )
    ano_fim: int | None = Field(
        default=None, ge=2000, description="Último ano de entrada, incluído; sem ele, vai até o fim da base.",
        examples=[2013],
    )
    titulo: TextoAparado = Field(
        default="",
        description="Parte do título da patente ou do nome da marca, sem contar caixa e acentos; vazio não filtra.",
        examples=["filtro"],
    )

    @model_validator(mode="after")
    def _anos_em_ordem(self) -> "InputINPIDepositos":
        """Recusa o período invertido."""
        self._recusar_invertido("ano_inicio", "ano_fim")
        return self


class InputINPIPessoas(_ComFiltro):
    """Parâmetros das tabelas de depositantes e de inventores."""

    nome: TextoAparado = Field(
        default="",
        description="Parte do nome do depositante ou inventor, sem contar caixa e acentos; vazio não filtra.",
        examples=["universidade federal"],
    )
    uf: Annotated[UF, BeforeValidator(na_grafia_do_portal(UF))] = Field(
        default="", description="Sigla da UF do domicílio, só dos residentes no Brasil; vazio não filtra.",
        examples=["SP"],
    )


class InputINPIDespachos(_ComFiltro, IntervaloDatasMixin):
    """Parâmetros das tabelas de despachos; o período é o da publicação na RPI."""

    codigo_despacho: TextoMaiusculo | frozenset[TextoMaiusculo] | None = Field(
        default=None,
        description=(
            "Código do despacho, inteiro, ou uma lista deles. Em patentes, `16.1` é a concessão; o significado de cada "
            "código está na página da RPI."
        ),
        examples=["16.1"],
    )


class InputINPIMarcasClasses(_ComFiltro):
    """Parâmetros de ``inpi.marcas_classes()``."""

    classe_nice: _Classe | frozenset[_Classe] | None = Field(
        default=None, description="Número da classe de Nice, de 1 a 45, ou uma lista deles.", examples=[41]
    )


class InputINPIPatentesIPC(_ComFiltro):
    """Parâmetros de ``inpi.patentes_ipc()``."""

    ipc: TextoMaiusculo = Field(
        default="",
        description="Começo do código da IPC: `A61` (classe), `A61K` (subclasse) ou `A61K 8/18`; vazio não filtra.",
        examples=["A61K"],
    )


class _PorPedido(OutputRaiz):
    """A chave que liga as tabelas do mesmo ativo."""

    no_pedido: str = Field(
        description="Número do pedido, que liga as tabelas do mesmo ativo.", examples=["PI0300001"]
    )


class _PorPatenteDesde2012(OutputRaiz):
    """A chave de patentes, com um exemplo da numeração que vale desde 2012."""

    no_pedido: str = Field(description="Número do pedido, que liga as tabelas de patentes.", examples=["102012000001"])


class _PorMarca(OutputRaiz):
    """A chave que liga as tabelas de marcas."""

    no_pedido: str = Field(description="Número do pedido, que liga as tabelas de marcas.", examples=["900000001"])


class _Deposito(OutputRaiz):
    """O que patentes e marcas trazem do depósito."""

    ano: int = Field(description="Ano de entrada no INPI.", examples=[2003])
    dt_entrada_inpi: str = Field(
        description="Data do depósito no INPI ou da entrada na fase nacional, em YYYY-MM-DD.", examples=["2003-03-01"]
    )
    dt_deposito: str = Field(
        description=(
            "Data do primeiro depósito, em YYYY-MM-DD: no pedido que veio por tratado internacional, a da fase "
            "internacional."
        ),
        examples=["2003-03-01"],
    )


class OutputINPIPatentes(_Deposito, _PorPedido):
    """Pedidos de patente depositados desde 2000, um por linha."""

    nm_titulo_patente: str | None = Field(description="Título do pedido.", examples=["FILTRO FICTÍCIO 1"])


class OutputINPIMarcas(_Deposito, _PorMarca):
    """Pedidos de registro de marca depositados desde 2000, um por linha."""

    tp_entrada: str = Field(description="Via do pedido: M (direta) ou T (Protocolo de Madri).", examples=["M", "T"])
    nm_titulo_marca: str | None = Field(
        description="Nome da marca; nulo na que é só figura.", examples=["MARCA FICTÍCIA 1"]
    )
    cd_naturez_marca: str = Field(description="Código da natureza da marca.", examples=["2"])
    ds_naturez_marca: str = Field(description="Natureza da marca.", examples=["Marca de Serviço"])
    cd_apresen_marca: str = Field(
        description="Apresentação: M (mista), D (nominativa), F (figurativa), T (tridimensional) ou O.",
        examples=["M", "D"],
    )


class _Pessoa(_PorPedido):
    """O que depositantes e inventores trazem."""

    no_ordem: int | None = Field(
        description="Ordem no pedido; o primeiro define a origem dele. Vem vazia em boa parte das marcas.",
        examples=[1],
    )
    nm_complet_pfpj: str | None = Field(
        description="Nome, inclusive de pessoas físicas; no inventor que pediu sigilo, um aviso no lugar dele.",
        examples=["PESSOA FICTÍCIA 1"],
    )
    cd_pais_pfpj: str | None = Field(description="Sigla do país de domicílio ou sede.", examples=["BR"])
    cd_uf_pfpj: str | None = Field(description="UF, só dos residentes no Brasil.", examples=["SP"])
    nm_cidade_pfpj: str | None = Field(description="Município ou cidade.", examples=["São Paulo"])
    cd_ibge_cidade: str | None = Field(
        description="Código do município no IBGE; `0000000` quando não há.", examples=["3550308"]
    )


class OutputINPIDepositantes(_Pessoa):
    """Depositantes, um por linha: o pedido com vários sai em várias linhas."""

    cd_tipo_pfpj: str | None = Field(
        description="F (pessoa física) ou J (jurídica); vazio na maioria dos estrangeiros.", examples=["J", "F"]
    )
    no_cnpj: str | None = Field(
        description="CNPJ da pessoa jurídica. O documento de pessoa física fica fora.", examples=["11222333000181"]
    )


class OutputINPIInventores(_Pessoa):
    """Inventores, um por linha. O CPF, que o INPI publica mascarado, fica fora."""

    cd_anonima: str = Field(description="S se o inventor pediu sigilo do nome, N se não.", examples=["N"])


class _Despacho(OutputRaiz):
    """O que os despachos de patentes e marcas trazem."""

    no_rpi: int = Field(description="Número da Revista da Propriedade Industrial (RPI).", examples=[2000])
    dt_publicacao: str = Field(description="Data da revista, em YYYY-MM-DD.", examples=["2010-03-02"])


class OutputINPIPatentesDespachos(_Despacho, _PorPedido):
    """Despachos dos pedidos de patente, um por linha."""

    cd_despach_rpi: str = Field(description="Código do despacho na RPI.", examples=["16.1"])
    ds_tipo_despach: str = Field(
        description="Descrição do código, às vezes cortada pelo INPI.", examples=["Arquivamento - Art.86 da LPI"]
    )


class OutputINPIMarcasDespachos(_Despacho, _PorMarca):
    """Despachos dos pedidos de marca, um por linha. A base não traz a descrição do código."""

    cd_despach_rpi: str = Field(description="Código do despacho na RPI.", examples=["IPAS158"])


class OutputINPIMarcasClasses(_PorMarca):
    """Classes de Nice de cada pedido de marca, uma por linha."""

    cd_classe_nice: int = Field(description="Classe de Nice, de 1 a 45.", examples=[41])
    rev_classe_nice: int = Field(description="Edição da classificação de Nice; 0 quando não há.", examples=[11])
    st_classe_nice: str = Field(
        description=(
            "Situação da classe: L (da lista oficial), P (provisória), Y (confirmada), I (indefinida), N (não se "
            "aplica) ou C."
        ),
        examples=["Y"],
    )


class OutputINPIPatentesIPC(_PorPatenteDesde2012):
    """Classificações internacionais (IPC) de cada pedido de patente, uma por linha."""

    no_ordem_classe: int = Field(description="Ordem da classificação no pedido.", examples=[1])
    cd_classif: str | None = Field(
        description="Código da IPC; nulo no pedido ainda sem classificação.", examples=["A61K 8/18"]
    )
    version_indicator: str | None = Field(description="Versão da IPC, em ano e mês.", examples=["2006.01"])
    campo_tec: int | None = Field(
        description="Campo tecnológico da OMPI, de 1 a 35 (16 é o de produtos farmacêuticos).", examples=[14]
    )


class OutputINPIPatentesPCT(_PorPatenteDesde2012):
    """Pedidos que vieram pelo tratado de cooperação em patentes (PCT)."""

    no_pct: str | None = Field(description="Número do pedido internacional.", examples=["BR2010000001"])
    dt_pct: str = Field(description="Data do depósito internacional, em YYYY-MM-DD.", examples=["2010-03-02"])
    cd_ompi: str | None = Field(description="Número da publicação internacional.", examples=["2010/000001"])
    dt_ompi: str | None = Field(description="Data da publicação internacional, em YYYY-MM-DD.", examples=["2010-09-02"])


class OutputINPIPatentesPrioridades(_PorPatenteDesde2012):
    """Prioridades unionistas de cada pedido de patente, uma por linha."""

    no_pedido_origem: str = Field(description="Número do pedido no país de origem.", examples=["10/000001"])
    cd_pais: str = Field(description="Sigla do país ou do escritório de origem.", examples=["US"])
