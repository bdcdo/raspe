"""Schemas dos gastos, benefícios e gabinetes dos senadores na API de Dados Abertos Administrativos do Senado.

Servem a ``raspe.senado_ceaps()`` (as despesas da cota parlamentar de um ano),
``raspe.senado_recursos_utilizados()`` (o resumo anual dos recursos de um senador),
``raspe.senado_auxilio_moradia()`` (quem usa auxílio-moradia e imóvel funcional),
``raspe.senado_escritorios_apoio()`` (os escritórios de apoio nos estados),
``raspe.senado_gabinetes()`` (o gabinete de cada senador em exercício) e
``raspe.senado_quantitativos_senadores()`` (os senadores e ex-senadores na folha, por data).

A API é JSON nativo: os números vêm como número, e os demais valores como ela os escreve.
"""

from typing import Any, Literal

from pydantic import Field

from .base import AnoMixin, FormatoCsvMixin, InputBase, OutputRaiz, campo_de_ids

# ---------------------------------------------------------------- entradas


class InputSenadoCeaps(AnoMixin, FormatoCsvMixin):
    """Parâmetros de ``ScraperSenadoCeaps.raspar()``: o ano, obrigatório, e o formato."""

    ano: int | None = Field(
        default=None,
        description=(
            "Ano das despesas, um por vez. A série começa em 2008; o ano sem despesas (anterior a ela, futuro) sai "
            "vazio."
        ),
        examples=[2025],
    )


class InputSenadoRecursosUtilizados(AnoMixin):
    """Parâmetros de ``ScraperSenadoRecursosUtilizados.raspar()``: o senador e, se quiser, o ano."""

    id_senador: int | list[int] = campo_de_ids(
        "Código do senador em exercício, como o `codigo_parlamentar` das listas de senadores. O que não está em "
        "exercício levanta `APIError`; numa lista, fica de fora, com um aviso.",
        5012,
        obrigatorio=True,
    )
    ano: int | None = Field(default=None, description="Ano dos recursos; sem ele, o ano corrente.", examples=[2024])


class InputSenadoAdmSemFiltro(InputBase):
    """Parâmetros de ``raspar()`` nas tabelas da API administrativa sem filtro: nenhum, a lista é a completa."""


class InputSenadoAdmSoFormato(FormatoCsvMixin):
    """Parâmetros de ``raspar()`` nas listas sem filtro que a API também publica em CSV: só o formato."""


class InputSenadoGabinetes(InputBase):
    """Parâmetros de ``ScraperSenadoGabinetes.raspar()``: um senador, se quiser, e o formato da lista."""

    id_senador: int | list[int] | None = campo_de_ids(
        "Código do senador em exercício; sem ele, vêm todos. O que não está em exercício sai vazio; numa "
        "lista, fica de fora, sem aviso.",
        5012,
    )
    formato: Literal["json", "hal"] = Field(
        default="json",
        description=(
            "Formato em que a API entrega a lista: `json` ou `hal`, que traz os mesmos senadores e campos e preenche "
            "as colunas `link_*`. Com `id_senador`, só `json`."
        ),
        examples=["hal"],
    )


# ---------------------------------------------------------------- saídas


class OutputSenadoCeaps(OutputRaiz):
    """Despesas da Cota para o Exercício da Atividade Parlamentar dos Senadores (``/senadores/despesas_ceaps/{ano}``).

    Uma despesa reembolsada por linha.
    """

    ano: int = Field(description="Ano pedido em `ano`, o das despesas.", examples=[2025])
    id: int = Field(description="Código da despesa.", examples=[2008060348802])
    mes: int = Field(description="Mês da despesa.", examples=[6])
    cod_senador: int = Field(
        description="Código do senador, o `codigo_parlamentar` da API legislativa.", examples=[3433]
    )
    nome_senador: str = Field(description="Nome parlamentar do senador.", examples=["ALMEIDA LIMA"])
    tipo_despesa: str = Field(
        description="Tipo de despesa da cota.",
        examples=["Locomoção, hospedagem, alimentação, combustíveis e lubrificantes"],
    )
    tipo_documento: str | None = Field(
        default=None, description="Tipo do comprovante (nulo antes de 2009).", examples=["Fatura"]
    )
    cpf_cnpj: str | None = Field(
        default=None,
        description="CNPJ do fornecedor, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`).",
        examples=["05.120.923/0001-09"],
    )
    fornecedor: str | None = Field(default=None, description="Nome do fornecedor.", examples=["Aerotur Serviços"])
    documento: str | None = Field(default=None, description="Número do comprovante.", examples=["8800006688"])
    data: str | None = Field(default=None, description="Dia da despesa (AAAA-MM-DD).", examples=["2025-06-24"])
    detalhamento: str | None = Field(
        default=None,
        description="Detalhe da despesa, como o trecho e os passageiros da passagem.",
        examples=[
            (
                "Companhia Aérea: Aerotur Serviços, Localizador: SVEBEI. Passageiros: ANTONIO HAMILTON MARTINS MOURÃO "
                "(Matrícula 396397, PARLAMENTAR), Voo: 3432 - BSB/POA - 09/03/25"
            )
        ],
    )
    valor_reembolsado: float = Field(description="Valor reembolsado, em reais.", examples=[686.66])


