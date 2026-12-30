# Contribuindo com o raspe

As regras gerais do projeto (idioma, estilo, hooks, testes, CHANGELOG, Git) estão no
[`CLAUDE.md`](CLAUDE.md). Este documento diz que fontes entram no raspe e trata das tabelas das
APIs de Dados Abertos da Câmara e do Senado (issue #29): aonde a série quer chegar, quando uma
tabela está pronta e como acrescentar uma.

## Que fontes entram

Decisão de 26/12/2026, que substitui o critério da issue #27 (só fontes com busca):

- Entram as fontes que não são de tribunal, também as que só publicam listas ou arquivos para
  baixar. Tribunal, inclusive de contas, vai para o
  [juscraper](https://github.com/jtrecenti/juscraper).
- Fonte que publica os dados em arquivos (CSV, ZIP, dump): se o que a pesquisa pede está neles, o
  raspador os usa em vez de raspar a busca. Ele baixa tudo uma vez, guarda num cache local e, nas
  chamadas seguintes, baixa só o que é novo ou mudou no portal. O `camara.arquivos()` é anterior a
  esta regra e não guarda cache entre chamadas.

## Estado-alvo das tabelas da Câmara e do Senado

Todo endpoint GET não descontinuado das APIs de Dados Abertos da Câmara
(`dadosabertos.camara.leg.br/api/v2`) e do Senado (`legis.senado.leg.br/dadosabertos`) tem
uma coleta no raspe, ou fica fora com o motivo escrito. A API de Dados Abertos Administrativos
do Senado (`adm.senado.gov.br/adm-dadosabertos`) entra inteira também (decisão de 24/12/2026):
gastos e benefícios dos senadores, servidores, contratações e as versões em CSV das rotas.

- Um método por tabela no objeto do órgão (`camara.votos()`, `senado.votacoes()`, com
  `camara = raspe.scraper("camara")`), com schemas de entrada e de saída e contratos com samples
  reais.
- `id_*` aceita valor ou lista, e o id volta como coluna com o mesmo nome. Objetos aninhados
  viram colunas com prefixo; listas ficam na célula.
- Onde a API tem janela padrão ou limite de período, o raspador exige o filtro ou divide o
  período. Nada de devolver a janela padrão sem avisar.
- `camara.legislacao()` e `senado.legislacao()` ficam como estão (HTML): as APIs não buscam normas por
  palavra-chave.
- Os arquivos anuais da Câmara entram em `camara.arquivos(...)`, exceção à regra do schema de
  saída (as colunas variam por arquivo; ver [a exceção](#a-exceção-camara_arquivos)).
- Fora do escopo destas tabelas: cache, rate limit configurável, async, helpers de join e CLI.

## A série de PRs

Cada endpoint pendente está em `PENDENTES`, em
[`tests/apis/test_cobertura_endpoints.py`](tests/apis/test_cobertura_endpoints.py), com o
método previsto e a posição na série: `"camara.deputados_despesas (PR 3)"`. A lista só encolhe.

| PR | Câmara | Senado |
| --- | --- | --- |
| 1 | Fundação (`APIScraper`, cobertura, guardas) e votações | |
| 2 | | Votações e orientações (plenário e comissões) |
| 3 | Deputados e despesas | Senadores |
| 4 | Proposições (detalhes, autores, tramitações...); `camara.proposicoes()` fica fora da base (`FORA_DA_BASE`) | |
| 5 | | Processos (detalhes, documentos, emendas...) e `senado.processos()` na base declarativa |
| 6 | Discursos | Discursos |
| 7 | Órgãos | Comissões, mesa, blocos, composição |
| 8 | Eventos | Reuniões, plenário, requerimentos de CPI |
| 9 | Blocos, frentes, grupos, partidos, legislaturas, referências | Referências |
| 10 | | Vídeos, notas taquigráficas, autores e o resto |
| último | `camara.arquivos(...)`, notebook de cruzamento das tabelas, fechamento da #29 | |

Da API de Dados Abertos Administrativos do Senado (`SenadoAdmAPIScraper`), os gastos e benefícios
dos senadores vieram primeiro (CEAPS, auxílio-moradia e imóveis funcionais, escritórios de apoio,
recursos utilizados), e depois o cadastro de servidores, os gabinetes e os quantitativos deles e os
ex-senadores aposentados e pensionistas. A remuneração dos servidores e as contratações vieram em seguida,
cada grupo num PR. A API está coberta inteira, e nenhuma rota dela pode ir para `EXCLUIDOS`. Os defeitos
que a API mostrou na cobertura, e como o raspe lida com cada um, estão em
[`docs/defeitos_api_senado_adm.md`](docs/defeitos_api_senado_adm.md).

A Câmara e o Senado podem andar em paralelo. Os dois lados mexem nos mesmos arquivos
compartilhados (`src/raspe/scrapers/__init__.py`, README, CHANGELOG, `docs/colunas.md`,
`PENDENTES`): atualize a branch com a `main` antes de cada merge.

## Definição de pronto

1. **Cobertura.** O teste de cobertura confere que todo endpoint GET não descontinuado tem
   rota numa tabela, ou está em `EXCLUIDOS` com o motivo, ou em `PENDENTES`, ou em `FORA_DA_BASE`
   (raspador que não usa a base declarativa, com o motivo), contra a cópia do
   Swagger em `tests/apis/`. O teste `integration` do mesmo arquivo compara a cópia com o
   Swagger ao vivo (`pytest -m integration tests/apis`).
2. **Schemas e contratos.** Cada coleta tem schemas de entrada e de saída, entrada em
   [`docs/colunas.md`](docs/colunas.md) e contratos com samples reais: typical (com paginação,
   onde houver), single_page e no_results.
3. **Janelas.** Cada endpoint com janela padrão ou limite de período tem teste que prova que o
   resultado não sai cortado: as janelas cobrem o período sem buraco e respeitam o limite da API.
4. **Chamada real.** Cada PR registra na descrição uma chamada real das coletas novas (o que
   foi pedido, quantas linhas vieram, o total que a API informou) e atualiza README e CHANGELOG.
5. **Sem repetir a base.** A tabela e os contratos usam o que a base e os helpers já declaram
   (passos 3 e 5); o `tests/apis/test_guardas_base.py` reprova a cópia local.

### A exceção: `camara_arquivos`

`camara.arquivos()` não declara `schema_saida`, nem passa pela base declarativa. Os 33
arquivos têm colunas próprias, que a Câmara muda sem aviso, e um schema por arquivo repetiria em
Python 33 cabeçalhos que o próprio CSV já traz. O raspador devolve as colunas do cabeçalho, em
snake_case e como texto. O que faz as vezes do schema:

- **Entrada.** O `schema_entrada` (`InputCamaraArquivos`) existe e confere o nome do arquivo contra
  o catálogo (`raspe.schemas.camara_arquivos.ARQUIVOS`), e o raspador exige o ano ou a legislatura
  que cada arquivo pede.
- **Colunas.** Os contratos de `tests/camara_arquivos/` conferem as colunas por igualdade, contra o
  cabeçalho dos samples, e a busca vazia (arquivo só com cabeçalho) mantém as colunas.
- **Catálogo.** O teste `integration` de `tests/camara_arquivos/test_catalogo.py` compara o catálogo
  com a página de arquivos da Câmara e pede cada arquivo; é o equivalente ao teste de cobertura dos
  Swaggers. O registro fica em `SEM_SCHEMA_DE_SAIDA`, em `tests/schemas/test_schema_coverage.py`,
  com o motivo.

Por não ter schema de saída, a tabela não aparece em [`docs/colunas.md`](docs/colunas.md); o
README descreve as colunas e as regras dos arquivos.

## Como acrescentar uma tabela

A base declarativa ([`src/raspe/api_scraper.py`](src/raspe/api_scraper.py)) faz a paginação, a
divisão de período, a leitura do JSON, os ids como coluna e a conferência do total. Uma tabela
nova é quase só declaração. O exemplo completo é
[`src/raspe/scrapers/camara_votacoes.py`](src/raspe/scrapers/camara_votacoes.py).

### 1. Sonde a API ao vivo antes de escrever

O Swagger não conta os cortes silenciosos. Para cada endpoint, confira com `curl`:

- **Sem filtro de data**, quantos itens vêm e de que período. Se vier só uma janela recente,
  a rota exige `data_inicio` (`exige_periodo=True`). Compare também só `dataInicio` com `dataInicio`
  mais `dataFim` de hoje: se der menos, a API filtra pelo início do registro (`ate_hoje=True`).
- **Com as duas datas**, qual a maior distância aceita (a API responde 400 além dela) e se as
  datas precisam cair no mesmo ano. Isso vira `meses_por_consulta` ou `calendario="ano"`. A rota que
  só recebe o início e vai até o fim do mês dele vira `calendario="mes"` com `coluna_data`.
- **Dia a dia**: a soma de `dataInicio=dataFim=D` e `dataInicio=dataFim=D+1` deve bater com
  `dataInicio=D&dataFim=D+1`. Nas votações da Câmara não bate: o filtro deixa de fora quase todo
  o último dia. Onde isso acontecer, declare `coluna_data` na rota.
- **Paginação**: se `itens` e `pagina` são aceitos (os sub-recursos da Câmara respondem 400) e se
  o header `X-Total-Count` vem.
- **Filtro por id**: se o parâmetro de query (`?idProposicao=`) acha o mesmo que o sub-recurso
  (`/proposicoes/{id}/votacoes`). Nas votações não achava; use o sub-recurso.
- **Campos nulos**: rode algumas janelas de anos diferentes e veja quais campos vêm `null`.

Escreva o que achou, com data e números, na docstring da classe.

### 2. Schemas, em `src/raspe/schemas/<area>.py`

- Entrada: herda de `InputBase` (ou de `IntervaloDatasMixin`, se tiver `data_inicio` e
  `data_fim`), com cada `id_*` como `int | list[int] | None` (ou `str`, se o id for texto), montado
  com `campo_de_ids(...)` (`obrigatorio=True` quando `rotas` não tem a chave `None`, a rota sem
  id), e os filtros que as rotas aceitam. Filtro de um dia só usa o tipo `Dia` de `schemas/base.py`,
  que aceita os três formatos e `date` e vai à API no `formato_data` da rota.
- Saída: herda de `OutputRaiz` (sem `termo_busca`: quem diz de onde veio a linha é a coluna de
  id). Primeiro as colunas de id, com o nome do parâmetro, e depois os campos do item na ordem da
  API, já achatados e em snake_case (`deputado_sigla_partido`). Campo que pode faltar ou vir
  `null` leva `| None`; campo obrigatório que falta é erro na leitura. Cada campo tem descrição e
  um exemplo que aparece nos samples.
- Campos que outra tabela já declara (a lista e o detalhe do mesmo registro) saem de uma base comum,
  com exemplos que aparecem nas amostras das duas; a coluna de id pedida vem de um mixin posto à
  direita na lista de bases, para ficar na frente (`OutputCamaraOrgaosDetalhes(OutputCamaraOrgaos,
  _PorOrgao)`). O `tests/schemas/test_canonical_types.py` reprova a cópia.
- Exporte os schemas em `src/raspe/schemas/__init__.py`.

### 3. A classe, em `src/raspe/scrapers/<area>.py`

```python
class ScraperCamaraVotos(CamaraAPIScraper):
    """Votos de cada deputado numa votação (``/votacoes/{id}/votos``)."""

    nome = "CAMARA_VOTOS"
    schema_entrada = InputCamaraPorVotacao
    schema_saida = OutputCamaraVotos
    rotas = {'id_votacao': Rota("/votacoes/{id}/votos")}
```

A tabela da Câmara herda de `CamaraAPIScraper`, que já traz a raiz (`API_CAMARA`); não declare
`api_raiz`. `rotas` liga o parâmetro de id à rota; a chave `None` é a rota sem id. Os atributos da
[`Rota`](src/raspe/api_scraper.py): `paginada`, `filtros` (parâmetro de `raspar()` -> da API;
`FILTROS_DE_DATA` para `data_inicio` e `data_fim`), `fixos` (ordenação estável: `ORDEM_POR_ID` nas
listas paginadas da Câmara que a aceitam; os sub-recursos costumam responder 400),
`meses_por_consulta` e `calendario` (`"ano"` ou `"mes"`: uma consulta por ano ou mês do calendário; na
rota que divide o período sem `exige_periodo`, a base recusa `data_fim` sem `data_inicio`; a rota que só
recebe o início e vai até o fim do mês não manda `data_fim` e corta pela `coluna_data`),
`exige_periodo`, `ate_hoje` (sem `data_fim`, a API filtra pelo início do
registro: a base manda a de hoje), `coluna_data` (em YYYY-MM-DD, com ou sem hora, ou DD/MM/YYYY),
`formato_data` (`AAAAMMDD`, o `%Y%m%d`, em boa parte do Senado; vale para o período e para todo filtro `Dia`),
`dispensam_periodo` (filtros com que a API deixa de limitar o período; o id que vai na query e dispensa o
período entra aqui, e a mesma rota serve à chave do id e à `None`), `exige_um_de` (filtros dos quais a
consulta precisa de ao menos um, quando sem nenhum a API devolve só uma janela padrão),
`corpo_vazio_sem_registros` (a API responde 200 sem corpo quando não há registro), `caminho_do_dia` (o recorte
de um dia que a API oferece ao lado da rota de período, com os mesmos campos: a consulta com `data_inicio`
igual a `data_fim` vai a ele; a regra está no docstring de `Rota`) e `padrao_id` (regex com
grupos nomeados que dividem o id no caminho, no lugar de `{id}`: `PEC 45/2019` em
`/materia/{sigla}/{numero}/{ano}`; todo grupo vai no caminho e tem de casar; a barra que um grupo casa
fica no caminho, para listas de dois ou três trechos num `/{lista}`).
O caminho também aceita `{<parâmetro>}`, como `/agenda/{data_inicio}/{data_fim}`: o parâmetro
vai no caminho e fica obrigatório na rota. Declare `coluna_id` quando o período for dividido, para
tirar as linhas repetidas entre janelas; uma tupla de colunas faz a chave composta, quando o código
se repete em linhas legítimas (a sessão que atravessa dias vem uma vez por dia). Filtro que a rota
não aceita é recusado com `ValidationError` antes da coleta. Lista vazia num id ou filtro, depois das demais validações da rota,
devolve o DataFrame vazio sem requisição, e item repetido sai uma vez só: a tabela não trata nenhum dos dois.

No Senado, a tabela herda de `SenadoAPIScraper` (a raiz já é `API_SENADO`) e declara onde estão
os registros: `registros` é o caminho de chaves até a lista (vazio se a resposta já é a lista;
`"*"` casa a chave única, como a raiz, cujo nome muda de rota para rota) e `listas` desembrulha as listas do XML
convertido (`{"Votos": {"Voto": [...]}}` vira a coluna `votos`; chave `None` para o item repetido
sem embrulho, que chega objeto quando é um só; o campo pode ser um caminho, como
`"presidente.liderancas"`, que atravessa também os itens de uma lista: `"Mandatos.Suplentes"` desembrulha
os suplentes de cada mandato; a lista que o XML embrulha dentro dos itens de uma coluna de lista também
entra em `listas`, e `tests/apis/test_guardas_base.py` reprova a que ficar embrulhada nas amostras). A lista de textos (`{"Classes": {"Classe": "Saúde"}}`) entra também em
`listas_de_texto`, que faz do texto único uma lista de um. `sem_prefixo` sobe os campos de
um objeto para o registro (`IdentificacaoParlamentar` > `CodigoParlamentar` vira `codigo_parlamentar`).
`explodir` faz de cada item de uma lista do registro um registro, com os campos de fora
(`("Pronunciamentos", "Pronunciamento")` numa lista de sessões dá um pronunciamento por linha,
com os campos da sessão; chave `None` para a lista que a API nunca embrulha, como em `listas`).
O `"*"` não conta os metadados do XML convertido (`Metadados`, `noNamespaceSchemaLocation`):
`("*", "*", "*")` lê `Lista* > coleção > item` de qualquer lista. Registro único que chega como
objeto e coleção vazia que some da resposta já são tratados. Número que chega como texto vira
inteiro se o schema o declara `int`. Nenhuma rota do Senado vista até aqui pagina.

A tabela de um documento por id (PDF, DOCX, texto) herda também de `DocumentoPorId`, antes da base da API: a página
vai gravada com os bytes da resposta, e o id que a fonte não tem (`_find_n_pags` devolve 0) sai numa linha com as
demais colunas nulas.

A API administrativa do Senado tem a base `SenadoAdmAPIScraper` (raiz `API_SENADO_ADM`, que para
antes da versão: os caminhos começam em `/v1` ou `/v2`; os registros em `data`, ou `registros = ()`
quando a resposta já é a lista). Onde a API publica a mesma consulta em CSV (`.../csv`), a rota
declara `formatos={"csv": "<caminho>/csv"}`, a entrada herda de `FormatoCsvMixin` (o parâmetro
`formato`) e a tabela diz em `colunas_csv` qual coluna do schema sai de cada cabeçalho do CSV; a
coluna que o CSV não traz sai nula. Antes, compare o CSV com o JSON ao vivo (linhas, campos, formato
dos valores) e escreva o que achou na docstring.

As tabelas do Banco Central (plataforma Olinda, OData) herdam de `OlindaAPIScraper`
([`src/raspe/olinda_scraper.py`](src/raspe/olinda_scraper.py)) e declaram `servico` e `versao`. Em
`filtros`, o parâmetro liga à condição OData, com `{}` no lugar do valor (`"cnpj8": "cnpj8 eq {}"`), ou
`{dia}` na coluna `Edm.Date`, que a API só compara com a data sem aspas; a base
junta as condições no `$filter`, e a lista vira um `or` na mesma consulta (`campo_de_ids(..., numa_consulta=True)`).
A rota paginada declara em `fixos` um `$orderby` sem empates, e a tabela, `coluna_id`: a API não informa o
total, e cada página começa no último registro da anterior, para acusar a base que mudou no meio. A
especificação de cada serviço é o `$metadata`: a cópia vai em `tests/apis/`, e o serviço, em `SWAGGERS`, no
teste de cobertura. A função com parâmetro obrigatório é uma rota pelo id, com o valor no caminho
(`{"mes": Rota("/Funcao(dataBase='{id}')")}`), e a lista faz uma consulta por item.

### 4. Ligações

- Import em `src/raspe/scrapers/__init__.py` e no `__all__` dele.
- Método na classe do órgão, em `src/raspe/orgaos/<orgao>.py`, junto dos métodos afins e sem corpo:

  ```python
  @coleta(scrapers.ScraperCamaraVotos)
  def votos(self):
      """Os votos de cada deputado nas votações nominais, pela API oficial de Dados Abertos.

      Examples:
          >>> camara = raspe.scraper("camara")
          >>> df = camara.votos(id_votacao="2265603-43")
      """
  ```

  A assinatura e as seções `Args` e `Returns` saem do schema de entrada; não as escreva. Órgão novo
  é um módulo novo em `src/raspe/orgaos/`, com uma subclasse de `Orgao`,
  sem registro em mais lugar nenhum: `raspe.scraper()` acha o módulo pelo nome. As regras do nome do
  método estão em "Uma coleta nova num órgão", no [`CLAUDE.md`](CLAUDE.md).
- `Registro` na tupla `REGISTROS` de `tests/<area>/registro.py`.
- Tire os endpoints atendidos de `PENDENTES`. O teste de cobertura reprova enquanto estiverem lá.

### 5. Samples e contratos

- Script de captura por área, `tests/fixtures/capture/<area>.py`, que usa as classes do raspe
  (o teste de proveniência confere) e grava em `tests/<area>/samples/<tabela>/` com
  `capturar_tabela` e os helpers de `tests/fixtures/capture/_util.py` (ver o README da pasta).
  Escreva na docstring do script o total de cada cenário e a data da captura.
- Nenhum CPF real nos samples: troque por `CPF_FICTICIO`, com o `sem_cpf` de `_util.py`, o CPF de
  deputado, o de fornecedor pessoa física e o login de servidor que é CPF. A guarda
  (`tests/test_samples_guardas.py`) acusa também qualquer número de 11 dígitos com dígito
  verificador de CPF válido fora de `CAMPOS_SEM_CPF`. A saída dos raspadores não mascara nada, com uma
  exceção: `ibama.autos()` tira o nome e o CPF das pessoas físicas autuadas, que o IBAMA publica sem
  máscara (decisão de 30/12/2026).
- Contratos em `tests/<area>/test_raspar_contract.py` (e `test_raspar_<grupo>_contract.py`, quando a
  área tem várias tabelas), com `responses` e `query_param_matcher` na query exata: use, de
  `tests/_helpers.py`, `registrar_api` (rota sem paginação) e `registrar_pagina_api` (página com
  `X-Total-Count`), que recebem o sample como `<tabela>/<cenário>` e acham a pasta da área pelo
  nome da tabela (`amostra_api` carrega o sample assim), e o 404 de cada API: `registrar_404_camara`
  (Câmara), `registrar_erro_senado` (Dados Abertos do Senado) e `registrar_404_senado_adm` (API
  administrativa);
  `mocker.patch("time.sleep")` onde houver mais de uma requisição; e colunas por igualdade com o
  schema. Um teste por regra de período (janelas, mesmo ano, até hoje, recusa) e
  um teste parametrizado que prova que as janelas cobrem o período sem buraco.
- Os testes offline não tocam a rede: o `tests/conftest.py` reprova qualquer conexão externa.

### 6. Fechamento

- `python -m raspe.schemas.documentacao` para regerar `docs/colunas.md`.
- README (seção da área, com as regras da API que o usuário precisa saber) e CHANGELOG
  (`Adicionado`).
- `pre-commit run --all-files` e `pytest`.
- Chamada real das coletas novas, registrada na descrição do PR.
