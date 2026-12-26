"""Script ad-hoc para capturar samples dos senadores (API de Dados Abertos do Senado).

Cobre ``raspe.senado_senadores()``, ``senado_senadores_afastados()``,
``senado_senadores_legislatura()`` e as tabelas por senador. Faz requisições reais,
fora do CI, a partir da raiz do repositório:

    uv run python -m tests.fixtures.capture.senado_senadores
    saida=$(mktemp -d)
    uv run python -m tests.fixtures.capture.senado_senadores --saida "$saida"

Sem ``--saida``, os samples vão para ``tests/senado_senadores/samples/<fábrica>/``
e sobrescrevem os commitados. As requisições saem da sessão, da rota e da query
dos próprios raspadores. A API do Senado não pagina nem informa total; os totais
abaixo são as linhas de cada resposta, em 23/12/2026 (5672 é Alan Rick, 4981 é
Acir Gurgacz e 5012 é Randolfe Rodrigues):

- ``senado_senadores/single_page.json`` — em exercício: 81.
- ``senado_senadores/uf.json`` — em exercício por SP: 3.
- ``senado_senadores/suplentes.json`` — suplentes em exercício: 10.
- ``senado_senadores/no_results.json`` — UF ``XX``: 0.
- ``senado_senadores_afastados/single_page.json`` — afastados: 45. A rota não tem parâmetro, e não há
  como capturar a lista vazia; o contrato usa ``senado_senadores/no_results.json``, de mesma forma (só
  os metadados, sob outra raiz).
- ``senado_senadores_legislatura/single_page.json`` — 57ª legislatura por SP: 8.
- ``senado_senadores_legislatura/leg_56.json`` e ``leg_57.json`` — 56ª e 57ª pelo AC.
- ``senado_senadores_legislatura/no_results.json`` — 99ª legislatura: 0.
- ``senado_senadores_legislatura/intervalo.json`` — da 56ª à 57ª pelo AC, numa consulta (26/12/2026).
- ``senado_senadores_detalhes/<código>.json`` — 5672, 5012, 4981 e 5666 (Major Olimpio, com
  ``DataFalecimento``); ``no_results.json``, 99999999.
- ``senado_senadores_profissoes/`` — 4981 e 5012 (uma cada); ``no_results.json``, 5672 (nenhuma).
- ``senado_senadores_mandatos/`` — 4981 (dois), 5672 (um) e 6358 (Ana Paula Lobato, suplente de Flávio
  Dino, com o titular); ``no_results.json``, 99999999.
- ``senado_senadores_licencas/`` — 5672 sem datas (16), 4981 em 2020 (2);
  ``no_results.json``, 4981 em março de 2015 (0).
- ``senado_senadores_historico_academico/`` — 5012 (5) e 35 (um curso sem grau de instrução);
  ``no_results.json``, 5672.
- ``senado_senadores_filiacoes/`` — 5672 (4), 4981 (1), 1451 e 1569 (filiações antigas, com ano
  em vez de data ou sem código do partido); ``no_results.json``, 99999999.
- ``senado_senadores_comissoes/`` — 5672 atuais (27) e na CCJ (12); ``no_results.json``, comissão ``XYZ``.
- ``senado_senadores_cargos/`` — 5672 (4) e 5012 (21); ``no_results.json``, 4981 na CCJ (0).
"""


from raspe.scrapers.senado_senadores import (
    ScraperSenadoSenadores,
    ScraperSenadoSenadoresAfastados,
    ScraperSenadoSenadoresCargos,
    ScraperSenadoSenadoresComissoes,
    ScraperSenadoSenadoresDetalhes,
    ScraperSenadoSenadoresFiliacoes,
    ScraperSenadoSenadoresHistoricoAcademico,
    ScraperSenadoSenadoresLegislatura,
    ScraperSenadoSenadoresLicencas,
    ScraperSenadoSenadoresMandatos,
    ScraperSenadoSenadoresProfissoes,
)
from tests.fixtures.capture._util import capturar_tabela, pasta_saida

