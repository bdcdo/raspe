"""Vetos presidenciais na API de Dados Abertos do Senado (Congresso Nacional).

Três tabelas:

- ``raspe.senado_vetos()``: os vetos de um ano (``ano``, desde 1994) ou de uma situação
  (``situacao``: encerrados, ou em tramitação antes ou depois da Resolução 1/2013-CN),
  com o projeto vetado, a norma gerada e a mensagem.
- ``raspe.senado_vetos_dispositivos()``: os dispositivos de um veto, com a razão do veto
  e o resultado, pelo código do veto (``id_veto``) ou da matéria do veto
  (``codigo_materia``).
- ``raspe.senado_vetos_votacoes()``: a votação nominal de um dispositivo
  (``id_dispositivo``), com os votos da Câmara e do Senado em listas.

Regras da API, vistas em 2026-12-24:

- As três situações repartem os vetos sem repetição; o ano é a outra divisão.
- O ano fora da série (antes de 1994, ou depois do ano corrente), o veto, a matéria ou o
  dispositivo inexistentes respondem 404, e a tabela levanta ``APIError``; numa lista, o
  que falta fica de fora, com um aviso. O ano da série sem vetos (1996, 1997) sai vazio.
- O número da mensagem vem às vezes com ponto de milhar (``"2.114"`` ao lado de
  ``"2088"`` nos vetos de 2000), que o raspador tira antes de convertê-lo em inteiro.
- ``/plenario/resultado/veto/{codigo}`` e ``/plenario/resultado/veto/materia/{codigo}``
  trazem o mesmo veto. Os dispositivos não repetem os campos do veto, que estão em
  ``senado_vetos()``; os PDFs do resultado (``PdfsResultadoVotacao``) ficam fora. O veto
  total tem um dispositivo só, sem código.
- Os votos trazem nome, partido, UF e voto, sem o código do parlamentar.
"""

from typing import get_args

import pandas as pd

from ..api_scraper import Rota, SenadoAPIScraper
from ..schemas.senado_vetos import (
    InputSenadoVetos,
    InputSenadoVetosDispositivos,
    InputSenadoVetosVotacoes,
    OutputSenadoVetos,
    OutputSenadoVetosDispositivos,
    OutputSenadoVetosVotacoes,
    SituacaoDoVeto,
)


class ScraperSenadoVetos(SenadoAPIScraper):
    """Vetos presidenciais de um ano ou de uma situação."""

    nome = "SENADO_VETOS"
    schema_entrada = InputSenadoVetos
    schema_saida = OutputSenadoVetos
    registros = ("*", "Vetos", "Veto")
    rotas = {
        'ano': Rota("/materia/vetos/{id}"),
        'situacao': Rota("/materia/vetos/{situacao}", padrao_id=rf"(?P<situacao>{'|'.join(get_args(SituacaoDoVeto))})"),
    }

    def _tipar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tira o ponto de milhar do número da mensagem (``"2.114"``) antes de tipar.

        Só o ponto entre um a três dígitos e três dígitos sai: outro formato continua
        levantando ``APIError`` na conversão.

        Args:
            df: Linhas lidas.

        Returns:
            pd.DataFrame: O mesmo DataFrame, com os dtypes ajustados.
        """
        df["mensagem_numero"] = df["mensagem_numero"].replace(r"^(\d{1,3})\.(\d{3})$", r"\1\2", regex=True)
        return super()._tipar(df)


class ScraperSenadoVetosDispositivos(SenadoAPIScraper):
    """Dispositivos de um veto, com o resultado."""

    nome = "SENADO_VETOS_DISPOSITIVOS"
    schema_entrada = InputSenadoVetosDispositivos
    schema_saida = OutputSenadoVetosDispositivos
    registros = ("*", "Veto", "Dispositivos", "Dispositivo")
    rotas = {
        'id_veto': Rota("/plenario/resultado/veto/{id}"),
        'codigo_materia': Rota("/plenario/resultado/veto/materia/{id}"),
    }


class ScraperSenadoVetosVotacoes(SenadoAPIScraper):
    """Votação nominal de um dispositivo de veto."""

    nome = "SENADO_VETOS_VOTACOES"
    schema_entrada = InputSenadoVetosVotacoes
    schema_saida = OutputSenadoVetosVotacoes
    registros = ("*", "Votacao")
    listas = {"Camara": "Voto", "Senado": "Voto"}
    rotas = {'id_dispositivo': Rota("/plenario/resultado/veto/dispositivo/{id}")}