class OutputSenadoRecursosUtilizados(OutputRaiz):
    """Recursos usados por um senador num ano (``/senadores/{codigo}/recursos-utilizados``), um por linha."""

    id_senador: int = Field(description="Senador pedido em `id_senador`.", examples=[5012])
    ano: int = Field(description="Ano dos recursos.", examples=[2026])
    parlamentar_nome: str = Field(description="Nome do senador.", examples=["Randolfe Rodrigues"])
    parlamentar_partido: str | None = Field(default=None, description="Partido.", examples=["PT"])
    parlamentar_estado: str | None = Field(default=None, description="UF.", examples=["AP"])
    cotas_despesas: list[dict[str, Any]] = Field(
        description="Gasto da cota parlamentar por tipo de despesa (`recurso`, `valor` em reais).",
        examples=[[{"recurso": "Aluguel de imóveis para escritório político", "valor": 67874.99}]],
    )
    cotas_total_valor: float = Field(description="Total da cota parlamentar, em reais.", examples=[572548.1])
    gastos_nao_inclusos_despesas: list[dict[str, Any]] = Field(
        description=(
            "Gastos fora da cota (diárias, correios, material, impulsionamento em mídias sociais), por recurso "
            "(`recurso`, `valor` em reais)."
        ),
        examples=[[{"recurso": "Viagens Oficiais - Diárias", "valor": 0}]],
    )
    gastos_nao_inclusos_total_valor: float = Field(description="Total dos gastos fora da cota.", examples=[41908.8])
    beneficios: list[dict[str, Any]] = Field(
        description="Uso do auxílio-moradia e do imóvel funcional (`beneficio`, `utilizacao`).",
        examples=[[{"beneficio": "Auxílio-Moradia", "utilizacao": "Não utilizou"}]],
    )
    pessoal: list[dict[str, Any]] = Field(
        description="Pessoal do gabinete e dos escritórios de apoio, com a quantidade por vínculo.",
        examples=[
            [
                {
                    "local": "Gabinete",
                    "quantidade": 24,
                    "vinculos": [
                        {"vinculo": "Comissionado", "quantidade": 21},
                        {"vinculo": "Efetivo", "quantidade": 3},
                    ],
                    "quantidadeTotalEscritorio": 24,
                }
            ]
        ],
    )


class OutputSenadoAuxilioMoradia(OutputRaiz):
    """Auxílio-moradia e imóveis funcionais dos senadores (``/senadores/auxilio-moradia-imoveis-funcionais``)."""

    nome_parlamentar: str = Field(description="Nome do senador.", examples=["ALAN RICK"])
    estado_eleito: str | None = Field(default=None, description="UF pela qual foi eleito.", examples=["AC"])
    partido_eleito: str | None = Field(
        default=None, description="Partido pelo qual foi eleito.", examples=["REPUBLICANOS"]
    )
    auxilio_moradia: str = Field(description="Se recebe auxílio-moradia (S ou N).", examples=["N"])
    imovel_funcional: str = Field(description="Se ocupa imóvel funcional (S ou N).", examples=["S"])


class OutputSenadoEscritoriosApoio(OutputRaiz):
    """Escritórios de apoio dos senadores nos estados (``/senadores/escritorios-apoio``), um por linha."""

    parlamentar_nome: str = Field(description="Nome do senador.", examples=["ALAN RICK"])
    parlamentar_estado: str | None = Field(default=None, description="UF do senador.", examples=["AC"])
    setor_nome: str = Field(
        description="Nome do escritório.", examples=["Escritório de Apoio nº 1 do Senador Alan Rick"]
    )
    setor_endereco: str | None = Field(default=None, description="Endereço do escritório.", examples=["RIO BRANCO."])
    setor_telefone: str | None = Field(default=None, description="Telefone do escritório.", examples=["(79) 3303-4349"])


