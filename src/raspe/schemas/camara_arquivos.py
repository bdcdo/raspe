"""Schema de entrada dos arquivos anuais da Câmara (``raspe.camara_arquivos()``).

A tabela não declara schema de saída: cada arquivo tem colunas próprias, que saem
como o cabeçalho do CSV (ver :mod:`raspe.scrapers.camara_arquivos`). O catálogo
abaixo é a lista da página https://dadosabertos.camara.leg.br/swagger/arquivos.html,
com o parâmetro que cada arquivo pede.
"""

from typing import Literal

from pydantic import Field, field_validator

from .base import AnoMixin

#: Arquivo -> parâmetro que o separa: ``ano``, ``legislatura`` ou nenhum (arquivo único).
ARQUIVOS: dict[str, Literal['ano', 'legislatura'] | None] = {
    # Cota para o Exercício da Atividade Parlamentar (CEAP), por ano da despesa.
    'cotas': 'ano',
    'deputados': None,
    'deputadosOcupacoes': None,
    'deputadosProfissoes': None,
    'eventos': 'ano',
    'eventosOrgaos': 'ano',
    'eventosPresencaDeputados': 'ano',
    'eventosRequerimentos': 'ano',
    'frentes': None,
    'frentesDeputados': None,
    'funcionarios': None,
    'grupos': None,
    'gruposHistorico': None,
    'gruposMembros': None,
    'legislaturas': None,
    'legislaturasMesas': None,
    'licitacoes': 'ano',
    'licitacoesContratos': 'ano',
    'licitacoesItens': 'ano',
    'licitacoesPedidos': 'ano',
    'licitacoesPropostas': 'ano',
    'orgaos': None,
    'orgaosDeputados': 'legislatura',
    'proposicoes': 'ano',
    'proposicoesAutores': 'ano',
    'proposicoesTemas': 'ano',
    'tecadCategorias': None,
    'tecadTermos': None,
    'votacoes': 'ano',
    'votacoesObjetos': 'ano',
    'votacoesOrientacoes': 'ano',
    'votacoesProposicoes': 'ano',
    'votacoesVotos': 'ano',
}


class InputCamaraArquivos(AnoMixin):
    """Parâmetros de ``ScraperCamaraArquivos.raspar()``: o arquivo e, se ele pedir, o ano ou a legislatura.

    Um arquivo por chamada: para vários anos, chame uma vez por ano e junte com ``pd.concat``.
    """

    arquivo: str = Field(
        description=(
            "Nome do arquivo, como na página de arquivos da Câmara: `votacoesVotos`, `proposicoes`, `cotas` "
            "(despesas da cota parlamentar), `deputados`... A lista completa está em "
            "`raspe.schemas.camara_arquivos.ARQUIVOS`."
        ),
        examples=["votacoesVotos"],
    )
    ano: int | None = Field(
        default=None,
        description=(
            "Ano do arquivo (o das votações, o de apresentação das proposições, o da despesa). Obrigatório "
            "nos arquivos anuais, recusado nos demais."
        ),
        examples=[2024],
    )
    legislatura: int | None = Field(
        default=None, ge=1, description="Legislatura, só em `orgaosDeputados` (57 é a de 2023 a 2027).",
        examples=[57],
    )

    @field_validator("arquivo")
    @classmethod
    def _arquivo_do_catalogo(cls, arquivo: str) -> str:
        """Recusa o arquivo fora do catálogo, com a lista dos que existem."""
        if arquivo not in ARQUIVOS:
            raise ValueError(f"arquivo {arquivo!r} não existe; escolha um de: {', '.join(ARQUIVOS)}")
        return arquivo
