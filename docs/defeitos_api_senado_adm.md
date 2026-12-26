# Defeitos da API de Dados Abertos Administrativos do Senado

Defeitos encontrados na API administrativa do Senado (`adm.senado.gov.br/adm-dadosabertos/api`)
ao cobri-la inteira no raspe (série de PRs da #29, de 24 a 25/12/2026). Cada item diz o que se viu,
quando e como o raspe lida com ele hoje.

Nada disto foi comunicado ao Senado. A lista existe para servir de base, se um dia for decidido
avisá-los, e para quem mantém as tabelas saber o que é da API e o que é do raspe.

## Dado errado ou faltando

### Remuneração dos pensionistas igual à dos servidores

- **Rota:** `/v1/servidores/pensionistas/remuneracoes/{ano}/{mes}` (e o `/csv` dela).
- **O que se viu:** devolve a folha dos servidores, idêntica à de `/v1/servidores/remuneracoes/{ano}/{mes}`,
  nos seis meses conferidos entre 2013 e 2026. Em nov/2026, as duas rotas trouxeram as mesmas 11.180 linhas.
- **No raspe:** `senado_remuneracoes(grupo="servidores/pensionistas")` emite `UserWarning` (#165).

### Compras de suprimento de fundos repetidas ou omitidas

- **Rota:** `/v1/supridos/movimentacoes/{ano}` (as compras até 2019).
- **O que se viu:** a API usa o mesmo código para movimentações diferentes (532 códigos, sempre com uma
  de 2018 e outra de 2014 a 2018) e dá às duas os subtipos de despesa de ambas. Em três desses códigos, traz
  uma compra duas vezes e omite a outra, e qual delas vem pode mudar: o total de 2018 passou de
  633.092,31 para 632.741,31 reais entre duas capturas (24/12/2026, depois de a API reprocessar os dados).
- **No raspe:** as linhas saem como a API manda; a docstring de `senado_supridos_movimentacoes()` e o
  README avisam (#163).

### Atos de concessão sem os empenhos

- **Rotas:** `/v1/supridos/atosConcessao/{ano}` e `/v1/supridos/empenhos/{ano}`.
- **O que se viu:** em 141 atos (140 de 2026), `empenhos` vem nulo mesmo com o total empenhado do ato (`valor_total_empenhos`, no
  raspe) maior que zero, e o ato também falta na lista de empenhos. O conjunto muda de um dia para o outro: entre 24 e
  25/12/2026, três atos ganharam os empenhos e três os perderam.
- **No raspe:** sai como a API manda; documentado no README e na docstring (#163).

### Aditivos de contrato instáveis

- **Rota:** `/v1/contratacoes/contratos/{id}/aditivos`.
- **O que se viu:** nos contratos 6244, 6245, 6246, 6446, 6447 e 6448, a API traz um de dois registros do
  mesmo aditivo, e a escolha mudou de 24 para 25/12/2026. O aditivo 2 do contrato 6245 veio com
  57.240,00 reais num dia e sem valor no outro.
- **No raspe:** `UserWarning` uma vez por busca quando o mesmo aditivo vem repetido; as linhas saem como a
  API manda (#166).

### Empresas contratadas repetidas e omitidas

- **Rota:** `/v1/contratacoes/empresas`.
- **O que se viu:** a lista repete 5 empresas e omite outras 5, quase todas estrangeiras sem CNPJ. Há
  empresa com contrato que não aparece na lista (a Philips, por exemplo). O parâmetro `pagina` devolve
  páginas que se sobrepõem.
- **No raspe:** tira as repetidas e avisa da omissão em toda busca que não ache a empresa pelo CNPJ;
  não oferece `pagina` (#164).

### Contratos encerrados omitidos sem aviso

- **Rota:** `/v1/contratacoes/contratos`.
- **O que se viu:** sem o parâmetro `status`, a lista traz 2.421 contratos e deixa de fora 6.109
  encerrados (8.530 no total), sem dizer que filtrou.
- **No raspe:** pede todas as situações por padrão; `status` vira coluna (#164).

### Atas misturadas à lista de contratos

- **Rota:** `/v1/contratacoes/contratos`.
- **O que se viu:** as atas de registro de preço aparecem também na lista de contratos, com o `id` somado a
  10.000.000. Esse id não acha nada nas rotas de detalhe do contrato.
- **No raspe:** o id de contrato a partir de 10.000.000 levanta `ValidationError` e aponta
  `senado_atas_registro_preco()` (#166).

## Formato e protocolo

### CSV de pagamentos só com o cabeçalho

- **Rota:** `/v1/contratacoes/{tipoContratacao}/{id}/pagamentos/csv`.
- **O que se viu:** em 25/12/2026, veio só o cabeçalho nos seis contratos com pagamentos, com todos os
  parâmetros testados; o JSON da mesma consulta traz os pagamentos.
- **No raspe:** `formato="csv"` sai vazio com `UserWarning` (#166).

### CSV de empresas rotulado como JSON

- **Rota:** `/v1/contratacoes/empresas/csv`.
- **O que se viu:** a resposta vem com `Content-Type` de JSON (o CSV só se reconhece pelo
  `Content-Disposition`) e responde 406 ao `Accept: text/csv` sozinho. As demais rotas CSV respondem 406
  ao `Accept: application/json` sozinho.
- **No raspe:** manda `Accept: text/csv, application/json` e reconhece o CSV pelo nome do anexo (#150).

### Erro de servidor com HTTP 200

- **Rotas:** várias da API administrativa.
- **O que se viu:** a API responde HTTP 200 com `statusCode` 5xx no corpo (`"Erro ao gerar dados"`).
- **No raspe:** tratado como o HTTP 5xx, com nova tentativa (#167).

### Busca vazia com 412

- **Rota:** `/v1/contratacoes/contratacoes-diretas` com `ano`.
- **O que se viu:** o ano sem dados responde 412 sem corpo, e não 404 ou lista vazia, como as demais rotas.
- **No raspe:** o 412 com `ano` sai como busca vazia, só nessa tabela (#164).

### Linha do CSV com um valor a mais que o cabeçalho

- **Rotas:** CSVs de detalhes das contratações.
- **O que se viu:** linhas com um valor depois da última coluna do cabeçalho, sem nome.
- **No raspe:** o cabeçalho `""` em `colunas_csv` lê esse valor; a linha mais longa que isso levanta erro (#150).

## Filtros que não funcionam como o Swagger descreve

- **Licitações, `aberturaRangeBegin` e `aberturaRangeEnd`:** 404 com datas ISO e 500 com barras ou só o
  ano. O raspe não oferece filtro de período nas licitações (#164).
- **Contratos, `fornecedor`:** não acha os nomes cadastrados com minúsculas (80 dos 8.530 contratos).
  Documentado no README e na docstring (#164).
- **Contratos, `cnpjCpf`:** só acha o CNPJ sem pontuação. O raspe tira a pontuação (#164).
- **Servidores, `situacao="INATIVO"`:** a API aceita o valor, mas não traz registro: os aposentados têm a
  situação `APOSENTADO`. Documentado (#161).

## Instabilidade de ordem

A ordem das listas de supridos, atos, empenhos e despesas da CEAPS muda entre capturas. As tabelas do
raspe não dependem dela, mas uma recaptura dos samples escolhe outros registros.