class OutputSenadoGabinetes(OutputRaiz):
    """Gabinete dos senadores em exercício (``/v1/senadores``, ``/v2/senadores``), um senador por linha."""

    id_senador: int | None = Field(
        default=None, description="Senador pedido em `id_senador`; nulo na lista completa.", examples=[5012]
    )
    codigo_parlamentar: int = Field(
        description="Código do senador, o `id_senador` das tabelas por senador.", examples=[5672]
    )
    nome_parlamentar: str = Field(description="Nome parlamentar, em maiúsculas.", examples=["ALAN RICK"])
    titular_suplente: str | None = Field(
        default=None, description="Se é o titular do mandato ou qual suplente.", examples=["Titular", "1º Suplente"]
    )
    uf: str | None = Field(default=None, description="UF que o senador representa.", examples=["AC"])
    partido: str | None = Field(default=None, description="Partido atual.", examples=["REPUBLICANOS"])
    endereco: str | None = Field(
        default=None,
        description="Endereço do gabinete no Senado, com os espaços repetidos que a API manda.",
        examples=["SENADO FEDERAL ANEXO 2   ALA TEOTÔNIO VILELA GABINETE 05"],
    )
    telefones: str | None = Field(
        default=None,
        description="Telefones do gabinete, separados por ponto e vírgula.",
        examples=["(61)3303-9011; (61)3303-9014"],
    )
    fax: str | None = Field(
        default=None, description="Fax do gabinete; `-` se não há.", examples=["-", "(61)3303-9828"]
    )
    data_nascimento: str | None = Field(
        default=None, description="Data de nascimento (DD/MM/AAAA).", examples=["23/10/1976"]
    )
    email: str | None = Field(default=None, description="E-mail do gabinete.", examples=["sen.alanrick@senado.leg.br"])
    chefe_gabinete: str | None = Field(
        default=None, description="Nome do chefe de gabinete.", examples=["Maria Janete Sousa Dos Santos"]
    )
    aniversario: str | None = Field(default=None, description="Dia e mês do aniversário.", examples=["23/out"])
    mandato: str | None = Field(
        default=None, description="Anos de início e de fim do mandato.", examples=["2023 / 2031"]
    )
    link_self: str | None = Field(
        default=None,
        description="Endereço do senador nesta API; só com `formato=\"hal\"`.",
        examples=["https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/5672"],
    )
    link_recursos_utilizados: str | None = Field(
        default=None,
        description=(
            "Endereço dos recursos utilizados no ano corrente (os de `raspe.senado_recursos_utilizados()`); só com "
            "`formato=\"hal\"`."
        ),
        examples=[
            (
                "https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/5672/recursos-utilizados?ano=2026"
                "&formato=json"
            )
        ],
    )
    link_perfil_legis: str | None = Field(
        default=None,
        description="Endereço do senador na API legislativa; só com `formato=\"hal\"`.",
        examples=["https://legis.senado.leg.br/dadosabertos/senador/5672"],
    )
    link_discursos: str | None = Field(
        default=None,
        description="Endereço dos discursos na API legislativa; só com `formato=\"hal\"`.",
        examples=["https://legis.senado.leg.br/dadosabertos/senador/5672/discursos"],
    )
    link_comissoes: str | None = Field(
        default=None,
        description="Endereço das comissões na API legislativa; só com `formato=\"hal\"`.",
        examples=["https://legis.senado.leg.br/dadosabertos/senador/5672/comissoes"],
    )
    link_mandatos: str | None = Field(
        default=None,
        description="Endereço dos mandatos na API legislativa; só com `formato=\"hal\"`.",
        examples=["https://legis.senado.leg.br/dadosabertos/senador/5672/mandatos"],
    )
    link_filiacoes: str | None = Field(
        default=None,
        description="Endereço das filiações partidárias na API legislativa; só com `formato=\"hal\"`.",
        examples=["https://legis.senado.leg.br/dadosabertos/senador/5672/filiacoes"],
    )
    link_cargos: str | None = Field(
        default=None,
        description="Endereço dos cargos na API legislativa; só com `formato=\"hal\"`.",
        examples=["https://legis.senado.leg.br/dadosabertos/senador/5672/cargos"],
    )


class OutputSenadoQuantitativosSenadores(OutputRaiz):
    """Senadores e ex-senadores na folha do Senado (``/senadores/quantitativos/senadores``), uma data por linha."""

    cargo: str = Field(description="Cargo contado, sempre o de senador.", examples=["SENADOR DA REPÚBLICA"])
    data: str = Field(description="Data da contagem (AAAA-MM-DD).", examples=["2021-12-01"])
    aposentados: int = Field(description="Ex-senadores aposentados.", examples=[67])
    ocupados_ativo: int = Field(
        description="Senadores ativos na folha; pode passar das 81 cadeiras.", examples=[85]
    )
    vagos_ativo: int = Field(description="Cargos vagos.", examples=[0])
    total_ativo: int = Field(description="Soma de ocupados e vagos.", examples=[85])
    instituidores_pensao: int = Field(description="Senadores falecidos que deixaram pensão.", examples=[72])
    total_inativo: int = Field(description="Soma de aposentados e instituidores de pensão.", examples=[139])
    beneficiarios_pensao: int = Field(description="Pessoas que recebem as pensões.", examples=[83])