INEXISTENTE = 99999999

# Raspador -> (arquivo de saída, parâmetros de raspar, página do raspe)
CENARIOS = {
    ScraperSenadoSenadores: (
        ("single_page.json", {}, 1),
        ("uf.json", {"uf": "SP"}, 1),
        ("suplentes.json", {"participacao": "S"}, 1),
        ("no_results.json", {"uf": "XX"}, 1),
    ),
    ScraperSenadoSenadoresAfastados: (("single_page.json", {}, 1),),
    ScraperSenadoSenadoresLegislatura: (
        ("single_page.json", {"legislatura": 57, "uf": "SP"}, 1),
        ("leg_56.json", {"legislatura": 56, "uf": "AC"}, 1),
        ("leg_57.json", {"legislatura": 57, "uf": "AC"}, 1),
        ("no_results.json", {"legislatura": 99}, 1),
        ("intervalo.json", {"legislatura_inicio": 56, "legislatura_fim": 57, "uf": "AC"}, 1),
    ),
    ScraperSenadoSenadoresDetalhes: (
        ("5672.json", {"id_senador": 5672}, 1),
        ("5012.json", {"id_senador": 5012}, 1),
        ("4981.json", {"id_senador": 4981}, 1),
        ("5666.json", {"id_senador": 5666}, 1),
        ("no_results.json", {"id_senador": INEXISTENTE}, 1),
    ),
    ScraperSenadoSenadoresProfissoes: (
        ("4981.json", {"id_senador": 4981}, 1),
        ("5012.json", {"id_senador": 5012}, 1),
        ("no_results.json", {"id_senador": 5672}, 1),
    ),
    ScraperSenadoSenadoresMandatos: (
        ("4981.json", {"id_senador": 4981}, 1),
        ("5672.json", {"id_senador": 5672}, 1),
        ("6358.json", {"id_senador": 6358}, 1),
        ("no_results.json", {"id_senador": INEXISTENTE}, 1),
    ),
    ScraperSenadoSenadoresLicencas: (
        ("5672.json", {"id_senador": 5672}, 1),
        ("4981_2020.json", {"id_senador": 4981, "data_inicio": "2020-01-01", "data_fim": "2020-12-31"}, 1),
        ("no_results.json", {"id_senador": 4981, "data_inicio": "2015-03-01", "data_fim": "2015-03-31"}, 1),
    ),
    ScraperSenadoSenadoresHistoricoAcademico: (
        ("5012.json", {"id_senador": 5012}, 1),
        ("35.json", {"id_senador": 35}, 1),
        ("no_results.json", {"id_senador": 5672}, 1),
    ),
    ScraperSenadoSenadoresFiliacoes: (
        ("5672.json", {"id_senador": 5672}, 1),
        ("4981.json", {"id_senador": 4981}, 1),
        ("1451.json", {"id_senador": 1451}, 1),
        ("1569.json", {"id_senador": 1569}, 1),
        ("no_results.json", {"id_senador": INEXISTENTE}, 1),
    ),
    ScraperSenadoSenadoresComissoes: (
        ("ativas.json", {"id_senador": 5672, "ativo": "S"}, 1),
        ("ccj.json", {"id_senador": 5672, "sigla_comissao": "CCJ"}, 1),
        ("no_results.json", {"id_senador": 5672, "sigla_comissao": "XYZ"}, 1),
    ),
    ScraperSenadoSenadoresCargos: (
        ("5672.json", {"id_senador": 5672}, 1),
        ("5012.json", {"id_senador": 5012}, 1),
        ("no_results.json", {"id_senador": 4981, "sigla_comissao": "CCJ"}, 1),
    ),
}


def main() -> None:
    saida = pasta_saida(__file__, __doc__)
    for classe, cenarios in CENARIOS.items():
        capturar_tabela(classe, cenarios, saida)


if __name__ == "__main__":
    main()
