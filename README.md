# raspe - Raspadores para Pesquisas Acadêmicas 🔍📊

**Coleta automática de dados de fontes oficiais brasileiras para pesquisa empírica**

---

## 📖 Para quem é esta ferramenta?

O **raspe** foi desenvolvido para **pesquisadores** que precisam coletar grandes volumes de dados de fontes oficiais brasileiras, mas têm pouco ou nenhum conhecimento de programação.

**Exemplo prático:** Imagine que você precisa analisar todas as publicações sobre "políticas públicas" dos últimos anos. Fazer isso manualmente levaria semanas. Com o raspe, você consegue em minutos.

---

## 🎯 O que o raspe faz?

O raspe automatiza a coleta de dados de 20 fontes:

**Legislação federal**
- 🏛️ **Presidência da República** - Leis, decretos e legislação federal
- 📋 **Câmara dos Deputados** - Legislação federal na busca da Câmara
- 📜 **Senado Federal** - Legislação federal na busca do Senado
- ⚖️ **CARF** - Acórdãos do Conselho Administrativo de Recursos Fiscais, com o inteiro teor em PDF
- 📡 **Anatel** - Resoluções da agência, com a situação (vigente ou revogada), o texto e as alterações
- 🧾 **Receita Federal** - Instruções normativas, portarias, soluções de consulta e outros atos, e as ementas dos acórdãos das Delegacias de Julgamento (DRJ)

**Meio ambiente**
- 🌳 **IBAMA** - Autos de infração ambiental desde 1977, com o número do processo

**Direitos humanos**
- 🌎 **Corte Interamericana (CorteIDH)** - Casos em supervisão de cumprimento de sentença e casos arquivados

**Saúde**
- 🩺 **CFM** - Normas do Conselho Federal de Medicina e dos CRMs
- 💊 **SaudeLegis** - Normas sanitárias do Ministério da Saúde
- 🏥 **ANS** - Atos da Agência Nacional de Saúde Suplementar e reclamações de beneficiários de planos de saúde (NIP)
- 🧪 **ANVISA** - Atos da Agência Nacional de Vigilância Sanitária

**Transparência**
- 🔎 **CGU** - Pedidos de acesso à informação e recursos do Fala.BR

**Economia e finanças**
- 🏦 **Banco Central** - Taxas de juros de cada instituição financeira, por modalidade de crédito, e as sanções, as liquidações, os pedidos de autorização, as tarifas bancárias, as ouvidorias e o cadastro das instituições

**Pesquisa acadêmica**
- 📊 **IPEA** - Estudos e pesquisas econômicas aplicadas
- 🎓 **CAPES** - Metadados acadêmicos do Portal de Periódicos e os docentes da pós-graduação
- 📚 **BDTD** - Teses e dissertações das universidades brasileiras
- 📚 **Revistas em OJS** - Artigos de revistas acadêmicas que usam o Open Journal Systems

**Imprensa**
- 📰 **Folha de São Paulo** - Notícias e artigos do jornal brasileiro
- 🗽 **New York Times** - Artigos do jornal americano (requer API key gratuita)

**O resultado:** Todos os dados organizados em tabelas prontas para análise no Excel, Python, R ou qualquer ferramenta de sua preferência.

---

## 🚀 Instalação Passo a Passo

### Pré-requisitos

Você precisará ter o **Python** instalado no seu computador. Se ainda não tem:

1. **Windows/Mac:** Baixe em [python.org/downloads](https://www.python.org/downloads/) (versão 3.11 ou superior)
2. **Linux:** Geralmente já vem instalado. Se não, use: `sudo apt install python3 python3-pip`

### Instalando o raspe

Abra o terminal (no Windows, procure por "Prompt de Comando" ou "PowerShell") e digite:

```bash
pip install git+https://github.com/bdcdo/raspe.git
```

**Pronto!** O raspe está instalado e pronto para uso.

### 🎯 Compatibilidade com Google Colab

O RasPe é **totalmente compatível com Google Colab**! Você pode usar a ferramenta diretamente no navegador, sem precisar instalar Python no seu computador.

Para usar no Google Colab:

1. Acesse [colab.research.google.com](https://colab.research.google.com/)
2. Crie um novo notebook
3. Na primeira célula, instale o RasPe:
   ```python
   !pip install git+https://github.com/bdcdo/raspe.git
   ```
4. Execute a célula e comece a usar!

O Google Colab já vem com uma versão do Python compatível com o RasPe.

---

## 💻 Como Usar - Passo a Passo

### Exemplo 1: Buscar leis sobre "meio ambiente" na Presidência

```python
# 1. Importar a biblioteca
import raspe

# 2. Escolher a fonte: a Presidência da República
presidencia = raspe.scraper("presidencia")

# 3. Buscar dados (isso pode levar alguns minutos)
dados = presidencia.legislacao(pesquisa="meio ambiente")

# 4. Salvar os resultados em Excel
dados.to_excel("leis_meio_ambiente.xlsx", index=False)

# Pronto! Agora você tem um arquivo Excel com todos os resultados
```

### Exemplo 2: Buscar legislação federal sobre "educação" na Câmara

```python
import raspe

camara = raspe.scraper("camara")
dados = camara.legislacao(pesquisa="educação")

# Salvar em Excel
dados.to_excel("camara_educacao.xlsx", index=False)
```

### Exemplo 3: Buscar múltiplos temas de uma vez

```python
import raspe

# Buscar três temas, um depois do outro
senado = raspe.scraper("senado")
dados = senado.legislacao(pesquisa=["educação", "saúde", "segurança"])

# O resultado terá uma coluna 'termo_busca' identificando cada tema
dados.to_excel("senado_multiplos.xlsx", index=False)
```

### Exemplo 4: Limitar o número de páginas (para testes rápidos)

```python
import raspe

# Buscar apenas as primeiras 5 páginas (para testar rapidamente)
senado = raspe.scraper("senado")
dados = senado.legislacao(pesquisa="reforma tributária", paginas=range(1, 6))

dados.to_excel("senado_teste.xlsx", index=False)
```

---

## 📊 Entendendo os Resultados

Após executar o código, você terá um **DataFrame** (uma tabela) com os dados coletados. Você pode:

- **Visualizar na tela:** `print(dados.head())` - mostra as primeiras linhas
- **Salvar em Excel:** `dados.to_excel("meus_dados.xlsx", index=False)`
- **Salvar em CSV:** `dados.to_csv("meus_dados.csv", index=False)`
- **Ver quantas linhas:** `print(len(dados))` - mostra o número total de registros
- **Ver as colunas:** `print(dados.columns)` - mostra quais informações foram coletadas

O que cada coluna significa, fonte por fonte, com tipo, descrição e exemplo, está em [`docs/colunas.md`](docs/colunas.md). A busca sem resultado devolve uma tabela vazia com as mesmas colunas.

---

## 🎓 Tutorial Completo para Iniciantes

### Exemplos prontos

Para partir de um script que já funciona, a pasta [`examples/`](examples) traz quatro exemplos de uma pesquisa sobre doenças raras e judicialização de medicamentos, do mais simples ao mais completo: busca em uma fonte, a mesma busca em três fontes legislativas, série temporal da produção acadêmica e um pipeline com coleta, limpeza, análise e exportação. O [README da pasta](examples/README.md) diz quanto tempo cada um leva e quantas requisições faz, e `examples/datasets/` guarda as tabelas que eles geraram.

Três notebooks explicam esses exemplos célula por célula:

- [`10_pipeline_completo.ipynb`](notebooks/10_pipeline_completo.ipynb): coleta, limpeza, análise e exportação, com tratamento de erro;
- [`11_multiplas_fontes.ipynb`](notebooks/11_multiplas_fontes.ipynb): a mesma busca na Presidência, na Câmara e no Senado, comparadas;
- [`12_analise_longitudinal.ipynb`](notebooks/12_analise_longitudinal.ipynb): a produção acadêmica sobre judicialização de medicamentos ano a ano.

O [`14_cruzando_tabelas.ipynb`](notebooks/14_cruzando_tabelas.ipynb) cruza as tabelas das APIs da Câmara e do Senado com `pd.merge`: senador com processos e votações, deputado com a cota parlamentar e a cota dos senadores com a lista de senadores.

Há também um notebook por fonte, de [`01_presidencia.ipynb`](notebooks/01_presidencia.ipynb) a [`09_saudelegis.ipynb`](notebooks/09_saudelegis.ipynb), mais [`13_anvisa.ipynb`](notebooks/13_anvisa.ipynb), para dez das 20 fontes (a Anatel, a ANS, o Banco Central, a BDTD, a CGU, o CARF, a Corte Interamericana, o IBAMA, a Receita e as revistas em OJS ainda não têm).

### Passo 1: Criar um arquivo Python

1. Abra um editor de texto (pode ser o Bloco de Notas, mas recomendo o [Visual Studio Code](https://code.visualstudio.com/))
2. Crie um novo arquivo chamado `minha_pesquisa.py`
3. Cole um dos exemplos acima
4. Salve o arquivo

### Passo 2: Executar o código

1. Abra o terminal na pasta onde salvou o arquivo
2. Digite: `python minha_pesquisa.py`
3. Aguarde a coleta (pode levar de alguns minutos a horas, dependendo da busca)
4. O arquivo Excel aparecerá na mesma pasta

### Passo 3: Analisar os dados

Abra o arquivo Excel gerado e analise os dados com as ferramentas que você já conhece!

---

## 🔧 Fontes Disponíveis e Como Usar

Todas as fontes seguem o mesmo padrão: `raspe.scraper("<nome>")` cria o objeto do órgão ou da fonte, e cada coleta é um método dele, que já devolve a tabela:

```python
import raspe

camara = raspe.scraper("camara")
leis = camara.legislacao(pesquisa="educação")
projetos = camara.proposicoes(pesquisa="educação", ano=2020)
```

Na tabela abaixo, `camara.proposicoes()` é o método `proposicoes` do objeto que `raspe.scraper("camara")` devolve, e assim por diante. No Python, `help(camara.proposicoes)` mostra os parâmetros e um exemplo, e `dir(camara)` lista os métodos. O que cada coluna do resultado significa está em [`docs/colunas.md`](docs/colunas.md).

| Fonte | Comando | O que busca |
|-------|---------|-------------|
| Presidência | `presidencia.legislacao()` | Leis, decretos e legislação federal |
| Câmara | `camara.legislacao()` | Legislação federal na busca da Câmara |
| Câmara (proposições) | `camara.proposicoes()` | Projetos de lei, PECs e demais proposições, pela API oficial de Dados Abertos |
| Câmara (proposições, busca do site) | `camara.proposicoes_busca()` | Proposições pela busca do site, que procura também no inteiro teor, com situação, autores e relatores |
| Câmara (proposições, detalhes) | `camara.proposicoes_detalhes()`, `camara.proposicoes_autores()`, `camara.proposicoes_relacionadas()`, `camara.proposicoes_temas()`, `camara.proposicoes_tramitacoes()` | Status, autores, proposições relacionadas, temas e tramitação de cada proposição, pela API oficial de Dados Abertos |
| Câmara (proposições, inteiro teor) | `camara.proposicoes_inteiro_teor()` | O arquivo do inteiro teor das proposições, em bytes |
| Senado | `senado.legislacao()` | Legislação federal na busca do Senado |
| Senado (processos) | `senado.processos()` | Projetos de lei, PECs e demais processos legislativos, pela API oficial de Dados Abertos |
| Câmara (votações) | `camara.votacoes()`, `camara.votacoes_detalhes()`, `camara.votos()`, `camara.orientacoes()` | Votações, voto de cada deputado e orientação de cada partido, pela API oficial de Dados Abertos |
| Câmara (deputados) | `camara.deputados()`, `camara.deputados_despesas()` e outras seis tabelas por deputado | Deputados, dados pessoais, despesas da cota parlamentar, frentes, órgãos e carreira, pela API oficial de Dados Abertos |
| Câmara (discursos) | `camara.discursos()` | Discursos de deputados, com transcrição, resumo e palavras-chave, pela API oficial de Dados Abertos |
| Câmara (órgãos) | `camara.orgaos()`, `camara.orgaos_detalhes()`, `camara.orgaos_membros()` | Comissões e demais órgãos, com os membros de cada um, pela API oficial de Dados Abertos |
| Câmara (eventos) | `camara.eventos()`, `camara.eventos_detalhes()`, `camara.eventos_deputados()`, `camara.eventos_orgaos()`, `camara.eventos_pauta()` | Sessões, reuniões e audiências, com a presença de deputados, os órgãos e a pauta, pela API oficial de Dados Abertos |
| Câmara (partidos e blocos) | `camara.partidos()`, `camara.partidos_detalhes()`, `camara.partidos_membros()`, `camara.partidos_lideres()`, `camara.blocos()`, `camara.blocos_partidos()` | Partidos, seus deputados e líderes, blocos e federações, pela API oficial de Dados Abertos |
| Câmara (legislaturas, líderes e Mesa) | `camara.legislaturas()`, `camara.lideres()`, `camara.mesa()` | Legislaturas, líderes de bancada e Mesa Diretora de cada uma, pela API oficial de Dados Abertos |
| Câmara (frentes e grupos) | `camara.frentes()`, `camara.grupos()` e mais cinco tabelas por frente ou grupo | Frentes parlamentares e grupos interparlamentares, com os membros, pela API oficial de Dados Abertos |
| Câmara (arquivos anuais) | `camara.arquivos()` | Os arquivos de dados abertos da Câmara, um por chamada: votações, votos, orientações, proposições, eventos e licitações de um ano, a cota parlamentar de todos os deputados num ano, deputados, órgãos, frentes e funcionários |
| Câmara (referências) | `camara.referencias()` | Códigos e siglas aceitos nos filtros das demais tabelas da Câmara (tipos de evento, de órgão, temas, situações), pela API oficial de Dados Abertos |
| Senado (votações) | `senado.votacoes()`, `senado.votacoes_comissao()`, `senado.orientacoes()` | Votações do Plenário e das comissões, com o voto de cada senador e a orientação das lideranças, pela API oficial de Dados Abertos |
| Senado (senadores) | `senado.senadores()`, `senado.senadores_legislatura()` e outras nove tabelas por senador | Senadores em exercício, afastados ou por legislatura, dados pessoais, mandatos, licenças, filiações, comissões e cargos, pela API oficial de Dados Abertos |
| Senado (tabelas dos processos) | `senado.processos_detalhes()`, `senado.documentos()`, `senado.emendas()`, `senado.relatorias()`, `senado.prazos()` | Detalhes, documentos, emendas, relatores e prazos dos processos do Senado, pela API oficial de Dados Abertos |
| Senado (discursos) | `senado.discursos()`, `senado.senadores_discursos()`, `senado.senadores_apartes()`, `senado.discursos_texto()`, `senado.discursos_arquivo()` | Pronunciamentos nas sessões do Senado e do Congresso, discursos e apartes de cada senador e o texto integral, puro ou no arquivo formatado, pela API oficial de Dados Abertos |
| Senado (comissões) | `senado.comissoes()`, `senado.comissoes_detalhes()`, `senado.comissoes_membros()`, `senado.comissoes_mistas_membros()` | Colegiados do Senado e do Congresso em atividade, os detalhes de cada um, a composição atual de cada um e os membros das comissões mistas num período, pela API oficial de Dados Abertos |
| Senado (composições) | `senado.comissoes_tipo()`, `senado.comissoes_mistas()`, `senado.comissoes_mistas_composicao()`, `senado.composicoes()`, `senado.composicoes_congresso()`, `senado.mesa_senado()`, `senado.mesa_congresso()` | As comissões do Senado e do Congresso por tipo, com a composição atual e as subcomissões, e as mesas diretoras, pela API oficial de Dados Abertos |
| Senado (blocos e lideranças) | `senado.blocos()`, `senado.blocos_detalhes()`, `senado.liderancas()` | Blocos parlamentares do Senado e os detalhes de cada bloco (também os da Câmara), e as lideranças do Senado, da Câmara e do Congresso, pela API oficial de Dados Abertos |
| Senado (reuniões de comissão) | `senado.reunioes()`, `senado.reunioes_documentos()` | Reuniões das comissões do Senado e do Congresso num período ou por código, com a situação, o presidente e a pauta, e o endereço da pauta ou do resultado da última reunião de uma comissão, pela API oficial de Dados Abertos |
| Senado (sessões plenárias) | `senado.sessoes()`, `senado.sessoes_pauta()`, `senado.sessoes_detalhes()`, `senado.sessoes_resumo()`, `senado.sessoes_realizadas()`, `senado.sessoes_resultados()`, `senado.sessoes_congresso()`, `senado.sessoes_resultados_congresso()`, `senado.sessoes_proximas()`, `senado.legislaturas()` | Agenda do plenário do Senado e do Congresso num período e a dos próximos 30 dias, a pauta, o registro, o resumo e a sessão realizada de cada sessão, o resultado dos itens apreciados, a agenda e o resultado próprios do Congresso e a legislatura de um dia, pela API oficial de Dados Abertos |
| Senado (referências) | `senado.referencias()` | Tipos, siglas, classes e códigos que as demais tabelas do Senado usam (tipos de colegiado, de cargo e de sessão, partidos, legislaturas, tipos de norma, assuntos e entes dos processos), pela API oficial de Dados Abertos |
| Senado (o que tramita hoje) | `senado.autores()`, `senado.processos_em_tramitacao()`, `senado.distribuicao_autoria()`, `senado.distribuicao_relatoria()` | Autores de processos em tramitação, processos em cada colegiado por tipo e ano, e a distribuição da autoria e da relatoria pelas comissões, pela API oficial de Dados Abertos |
| Senado (vetos) | `senado.vetos()`, `senado.vetos_dispositivos()`, `senado.vetos_votacoes()` | Vetos presidenciais por ano ou situação, os dispositivos de cada veto com o resultado e a votação nominal de cada dispositivo no Congresso, pela API oficial de Dados Abertos |
| Senado (normas) | `senado.normas()`, `senado.normas_detalhes()`, `senado.termos()` | Pesquisa de normas federais, o detalhe de cada norma (publicações, alterações feitas e sofridas, indexação) e o catálogo de termos que as indexa, pela API oficial de Dados Abertos |
| Senado (orçamento) | `senado.orcamento_lotes()`, `senado.orcamento_oficios()` | Lotes de emendas ao orçamento por autor e projeto de lei orçamentária, e os ofícios de apoio às emendas, com as emendas apoiadas, pela API oficial de Dados Abertos |
| Senado (notas taquigráficas e vídeos) | `senado.notas_taquigraficas()`, `senado.videos()`, `senado.reunioes_notas()` | O texto das notas taquigráficas e os trechos de vídeo das sessões plenárias e das reuniões de comissão, e se a reunião tem notas, pela API oficial de Dados Abertos |
| Senado (gastos e gabinetes dos senadores) | `senado.ceaps()`, `senado.recursos_utilizados()`, `senado.auxilio_moradia()`, `senado.escritorios_apoio()`, `senado.gabinetes()`, `senado.quantitativos_senadores()` | As despesas da cota parlamentar (CEAPS), o resumo anual dos recursos de cada senador em exercício, o auxílio-moradia e os imóveis funcionais, os escritórios de apoio, o contato dos gabinetes e a contagem de senadores e ex-senadores na folha, pela API de Dados Abertos Administrativos |
| Senado (contratações) | `senado.contratos()`, `senado.atas_registro_preco()`, `senado.notas_empenho()`, `senado.empresas_contratadas()`, `senado.licitacoes()`, `senado.contratacoes_diretas()`, `senado.licitacoes_convocacoes()`, `senado.licitacoes_credenciamentos()` | Contratos, atas, notas de empenho, empresas, licitações, contratações diretas, convocações e credenciamentos do Senado, pela API de Dados Abertos Administrativos |
| Senado (ex-senadores aposentados) | `senado.senadores_aposentados()`, `senado.senadores_aposentados_regime()`, `senado.senadores_pensionistas()` | Os ex-senadores aposentados com a remuneração, os de cada regime (IPC, PSSC) com a data da aposentadoria e os pensionistas pelo IPC, pela API de Dados Abertos Administrativos |
| Senado (servidores) | `senado.servidores()`, `senado.servidores_ativos()`, `senado.servidores_aposentados()`, `senado.servidores_cedidos_ao_senado()`, `senado.servidores_cedidos_pelo_senado()`, `senado.servidores_exonerados()`, `senado.servidores_pensionistas()`, `senado.servidores_referencias()`, `senado.estagiarios()` | O cadastro de servidores, os ativos com jornada e lotação, os aposentados, os cedidos, as exonerações, os pensionistas, as listas de cargos e lotações e os estagiários, pela API de Dados Abertos Administrativos |
| Senado (suprimento de fundos) | `senado.supridos()`, `senado.supridos_atos()`, `senado.supridos_empenhos()`, `senado.supridos_transacoes()`, `senado.supridos_movimentacoes()` | Os adiantamentos a servidores para despesas: quem recebeu, os atos de concessão, os empenhos e as compras, pela API de Dados Abertos Administrativos |
| Senado (quadros e gestão) | `senado.quantitativos_pessoal()`, `senado.quantitativos_cargos_funcoes()`, `senado.previsao_aposentadoria()`, `senado.quadro_estabilidade()`, `senado.diretores_coordenadores()`, `senado.quadro_cargos_efetivos()`, `senado.quadro_cargos_efetivos_categorias()`, `senado.quadro_funcoes_comissionadas()` | Contagens de servidores, cargos e funções, a previsão de aposentadoria e os titulares de cada setor, pela API de Dados Abertos Administrativos |
| Senado (detalhes das contratações) | `senado.contratacoes_itens()`, `senado.contratacoes_garantias()`, `senado.contratacoes_pagamentos()`, `senado.contratacoes_pagamentos_documentos()`, `senado.contratacoes_pagamentos_empenhos()`, `senado.contratos_aditivos()`, `senado.atas_acionamentos()`, `senado.licitacoes_detalhamentos()` | O que cada contrato, ata de registro de preços, nota de empenho ou licitação traz: itens, garantias, pagamentos, aditivos, acionamentos e documentos publicados, pela API de Dados Abertos Administrativos |
| Senado (terceirizados e aprendizes) | `senado.terceirizados()`, `senado.menores_aprendizes()` | Os terceirizados, todos ou por contrato, e os menores aprendizes do Senado, pela API de Dados Abertos Administrativos |
| IPEA | `ipea.publicacoes()` | Publicações e estudos do IPEA |
| CARF | `carf.acordaos()`, `carf.inteiro_teor()` | Acórdãos do Conselho Administrativo de Recursos Fiscais e dos antigos Conselhos de Contribuintes, com ementa e decisão, e o PDF do inteiro teor |
| IBAMA | `ibama.autos()` | Autos de infração ambiental: processo, valor, descrição, infração, local e situação, sem nome nem CPF de pessoas físicas |
| Banco Central (juros) | `bcb.juros_diarios()`, `bcb.juros_mensais()`, `bcb.juros_modalidades()`, `bcb.juros_periodos()` | Taxa média de juros de cada instituição por modalidade de crédito, em janelas de cinco dias úteis desde 2012, a mensal do financiamento imobiliário, os códigos das modalidades e os períodos publicados, pela API oficial de dados abertos |
| Banco Central (sanções e supervisão) | `bcb.penalidades()`, `bcb.inabilitados()`, `bcb.proibidos()`, `bcb.multas()`, `bcb.regimes_resolucao()`, `bcb.processos_autorizacao()`, `bcb.processos_autorizacao_situacao()` | Penalidades dos processos administrativos sancionadores, com o recurso ao CRSFN, os inabilitados e os proibidos de atuar, os totais de multas, as instituições em liquidação extrajudicial e outros regimes e os pedidos de autorização para funcionar, pela API oficial de dados abertos |
| Banco Central (tarifas e ouvidorias) | `bcb.tarifas()`, `bcb.tarifas_por_servico()`, `bcb.tarifas_valores()`, `bcb.tarifas_servicos()`, `bcb.tarifas_grupos()`, `bcb.tarifas_grupos_instituicoes()`, `bcb.ouvidorias()`, `bcb.ouvidorias_ranking()`, `bcb.ouvidorias_ranking_periodos()` | Tarifas bancárias em vigor, por instituição, por serviço e por grupo de instituições, o contato da ouvidoria de cada instituição e o ranking das ouvidorias de 2017 a 2021, pela API oficial de dados abertos |
| Banco Central (instituições) | `bcb.instituicoes()`, `bcb.instituicoes_dominios()`, `bcb.entidades()`, `bcb.entidades_cooperativas()`, `bcb.entidades_referencias()`, `bcb.agencias()`, `bcb.correspondentes()`, `bcb.postos_atendimento()`, `bcb.postos_eletronicos()`, `bcb.consorcios_filiais()`, `bcb.tomadores_baas()` | Instituições em funcionamento, com o contato da sede e os domínios de internet, a situação de cada entidade supervisionada num dia (em atividade, em liquidação, encerrada), as agências, os correspondentes, os postos e as empresas que oferecem serviços financeiros por meio de outra instituição, pela API oficial de dados abertos |
| CFM | `cfm.normas()` | Normas do Conselho Federal de Medicina e dos CRMs |
| Folha | `folha.noticias()` | Notícias da Folha de São Paulo |
| Receita Federal | `receita.normas()` | Atos do portal de normas da Receita: instruções normativas, portarias, soluções de consulta e outros |
| Receita Federal (por ato) | `receita.normas_textos()`, `receita.normas_relacoes()` | Texto integral de cada ato e os atos que ele altera ou revoga, ou que o alteram ou revogam |
| Receita Federal (julgamentos) | `receita.decisoes_drj()` | Ementas dos acórdãos das Delegacias de Julgamento (DRJ), das câmaras e turmas recursais e do CEJUL, e das soluções de consulta e de divergência |
| Corte Interamericana (CorteIDH) | `corteidh.casos()` | Casos em supervisão de cumprimento de sentença e casos arquivados, com os PDFs das sentenças e das resoluções como opção |
| CAPES | `capes.periodicos()` | Metadados de artigos do Portal de Periódicos da CAPES |
| CAPES (docentes da pós-graduação) | `capes.docentes()` | Os docentes de cada programa de mestrado e doutorado, com a categoria do vínculo, de 2013 em diante, pelos dados abertos da CAPES |
| BDTD | `bdtd.teses()` | Teses e dissertações da Biblioteca Digital do IBICT, com orientador, instituição, resumo e o link do repositório |
| Revistas em OJS | `ojs.artigos()` | Artigos de revistas acadêmicas que usam o Open Journal Systems, por termo e período |
| NYT | `nyt.noticias()` | Artigos do New York Times (requer API key: `raspe.scraper("nyt", api_key="...")`) |
| **SaudeLegis** | `saudelegis.normas()` | Normas do Ministério da Saúde (requer browser) |
| **ANS** | `ans.normas()` | Atos da Agência Nacional de Saúde (requer browser) |
| ANS (reclamações) | `ans.nip()` | Demandas de consumidores contra operadoras de planos de saúde tratadas pela NIP, de 2011 em diante, pelos dados abertos da ANS |
| CGU (Fala.BR) | `cgu.pedidos()`, `cgu.recursos()` | Todos os pedidos de acesso à informação e os recursos, de 2012 em diante, pelos dados abertos da CGU |
| CGU (Busca LAI) | `cgu.pedidos_textos()`, `cgu.recursos_textos()` | Os pedidos e recursos publicados na Busca LAI, com o texto do pedido e da resposta, de 2015 em diante |
| INPI | `inpi.patentes()`, `inpi.marcas()` e as tabelas ligadas a elas | Pedidos de patente e de marca de 2000 em diante, com depositantes, inventores, despachos e classificações, pelos microdados do INPI (BADEPI) |
| Anatel | `anatel.normas()`, `anatel.normas_textos()` | Resoluções da Anatel, com ementa e situação (vigente ou revogada), e o texto de cada uma, com as resoluções que a alteraram |
| **ANVISA** | `anvisa.normas()` | Atos da Agência de Vigilância Sanitária (requer browser) |

**Paginação e vários termos.** Os raspadores HTTP de busca por termo aceitam `paginas`, um `range` com as páginas a coletar (ex.: `paginas=range(1, 6)`), e uma **lista** em `pesquisa`: o raspador faz uma busca por termo e junta os resultados, e a coluna `termo_busca` diz de qual busca veio cada linha. SaudeLegis, ANS e ANVISA recusam os dois: recebem um termo por chamada e coletam da primeira página até o limite da opção [`max_paginas`](#limite-de-páginas).

### Escolhendo a fonte pelo nome

`raspe.scraper()` recebe o nome da fonte como texto, que pode vir de uma variável (de um arquivo de configuração, de um laço):

```python
import raspe

resultados = {}
for fonte, coleta in [("presidencia", "legislacao"), ("cfm", "normas"), ("capes", "periodicos")]:
    resultados[fonte] = getattr(raspe.scraper(fonte), coleta)(pesquisa="doença rara", paginas=range(1, 2))
```

Os nomes são `anatel`, `ans`, `anvisa`, `bcb`, `bdtd`, `camara`, `capes`, `carf`, `cfm`, `cgu`, `corteidh`, `folha`, `ibama`, `inpi`, `ipea`, `nyt`, `ojs`, `presidencia`, `receita`, `saudelegis` e `senado`, sem diferenciar maiúsculas de minúsculas. As opções do objeto vão na mesma chamada e valem para todas as coletas dele:

| Opção | Onde vale | O que faz |
| --- | --- | --- |
| `debug` | todas as fontes | `False` tira as mensagens de cada passo da coleta e não guarda as páginas baixadas (o cache de `corteidh` fica) |
| `download_path` | todas as fontes, menos `anatel.normas()`, `ans.nip()`, `cgu` e `inpi` (use `pasta_cache`) e `corteidh` (use `cache_path`) | pasta das páginas baixadas |
| `timeout` | todas as fontes, menos as com navegador | limites de conexão e de leitura de cada pedido, em segundos, como `(10, 600)` |
| `sleep_time` | todas as fontes, menos as com navegador | intervalo mínimo entre dois pedidos, em segundos |
| `max_retries` | todas as fontes, menos as com navegador | número máximo de tentativas de cada pedido |
| `pasta` | `camara`, só em `proposicoes_inteiro_teor()` | onde guardar os arquivos do inteiro teor, que assim não são baixados de novo |
| `headless` | `ans`, `anvisa` e `saudelegis` | `False` mostra a janela do navegador |
| `pasta_cache` | `anatel.normas()`, `ans.nip()`, `capes.docentes()`, `cgu` e `inpi` | pasta dos arquivos já baixados, no lugar de `~/.cache/raspe` |
| `max_paginas` | `ans`, `anvisa` e `saudelegis` | máximo de páginas de resultado por busca (padrão: 100 na ANS e na ANVISA, 50 no SaudeLegis) |
| `api_key` | `nyt` | chave da API do New York Times |
| `cache_path` | `corteidh` | pasta do cache das listas e dos PDFs |

### Presidência, Câmara, Senado e IPEA

```python
import raspe

presidencia = raspe.scraper("presidencia")
camara = raspe.scraper("camara")
senado = raspe.scraper("senado")
ipea = raspe.scraper("ipea")

df = presidencia.legislacao(pesquisa="meio ambiente")
df = camara.legislacao(pesquisa="educação")
df = senado.legislacao(pesquisa="reforma tributária")
df = ipea.publicacoes(pesquisa="desigualdade")
```

A Câmara e o Senado aceitam `ano`, com quatro dígitos, e `tipo_materia`, com o tipo de norma escrito como no filtro de cada site: `"Lei Ordinária"` na Câmara, `"LEI - Lei"` no Senado. Na Câmara, o tipo vale em qualquer caixa e com ou sem acentos, e vários vão separados por vírgula (`"Lei Ordinária,Decreto"`). Parâmetro desconhecido, ano inválido ou tipo fora das opções do filtro da Câmara levanta `ValidationError` antes da busca:

```python
df = camara.legislacao(pesquisa="saúde", ano=2023, tipo_materia="Lei Ordinária")
df = senado.legislacao(pesquisa="saúde", ano=2023, tipo_materia="LEI - Lei")
```

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: proposições pela API oficial

`camara.proposicoes()` consulta a [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html) e lista proposições (projetos de lei, PECs, requerimentos), tenham virado norma ou não. `pesquisa` procura na ementa e nas palavras-chave, e não no inteiro teor: para isso, use [`camara.proposicoes_busca()`](#câmara-busca-de-proposições-no-inteiro-teor). Para a legislação já publicada, use `camara.legislacao()`.

```python
import raspe

camara = raspe.scraper("camara")

df = camara.proposicoes(pesquisa="telemedicina")
df = camara.proposicoes(pesquisa="telemedicina", ano=2020, sigla_tipo="PL")
df = camara.proposicoes(pesquisa="telemedicina", data_inicio="2020-03-01", data_fim="2020-03-31")
df = camara.proposicoes(ano=2023, sigla_tipo="PL", sigla_partido_autor="PT,PSOL", cod_tema=56)
df = camara.proposicoes(autor="Adriana Ventura")
```

Além de `pesquisa`, aceita `ano` (o da identificação da proposição, como o 2020 de PL 696/2020, que pode não ser o ano de apresentação), `sigla_tipo` (como `"PL"` ou `"PEC"`), `data_inicio` e `data_fim`, que filtram pela data de apresentação, e os filtros abaixo.

| Parâmetro | Filtra por |
| --- | --- |
| `numero` | número da proposição (o 696 de PL 696/2020) |
| `autor` | nome do autor, ou parte dele |
| `id_autor` | `id` do deputado autor na API (`/api/v2/deputados`) |
| `sigla_partido_autor` | partido de algum dos autores; vários separados por vírgula |
| `sigla_uf_autor` | UF de algum dos autores; várias separadas por vírgula |
| `cod_tema` | [código da área temática](https://dadosabertos.camara.leg.br/api/v2/referencias/proposicoes/codTema) |

Não há filtro de situação: a API documenta `codSituacao`, mas o ignora (visto em 23/12/2026). Regras da API:

- Sem filtro de tempo, a API só devolveria as proposições dos últimos 30 dias. O raspe pede a base inteira quando você não passa `ano`, `data_inicio` nem `data_fim`.
- A base inteira só sai com `pesquisa`, `numero`, `autor`, `id_autor`, `sigla_partido_autor`, `sigla_uf_autor` ou `cod_tema`: sem um deles, a API não responde a tempo. Por isso a busca sem nenhum deles exige `ano`, `data_inicio` ou `data_fim`, e sem eles levanta `ValidationError`.
- `data_inicio` e `data_fim` juntas não podem distar mais de 3 meses numa consulta. O raspe divide o período maior em janelas seguidas de até 3 meses, faz uma consulta por janela e junta as proposições sem repetir. Nessa busca dividida, `paginas` levanta `ValidationError`. Uma data só (ou `ano`) não tem o limite e sai numa consulta. Com `pesquisa`, `numero`, `autor` ou `id_autor`, o raspe tenta antes a consulta só com `data_inicio` e tira do resultado o que foi apresentado depois de `data_fim`: quando ela cabe em até tantas páginas quantas seriam as janelas, a busca sai em bem menos requisições, com as mesmas proposições. No período dividido, as proposições vêm em ordem de `id`.

Cinco tabelas detalham cada proposição e se cruzam com a lista pelo id (`id` em `camara.proposicoes()`, `id_proposicao` nas demais):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.proposicoes_detalhes()` | proposição, com o status atual | `id_proposicao` |
| `camara.proposicoes_autores()` | autor da proposição | `id_proposicao` |
| `camara.proposicoes_relacionadas()` | proposição relacionada (parecer, requerimento, apensada) | `id_proposicao` |
| `camara.proposicoes_temas()` | área temática | `id_proposicao` |
| `camara.proposicoes_tramitacoes()` | tramitação | `id_proposicao`; `data_inicio`, `data_fim` |

```python
lista = camara.proposicoes(pesquisa="telemedicina", ano=2020)
ids = lista["id"].tolist()
autores = camara.proposicoes_autores(id_proposicao=ids)
tramitacoes = camara.proposicoes_tramitacoes(id_proposicao=ids, data_inicio="2020-03-01")
```

Com 20 proposições ou mais na lista, `camara.proposicoes_autores()` e `camara.proposicoes_temas()` leem os arquivos anuais da Câmara (até 45 MB por ano) e só pedem à API o que falta neles, com o mesmo resultado. Com `debug=True`, os arquivos ficam na pasta de downloads.

Sem data, `camara.proposicoes_tramitacoes()` traz o histórico inteiro; as datas contam dias inteiros. As votações de uma proposição estão em `camara.votacoes(id_proposicao=...)`.

`camara.proposicoes_inteiro_teor()` baixa o arquivo do inteiro teor, um pedido por endereço (`url_inteiro_teor`), ou dois por proposição (`id_proposicao`), porque o raspe precisa achar o endereço antes. Numa lista longa, prefira os endereços: eles estão em `camara.proposicoes_detalhes()` e, um ano inteiro num pedido, em `camara.arquivos(arquivo="proposicoes")`.

```python
camara = raspe.scraper("camara", pasta="textos")
proposicoes = camara.arquivos(arquivo="proposicoes", ano=2015)
pls = proposicoes[proposicoes["sigla_tipo"] == "PL"]
textos = camara.proposicoes_inteiro_teor(
    url_inteiro_teor=pls["url_inteiro_teor"].dropna().head(50).tolist()
)
for texto in textos[textos["situacao"] == "arquivo"].itertuples():
    print(texto.url_inteiro_teor, texto.formato, len(texto.conteudo))
```

Com a opção `pasta` de `raspe.scraper()`, cada arquivo fica guardado, com o código dele no nome (`1867127.pdf`), e não é baixado de novo: dá para retomar uma coleta interrompida. A pasta guarda também o endereço de cada proposição pedida por id; se o texto dela mudar na Câmara, apague `proposicao_<id>.txt` para o raspe procurar de novo. A coluna `situacao` diz o que veio:

- `arquivo`: o arquivo está em `conteudo`, e o formato, visto nos primeiros bytes, em `formato`.
- `diario`: o endereço leva ao Diário digitalizado, e não ao arquivo. É o caso das proposições até o começo de abril de 2002; nas amostras de 18/04/2002 em diante, todos os endereços levaram ao arquivo, quase sempre PDF. `url_diario` traz a página do Diário.
- `sem_endereco`: a API não dá o endereço. `nao_encontrado`: o site não acha o arquivo.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: busca de proposições no inteiro teor

`camara.proposicoes_busca()` usa a busca do [site da Câmara](https://www.camara.leg.br/busca-portal), que procura no inteiro teor, na ementa e nas palavras-chave. Numa busca por termo, acha bem mais do que `camara.proposicoes()`: `aborto`, nos PLs de 01/02/2019 a 31/01/2023, dá 110 proposições, contra 32. A rota não é documentada e pode mudar.

```python
import raspe

camara = raspe.scraper("camara")

df = camara.proposicoes_busca(pesquisa='"jogos de azar"', sigla_tipo="PL")
df = camara.proposicoes_busca(pesquisa="aborto", sigla_tipo="PL,PDL", data_inicio="2019-02-01", data_fim="2023-01-31")
df = camara.proposicoes_busca(pesquisa='"jogos de azar" OR loteria', ano=2015)
```

- `pesquisa` aceita `"frase exata"`, `OR`, `-termo` (tira), `termo*` (começo da palavra) e parênteses. Palavras soltas têm de aparecer todas. O `OR` só vale em maiúsculas.
- O firewall do site recusa alguns textos com parênteses seguidos de negação, e o raspe levanta `APIError`. Ponha a negação no começo: `-bingo (jogos OR azar)`.
- `sigla_tipo` aceita várias siglas separadas por vírgula. `ano` é o da identificação da proposição; `data_inicio` e `data_fim` filtram pela apresentação, sem limite de período.
- O site entrega as 10 mil proposições mais recentes de cada busca. Acima disso, o raspe avisa: divida por período, ano ou tipo.
- `encontrado_em` diz em que campos o termo apareceu, e `trechos`, o texto em volta dele no inteiro teor. A situação e os relatores são os do dia da coleta.
- Das proposições anteriores a 2002, o site quase nunca tem o texto pesquisável, e a busca as acha só pela ementa ou pelas palavras-chave. Entre os 2.244 PLs de `loteria`, o termo apareceu no inteiro teor de 25% dos apresentados em 2000 e 2001, de quase nenhum dos anteriores e de 97% dos de 2006 em diante.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: processos pela API oficial

`senado.processos()` consulta a [API de Dados Abertos do Senado](https://legis.senado.leg.br/dadosabertos/api-docs/swagger-ui/index.html) e lista os processos legislativos (projetos de lei, PECs, requerimentos) do Senado e do Congresso Nacional, tenham virado norma ou não. Para a legislação já publicada, use `senado.legislacao()`.

```python
import raspe

senado = raspe.scraper("senado")

df = senado.processos(pesquisa="telemedicina", ano=2020)
df = senado.processos(pesquisa="telemedicina", ano=2020, sigla_tipo="PL")
df = senado.processos(pesquisa="inteligência artificial", data_inicio="2023-01-01", data_fim="2024-12-31")
df = senado.processos(id_autor=5008, tramitando=True)
df = senado.processos(numero_norma=13989, ano_norma=2020)
```

`pesquisa` procura o termo nas palavras-chave do processo. Os outros filtros são `ano` (o da identificação do processo, como o 2020 de PL 696/2020, que pode não ser o ano de apresentação), `sigla_tipo` (como `"PL"` ou `"PEC"`), `data_inicio` e `data_fim`, que filtram pela data de apresentação, e os abaixo.

| Parâmetro | Filtra por |
| --- | --- |
| `numero` | número do processo (o 696 de PL 696/2020) |
| `autor` | nome do autor, ou parte dele |
| `id_autor` | código do parlamentar autor nos Dados Abertos do Senado |
| `sigla_situacao` | [sigla da situação atual](https://legis.senado.leg.br/dadosabertos/processo/tipos-situacao), como `"TNJR"` (transformada em norma) |
| `tramitando` | `True` só os que tramitam, `False` só os encerrados |
| `sigla_tipo_deliberacao` | [sigla da deliberação](https://legis.senado.leg.br/dadosabertos/processo/tipos-decisao) |
| `casa` | `"SF"` (Senado) ou `"CN"` (Congresso) |
| `tipo_norma`, `numero_norma`, `ano_norma` | norma em que o processo se transformou |

A API do Senado não informa partido nem UF do autor como filtro. Não há filtro de assunto: os processos de 2022 em diante não têm a classificação que a API filtra, e a busca voltaria vazia sem aviso. Regras da API:

- `ano`, `sigla_tipo`, `numero`, `id_autor`, `numero_norma` e `ano_norma` dispensam o período: com um deles, a busca cobre qualquer intervalo numa consulta só.
- Sem nenhum deles, a busca precisa de `data_inicio` e sem ela levanta `ValidationError`: só com `pesquisa` ou `autor`, a API devolveria apenas os processos que ainda tramitam, e só com `data_fim`, apenas os do ano anterior a ela.
- Também sem nenhum deles, cada consulta cobre no máximo um ano. O raspe divide o período (de `data_inicio` até `data_fim` ou, sem ela, até hoje) em janelas seguidas de até um ano, faz uma consulta por janela e junta os processos sem repetir.
- A API não pagina: cada consulta volta inteira. `paginas` só é aceito por paridade com os outros raspadores: `range(1, 2)` ou nenhum valor baixam tudo.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Receita Federal: portal de normas

`receita.normas()` consulta o [portal de normas da Receita Federal](https://normas.receita.fazenda.gov.br) e lista instruções normativas, portarias, atos declaratórios, soluções de consulta e os demais atos publicados, inclusive os revogados.

```python
import raspe

receita = raspe.scraper("receita")

df = receita.normas(pesquisa="drawback", ano=2020)
df = receita.normas(tipo="IN", orgao="RFB", data_inicio="2024-01-01", data_fim="2024-12-31")
df = receita.normas(numero="2121", ano=2022, tipo="IN")
```

`pesquisa` procura no texto dos atos; entre aspas (`'"regime de drawback"'`), procura a expressão. Os outros filtros:

- `ano`: o do ato, como o 2022 de IN RFB 2121/2022, que pode não ser o ano de publicação.
- `data_inicio` e `data_fim`: data de publicação.
- `tipo`: nome (`"Instrução Normativa"`) ou sigla (`"IN"`); `orgao`: sigla (`"RFB"`, `"Cosit"`). Um valor que o portal não tem levanta `ValidationError`, com o endereço da lista.
- `apenas_vigentes=True`: tira os atos que não estão vigentes na data da busca.

Sem filtro nenhum, a busca traz a base inteira (cerca de 117 mil atos em dezembro de 2026); use `paginas` para testar antes. A busca traz a ementa de cada ato; o texto integral e as relações com outros atos estão em duas tabelas próprias, que recebem o `id` da busca.

Para séries no tempo, veja antes o que o portal cobre em cada ano: de 2012 para 2013, o número de atos passa de 1.000 para 9.286, sobretudo com a entrada de atos das unidades locais.

#### Texto integral e relações entre atos

| Comando | Uma linha por | Filtro |
| --- | --- | --- |
| `receita.normas_textos()` | ato | `id_ato` |
| `receita.normas_relacoes()` | relação entre o ato pedido e outro | `id_ato` |

```python
import raspe

atos = receita.normas(pesquisa="drawback", ano=2020)
ids = atos["id"].tolist()
textos = receita.normas_textos(id_ato=ids)
relacoes = receita.normas_relacoes(id_ato=ids)

completo = atos.merge(textos.drop(columns=["data_publicacao", "vigente"]), left_on="id", right_on="id_ato")
```

`id_ato` aceita um valor ou uma lista, com uma consulta por ato, e volta como coluna. O texto vem em três versões:

- `texto_original`: como foi publicado.
- `texto_compilado`: a última redação de cada dispositivo, sem os revogados. No ato revogado, é a última redação antes da revogação.
- `texto_anotado`: todas as redações, com as anotações do portal entre colchetes (`[Redação dada pelo(a) ...]`).

Tabela em HTML entra com o texto dela; anexo em PDF, Word ou imagem, só com o nome do arquivo. Nas relações, `direcao` diz se o ato pedido fez (`feita`) ou sofreu (`sofrida`) a alteração, revogação ou retificação; a mesma relação aparece nos dois atos, e quem pede os dois recebe duas linhas.

O ato que o portal não abre fica fora do resultado, e um aviso diz qual foi. Alguns atos muito longos demoram minutos: se um deles passar do limite, aumente-o ao criar o objeto, com `raspe.scraper("receita", timeout=(10, 600))`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Receita Federal: atos decisórios (DRJ)

`receita.decisoes_drj()` consulta a [pesquisa de ementas dos atos decisórios da Receita](https://atosdecisorios.receita.fazenda.gov.br/consultaweb/index.jsf): acórdãos das Delegacias de Julgamento (DRJ), das câmaras e turmas recursais e do CEJUL, decisões e soluções de consulta e de divergência.

```python
import raspe

receita = raspe.scraper("receita")

df = receita.decisoes_drj(pesquisa='"stock options"', data_fim="2023-04-18")
df = receita.decisoes_drj(tipo="Solução de Divergência")
df = receita.decisoes_drj(unidade="DRJ08", assunto="IRPF", ano=2023)
```

- `pesquisa`: palavras da ementa. As aspas buscam a frase exata, e as palavras soltas têm de aparecer todas: `stock options` é o mesmo que `stock AND options`. No site da Receita, elas se somam (qualquer uma serve); para isso, escreva `stock OR options`. `-termo` tira os atos com o termo, `termo*` busca pelo começo da palavra, e os parênteses agrupam: `(ações OR quotas) renda`. Com `AND` e `OR` juntos, o `AND` vale antes. Os operadores só valem em maiúsculas. Se o texto tem dígitos, o portal traz também os atos com aquele número.
- A busca que o portal não entende (aspas ou parênteses que não fecham, operador sem termo, parte só com negação, `:`, `[ ]` ou `{ }` fora das aspas) levanta `ValidationError`: ele responderia zero atos, sem avisar.
- `data_inicio` e `data_fim`: data do ato. Há também `ano` e `numero`, este só com dígitos.
- `paginas`: páginas de 100 atos, como no site. Sem ele, a busca vem inteira, em pedidos de 1.000 atos.
- `tipo`, `unidade` e `assunto`: o nome ou a sigla que o formulário do portal usa, sem diferenciar maiúsculas nem acentos. As delegacias têm duas séries de siglas, as por cidade (`DRJ/SPO`) e as numeradas (`DRJ08`).

A busca precisa de `pesquisa` ou de algum filtro. A coluna `ementa` traz a ementa inteira. O inteiro teor fica de fora, porque o portal pede captcha para abrir cada ato.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### ANS: demandas de consumidores (NIP)

`ans.nip()` lê os [arquivos anuais da ANS](https://dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/) com as reclamações de beneficiários tratadas pela Notificação de Intermediação Preliminar (NIP). Não precisa de navegador.

```python
import raspe

ans = raspe.scraper("ans")
df = ans.nip(data_inicio="2013-01-01", data_fim="2018-10-31")
df = ans.nip(data_inicio="2024-01-01", operadora="unimed", assunto="reembolso")
df = ans.nip(data_inicio="2024-01-01", operadora="326305")
```

- `data_inicio` (obrigatória) e `data_fim`: data de abertura da demanda.
- `operadora`: o registro na ANS, só com dígitos, ou parte da razão social. `assunto`: parte do assunto. Os dois ignoram caixa, acentos e espaços repetidos.
- **Cache.** Os arquivos têm de 11 a 193 MB por ano e ficam em `~/.cache/raspe`; para usar outra pasta, `raspe.scraper("ans", pasta_cache="...")`. Cada busca lê a listagem da pasta da ANS e só baixa o ano que falta ou que mudou. A pasta pode ser apagada a qualquer momento.
- **Os números mudam.** A ANS refaz também os arquivos de anos fechados, e a contagem de um ano antigo pode diferir da publicada na época. Guarde a data da coleta.
- **Lacunas.** `natureza_nip` vem nula até 2013 e em parte de 2014. `idade_beneficiario` vem como a ANS a publica, com valores impossíveis (negativos e acima de 110).
- **Resposta do beneficiário.** `resposta_beneficiario` nula e `Ausência de resposta` querem dizer o mesmo: conte as duas ao calcular a taxa de resposta.
- **Dados pessoais.** As linhas não trazem nome nem CPF, mas trazem idade, sexo, município e o número do processo. Em município pequeno, essa combinação pode identificar a pessoa: ao publicar, agregue ou retire essas colunas.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### CGU: pedidos de acesso à informação (Fala.BR)

Quatro tabelas dos [arquivos anuais da CGU](https://buscalai.cgu.gov.br/DownloadDados/DownloadDados), uma linha por pedido ou recurso:

```python
import raspe

cgu = raspe.scraper("cgu")

# Todos os pedidos e recursos, sem os textos (de 2012 em diante)
pedidos = cgu.pedidos(data_inicio="2012-01-01", data_fim="2016-12-31")
recursos = cgu.recursos(data_inicio="2024-01-01", orgao="inss")

# Os da Busca LAI, com o texto do pedido, do recurso e da resposta (de 2015 em diante)
pedidos = cgu.pedidos_textos(data_inicio="2025-01-01", data_fim="2025-12-31", orgao="ministério da saúde")
recursos = cgu.recursos_textos(data_inicio="2025-01-01", data_fim="2025-12-31")
```

- `data_inicio` (obrigatória) e `data_fim`: data de registro do pedido ou do recurso.
- `orgao`: parte da sigla ou do nome do órgão que recebeu o pedido, sem contar caixa e acentos. Nos recursos, também é o órgão do pedido, e não o que julgou.
- **Virada do ano.** Se o arquivo do ano corrente ainda não saiu, a busca avisa e devolve os outros anos.
- **Motivo da negativa.** Filtre `decisao == "Acesso Negado"` e use `especificacao_decisao`, que traz o motivo em todos os anos. `motivo_negativa_acesso` só aparece em parte dos negados, desde abril de 2025, em texto livre.
- **Estados e municípios.** Desde 2020 `cgu.pedidos()` inclui pedidos a órgãos estaduais e municipais. Para comparar com anos anteriores, filtre `esfera == "Federal"`.
- **A Busca LAI é parte do total:** 71.116 dos 102.423 pedidos de 2015. Para contar, use `cgu.pedidos()`. O ZIP do ano tem 48 MB em 2015 e 92 MB em 2025 e serve às duas tabelas de textos.
- **Cache.** Os arquivos ficam em `~/.cache/raspe`; para usar outra pasta, `raspe.scraper("cgu", pasta_cache="...")`. A CGU os refaz todo dia, também os de anos fechados: a cópia vale por 12 horas e depois só é baixada de novo se mudou. Guarde a data da coleta.
- **Captcha.** O portal pede captcha depois de umas dezenas de pedidos em poucos minutos, e a busca levanta `RateLimitError`. Espere uns 10 minutos e rode de novo: os anos já baixados estão no cache.
- **Dados pessoais.** A CGU publica, no mesmo ZIP, nascimento, gênero, escolaridade, profissão e município dos solicitantes. O raspador não lê essa tabela e a retira antes de guardar o arquivo. Os textos da Busca LAI podem trazer dados pessoais que a CGU não tirou: reveja-os antes de publicar.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Corte Interamericana: casos em supervisão

`corteidh.casos()` lê as duas listas que a [Corte Interamericana de Direitos Humanos](https://www.corteidh.or.cr/casos_en_supervision_por_pais.cfm) publica: a dos casos em supervisão de cumprimento de sentença e a dos arquivados. Cada linha é um caso.

```python
import raspe

corteidh = raspe.scraper("corteidh")

df = corteidh.casos(pais=["Ecuador", "Paraguay"], data_inicio="2005-01-01", data_fim="2015-12-31")
df = corteidh.casos(caso="Yakye Axa", baixar_pdfs=True)
```

- **Casos sem supervisão não entram.** O raspador não substitui a busca de jurisprudência da Corte: ficam fora, por exemplo, as sentenças que não acharam violação e as opiniões consultivas. A coluna `situacao` diz em que lista o caso está.
- `pais` é o nome em espanhol, e `caso`, o nome do caso ou parte dele; os dois aceitam lista e não diferenciam caixa nem acentos. O período filtra a data da sentença que determinou as reparações.
- As listas e os PDFs ficam em `~/.cache/raspe/corteidh` (mude com `raspe.scraper("corteidh", cache_path="...")`). As listas valem por um dia; `atualizar=True` as pede antes disso. O PDF que já está no cache não é pedido de novo.
- `baixar_pdfs=True` baixa a sentença e as resoluções dos casos encontrados, um pedido a cada 2 segundos, e põe o caminho de cada arquivo em `arquivo_sentenca` e em `resolucoes`. Sem filtro, são mais de mil arquivos: filtre antes. Se o site pedir verificação antirrobô, o raspador para, e a chamada seguinte continua de onde parou.

### Senado: votações pela API oficial

Três tabelas da [API de Dados Abertos do Senado](https://legis.senado.leg.br/dadosabertos/api-docs/swagger-ui/index.html), uma linha por votação, com os votos de cada senador numa coluna de listas (`df.explode("votos")` dá uma linha por voto):

```python
import raspe

senado = raspe.scraper("senado")

# Plenário: votações nominais
df = senado.votacoes(data_inicio="2023-01-01", data_fim="2024-12-31")
df = senado.votacoes(id_senador=5672)          # só o voto dele, em toda a série
df = senado.votacoes(id_processo=8503515)      # o id de senado.processos()

# Comissões
df = senado.votacoes_comissao(sigla_comissao="CCJ", data_inicio="2024-01-01")
df = senado.votacoes_comissao(materia="PEC 45/2019")
df = senado.votacoes_comissao(id_senador=[5672, 5982])

# Orientação das lideranças no Plenário
df = senado.orientacoes(data_inicio="2024-12-01", data_fim="2024-12-31")
```

Regras da API (vistas em 23/12/2026):

- `senado.votacoes()` só traz votações nominais; a secreta vem com os totais. Sem `id_senador`, `id_processo`, `codigo_sessao`, `codigo_materia`, `numero` ou `ano`, a API devolveria só os últimos 12 meses e aceita no máximo 12 meses por consulta. Por isso, sem um desses filtros, a busca exige `data_inicio` (sem `data_fim`, vai até hoje) e o raspe divide o período em janelas de 12 meses. `ano` é o da proposição votada, e não o da votação. Com `id_senador`, cada votação traz só o voto dele.
- `senado.votacoes_comissao()` pede um de `id_senador`, `sigla_comissao` ou `materia` (`"PEC 45/2019"`), com valor ou lista. Sem datas, vem o histórico inteiro. A API ignora `data_fim` sem `data_inicio`; o raspe corta as votações posteriores a ela.
- `senado.orientacoes()` pede `data_inicio`. A API trata a data final como exclusiva; o raspe pede até o dia seguinte e devolve só o período pedido. A consulta de um dia só vai à rota de um dia. A série começa em outubro de 2018.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: senadores pela API oficial

Onze tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do senador (`codigo_parlamentar` nas listas, `id_senador` nas demais e em `senado.votacoes()`):

```python
import raspe

senado = raspe.scraper("senado")

# Listas
df = senado.senadores()                                # em exercício hoje
df = senado.senadores(uf="SP", participacao="S")       # suplentes em exercício por SP
df = senado.senadores_afastados()                      # afastados hoje
df = senado.senadores_legislatura(legislatura=[56, 57], exercicio="S")
df = senado.senadores_legislatura(legislatura_inicio=55, legislatura_fim=57)  # um registro por senador

# Tabelas por senador (id_senador aceita valor ou lista)
ids = list(df["codigo_parlamentar"].unique())
senado.senadores_detalhes(id_senador=ids)              # nascimento, naturalidade, contato
senado.senadores_mandatos(id_senador=ids)              # com suplentes, exercícios e partidos
senado.senadores_licencas(id_senador=ids, data_inicio="2023-02-01")
senado.senadores_filiacoes(id_senador=ids)
senado.senadores_comissoes(id_senador=ids, ativo="S")  # ou sigla_comissao="CCJ"
senado.senadores_cargos(id_senador=ids)
senado.senadores_profissoes(id_senador=ids)
senado.senadores_historico_academico(id_senador=ids)
```

Regras da API (vistas em 23/12/2026):

- `senado.senadores_legislatura()` traz titulares e suplentes com mandato na legislatura, em exercício ou não; com uma lista de legislaturas, o senador de mandato que atravessa duas aparece uma vez em cada, e a coluna `legislatura` diz de qual veio. Com o intervalo (`legislatura_inicio` e `legislatura_fim`), a consulta é uma só, cada senador vem uma vez, com os mandatos de todo o intervalo, e `legislatura` fica nula.
- Código de senador inexistente não dá erro: a tabela sai vazia.
- As licenças filtram pelo dia de início, com as duas pontas incluídas; sem datas, vêm todas.
- Os valores vêm como a API os escreve, inclusive `"Sim"`/`"Não"` e o espaço no fim de `forma_tratamento` (`"Senador "`) na lista de senadores em exercício.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: detalhes, documentos, emendas, relatorias e prazos dos processos

Cinco tabelas da API de Dados Abertos do Senado, que se cruzam com `senado.processos()` pelo id do processo (`id` lá e nos detalhes, `id_processo` nas demais):

```python
import raspe

senado = raspe.scraper("senado")

ids = list(senado.processos(pesquisa="inteligência artificial", ano=2023)["id"])
senado.processos_detalhes(id_processo=ids)   # ementa, situação, norma gerada, despachos
senado.documentos(id_processo=ids)           # pareceres, emendas, requerimentos, ofícios
senado.emendas(id_processo=ids)
senado.relatorias(id_processo=ids)
senado.prazos(id_processo=ids)

# Sem id do processo
senado.documentos(sigla_colegiado="CCJ", sigla_tipo="PARECER", data_inicio="2024-01-01")
senado.emendas(id_autor=5672)                # emendas de um senador
senado.relatorias(id_senador=[5672, 5012])   # relatorias de senadores, com as em curso
senado.relatorias(data_referencia="2024-11-12", sigla_tipo="PEC")
senado.prazos(data_inicio="2024-01-01", data_fim="2024-12-31")
```

Regras da API (vistas em 23/12/2026):

- Documentos, emendas e prazos: sem um filtro que tire o limite, a API devolveria só uma janela recente sem avisar e limita o período de cada consulta (6 meses nos documentos, 12 nas emendas e nos prazos). Nesse caso, a busca exige `data_inicio` (sem `data_fim`, vai até hoje) e o raspe divide o período em janelas. Tiram o limite: nos documentos, `id_processo`, `id_documento`, `codigo_materia`, `id_autor` e `id_ente_autor`; nas emendas, qualquer outro filtro; nos prazos, `id_processo`, `codigo_materia` e `data_referencia` (esta sem as datas). O período filtra pelo recebimento (documentos), pela apresentação (emendas) e pelo início do prazo, com as duas pontas incluídas.
- Relatorias: com `id_processo`, `codigo_materia` ou `id_senador`, vem o histórico inteiro; com `data_referencia`, as em curso naquele dia; sem nenhum deles, as em curso hoje. O raspe não oferece o período da API, que traz só as relatorias designadas **e encerradas** nele; para as designadas num período, busque por senador ou processo e filtre `data_designacao`. O filtro `numero` da API devolve sempre vazio e também fica de fora.
- O mesmo prazo pode valer para vários processos (o de sanção, por exemplo): sai numa linha por processo, com o mesmo `id`.
- Processo inexistente em `senado.processos_detalhes()` dá erro (a API responde 404); numa lista, o raspe avisa e segue com os outros.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: discursos e apartes

Cinco tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do pronunciamento (`codigo_pronunciamento`) e, com as tabelas de senadores, pelo código do senador:

```python
import raspe

senado = raspe.scraper("senado")

# Pronunciamentos das sessões do período, de senadores e de autores externos, com a sessão
discursos = senado.discursos(data_inicio="2024-11-01", data_fim="2024-11-30")
senado.discursos(sigla_casa="CN", data_inicio="2024-12-01")   # só as sessões do Congresso

# Discursos e apartes de senadores
senado.senadores_discursos(id_senador=825, data_inicio="2019-02-01")
senado.senadores_apartes(id_senador=[825, 5672])               # sem datas, a carreira inteira

# Texto integral
senado.discursos_texto(codigo_pronunciamento=list(discursos["codigo_pronunciamento"]))

# O mesmo texto no arquivo formatado, para gravar em disco
arquivo = senado.discursos_arquivo(codigo_pronunciamento=510287).iloc[0]
with open(f"510287.{arquivo['formato']}", "wb") as saida:
    saida.write(arquivo["conteudo"])
```

Regras da API (vistas em 24/12/2026):

- `senado.discursos()` exige `data_inicio` (sem `data_fim`, vai até hoje) e divide o período em janelas de um mês, o máximo que a API aceita. Vêm só as sessões com pronunciamento, uma linha por pronunciamento.
- `senado.senadores_discursos()` exige `data_inicio` e divide o período em janelas de 12 meses: sem datas a API não devolve nada, e com período maior que um ano devolve só o último ano, sem avisar. `senado.senadores_apartes()` não tem limite: sem datas vêm todos.
- Nos apartes, cada linha é o pronunciamento aparteado, e o partido e a UF na data são os do orador (`orador_*`), não os do senador pedido.
- `senado.discursos_texto()` traz o texto puro como a API o manda. O pronunciamento sem texto puro (16 de 707 no fim de dezembro de 2024, todos de duas sessões do Congresso) responde 404, como o código inexistente, e a linha sai com `texto` nulo. Em `senado.discursos_arquivo()`, o mesmo vale para `formato` e `conteudo`.
- `senado.discursos_arquivo()` traz o arquivo inteiro na memória: os vistos têm de 16 KB a 260 KB. A API chama todos de `.rtf`, mas parte é DOCX, e a coluna `formato` diz qual é.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: comissões

Quatro tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do colegiado (`codigo` na lista, `id_colegiado` nas demais):

```python
import raspe

senado = raspe.scraper("senado")

# Colegiados em atividade (comissões, subcomissões, conselhos, frentes, comissões de MP), do Senado e do Congresso
comissoes = senado.comissoes()

# Cada colegiado, com cargos, eventos e a composição por bloco em listas
senado.comissoes_detalhes(id_colegiado=[34, 449])

# Composição atual (CCJ e CAE)
senado.comissoes_membros(id_colegiado=[34, 38])

# Quem teve vaga numa comissão do Congresso no período (a CCAI em 2025)
senado.comissoes_mistas_membros(id_colegiado=449, data_inicio="2025-01-01", data_fim="2025-12-31")
```

Regras da API (vistas em 24/12/2026):

- `senado.comissoes()` traz os 219 colegiados em atividade (77 do Senado, 142 do Congresso). Em 23 deles a API não tem os detalhes, e `senado.comissoes_detalhes()` sai vazia, como no código inexistente.
- `senado.comissoes_membros()` só traz a composição atual (na comissão encerrada, a última), de colegiados das duas Casas: 131 dos 219 têm membros, e os outros, como os Plenários, saem vazios. A vaga sem ninguém costuma vir como `VAGO`, sem código, mas nem sempre: na CAE faltam duas.
- `senado.comissoes_mistas_membros()` exige `data_inicio` (sem `data_fim`, vai até hoje) e só traz as comissões mistas permanentes (CCAI, CMO e afins) na legislatura atual: o período antes de 01/02/2023 sai vazio. A composição de hoje é a do período de hoje.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: composições por tipo

As listas prontas da API de Dados Abertos do Senado, um colegiado por linha, com cargos e membros em listas. Trazem só o que está em atividade hoje; para uma tabela com uma vaga por linha, use `senado.comissoes_membros()`:

```python
import raspe

senado = raspe.scraper("senado")

# As comissões do Senado por tipo: só a lista, ou com membros, vagas vazias e subcomissões
senado.comissoes_tipo(tipo=["permanente", "cpi", "temporaria"])
senado.composicoes(tipo="permanente")

# Os colegiados do Congresso: comissões permanentes, de medida provisória, e os conselhos
senado.composicoes_congresso(tipo=["permanente", "mpv"])
senado.composicoes_congresso(tipo_geral="orgaos")

# As comissões mistas permanentes, e a composição de uma delas por dono da vaga
senado.comissoes_mistas()
senado.comissoes_mistas_composicao(id_colegiado=[449, 1664])

# As mesas diretoras
senado.mesa_senado()
senado.mesa_congresso()
```

Regras da API (vistas em 26/12/2026):

- `/composicao/lista/{tipo}` responde em dois formatos. As comissões do Senado (`permanente`, `cpi`, `temporaria`) estão em `senado.composicoes()`; os conselhos (`orgaos`) e as CPMIs (`cpmi`), em `senado.composicoes_congresso(tipo_geral=...)`, com as colunas de `senado.comissoes_detalhes()`, menos o fax e a agenda da secretaria, que a API não mandou em nenhum deles.
- Os tipos sem colegiado em atividade saem sem linhas: hoje, `orgaos` em `senado.comissoes_tipo()`, e `cpmi`, `veto`, `mistaEspecial`, `trabalhoCCS` e `representativa` no Congresso.
- Em `senado.composicoes()` e `senado.mesa_senado()`, o código do parlamentar vem no campo `Http` dos cargos e dos membros.
- As datas vêm em AAAA-MM-DD numas tabelas e em DD/MM/AAAA noutras, como a API as escreve.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: blocos e lideranças

Três tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do bloco (`codigo_bloco`) e, com as tabelas de senadores, pelo código do parlamentar:

```python
import raspe

senado = raspe.scraper("senado")

# Blocos do Senado em atividade, com os partidos que aderiram e os que saíram
blocos = senado.blocos()

# Cada bloco, com a composição e as lideranças em listas (o 239 é um bloco da Câmara)
senado.blocos_detalhes(codigo_bloco=[346, 239])

# Lideranças: as vigentes, a história do Senado e a de um senador
senado.liderancas()
senado.liderancas(casa="SF", vigente=["S", "N"])
senado.liderancas(codigo_parlamentar=5012)
```

Regras da API (vistas em 24/12/2026):

- `senado.blocos()` traz só os blocos em atividade no Senado (6). `senado.blocos_detalhes()` responde também a 83 blocos da Câmara, de 2015 em diante; o bloco inexistente sai vazio.
- `senado.liderancas()` sem filtro de código (`casa` e os de tipo não contam) traz só as lideranças vigentes. `vigente=["S", "N"]` faz duas consultas e traz a história inteira, desde 1995; `codigo_parlamentar`, `codigo_partido` e `codigo_bloco` trazem vigentes e encerradas.
- Não há filtro de período nas lideranças: com datas, a API só devolve a liderança contida inteira no período (da designação ao término, ou a hoje) e recusa mais de um ano. Para um período, pegue a história e filtre `data_designacao`.
- As mesas do Senado e do Congresso estão em `senado.mesa_senado()` e `senado.mesa_congresso()`, com os cargos, e `senado.comissoes_membros()` traz a composição.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: reuniões de comissão

Uma tabela da API de Dados Abertos do Senado, uma reunião por linha, que cruza com as comissões pelo código do colegiado (`colegiado_criador_codigo`, o `codigo` de `senado.comissoes()`):

```python
import raspe

senado = raspe.scraper("senado")

# As reuniões de um período (exige data_inicio; sem data_fim, vai até hoje)
reunioes = senado.reunioes(data_inicio="2024-11-01", data_fim="2024-11-30")

# As reuniões de códigos dados, com o mesmo registro
senado.reunioes(id_reuniao=[8508, 8524])

# O endereço do PDF da pauta (ou "pautacheia", "resultado") da última reunião de cada comissão
senado.reunioes_documentos(sigla_comissao=["CCJ", "CAE"], tipo_documento="pauta")
```

Regras da API (vistas em 24/12/2026):

- A agenda por período corta a consulta em 31 dias depois do início, sem avisar: o raspador divide o período em janelas de um mês. A agenda começa em 2011.
- A consulta de um dia só vai à agenda do dia, e a janela do dia 1 ao último dia de um mês, à agenda do mês, com o mesmo registro da agenda do período (vistas em 26/12/2026).
- Os objetos da reunião (colegiado, tipo, sessão legislativa, presidente, local) viram colunas com prefixo; os colegiados, as datas, as partes da pauta e os vídeos ficam em listas. As coleções de dentro delas (os itens de pauta de cada parte) vêm como a API as manda, objeto quando há um só. Sem presidente, `presidente_liderancas` fica nula.
- O código inexistente sai sem linhas (a API responde 200 com corpo vazio).
- `senado.reunioes_documentos()` devolve só o endereço, sem baixar o PDF; a comissão inexistente, ou sem o documento pedido, sai sem linhas. A sigla vai escrita como em `senado.comissoes()` (`CEsp`), porque a API diferencia maiúsculas. O endereço dos documentos das demais reuniões está nas colunas `url_*` de `senado.reunioes()`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: sessões plenárias

Nove tabelas da API de Dados Abertos do Senado, que cruzam pelo código da sessão (`codigo_sessao` nas agendas e nos resultados, `id_sessao` nas tabelas por sessão), e a das legislaturas:

```python
import raspe

senado = raspe.scraper("senado")

# A agenda do plenário num período, do Senado (SF) e do Congresso (CN); exige data_inicio
sessoes = senado.sessoes(data_inicio="2024-12-01", data_fim="2024-12-31")

# Os itens da pauta e o registro das sessões (a pauta, os oradores, os usos da palavra)
pauta = senado.sessoes_pauta(id_sessao=sessoes["codigo_sessao"].unique().tolist())
senado.sessoes_detalhes(id_sessao=448189)

# O resumo (quem abriu e encerrou a sessão no painel, as partes, a Mesa) e o registro da sessão realizada
senado.sessoes_resumo(id_sessao=448189)
senado.sessoes_realizadas(id_sessao=448189)

# O resultado dos itens apreciados num período, um item por linha
resultados = senado.sessoes_resultados(data_inicio="2024-12-01", data_fim="2024-12-31")

# A agenda do Congresso num período (desde maio de 2012), com o código e a sigla do tipo de sessão
congresso = senado.sessoes_congresso(data_inicio="2024-12-01", data_fim="2024-12-31")

# O resultado das sessões do Congresso nos dias dados, uma sessão por linha, com os itens em lista
senado.sessoes_resultados_congresso(data_sessao=congresso["data"].unique().tolist())

# A agenda do plenário dos próximos 30 dias, do calendário iCal; uid é o código da sessão
senado.sessoes_proximas()

# A legislatura de um dia, com as sessões legislativas
senado.legislaturas(data="2024-12-19")
```

Regras da API (vistas em 24/12/2026):

- A agenda e os resultados vêm por mês: uma consulta por mês do calendário, cortada em `data_fim`. A agenda começa em dezembro de 2014.
- Os resultados começam em fevereiro de 2004, mas só trazem a deliberação (`indicador_deliberacao`, `texto_resultado`) desde novembro de 2022: até 2018, o item vem sem ela, e de abril de 2017 a outubro de 2022 a API não traz nada (ali, o resultado está em `itens_resultado` de `senado.sessoes_pauta()`). A consulta que toca essa lacuna avisa (`UserWarning`). A data da sessão vem em AAAA-MM-DD até 2018 e em DD/MM/AAAA depois, como a API a manda. A sessão de mais de um dia repete os itens em cada dia: para contar deliberações, tire as repetidas por `codigo_sessao` e `codigo_item`.
- A sessão que passa da meia-noite aparece uma vez em cada dia, com o mesmo código: a linha da agenda é a sessão num dia (`codigo_sessao` e `data`).
- A consulta de um dia só (`data_inicio` igual a `data_fim`) vai às rotas de um dia da agenda e do resultado, que trazem os mesmos campos, sem buscar o mês inteiro.
- A sessão sem pauta (as solenes, as não deliberativas) sai sem linhas em `senado.sessoes_pauta()`, e a sessão inexistente levanta `APIError` (a API responde 404); numa lista de sessões, ela fica de fora do resultado, com um aviso.
- A agenda do Congresso vai numa consulta só, com os dois dias inclusive. Traz as sessões do Congresso da agenda do mês, com o código e a sigla do tipo de sessão e o feriado, e o texto em outra grafia (`16ª Sessão`, o número da matéria sem zeros à esquerda).
- O resultado do Congresso é de um dia (`data_sessao`, um ou uma lista), num formato que mudou com os anos: até 2017 a sessão vem sem código nem legislatura, e em 2015 e 2016 os itens vêm por parte da sessão (`pautas`). O código da sessão só cruza com o da agenda desde 15/08/2024. De abril de 2017 a 2019 a API não traz nada, e de 2020 a 2022 falta parte dos dias; o dia sem resultado sai sem linhas.
- O resumo traz o login e o nome de quem registrou a abertura, o encerramento, as partes e a Mesa no painel, como a API os publica (o login é, em parte, o CPF). A sessão realizada (`senado.sessoes_realizadas()`) traz as colunas `encontro_realizado_*` do detalhe, sem o prefixo; a não realizada sai sem linhas.
- As próximas sessões (`senado.sessoes_proximas()`) vêm do calendário iCal dos 30 dias seguintes ao da consulta: as colunas são as propriedades do evento (`dtstart`, `dtend`, `summary`, `location`, `organizer`, `description`), com as datas em AAAAMMDDTHHMMSS, sem fuso. Para um período qualquer, com mais campos, use `senado.sessoes()`.
- No detalhe, as coleções (a pauta, os oradores, as leituras, os segmentos dos dias, os usos da palavra) ficam em listas. Sem sessão realizada, as colunas `encontro_realizado_*` ficam nulas. A coluna `informacao` às vezes traz o histórico das mudanças de situação com o usuário do servidor que as fez, como a API o publica.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: listas de referência

`senado.referencias()` traz os tipos, siglas, classes e códigos que as demais tabelas do Senado usam. A `tabela` é uma de 27 listas (valor ou lista), pelo caminho na API:

```python
import raspe

senado = raspe.scraper("senado")

siglas = senado.referencias(tabela="processo/siglas")
varias = senado.referencias(tabela=["composicao/lista/partidos", "plenario/lista/legislaturas"])
```

Regras da API (vistas em 24/12/2026):

- Cada lista tem colunas próprias, e a tabela junta todas: a coluna que a lista não traz fica vazia. As listas de `processo/` e de `composicao/lideranca/` têm o código em `id`, e as demais (e `processo/classes`), em `codigo`; as de siglas, como `processo/destinos`, não têm código.
- As sessões legislativas de cada legislatura (`sessoes_legislativas`) e a árvore de `processo/classes` (`filhos`) ficam em listas, com as chaves da API.
- `processo/entes` é a maior lista (12 mil entes, 2,5 MB).
- `senador/partidos` e `composicao/lista/partidos` redirecionam ao mesmo arquivo e dão as mesmas linhas (visto em 26/12/2026). `plenario/legislatura/{data}`, uma linha de `plenario/lista/legislaturas`, é `senado.legislaturas()`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: o que tramita hoje

Quatro contagens da API de Dados Abertos do Senado, retratos do dia da consulta (sem período):

```python
import raspe

senado = raspe.scraper("senado")

# Os autores de processos em tramitação, com quantos processos de cada um tramitam
autores = senado.autores()

# Quantos processos estão em cada colegiado, por tipo e ano (filtros opcionais)
pecs = senado.processos_em_tramitacao(sigla_tipo="PEC")

# Quantos processos de cada senador estão em cada comissão: por comissão ou por senador
senado.distribuicao_autoria(sigla_comissao="CCJ")
senado.distribuicao_autoria(id_senador=5012)

# Quantos processos de uma comissão cada senador relata, pela unidade em que estão hoje
senado.distribuicao_relatoria(sigla_comissao=["CCJ", "CAE"])
```

Regras da API (vistas em 24/12/2026):

- O parlamentar autor por mais de um mandato (deputado e depois senador) vem uma vez por forma de tratamento em `senado.autores()`.
- Em `senado.processos_em_tramitacao()`, os processos fora de colegiado vêm sem código nem sigla, e há dois `PLEN`, o do Senado (1998) e o do Congresso (1999).
- `senado.distribuicao_autoria()` exige `sigla_comissao` ou `id_senador`: sem nenhum dos dois, a API devolve a lista vazia.
- Na relatoria, o mesmo senador vem uma vez por unidade em que estão os processos que relata, e a unidade às vezes falta.
- Comissão, sigla ou ano sem processo devolvem a tabela vazia, sem erro.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: vetos presidenciais

Três tabelas da API de Dados Abertos do Senado (os vetos são do Congresso Nacional), que cruzam pelo código do veto (`codigo` nos vetos, `id_veto` nos dispositivos) e do dispositivo (`codigo` nos dispositivos, `id_dispositivo` nas votações):

```python
import raspe

senado = raspe.scraper("senado")

# Os vetos de um ano, ou de uma situação (encerrados, aposrcn, antesrcn)
vetos = senado.vetos(ano=2024)
tramitando = senado.vetos(situacao=["aposrcn", "antesrcn"])

# Os dispositivos de cada veto, com a razão do veto e o resultado
dispositivos = senado.vetos_dispositivos(id_veto=vetos["codigo"].tolist())

# A votação nominal de um dispositivo, com os votos da Câmara e do Senado em listas
senado.vetos_votacoes(id_dispositivo=32549)
```

Regras da API (vistas em 24/12/2026):

- Os vetos começam em 1994. O ano fora da série, o veto, a matéria ou o dispositivo inexistentes levantam `APIError` (a API responde 404); numa lista, o que falta fica de fora, com um aviso. O ano da série sem vetos (1996, 1997) sai vazio.
- O número da mensagem vem às vezes com ponto de milhar (`2.114` ao lado de `2088` nos vetos de 2000); o raspe o tira e devolve o inteiro.
- As três situações repartem os vetos: `encerrados` (tramitação encerrada), `aposrcn` e `antesrcn` (em tramitação, posteriores e anteriores à Resolução 1/2013-CN).
- O veto total tem um dispositivo só, sem código. Os dispositivos não repetem os campos do veto, e os PDFs do resultado ficam fora.
- Os votos trazem nome, partido, UF e voto, sem o código do parlamentar. A votação por cédula traz só os votos do Senado, e o dispositivo ainda não votado vem com as duas listas vazias.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: normas federais

Três tabelas da API de Dados Abertos do Senado. O `id` da pesquisa é o `codigo` do detalhe:

```python
import raspe

senado = raspe.scraper("senado")

# A pesquisa, por tipo, número, ano ou dia da assinatura
leis = senado.normas(tipo="LEI", ano=2024)
senado.normas(data="2024-12-30")

# O detalhe, pelo código, pela URN ou por tipo/número/ano
detalhes = senado.normas_detalhes(codigo=leis["id"].tolist())
senado.normas_detalhes(identificacao="LEI/14133/2021")

# O catálogo de termos que indexa as normas
senado.termos(pesquisa="saude")
```

Regras da API (vistas em 24/12/2026):

- A pesquisa não pagina: devolve todas as normas de uma vez (2.773 em 1967). Sem número, ano nem dia, a API devolveria só o ano corrente, sem avisar, e por isso o raspe exige um deles. A API repete os atos internacionais com força de lei, e o raspe tira a repetição pelo `id`.
- A busca sem norma, o tipo inexistente e a norma inexistente no detalhe saem vazios, sem erro, também numa lista.
- O detalhe pelo caminho aceita o tipo com ou sem o sufixo (`LEI` ou `LEI-n`). A norma sem número vai por tipo, dia da assinatura e sequencial (`AILEI/20240715/0`).
- No detalhe, as publicações, as normas posteriores (`vides`) e anteriores (`edivs`) e os dispositivos citados (`disps`) vêm em listas de objetos. As listas de dentro desses itens ficam como a API as manda. A catalogação, a indexação e as classes vêm em listas de textos.
- O termo é procurado como palavra inteira, sem diferenciar maiúsculas nem acentos (`saude` acha SAUDE PUBLICA, `sau` não acha nada). Sem termo nem tipo, vem o catálogo inteiro (cerca de 2 MB).

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: emendas ao orçamento

Duas tabelas da API de Dados Abertos do Senado, sobre as emendas aos projetos de lei orçamentária (LOA, LDO e PPA):

```python
import raspe

senado = raspe.scraper("senado")

# Os lotes de emendas, um por autor e projeto
lotes = senado.orcamento_lotes()

# Os ofícios de apoio às emendas: todos, pelo protocolo de apresentação ou, sem protocolo, pelo código
oficios = senado.orcamento_oficios()
senado.orcamento_oficios(protocolo="CD261249149000")
senado.orcamento_oficios(codigo=1322)
```

Regras da API (vistas em 24/12/2026):

- As duas listas vêm inteiras, sem filtro nem paginação: 7.513 lotes (2,5 MB) e 1.558 ofícios (8,6 MB).
- O detalhe do ofício vai pelo protocolo de apresentação. Cerca de um em cada cinco ofícios não tem protocolo e vai pelo `id`, em `codigo`; o ofício com protocolo não sai pelo `id`. O protocolo ou código inexistente responde 404, e o raspe levanta `APIError`; numa lista, o que falta fica de fora, com um aviso.
- As emendas de cada ofício ficam numa lista de objetos, como a API as escreve. Parte delas vem só com tipo, favorecido e órgão, sem número nem autor. O favorecido quase sempre é pessoa jurídica, mas algumas emendas trazem um CPF no campo `cnpjFavorecido`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: notas taquigráficas e vídeos

Três tabelas da API de Dados Abertos do Senado, pela sessão plenária (`id_sessao`, o `codigo_sessao` de `senado.sessoes()`) ou pela reunião de comissão (`id_reuniao`, o `codigo` de `senado.reunioes()`):

```python
import raspe

senado = raspe.scraper("senado")

# O texto das notas, um quarto (trecho de cerca de 4 minutos) por linha, com as falas em lista
senado.notas_taquigraficas(id_sessao=597365)
senado.notas_taquigraficas(id_reuniao=[15066, 15014])

# Os trechos de vídeo, um por fala, com os endereços do vídeo e do áudio
senado.videos(id_reuniao=15014)

# Se a reunião tem notas (S ou N), com o endereço da página delas
senado.reunioes_notas(id_reuniao=[15061, 15032])
```

Regras da API (vistas em 24/12/2026):

- O encontro sem notas ou sem vídeo responde 404, igual ao código inexistente. Parte das sessões e reuniões recentes não tem um ou outro; nas sessões de 2015 vistas, há vídeo e não há notas. O raspe confere se a sessão ou a reunião existe (uma consulta a mais, só no 404): o encontro que existe sai sem linhas, e o código que não existe levanta `APIError` (numa lista, fica de fora, com um aviso).
- As notas repetem em cada quarto a data e o número do encontro e os dados da sessão (`dados_sessao_`) ou da reunião (`dados_reuniao_`). As falas do quarto (orador, papel e, na sessão, partido e UF) ficam numa lista de objetos, como a API as escreve.
- A reunião inexistente sai sem linhas em `senado.reunioes_notas()`, porque a API responde 200 sem corpo.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: gastos, benefícios e gabinetes dos senadores

Seis tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

senado = raspe.scraper("senado")

# As despesas da cota parlamentar (CEAPS) de um ano, uma por linha
ceaps = senado.ceaps(ano=2025)
ceaps = senado.ceaps(ano=2025, formato="csv")  # as mesmas despesas, pelo CSV da API

# O resumo anual dos recursos de um senador em exercício: cota, gastos fora dela, benefícios e pessoal
senado.recursos_utilizados(id_senador=5012, ano=2024)
senado.recursos_utilizados(id_senador=[5012, 5672])  # sem ano, o ano corrente

# Quem recebe auxílio-moradia ou ocupa imóvel funcional, e os escritórios de apoio nos estados
senado.auxilio_moradia()
senado.escritorios_apoio()

# O gabinete de cada senador em exercício: contato, chefe de gabinete, nascimento e mandato
senado.gabinetes()
senado.gabinetes(id_senador=[5012, 5672])
senado.gabinetes(formato="hal")  # a mesma lista, com os links de cada senador

# Quantos senadores, aposentados e pensões constam da folha de pagamento, por data
senado.quantitativos_senadores()
```

Regras da API (vistas em 24/12/2026):

- A CEAPS vem por ano, inteira: cerca de 24 mil despesas e 10 MB por ano recente. A série começa em 2008, que só traz o tipo de despesa e o valor. O ano sem despesas responde 404 sem corpo e sai vazio.
- A API publica a mesma consulta também em CSV, que `formato="csv"` escolhe. Na CEAPS, o CSV traz as mesmas despesas e os mesmos campos (as 23.937 de 2025) em 6,5 MB, com o valor em vírgula decimal, que o raspe converte. Nenhum CSV da API visto até aqui traz campo ou linha que o JSON não tenha: onde ele tem menos campos, as colunas que faltam saem nulas.
- O fornecedor pessoa física vem com o CPF mascarado pela API (`123.***.***-45`) e com o nome. O `detalhamento` às vezes nomeia passageiros e servidores.
- Os recursos utilizados só valem para senador em exercício. O código de outro senador responde 404 ("Senador não encontrado"), e o raspe levanta `APIError`; numa lista, o que falta fica de fora, com um aviso. As despesas da cota, os benefícios e o pessoal ficam em listas de objetos, como a API os escreve.
- O auxílio-moradia e os escritórios de apoio vêm inteiros e sem o código do senador: cruzam com as outras tabelas pelo nome.
- Os gabinetes são os dos 81 senadores em exercício. `formato="hal"` traz os mesmos senadores e campos e preenche as colunas `link_*`, com os endereços de cada um nesta API e na legislativa; só vale na lista completa. O código de quem não está em exercício responde 404 sem corpo, como o inexistente, e sai vazio, sem aviso.
- Os quantitativos vêm inteiros, com 13 datas, de quatro em quatro meses, de dezembro de 2017 a dezembro de 2021: a API não traz nada depois. Contam quem consta da folha, e não as cadeiras, e por isso os ocupados chegam a 90. O CSV (`formato="csv"`) é igual ao JSON.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: contratos, licitações e fornecedores

As listas de contratações da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `senado.contratos()` | contrato, acordo, credenciamento ou ata | `status`, `ano`, `numero`, `fornecedor`, `cnpj_cpf`, `sub_especie`, `objeto`, `mao_de_obra`, `obra_engenharia` |
| `senado.atas_registro_preco()` | ata de registro de preços | `status`, `ano`, `numero`, `fornecedor`, `cnpj_cpf`, `objeto`, `obra_engenharia` |
| `senado.notas_empenho()` | nota de empenho | os mesmos das atas |
| `senado.empresas_contratadas()` | empresa, com os contratos e as atas dela em lista | `nome`, `cnpj_cpf`, `status`, `mao_de_obra` |
| `senado.licitacoes()` | licitação, com os avisos e documentos em lista | `numero`, `objeto` |
| `senado.contratacoes_diretas()` | dispensa ou inexigibilidade, com o valor | `ano`, `vigentes` |
| `senado.licitacoes_convocacoes()` | chamamento, audiência pública ou manifestação de interesse | nenhum |
| `senado.licitacoes_credenciamentos()` | edital de credenciamento | nenhum |

```python
import raspe

senado = raspe.scraper("senado")

contratos = senado.contratos()  # de todas as situações, na coluna status
vigentes = senado.contratos(status="VIGENTE", sub_especie="CT")
notas = senado.notas_empenho(ano=2024, formato="csv")  # pelo CSV da API, com menos colunas
diretas = senado.contratacoes_diretas(ano=2024)

licitacoes = senado.licitacoes()
de_2024 = licitacoes[licitacoes["abertura"].str.startswith("2024")]
```

Regras da API (vistas em 24/12/2026):

- Sem situação, a API devolve só os 2.421 contratos vigentes e em renovação e omite os 6.109 encerrados. O raspe pede as três situações por padrão, uma consulta cada, e põe a situação na coluna `status`, que a API não traz na linha. Nas atas e notas de empenho, `status` é `VIGENTE` ou `ENCERRADO`, e o padrão pede as duas.
- Cada lista tem a sua numeração: o `id` 6433 é um acordo em `senado.contratos()` e uma ata de outra empresa em `senado.atas_registro_preco()`. As 713 atas estão também nos contratos (`sub_especie="RP"`), com o `id` mais 10.000.000: ao juntar as duas tabelas, tire a repetição. Quatro notas de empenho de 2008 e 2009 só estão nos contratos (`sub_especie="NE"`).
- O objeto diferencia maiúsculas, minúsculas e acentos (`medicamentos` acha, `MEDICAMENTOS` não). Nas atas e notas, escreva o `fornecedor` em maiúsculas; nos contratos e nas empresas, a API passa o termo para maiúsculas, e não acha os fornecedores cadastrados com minúsculas (80 dos 8.530 contratos, como os da UpToDate, Inc.): para não perdê-los, busque por `cnpj_cpf` ou filtre a tabela inteira. O `cnpj_cpf` vale com ou sem pontuação. O `ano` é o da numeração, e não o da assinatura.
- `senado.empresas_contratadas()` traz os fornecedores de contratos, cartas-contrato, atas e notas de empenho. Quem só tem acordo, convênio ou credenciamento não está na lista da API. A lista também omite algumas empresas, sem dizer quais (5 de 3.000, quase todas estrangeiras sem CNPJ), que às vezes aparecem numa busca por `nome`. O raspe avisa disso em toda busca, salvo a que acha a empresa pelo `cnpj_cpf`; confira a que faltar em `senado.contratos()`.
- O filtro de data das licitações não funciona na API (responde 404 a qualquer período), e o raspe não o oferece: as 2.786 licitações vêm inteiras, e o corte é pela coluna `abertura`.
- Em `senado.contratacoes_diretas()`, `id_contratacao` é o `id` do contrato ou o da nota de empenho, conforme o endereço em `links`. O raspe separa o valor, que a API manda em texto (`16.277,10 BRL`), em `valor` (número) e `moeda`: três das 2.129 contratações estão em dólar ou euro.
- `formato="csv"` vale nas cinco primeiras tabelas. As linhas são as mesmas; faltam colunas como o CNPJ, o processo e a modalidade nos contratos, atas e notas, e as listas nas empresas e licitações, que saem nulas.
- O fornecedor pessoa física vem com o CPF mascarado pela API (`123.***.***-45`) e com o nome.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: ex-senadores aposentados e pensionistas

Três tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

senado = raspe.scraper("senado")

# Os ex-senadores aposentados, com a remuneração
aposentados = senado.senadores_aposentados()
aposentados = senado.senadores_aposentados(formato="csv")  # as mesmas linhas, pelo CSV da API

# Os de um regime, com a data da aposentadoria: IPC (Instituto de Previdência dos Congressistas) ou
# PSSC (Plano de Seguridade Social dos Congressistas)
senado.senadores_aposentados_regime(regime="ipc")
senado.senadores_aposentados_regime(regime=["ipc", "pssc"])

# Os pensionistas de ex-senadores, pelo IPC
senado.senadores_pensionistas()
```

Regras da API (vistas em 24/12/2026):

- As listas vêm inteiras, sem filtro.
- A remuneração sai como número, em reais (a API manda o texto `30.416,22`). A API não diz o mês a que ela se refere nem se é bruta.
- As duas tabelas de aposentados não batem por um nome: a primeira traz 59 (37 do IPC e 22 do PSSC), e a por regime, 37 e 21. Os 58 desta estão na outra, com as mesmas datas; o que falta é um do PSSC, aposentado em 2018.
- As datas mudam de formato: AAAA-MM-DD em `senado.senadores_aposentados()`, DD/MM/AAAA nas outras duas.
- Dos 71 pensionistas, 70 têm `data_fim` `---` (sem data para acabar); `pd.to_datetime(df["data_fim"], format="%d/%m/%Y", errors="coerce")` deixa essas nulas. A lista não diz de qual ex-senador é a pensão, e a API não tem a do PSSC.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: cadastro de servidores

Nove tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

senado = raspe.scraper("senado")

# O cadastro de quem tem ou teve vínculo com o Senado: inteiro, filtrado ou por recorte
senado.servidores()
senado.servidores(situacao="ATIVO", vinculo="EFETIVO", cargo="ADVOGADO")
senado.servidores(recorte="ativos", formato="csv")

# Os ativos, com o dia da admissão, a jornada, o afastamento e a lotação na hierarquia
senado.servidores_ativos()

# Os aposentados, por vínculo ou por matrícula
senado.servidores_aposentados(vinculo=["efetivos", "comissionados"])
senado.servidores_aposentados(matricula_efetivo=38511)

# Os cedidos ao Senado e pelo Senado
senado.servidores_cedidos_ao_senado(grupo=["cedidos/para-senado", "cedidos/infraero-para-senado"])
senado.servidores_cedidos_pelo_senado()

# As exonerações, os pensionistas, as listas de cargos e lotações e os estagiários
senado.servidores_exonerados()
senado.servidores_pensionistas()
senado.servidores_referencias(tabela="lotacoes")
senado.estagiarios()
```

Regras da API (vistas em 24/12/2026):

- Cada lista vem inteira, sem paginação. O cadastro tem 23.129 registros (9,8 MB em JSON, 4,2 MB em CSV), entre ativos, aposentados e desligados, e inclui os parlamentares.
- Os recortes `ativos`, `inativos`, `comissionados` e `efetivos` são filtros prontos do cadastro. A API ignora os outros filtros neles, e o raspe recusa a combinação. `inativos` são os aposentados (a situação `APOSENTADO`; nenhum registro tem a situação `INATIVO`); `comissionados` e `efetivos` incluem os desligados. Um recorte de situação e um de vínculo na mesma lista repetem registros: tire a repetição por `sequencial`, que é único no cadastro.
- `cargo` casa o nome inteiro, e `lotacao`, a sigla. O filtro que não acha nada sai vazio.
- `formato="csv"` vale no cadastro e nos pensionistas, com os mesmos registros e valores do JSON. No cadastro, falta só o código da função.
- `senado.servidores_ativos()` não traz os parlamentares: são 6.613, contra 6.697 no recorte `ativos`.
- `cedidos/para-senado` (175) não inclui os da Infraero (53). `exercicio-provisorio` veio vazio, e o Swagger não descreve os campos dele: as colunas são as do cabeçalho do CSV que a API publica.
- As exonerações começam em 2022, e a mesma pessoa pode ter várias. A lista de cargos repete nomes, e a de lotações só tem parte das siglas do cadastro.
- As datas vêm em AAAA-MM-DD nos pensionistas e em DD/MM/AAAA nas demais tabelas.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: suprimento de fundos

Cinco tabelas da API de Dados Abertos Administrativos do Senado sobre o suprimento de fundos, o adiantamento a um servidor para despesas que não esperam a contratação normal. Todas pedem `ano`, um por vez:

```python
import raspe

senado = raspe.scraper("senado")

# Quem recebeu suprimento de fundos e os atos de concessão
senado.supridos(ano=2025)
senado.supridos_atos(ano=2025)

# Os empenhos dos atos
senado.supridos_empenhos(ano=2025)

# As compras: transações desde 2020, movimentações até 2019
compras = senado.supridos_transacoes(ano=2025)
total = compras.drop_duplicates("id")["valor"].sum()  # o valor se repete em cada objeto da transação
antigas = senado.supridos_movimentacoes(ano=2018)
total = antigas.drop_duplicates(["ano", "id"])["valor"].sum()  # o id se repete entre os anos

# Qualquer uma delas, pelo CSV da API
senado.supridos_transacoes(ano=2025, formato="csv")
```

Regras da API (vistas em 24/12/2026):

- A série começa em 2013. O ano fora dela sai vazio, como as transações até 2019 e as movimentações de 2020 em diante.
- `codigo_ato_concessao` liga as tabelas; `codigo_suprido`, nos atos, é o `codigo` dos supridos. `senado.supridos()` traz uma linha por ato, e quem recebeu vários se repete (198 linhas e 60 pessoas em 2025).
- As transações saem com uma linha por objeto comprado, e as movimentações, com uma por subtipo de despesa, como no CSV da API. Os campos da compra, inclusive o `valor`, se repetem nessas linhas. A transação sem objetos (três na série) fica com uma linha.
- **Subtipos trocados nas movimentações.** A API usa o mesmo código para movimentações diferentes (532 códigos, sempre com uma de 2018 e outra de 2014 a 2018) e dá às duas os subtipos de ambas: são 1.064 das 3.230 movimentações. O `valor` da movimentação não é afetado; as colunas `subtipo_*` são. Em três códigos, as duas são de 2018, e a API traz uma delas duas vezes e deixa a outra de fora: o total certo do ato é o `valor_total_movimentacoes` de `senado.supridos_atos()`. Para achar os códigos repetidos, baixe os anos de 2014 a 2018.
- Em 141 atos (140 de 2026), `empenhos` vem nulo mesmo com `valor_total_empenhos` maior que zero, e o ato também falta em `senado.supridos_empenhos()`. Quais são muda de um dia para o outro.
- O CSV traz as mesmas linhas, com menos colunas nas três primeiras tabelas: faltam o ato (nos supridos), as listas e a publicação no boletim (nos atos) e as datas (nos empenhos), que saem nulos.
- A API publica o CPF do fornecedor pessoa física sem máscara (em `inscricao` e, às vezes, no nome do microempreendedor), e o raspe não o altera.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: folha de pagamento e horas extras

```python
import raspe

senado = raspe.scraper("senado")

# A folha de um mês, uma linha por pessoa e tipo de folha (Normal ou Suplementar)
senado.remuneracoes(ano=2026, mes=11)
senado.remuneracoes(ano=2025, mes=list(range(1, 13)))  # o ano inteiro, uma consulta por mês
senado.remuneracoes(ano=2026, mes=11, formato="csv")   # as mesmas linhas, pelo CSV da API

# As horas extras pagas num mês, uma linha por servidor e mês de prestação, com os dias em lista
senado.horas_extras(ano=2026, mes=11)
```

Regras da API (vistas em 24/12/2026):

- As duas séries começam em janeiro de 2013. O mês sem dados sai vazio. `ano` e `mes` são obrigatórios, e só `mes` aceita lista.
- **A API não entrega a remuneração dos pensionistas.** A rota deles (`grupo="servidores/pensionistas"`) devolveu a folha dos servidores, idêntica, nos seis meses conferidos entre 2013 e 2026. O raspe devolve o que a API manda, com um aviso (`UserWarning`) enquanto a rota trouxer os campos que a documentação só prevê para os servidores.
- O `sequencial` da folha é estável de um mês para outro, mas não é o do cadastro de servidores: os dois só cruzam pelo nome. O `sequencial` das horas extras é o do cadastro.
- Os valores vêm como texto (`"11.018,24"`) e saem como número, com os descontos negativos. A `remuneracao_liquida` não inclui diárias, auxílios nem vantagens indenizatórias. Uma pessoa pode sair em mais de uma linha no mês, e a própria API repete uma linha.
- Nas horas extras, o CSV da API tem uma linha por dia; o raspe junta os dias de cada pagamento em `horas_extras`, e os dois formatos dão as mesmas linhas. O pagamento pode ser de horas de meses ou anos anteriores (`mes_ano_prestacao`).

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: quadros de pessoal e gestão

Oito tabelas com a situação do dia, sem filtro:

```python
import raspe

senado = raspe.scraper("senado")

senado.quantitativos_pessoal()              # efetivos, aposentados e pensões por padrão da carreira
senado.quantitativos_cargos_funcoes()       # cargos em comissão e funções por nível
senado.previsao_aposentadoria()             # servidores por mês em que adquirem o direito
senado.quadro_estabilidade()                # estáveis e não estáveis por cargo
senado.diretores_coordenadores()            # titular e substituto de cada setor
senado.quadro_cargos_efetivos()             # cargos ocupados e vagos por especialidade
senado.quadro_cargos_efetivos_categorias()  # os totais por categoria e o geral
senado.quadro_funcoes_comissionadas()       # funções ocupadas e livres por referência
```

Regras da API (vistas em 24/12/2026):

- Os dois quantitativos aceitam `formato="csv"`, com as mesmas linhas.
- Em `senado.quantitativos_pessoal()`, `vagos` e `total_ativo` são do `grupo` inteiro e se repetem em cada linha dele: não os some entre as linhas.
- Nos quadros que comparam duas datas (`_ant` e `_hoje`), a API não diz qual é a data anterior.
- Os diretores e coordenadores têm também a rota agrupada por setor superior, que `formato="agrupado"` escolhe: as linhas são as mesmas.
- Em `senado.quadro_cargos_efetivos_categorias()`, a última linha é o total geral, com `categoria` nula: tire-a antes de somar.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: detalhes das contratações, terceirizados e aprendizes

Dez tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

senado = raspe.scraper("senado")

# Por contratação: o tipo (contratos, atas_registro_preco ou notas_empenho) e o id, valor ou lista
senado.contratacoes_itens(id_contratacao=["contratos/9373", "notas_empenho/7593"])
senado.contratacoes_garantias(id_contratacao="contratos/9373")
pagamentos = senado.contratacoes_pagamentos(id_contratacao="contratos/3931")

# Por pagamento: a contratação e o id do pagamento
ids = (pagamentos["id_contratacao"] + "/" + pagamentos["id"].astype(str)).tolist()
senado.contratacoes_pagamentos_documentos(id_pagamento=ids[:3])
senado.contratacoes_pagamentos_empenhos(id_pagamento="contratos/3931/3862")

# Por contrato, ata e licitação
senado.contratos_aditivos(id_contrato=9373)
senado.atas_acionamentos(id_ata=423)
senado.licitacoes_detalhamentos(id_licitacao=202)
senado.licitacoes_detalhamentos(id_detalhamento="202/322")  # um só, com a licitação dele

# Terceirizados (todos ou de um contrato) e menores aprendizes
senado.terceirizados()
senado.terceirizados(id_contrato=9373, situacao="ATIVO", formato="csv")
senado.menores_aprendizes()
```

Regras da API (vistas em 24/12/2026):

- Contratos, atas e notas de empenho repetem números entre si, e por isso `id_contratacao` leva o tipo na frente. A lista de contratos da API inclui 114 atas com o id somado a 10.000.000: com esse id nada é encontrado, e o raspe levanta `ValidationError` com o id da ata, que se usa como `atas_registro_preco/<id>`.
- A contratação sem registros sai vazia, como o id inexistente: a API não distingue os dois.
- Só seis contratos têm pagamentos (2412, 3729, 3734, 3740, 3842 e 3931). O campo `documentos_fiscais` de cada pagamento traz os documentos da contratação inteira, iguais em todos; os de cada pagamento estão em `senado.contratacoes_pagamentos_documentos()`.
- `formato="csv"` traz as mesmas linhas. O CSV dos itens não tem a data de atualização, e o dos detalhamentos só traz o número da licitação. O CSV dos pagamentos vem só com o cabeçalho, mesmo nos seis contratos que os têm (visto em 25/12/2026): `senado.contratacoes_pagamentos()` sai vazio com um `UserWarning`, e o JSON, o padrão, traz os pagamentos.
- Em sete contratos (6244, 6245, 6246, 6446, 6447, 6448 e 7251), parte dos aditivos sai em duas linhas iguais, como a API as manda, com um `UserWarning` que cita os contratos. Tire a repetição com `drop_duplicates()` antes de somar, mas confira esses contratos em outra fonte: em seis deles a API tem dois registros do mesmo aditivo, com `id` e valor diferentes, e mostra um só, que muda de um dia para o outro (o aditivo 2 do 6245 veio com 57.240,00 em 24/12/2026 e sem valor em 25/12/2026).
- Os 3.278 terceirizados têm o CPF mascarado pela API, como os 89 aprendizes. O `id` do terceirizado é o do item do contrato, e se repete: não identifica a pessoa. `situacao` só vale com `id_contrato`, e todos vistos estão `Ativo`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### CAPES (Portal de Periódicos)

```python
import raspe

capes = raspe.scraper("capes")

df = capes.periodicos(pesquisa="natjus")
df.to_excel("artigos_capes.xlsx", index=False)

# Os filtros do portal cortam antes de baixar: 2 páginas em vez de 22 (visto em 27/12/2026)
df = capes.periodicos(
    pesquisa='"terrorismo de Estado"', idioma="português", ano_inicio=2015, ano_fim=2020
)
```

- Filtros: `idioma`, `tipo`, `ano_inicio`, `ano_fim`, `acesso_aberto`, `producao_nacional` e `revisado_por_pares`. Eles se somam. Tipo desconhecido é recusado antes do pedido, e idioma fora da lista do raspe vai ao portal com aviso, porque o portal responde vazio, sem dizer nada, ao valor que não conhece.
- A tabela não tem a coluna de idioma. O registro sem idioma no portal fica fora de qualquer `idioma` (menos de 0,1% da base em 28/12/2026).
- `acesso_aberto`, `producao_nacional` e `revisado_por_pares` aceitam `True` ou `False`. Uns 0,4% da base não têm a marca de produção nacional e ficam fora dos dois valores.

### CAPES: docentes da pós-graduação

Uma linha por vínculo entre docente e programa em cada ano, dos [dados abertos da CAPES](https://dadosabertos.capes.gov.br):

```python
capes = raspe.scraper("capes")

df = capes.docentes(ano_inicio=2016, ano_fim=2024, area_avaliacao="direito")
permanentes = df[df["ds_categoria_docente"] == "PERMANENTE"]
permanentes.groupby("an_base")["id_pessoa"].nunique()  # pessoas, e não vínculos
```

- **Filtros.** `ano_inicio` é obrigatório; sem `ano_fim`, vai até o último ano publicado (2024, em dezembro de 2026). `area_avaliacao` aceita parte do nome; `instituicao`, a sigla inteira ou palavras seguidas do nome; `uf`, a do programa; `categoria`, `"permanente"`, `"colaborador"` ou `"visitante"`.
- **Vínculos e pessoas.** Quem atua em dois programas aparece em duas linhas. Para contar pessoas, use `id_pessoa`.
- **De 2004 a 2012** a CAPES publica um arquivo só, com outras colunas. O raspador não o lê.
- **Cache.** Cada ano tem de 37 a 52 MB, baixados na primeira busca e guardados em `~/.cache/raspe`; para usar outra pasta, `raspe.scraper("capes", pasta_cache="...")`. O arquivo só é baixado de novo quando a data dele muda no catálogo.
- **Dados pessoais.** A tabela traz nome, ano de nascimento e nacionalidade dos docentes. O CPF mascarado e o número do passaporte, que vêm no arquivo da CAPES, são retirados antes de ele entrar no cache.

### INPI: patentes e marcas

Os microdados do INPI (BADEPI) saem uma vez por ano. Cada tabela é um método, e `no_pedido` liga umas às outras:

| Patentes | Marcas | O que traz | Filtros, além de `no_pedido` |
|---|---|---|---|
| `inpi.patentes()` | `inpi.marcas()` | Um pedido por linha: título, ano e datas | `ano_inicio`, `ano_fim`, `titulo` |
| `inpi.patentes_depositantes()` | `inpi.marcas_depositantes()` | Nome, domicílio e CNPJ | `nome`, `uf` |
| `inpi.patentes_inventores()` | | Nome e domicílio | `nome`, `uf` |
| `inpi.patentes_despachos()` | `inpi.marcas_despachos()` | Código, data e número da RPI | `codigo_despacho`, `data_inicio`, `data_fim` |
| `inpi.patentes_ipc()` | `inpi.marcas_classes()` | Classificação (IPC ou Nice) | `ipc` ou `classe_nice` |
| `inpi.patentes_pct()` | | Pedido e publicação internacionais, só da numeração de 2012 em diante | |
| `inpi.patentes_prioridades()` | | Número e país do pedido de origem, só da numeração de 2012 em diante | |

```python
inpi = raspe.scraper("inpi")

# Depósitos de patente por ano
pedidos = inpi.patentes(ano_inicio=2010, ano_fim=2013)
pedidos["ano"].value_counts()

# As marcas de um depositante: a lista de pedidos é lida de uma vez
clube = inpi.marcas_depositantes(nome="sociedade esportiva palmeiras")
marcas = inpi.marcas(no_pedido=clube["no_pedido"].tolist())
```

- **Só pedidos de 2000 em diante.** A contagem de depósitos por ano sai certa. O número de concessões por ano e o tempo até a concessão saem **menores que os reais**, sobretudo nos primeiros anos, porque faltam os pedidos feitos antes de 2000. Em 2010, a base tem 3.073 concessões, e um artigo que usou a estatística do INPI conta 3.609. A busca por `codigo_despacho="16.1"`, a concessão, avisa disso.
- **Filtro.** As tabelas têm até milhões de linhas, e a busca pede ao menos um filtro. As de PCT e de prioridades dispensam.
- **Número do pedido.** A base o traz sem `BR`, espaços nem dígito verificador: `102012000290`, `PI0300001`. O filtro aceita também o número impresso, `BR 10 2012 000290 3`.
- **Cache.** A primeira busca baixa só a tabela pedida, de 3 a 146 MB, e a guarda em `~/.cache/raspe`; para usar outra pasta, `raspe.scraper("inpi", pasta_cache="...")`. A página do INPI é conferida uma vez por dia, e a tabela só é baixada de novo quando a versão da base ou o endereço muda. Se o INPI corrigir o arquivo sem mudar nenhum dos dois, apague a pasta `inpi` do cache.
- **Dados pessoais.** As tabelas de depositantes e inventores trazem o nome de pessoas físicas. O CPF, que o INPI publica mascarado, é retirado antes de o arquivo entrar no cache; fica só o CNPJ. O que a razão social de empresário individual traz vira `[CPF omitido]`.
- **Ainda fora.** Desenhos industriais, contratos, programas de computador, indicações geográficas, topografias e a base de PI e gênero.

### Anatel: resoluções

`anatel.normas()` lê o índice de resoluções que a Anatel publica nos dados abertos, e `anatel.normas_textos()`, a página de cada resolução:

```python
anatel = raspe.scraper("anatel")

vigentes = anatel.normas(situacao="Vigente")
anatel.normas(pesquisa="satélite", ano=2021)  # também numero=717 e tema="Gestão Interna"

# Texto e alterações: um pedido por resolução
textos = anatel.normas_textos(url=vigentes["url"].tolist())
alteradas = textos[textos["alterada_por"].str.len() > 0]
```

- **Situação.** A Anatel só informa `Vigente` ou `Revogada`, com o número da resolução que revogou e a data. A **resolução alterada consta como `Vigente`**. Para achá-la, use `alterada_por`, de `anatel.normas_textos()`, que o raspe lê das notas do texto, como "(Redação dada pela Resolução nº 718, de 07 de fevereiro de 2020)". Alteração sem nota, ou feita por acórdão ou outro ato, fica de fora.
- **Texto.** `texto` traz tudo o que a página mostra, inclusive os dispositivos revogados e as redações anteriores, que ela risca. `texto_sem_riscados` tira esses trechos: na resolução vigente, é a redação em vigor; na revogada, que a Anatel risca inteira, quase nada sobra.
- **Busca.** `pesquisa` procura no título, na ementa, no tema e nas palavras-chave, e não no texto da norma. Todas as palavras precisam aparecer; entre aspas, vale o trecho exato. Também aceita `OR`, `NOT` (ou `-termo`) e parênteses.
- **O que há no índice** (28/12/2026). 774 resoluções de 1997 a 2026, 85 delas vigentes. Faltam 24 números entre 1 e 794, sem explicação da Anatel. Súmulas, portarias, atos e resoluções internas ficam de fora.
- **Cache.** O índice tem 1 MB e fica em `~/.cache/raspe`; para usar outra pasta, `raspe.scraper("anatel", pasta_cache="...")`. Ele é conferido no portal no máximo a cada quatro horas e só é baixado de novo se mudou.

### BDTD (teses e dissertações)

`bdtd.teses()` consulta a [Biblioteca Digital Brasileira de Teses e Dissertações](https://bdtd.ibict.br), do IBICT, com mais de um milhão de trabalhos.

```python
import raspe

bdtd = raspe.scraper("bdtd")

df = bdtd.teses(pesquisa='"ensino jurídico"', campo="titulo", ano_inicio=2004, ano_fim=2014)
df = bdtd.teses(pesquisa="pretuguês", tipo="tese")
```

- A busca lê os metadados (título, resumo, assunto, autor), e não o texto do trabalho. Quem espera o resultado do Google Acadêmico acha menos. O PDF fica no repositório de cada universidade, no endereço da coluna `link`.
- `campo` diz onde procurar: `todos` (o padrão), `titulo`, `autor` ou `assunto`. Dá para buscar também só por `tipo` e período.
- Palavras soltas têm de aparecer todas; aspas buscam a expressão exata, e `OR` aceita qualquer uma. Aspas ou parênteses que não fecham são recusados.
- O mesmo trabalho pode sair em mais de uma linha, com `id` diferente, quando mais de um repositório o informa: foram nove pares nos 147 trabalhos com "ensino jurídico" no título. Para contar trabalhos, compare título e autor; o ano pode mudar de um repositório para o outro.
- `orientador`, `coorientador` e `programa` só vêm quando o repositório os informa: em 100 trabalhos sobre ensino jurídico, 72 tinham o orientador e 36, o programa.

### Revistas em OJS

`ojs.artigos()` busca artigos em revistas que usam o Open Journal Systems (OJS), como boa parte das revistas jurídicas brasileiras. Informe o endereço da página inicial da revista:

```python
ojs = raspe.scraper("ojs")
rbccrim = "https://publicacoes.ibccrim.org.br/index.php/RBCCRIM"

df = ojs.artigos(revista=rbccrim, pesquisa="tráfico", data_inicio="2000-01-01", data_fim="2019-12-31")
df = ojs.artigos(revista=rbccrim, pesquisa='trafic* OR "lei de drogas"')
df = ojs.artigos(revista=rbccrim)  # a revista inteira
```

- **Coleta.** A primeira busca baixa os metadados da revista inteira pelo OAI-PMH, 100 artigos por pedido (a revista da Faculdade de Direito da USP, com 2,6 mil, levou quatro minutos). As buscas seguintes, com o mesmo `ojs`, usam o que já veio. Crie outro objeto (`raspe.scraper("ojs")`) para atualizar.
- **Onde a busca procura.** No título, no resumo e nas palavras-chave, em todos os idiomas, e **não no texto do artigo**. Artigo antigo sem resumo cadastrado só aparece pelo título. Na RBCCRIM, "tráfico" de 2000 a 2019 deu 47 artigos, contra 48 na busca do site.
- **Como escrever a busca.** Acentos e maiúsculas não contam. As palavras são inteiras (`tráfico` não acha "traficante"; `trafic*` acha), e as soltas têm de aparecer todas. Valem `AND`, `OR`, `NOT`, `-`, aspas e parênteses.
- **Data.** O período filtra `data`, a de publicação no site. Quando a revista pôs números antigos no ar depois, essa data pode ser anos posterior à edição. O raspe avisa quando os anos de `data` e de `ano_edicao` discordam sobre o período; para filtrar pela edição, busque sem período e use `ano_edicao`.
- **PDF.** A coluna `pdf` traz o endereço; o arquivo não é baixado.
- **Registro com defeito.** Quando o servidor da revista falha numa página, o raspe divide a coleta até cercar os registros com defeito, traz os demais e avisa do que faltou. Com mais de dez defeitos, para com erro.
- **Sites.** Testado em nove revistas com OJS 3.3, 3.4 e 3.5; nenhuma com OJS 2. O raspador lê o `robots.txt` do site e para com erro se ele vedar a coleta. A revista que desligou o OAI-PMH ou bloqueia robôs também dá erro.

### CARF (Conselho Administrativo de Recursos Fiscais)

`carf.acordaos()` consulta a [pesquisa de acórdãos do CARF](https://acordaos.economia.gov.br), que inclui os antigos Conselhos de Contribuintes e a Câmara Superior de Recursos Fiscais. `carf.inteiro_teor()` baixa os PDFs.

```python
from pathlib import Path

import raspe

carf = raspe.scraper("carf")

df = carf.acordaos(pesquisa='"stock options"', data_fim="2023-04-20")
df = carf.acordaos(pesquisa='"stock options" OR "opção de compra de ações"', relator="Maria Helena Cotta Cardozo")

# O inteiro teor, um pedido por acórdão
pdfs = carf.inteiro_teor(arquivo_pdf=list(df["arquivo_pdf"].dropna()))
for pdf in pdfs.dropna().itertuples():
    Path(pdf.arquivo_pdf).write_bytes(pdf.conteudo)
```

`pesquisa` procura no inteiro teor e na ementa, com os operadores do portal: `"frase exata"`, `-termo` (tira), `termo*` (começo da palavra), `(a OR b) c`. Palavras soltas têm de aparecer todas: `stock options` é o mesmo que `stock AND options`. O `OR` só vale em maiúsculas: em minúsculas, é mais uma palavra que o acórdão precisa ter. Com os dois na mesma busca, o `AND` vale antes: `stock options OR drawback` é o mesmo que `(stock AND options) OR drawback`. As aspas curvas (`“ ”`) valem como retas. Aspas ou parênteses que não fecham e operador sem termo levantam `ValidationError`, porque o portal os descarta sem avisar.

Os filtros de data deixam de fora os acórdãos que o portal cadastrou sem a data: em dezembro de 2026, 8% da base não tinha data de publicação válida, e 6%, data de sessão. Um aviso lembra disso. Para achá-los, busque sem o filtro de data e veja as linhas com `data_publicacao` ou `data_sessao` nula ou de um ano impossível (há sessões de 2998).

Os filtros:

- `data_inicio` e `data_fim`: data de publicação; `data_sessao_inicio` e `data_sessao_fim`: data do julgamento. Há também `ano_publicacao`, `mes_publicacao` (AAAAMM) e `ano_sessao`.
- `processo`, `acordao`, `secao`, `texto_decisao` (palavras do texto da decisão, com os operadores de `pesquisa`).
- `camara`, `turma` e `relator`: o nome inteiro, sem diferenciar maiúsculas nem acentos. O portal grava o mesmo nome em várias grafias, e o raspador busca todas. O nome que o portal não tem levanta `ValidationError`, com os parecidos.

O portal entrega até 20 mil acórdãos por busca, e um aviso diz quando ela passa disso. Para volumes grandes, `exportacao=True` traz até 100 mil num pedido só (acima disso, o portal recusa), com duas diferenças: exige `data_sessao_inicio` e `data_sessao_fim`, deixando de fora os acórdãos sem data de sessão no período, e não traz `id`, `arquivo_pdf` nem `url_pdf`, sem os quais não há como baixar o PDF.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### IBAMA (autos de infração)

`ibama.autos()` consulta a camada de dados abertos do [PAMGIA](https://pamgia.ibama.gov.br), com mais de 700 mil autos desde 1977, atualizada todo dia. Vem o registro de cada auto, com o número do processo; os documentos do processo não são publicados ali.

```python
import raspe

ibama = raspe.scraper("ibama")

df = ibama.autos(pesquisa="carvão", uf="BA", data_inicio="2024-01-01")
df = ibama.autos(municipio="Canavieiras", uf="BA")
df = ibama.autos(processo="02006.000665/2018-00")

# A base inteira: cerca de 360 pedidos
tudo = ibama.autos(base_inteira=True)
```

Os filtros:

- `pesquisa`: um trecho da descrição do auto, sem diferenciar maiúsculas. Escreva os acentos: `vegetação` acha também `VEGETACAO`, mas `vegetacao` não acha `vegetação`. Várias palavras são procuradas juntas, nessa ordem.
- `data_inicio` e `data_fim`: a data do auto.
- `uf`, `municipio` (o nome inteiro, com ou sem acentos), `auto`, `processo`, `tipo_infracao`, `tipo_pessoa` (`PF` ou `PJ`) e `cancelado`. O filtro de `tipo_infracao` deixa de fora os autos sem tipo, cerca de 40% da base.

A busca sem filtro é recusada, a não ser com `base_inteira=True`; `tipo_pessoa` e `cancelado` não bastam sozinhos. Em 30/12/2026, os 12.311 autos de 2024 levaram 12 segundos e ocuparam 30 MB de memória; nesse ritmo, a base inteira leva cerca de 12 minutos e ocupa perto de 2 GB. Com pouca memória, colete por período.

**Dados pessoais.** O IBAMA publica o nome e o CPF dos autuados. O raspe tira os das pessoas físicas, e os dos autuados que a base não diz se são pessoa ou empresa, antes de gravar qualquer arquivo; o nome e o CNPJ de empresas vêm. Na descrição, o nome do autuado pessoa física vira `[nome omitido]`, e os CPFs, `[CPF omitido]`, mas o texto é livre e pode citar outras pessoas. Confira antes de publicar.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Banco Central: taxas de juros por instituição financeira

O Banco Central publica a taxa média de juros que cada instituição cobrou em cada modalidade de crédito. `bcb.juros_diarios()` traz as taxas em janelas de cinco dias úteis, desde 2012, e `bcb.juros_mensais()`, as do financiamento imobiliário, que só tem taxa mensal:

```python
bcb = raspe.scraper("bcb")

modalidades = bcb.juros_modalidades(tipo_modalidade="D")  # os códigos

# Rotativo do cartão de crédito no Digio e no Banco do Brasil
df = bcb.juros_diarios(
    codigo_modalidade="204101",
    cnpj8=["27098060", "00000000"],
    data_inicio="2024-01-01",
    data_fim="2024-12-31",
)

imobiliario = bcb.juros_mensais(data_inicio="2024-01-01", data_fim="2024-12-31")
```

| Parâmetro | Tabelas | O que filtra |
|-----------|---------|--------------|
| `data_inicio`, `data_fim` | todas, menos as modalidades | o primeiro dia da janela; nas mensais, os meses das duas datas entram inteiros; nos períodos, o mês conta pelo dia 1 |
| `codigo_modalidade` | diárias | código da modalidade, ou lista de códigos |
| `modalidade` | mensais | nome da modalidade de financiamento imobiliário, ou lista |
| `codigo_segmento` | diárias e modalidades | `"1"` para pessoa física, `"2"` para pessoa jurídica |
| `cnpj8` | diárias e mensais | os 8 primeiros dígitos do CNPJ da instituição, com os zeros à esquerda, ou lista |
| `instituicao_financeira` | diárias e mensais | nome da instituição ou parte dele, ou lista |
| `tipo_modalidade` | modalidades e períodos | `"D"` para as diárias, `"M"` para as mensais |

Regras que mudam o resultado:

- **As janelas se sobrepõem.** Há uma janela para cada dia útil, e cada uma cobre cinco. Para uma série sem sobreposição, escolha uma janela a cada cinco (as datas estão em `bcb.juros_periodos()`).
- **O nome da instituição é o atual**, também nas taxas antigas. Prefira o `cnpj8`. Na busca pelo nome, os acentos contam: `"ITAÚ"` não acha `BCO ITAUCARD`.
- **As taxas diárias pedem a modalidade, a instituição ou `data_inicio`**, porque a base inteira tem milhões de linhas. Um trimestre com todas as modalidades tem cerca de 48 mil.
- A lista de códigos, de CNPJs ou de nomes vai numa consulta só. Quando o endereço ficaria longo demais (cerca de 200 CNPJs ou 100 nomes), ela vai em partes, e as linhas saem em ordem de data dentro de cada parte, não no conjunto.

### Banco Central: sanções e supervisão

As penalidades dos processos administrativos sancionadores, as instituições em regime de resolução e os pedidos de autorização para funcionar:

```python
bcb = raspe.scraper("bcb")

df = bcb.penalidades(data_inicio="2024-01-01", data_fim="2024-12-31")
caixa = bcb.penalidades(cpf_cnpj="00.360.305/0001-04")

inabilitados = bcb.inabilitados()        # inabilitações em cumprimento
proibidos = bcb.proibidos()              # proibições de atuar em cumprimento
multas = bcb.multas(ano=2024)            # totais por fundamento legal e infração
liquidacoes = bcb.regimes_resolucao()    # regimes em curso hoje

pedidos = bcb.processos_autorizacao(mes=["2026-10", "2026-11"])
situacao = bcb.processos_autorizacao_situacao(numero_pe=[319847, 319470])
```

| Parâmetro | Tabelas | O que filtra |
|-----------|---------|--------------|
| `data_inicio`, `data_fim` | penalidades | o dia da decisão de 1ª instância |
| `nome` | penalidades, inabilitados e proibidos | nome da pessoa ou da empresa, ou parte dele, ou lista |
| `cpf_cnpj` | penalidades e proibidos | CNPJ ou CPF completo, com ou sem pontuação, ou lista |
| `cpf` | inabilitados | CPF completo, com ou sem pontuação, ou lista |
| `pas` | penalidades, inabilitados e proibidos | número do processo administrativo sancionador, ou lista |
| `ano` | multas | ano da multa, desde 2020 |
| `mes` | processos de autorização | obrigatório: mês em `YYYY-MM` ou `MM/YYYY`, ou lista |
| `numero_pe` | situação do processo de autorização | obrigatório: número do processo, ou lista |

Regras que mudam o resultado:

- **O CPF vem mascarado**, só com os seis dígitos do meio (`***.220.888-**`), e a busca por CPF compara só esses seis. Pessoas diferentes podem ter os mesmos: confira o nome.
- **Uma pessoa pode ter várias linhas no mesmo processo**, uma por penalidade. Para contar pessoas ou processos, tire as repetições antes. A base de penalidades inteira (cerca de 17 mil linhas) vem num pedido só.
- **`NÃO HOUVE PENALIDADE` também é linha** de `bcb.penalidades()`: olhe o tipo de penalidade nas duas instâncias antes de contar sanções.
- **`bcb.inabilitados()`, `bcb.proibidos()` e `bcb.regimes_resolucao()` são a lista do dia da coleta.** O que já terminou não aparece, e, no caso dos regimes, a API não guarda o histórico.
- **A busca de sanção sem resultado é confirmada** com mais dois pedidos, porque o serviço já respondeu vazio, por instantes, a quem tinha penalidade: um de uma linha, para ver se a lista tem dados, e a busca de novo. Se a lista inteira vier vazia, sai `APIError`, também em `bcb.regimes_resolucao()`. Em `bcb.proibidos()`, que tem poucas linhas e pode esvaziar de fato, sai um aviso.
- **O mês ainda não publicado** vem vazio em `bcb.processos_autorizacao()`.
- A lista de `mes` ou de `numero_pe` faz uma consulta por item; a dos demais filtros vai numa consulta só, ou em partes, se for muito longa.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Banco Central: tarifas bancárias e ouvidorias

As tarifas que cada instituição cobra de pessoas físicas (`pessoa="F"`) e jurídicas (`"J"`), e o contato e o ranking das ouvidorias:

```python
bcb = raspe.scraper("bcb")

df = bcb.tarifas(cnpj8="00360305", pessoa="F")                        # todas as tarifas de uma instituição
cadastro = bcb.tarifas_por_servico(codigo_servico="1101")             # um serviço em todas as instituições
privados = bcb.tarifas_valores(codigo_grupo="01", pessoa="F")         # menor, maior e média por serviço

servicos = bcb.tarifas_servicos()                                     # os códigos dos serviços
grupos = bcb.tarifas_grupos()                                         # os códigos dos grupos
bancos = bcb.tarifas_grupos_instituicoes(codigo_grupo="01")           # as instituições de um grupo

ouvidorias = bcb.ouvidorias()                                         # ouvidor, telefone e página
ranking = bcb.ouvidorias_ranking(ano=2021, periodo=[1, 2, 3, 4])      # trimestres de 2021
```

| Parâmetro | Tabelas | O que filtra |
|-----------|---------|--------------|
| `cnpj8` | tarifas e ouvidorias | raiz do CNPJ (8 dígitos, com os zeros à esquerda), ou lista; obrigatório em `bcb.tarifas()` |
| `pessoa` | tarifas e valores | obrigatório: `F` ou `J` |
| `codigo_servico` | tarifas por serviço | obrigatório: código de 4 dígitos, ou lista |
| `codigo_grupo` | valores, instituições do grupo e tarifas por serviço | código de 2 dígitos; aceita lista nas duas primeiras, em que é obrigatório; na última, o padrão é `15` (todas) |
| `nome` | ouvidorias | nome da instituição, ou parte dele, ou lista |
| `ano`, `periodo`, `tipo_periodo` | ranking | ano (2017 a 2021), trimestre (ou lista) e, só no primeiro semestre de 2017, `tipo_periodo="S"` |

Regras que mudam o resultado:

- **As tarifas são as do dia da coleta.** A API não guarda as anteriores: `data_vigencia` diz desde quando o valor vale.
- **Tarifa 0 com periodicidade `-` é valor não informado**, e não serviço gratuito. O menor valor e a média de `bcb.tarifas_valores()` contam essas instituições como 0, e a média vem nula na tarifa que não é por evento, em que o Banco Central não a calcula. Para uma média só das que informam, use `bcb.tarifas_por_servico()` e tire essas linhas.
- **Há valores como 99999,99**, que puxam a média para cima: confira a distribuição antes de usá-la.
- **O código terminado em `00`** em `bcb.tarifas_servicos()` (`0100`, Cadastro) é o título de um conjunto de serviços e não tem tarifa.
- **Nota 0 no ranking** aparece em ouvidorias com poucas respostas (no fim de 2021, até 47), quase sempre com nota de prazo e tempo médio também 0: não a leia como a pior nota.
- **Código ou CNPJ que não existe** vem vazio, sem erro. Em `bcb.ouvidorias()`, a busca vazia é confirmada com mais dois pedidos, como a das sanções; se uma lista inteira vier vazia, sai `APIError`.
- A lista de `nome` ou de `cnpj8` em `bcb.ouvidorias()` vai numa consulta só; as demais listas fazem uma consulta por item.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Banco Central: cadastro das instituições

Quem funciona hoje, quem funcionava numa data e onde cada instituição atende:

```python
bcb = raspe.scraper("bcb")

instituicoes = bcb.instituicoes()                                        # todas as que funcionam hoje
bancos = bcb.instituicoes(tipo="BancoComMultCE", uf="SP")
dominios = bcb.instituicoes_dominios()                                   # sites verificados e o titular do registro

entidades = bcb.entidades(data="2026-11-30")                             # a situação de cada entidade no dia
historico = bcb.entidades(data=["2020-12-31", "2026-11-30"], cnpj8="00000000")
coop = bcb.entidades_cooperativas(data="2026-11-30")
situacoes = bcb.entidades_referencias(tabela="TipoSituacaoPessoaJuridica")

agencias = bcb.agencias(municipio_ibge="3550308")
postos = bcb.postos_atendimento(uf="AC")
eletronicos = bcb.postos_eletronicos(uf="AC")
filiais = bcb.consorcios_filiais()
correspondentes = bcb.correspondentes(cnpj_contratante="00360305", uf="AC")
baas = bcb.tomadores_baas()                                              # banking as a service
```

| Parâmetro | Tabelas | O que filtra |
|-----------|---------|--------------|
| `data` | entidades e cooperativas do histórico | obrigatório: o dia, ou lista |
| `cnpj8`, `nome` | todas, menos domínios, tomadores, correspondentes e códigos | raiz do CNPJ (8 dígitos) e nome da instituição, ou parte dele, ou lista |
| `uf`, `municipio_ibge` | sedes, agências, postos, filiais e correspondentes | sigla do estado e código do município no IBGE (7 dígitos), ou lista |
| `cnpj_contratante`, `cnpj_correspondente` | correspondentes | raiz do CNPJ da instituição e do correspondente, ou lista |
| `tipo` | instituições | `BancoComMultCE` (bancos e Caixa), `Sociedades` (financeiras, corretoras, instituições de pagamento e outras), `Consorcios` ou `Cooperativas`, ou lista; sem ele, as quatro |
| `tabela` | códigos das entidades | obrigatório: nome da tabela na API, ou lista |

Regras que mudam o resultado:

- **Só `bcb.entidades()` e `bcb.entidades_cooperativas()` têm histórico.** As demais são a lista do dia da coleta, ou de um dia antes (a coluna `posicao`).
- **`bcb.entidades()` inclui as já encerradas**, mais da metade das linhas: filtre `descricao_tipo_situacao_pessoa_juridica` antes de contar. Há linhas com `Falta de integridade referencial na fonte`, texto do próprio Banco Central.
- **O CPF no nome sai mascarado** em `bcb.correspondentes()` e `bcb.tomadores_baas()`. A API publica o CPF completo na razão social de microempreendedores individuais (cerca de 12,9 mil linhas de correspondentes); aqui ele vira `***.456.789-**`. O CNPJ continua na linha.
- **Cada linha de `bcb.correspondentes()` é um ponto por instituição contratante**: o mesmo correspondente aparece uma vez para cada banco. A lista inteira tem mais de 200 mil linhas (73 MB) e vem num pedido só; filtre se não precisar dela toda.
- **Os postos têm linhas repetidas na própria API**, que ficam no resultado.
- **`bcb.instituicoes_dominios()` e `bcb.tomadores_baas()` não têm filtro**: a API recusa qualquer um. Instituição sem domínio verificado também é linha.
- **A busca vazia é confirmada** com mais dois pedidos nas listas do dia; no histórico e nos códigos de uma data sem dados, o vazio vem direto.
- A lista de `data`, de `tipo` ou de `tabela` faz uma consulta por item; a dos demais filtros vai numa consulta só.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### CFM (Conselho Federal de Medicina)

Normas do CFM e dos Conselhos Regionais de Medicina (CRMs): resoluções, pareceres, emendas, normas e decisões.

```python
import raspe

cfm = raspe.scraper("cfm")

df = cfm.normas(pesquisa="doença rara", uf="SP")
df.to_excel("normas_cfm.xlsx", index=False)
```

Além de `pesquisa`, o CFM aceita `uf` (UF do CRM, ou `BR` para o próprio CFM; vazio busca em todos), `revogada` (`S` revogada, `N` em
vigor, `U` suspensa; vazio não filtra), `numero` e `ano`.

---

## 🌐 Raspadores com Navegador (ANS, ANVISA, SaudeLegis)

Algumas fontes possuem proteção anti-bot (Cloudflare) e requerem automação de navegador. Para usar esses raspadores, instale as dependências extras:

### Instalação

```bash
# Instalar o raspe com suporte a navegador
pip install "raspe[browser] @ git+https://github.com/bdcdo/raspe.git"

# Instalar o navegador Chromium (necessário apenas uma vez)
python -m playwright install chromium
```

### Exemplo: ANS (Agência Nacional de Saúde Suplementar)

```python
import raspe

ans = raspe.scraper("ans")

# Buscar atos normativos sobre doenças raras
df = ans.normas(pesquisa="doença rara")
df.to_excel("atos_ans.xlsx", index=False)
```

### Exemplo: ANVISA (Agência de Vigilância Sanitária)

```python
import raspe

anvisa = raspe.scraper("anvisa")

# Buscar atos normativos sobre medicamentos
df = anvisa.normas(pesquisa="medicamento órfão")
df.to_excel("atos_anvisa.xlsx", index=False)
```

### Exemplo: SaudeLegis (Ministério da Saúde)

```python
import raspe

saudelegis = raspe.scraper("saudelegis")

# Buscar normas sanitárias
df = saudelegis.normas(pesquisa="doença rara")
df.to_excel("normas_saude.xlsx", index=False)
```

### Dados retornados (ANS/ANVISA)

As colunas estão em [`docs/colunas.md`](docs/colunas.md#raspeans-e-raspeanvisa).

### Limite de páginas

Cada página leva alguns segundos para abrir, e uma busca genérica pode ter centenas delas. A coleta para no limite padrão de cada fonte ([tabela de opções](#escolhendo-a-fonte-pelo-nome)). A opção `max_paginas` muda esse limite, para uma coleta de teste ou para ir além dele:

```python
# Só as duas primeiras páginas
df = raspe.scraper("anvisa", max_paginas=2).normas(pesquisa="medicamento")
```

Quando a busca tem mais páginas do que o limite, um `UserWarning` diz quantas são e que o resultado ficou incompleto.

### Modo visual (debug)

Se precisar visualizar o navegador durante a coleta (útil para debug):

```python
# Executa com navegador visível
df = raspe.scraper("ans", headless=False).normas(pesquisa="doença rara")
```

---

## 📰 Folha de São Paulo

O raspador da Folha de São Paulo permite buscar notícias por termo de pesquisa, filtrar por tipo de conteúdo e período.

### Exemplo de uso

```python
import raspe

# Criar o objeto da fonte
folha = raspe.scraper("folha")

# Busca simples
dados = folha.noticias(pesquisa="educação")

# Busca com filtros
dados = folha.noticias(
    pesquisa="reforma tributária",
    site="online",  # 'todos', 'online' ou 'jornal'
    data_inicio="2024-01-01",
    data_fim="2024-12-31"
)

# Salvar resultados
dados.to_excel("noticias_folha.xlsx", index=False)
```

### Parâmetros disponíveis

| Parâmetro | Descrição | Valores |
|-----------|-----------|---------|
| `pesquisa` | Termo de busca | Texto livre |
| `site` | Tipo de conteúdo | `'todos'` (padrão), `'online'`, `'jornal'` |
| `data_inicio` | Data inicial | `YYYY-MM-DD`, `DD/MM/YYYY` ou `YYYYMMDD` |
| `data_fim` | Data final | `YYYY-MM-DD`, `DD/MM/YYYY` ou `YYYYMMDD` |

### Dados retornados

As colunas estão em [`docs/colunas.md`](docs/colunas.md#raspefolha).

---

## 🗽 New York Times (NYT)

O raspador do New York Times utiliza a **API oficial** do jornal, que requer uma chave de acesso gratuita.

### Obtendo sua API Key

1. Acesse [developer.nytimes.com/get-started](https://developer.nytimes.com/get-started)
2. Crie uma conta gratuita
3. Crie um novo "App" e ative a "Article Search API"
4. Copie sua API key

### Exemplo de uso

```python
import raspe

# Criar o objeto da fonte com sua API key
nyt = raspe.scraper("nyt", api_key="sua-api-key-aqui")

# Busca simples
dados = nyt.noticias(pesquisa="climate change", ano=2024)

# Busca com intervalo de datas
dados = nyt.noticias(
    pesquisa="Brazil",
    data_inicio="2024-01-01",
    data_fim="2024-06-30"
)

# Busca com filtros avançados (seção específica)
dados = nyt.noticias(
    pesquisa="election",
    ano=2024,
    filtro='section.name:"Politics"'
)

# Salvar resultados
dados.to_excel("artigos_nyt.xlsx", index=False)
```

### Limites da API

- **10 resultados por página**, máximo de **1000 resultados** por busca
- **Rate limit**: 5 requisições por minuto, 500 por dia
- Se precisar de mais resultados, divida sua busca por intervalos de datas

---

### Câmara: votações pela API oficial

Quatro tabelas da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html), que se cruzam pelo id da votação (`"2196833-395"`, por exemplo):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.votacoes()` | votação | `data_inicio` e `data_fim`; ou `id_proposicao`, `id_orgao` ou `id_evento` |
| `camara.votacoes_detalhes()` | votação, com efeitos e proposições afetadas | `id_votacao` |
| `camara.votos()` | voto de um deputado numa votação nominal | `id_votacao` |
| `camara.orientacoes()` | orientação de um partido ou bloco numa votação | `id_votacao` |

```python
import raspe

camara = raspe.scraper("camara")

votacoes = camara.votacoes(data_inicio="2024-01-01", data_fim="2024-06-30")
da_pec = camara.votacoes(id_proposicao=2196833)          # PEC 45/2019
da_ccjc = camara.votacoes(id_orgao=2003, data_inicio="2023-05-01", data_fim="2023-05-31")
votos = camara.votos(id_votacao=da_pec["id"].tolist())
orientacoes = camara.orientacoes(id_votacao=da_pec["id"].tolist())
```

Os ids aceitam um valor ou uma lista: o raspe faz uma consulta por item e põe o id pedido numa coluna de mesmo nome (`id_votacao`, `id_proposicao`...), que diz de onde veio cada linha. Essas tabelas não têm `pesquisa` nem `termo_busca`. Regras da API:

- Sem `data_inicio`, a API devolveria só uma janela recente (os últimos meses, ou o ano corrente na busca por órgão) sem avisar. Por isso a busca por período e a por `id_orgao` exigem `data_inicio`; sem `data_fim`, vão até hoje.
- A busca por período sai em consultas de até 3 meses, e a por órgão, numa consulta por ano. O raspe junta as votações sem repetir.
- O filtro de data da API deixa de fora quase todas as votações do último dia do período. O raspe pede até o dia seguinte e tira do resultado o que passa de `data_fim`.
- `id_proposicao` e `id_evento` trazem todas as votações de uma vez e não aceitam filtro de data: filtre o DataFrame depois.
- Votação simbólica não tem votos registrados: `camara.votos()` devolve um DataFrame vazio para ela.
- Com 20 votações ou mais na lista, `camara.votos()` e `camara.orientacoes()` leem os arquivos anuais da Câmara (o de votos, a partir de 50 votações nominais no ano) e só pedem à API o que falta neles: os votos de todas as votações de um ano saem em segundos. O resultado é o mesmo. Com `debug=True`, os arquivos (até 110 MB por ano) ficam na pasta de downloads.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: deputados e despesas pela API oficial

Tabelas da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html) que se cruzam pelo id do deputado (`id` na lista, `id_deputado` nas demais):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.deputados()` | deputado, legislatura e partido | `id_legislatura`, `data_inicio` e `data_fim`, `sigla_uf`, `sigla_partido`, `sigla_sexo`, `nome` |
| `camara.deputados_detalhes()` | deputado, com dados pessoais e último status | `id_deputado` |
| `camara.deputados_despesas()` | despesa da cota parlamentar | `id_deputado` com `ano` ou `id_legislatura`; `mes`, `cnpj_cpf_fornecedor` |
| `camara.deputados_orgaos()` | participação do deputado num órgão | `id_deputado` com `data_inicio`; `data_fim` |
| `camara.deputados_frentes()` | frente parlamentar do deputado | `id_deputado` |
| `camara.deputados_historico()` | mudança no exercício do mandato | `id_deputado` |
| `camara.deputados_mandatos_externos()` | outro cargo eletivo | `id_deputado` |
| `camara.deputados_ocupacoes()` | emprego ou atividade declarada | `id_deputado` |
| `camara.deputados_profissoes()` | profissão declarada | `id_deputado` |

```python
import raspe

camara = raspe.scraper("camara")

paraibanos = camara.deputados(id_legislatura=57, sigla_uf="PB")
ids = paraibanos["id"].unique().tolist()
despesas = camara.deputados_despesas(id_deputado=ids, ano=2024)
comissoes = camara.deputados_orgaos(id_deputado=ids, data_inicio="2023-02-01")
```

Regras da API:

- Sem `id_legislatura` nem datas, `camara.deputados()` lista só os deputados em exercício hoje. O deputado que trocou de partido na legislatura aparece uma vez com cada sigla.
- Sem `ano` nem `id_legislatura`, a API devolveria só os últimos meses de despesas; por isso `camara.deputados_despesas()` exige um dos dois. A API filtra o ano só dentro da legislatura pedida (sem ela, a atual): com `ano`, o raspe pede as legislaturas que têm dias naquele ano. Em 2023, janeiro é da 56ª legislatura e o resto do ano, da 57ª.
- Sem data, a API listaria só os órgãos de que o deputado é membro hoje; por isso `camara.deputados_orgaos()` exige `data_inicio`. Sem `data_fim`, vai até hoje.
- `camara.deputados_detalhes()` traz o CPF do deputado, como a API o publica.
- Em `camara.deputados_despesas()`, `valor_liquido` (o valor reembolsado) vem com o sinal trocado, menos nas `PASSAGEM AÉREA - SIGEPA` (visto em 2025). O raspe não o corrige: o valor reembolsado é `-valor_liquido`, e `valor_liquido` nas SIGEPA. `valor_documento` menos `valor_glosa` erra os reembolsos parciais.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: órgãos pela API oficial

Comissões, Mesa, Plenário e demais órgãos da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` da lista é o `id_orgao` das demais tabelas e o de `camara.votacoes(id_orgao=...)`:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.orgaos()` | órgão | `sigla`, `cod_tipo_orgao`; `data_inicio` e `data_fim` (data de criação) |
| `camara.orgaos_detalhes()` | órgão, com datas, sala e página | `id_orgao` |
| `camara.orgaos_membros()` | deputado, cargo e período no órgão | `id_orgao` com `data_inicio`; `data_fim` |

```python
import raspe

camara = raspe.scraper("camara")

comissoes = camara.orgaos(cod_tipo_orgao=2)          # comissões permanentes
cpis = camara.orgaos(cod_tipo_orgao=4, data_inicio="2019-02-01")
membros = camara.orgaos_membros(id_orgao=2003, data_inicio="2023-02-01")
```

Regras da API (vistas em 23/12/2026):

- Sem data, `camara.orgaos()` traz só os órgãos sem data de fim: os ativos e os que não têm data nenhuma (comissões de medida provisória, unidades administrativas). Com data, só os órgãos com data de criação, e as datas filtram pela criação, não pelo período de atividade: a CCJC, criada em 2011, não vem com `data_inicio="2024-01-01"`. Para a lista mais completa, junte a busca sem data com a de `data_inicio="1900-01-01"`.
- Com `sigla`, a API ignora as datas; o raspe recusa os dois juntos.
- Sem data, a API listaria só os membros de hoje; por isso `camara.orgaos_membros()` exige `data_inicio`. Vêm as participações que tocam o período.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: eventos pela API oficial

Sessões do Plenário, reuniões e audiências de comissões e demais eventos da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` da lista é o `id_evento` das demais tabelas e o de `camara.votacoes(id_evento=...)`:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.eventos()` | evento e órgão que o promove | `data_inicio` (obrigatória), `data_fim`; um de `id_deputado` e `id_orgao`; sem id, `cod_tipo_evento`, `cod_situacao` e `cod_tipo_orgao`; com `id_orgao`, `cod_tipo_evento` |
| `camara.eventos_detalhes()` | evento, com os órgãos e os requerimentos em lista | `id_evento` |
| `camara.eventos_deputados()` | deputado presente no evento | `id_evento` |
| `camara.eventos_orgaos()` | órgão do evento | `id_evento` |
| `camara.eventos_pauta()` | item da pauta, com a proposição e o relator | `id_evento` |

```python
import raspe

camara = raspe.scraper("camara")

audiencias = camara.eventos(cod_tipo_evento=120, data_inicio="2024-06-01", data_fim="2024-06-30")
ccjc = camara.eventos(id_orgao=2003, data_inicio="2024-01-01", data_fim="2024-12-31")
pauta = camara.eventos_pauta(id_evento=ccjc["id"].tolist())
```

Regras da API (vistas em 23/12/2026):

- Sem data inicial, a API devolveria só os eventos em volta de hoje; por isso `camara.eventos()` exige `data_inicio`. Sem `data_fim`, vêm também os eventos já marcados para depois de hoje.
- A API conta e pagina vínculos entre evento e órgão, não eventos, e o cadastro repete vínculos. O raspe devolve um par (evento, órgão) por linha, sem repetição: a audiência conjunta de duas comissões sai em duas linhas. Com `id_orgao`, sai só o órgão pedido; os demais estão em `camara.eventos_orgaos()`.
- A lista e os detalhes podem dar horas de início diferentes para o mesmo evento (a audiência 73020 começa às 14:28 na lista e às 14:00 nos detalhes).
- `camara.eventos_detalhes()` às vezes repete o órgão em `orgaos`; `camara.eventos_orgaos()` traz a lista sem repetição.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: discursos pela API oficial

`camara.discursos()` traz os discursos de deputados (`id_deputado`, valor ou lista), um por linha, com a transcrição, o resumo, as palavras-chave, o tipo e a fase do evento, pela [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html).

```python
import raspe

camara = raspe.scraper("camara")

df = camara.discursos(id_deputado=[74041, 160541], data_inicio="2023-02-01")
df = camara.discursos(id_deputado=160541, data_inicio="2015-01-01", data_fim="2023-12-31")
```

Regras da API:

- Sem data inicial, a API devolveria só os discursos dos últimos sete dias; por isso `camara.discursos()` exige `data_inicio`. Sem `data_fim`, vai até hoje.
- A API recusa período de 5 anos ou mais; o raspe divide o período de mais de 4 anos em janelas de 4 anos e junta os discursos.
- Não há filtro de legislatura: o da API mistura no resultado os discursos dos últimos sete dias (visto em 23/12/2026). Use as datas: a legislatura N vai de 1º de fevereiro de `1795 + 4 * N` a 31 de janeiro, quatro anos depois (a 57ª, de `2023-02-01` a `2027-01-31`).
- `data_hora_fim`, `url_audio`, `url_video` e as datas da fase do evento vêm sempre nulos; `uri_evento` vem vazio quando a API não liga o discurso a um evento.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: partidos e blocos pela API oficial

Partidos, blocos partidários e federações da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` de `camara.partidos()` é o `id_partido` das demais tabelas de partido; o de `camara.blocos()`, o `id_bloco`:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.partidos()` | partido | `sigla`, `id_legislatura`, `data_inicio` e `data_fim` |
| `camara.partidos_detalhes()` | partido, com a situação, o líder e as páginas | `id_partido` |
| `camara.partidos_membros()` | deputado do partido hoje | `id_partido` |
| `camara.partidos_lideres()` | líder ou vice-líder do partido na legislatura atual | `id_partido` |
| `camara.blocos()` | bloco ou federação | `id_legislatura`; ou `id_bloco` |
| `camara.blocos_partidos()` | partido de um bloco em vigor | `id_bloco` |

```python
import raspe

camara = raspe.scraper("camara")

partidos = camara.partidos(id_legislatura=57)
membros = camara.partidos_membros(id_partido=partidos["id"].tolist())
blocos = camara.blocos(id_legislatura=57)
```

Regras da API (vistas em 23/12/2026):

- Sem filtro, `camara.partidos()` traz só os partidos com deputados em exercício hoje; com `id_legislatura`, os da legislatura; com datas, os que tiveram deputados no período (67 desde 1990).
- `camara.partidos_membros()` traz só os deputados de hoje: as datas e a legislatura da API não trazem quem saiu e ficam de fora. Para quem passou pelo partido numa legislatura, use `camara.deputados(id_legislatura=..., sigla_partido=...)`.
- `camara.partidos_lideres()` só tem a legislatura atual; os líderes de outras estão em `camara.lideres()`.
- Sem filtro, `camara.blocos()` traz os blocos em vigor; com `id_legislatura`, todos os da legislatura, da 52ª em diante.
- `camara.blocos_partidos()` só tem os blocos em vigor. Nas colunas `id` e `uri` vem o bloco ou a federação pela qual o partido entra, e não o partido (a federação PSDB-Cidadania, 585, dentro do bloco 589).

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: legislaturas, líderes e Mesa pela API oficial

As legislaturas e, de cada uma, os líderes e a Mesa Diretora, pela [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.legislaturas()` | legislatura, com início e fim | `data` (a legislatura em curso no dia); ou `id_legislatura` |
| `camara.lideres()` | líder, vice-líder ou representante, por cargo e período | `id_legislatura` |
| `camara.mesa()` | deputado da Mesa Diretora, por cargo e período | `id_legislatura` |

```python
import raspe

camara = raspe.scraper("camara")

legislaturas = camara.legislaturas()
lideres = camara.lideres(id_legislatura=57)
mesa = camara.mesa(id_legislatura=[56, 57])
```

Os líderes só existem da 52ª legislatura (2003) em diante. A Mesa existe da 51ª (1999) em diante: a API omite a 51ª, e o raspe a lê do arquivo `legislaturasMesas`, sem `uri_partido` nem `url_foto`. Se você pedir uma Mesa anterior, que os dados abertos não têm, `camara.mesa()` avisa. O cadastro de líderes repete algumas linhas inteiras (35 na 56ª legislatura, vistas em 23/12/2026); `camara.lideres()` as devolve uma vez só. As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: frentes e grupos pela API oficial

Frentes parlamentares e grupos interparlamentares (de cooperação com parlamentos de outros países), pela [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` da lista é o `id_frente` ou o `id_grupo` das demais tabelas:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `camara.frentes()` | frente | `id_legislatura` |
| `camara.frentes_detalhes()` | frente, com o coordenador e o contato | `id_frente` |
| `camara.frentes_membros()` | deputado da frente | `id_frente` |
| `camara.grupos()` | grupo | nenhum |
| `camara.grupos_detalhes()` | grupo, com o ofício da última mudança | `id_grupo` |
| `camara.grupos_historico()` | mudança de estado do grupo | `id_grupo` |
| `camara.grupos_membros()` | parlamentar do grupo, por cargo e período | `id_grupo` com `data_inicio`; `data_fim` |

```python
import raspe

camara = raspe.scraper("camara")

frentes = camara.frentes(id_legislatura=57)
membros = camara.frentes_membros(id_frente=55703)
grupos = camara.grupos()
membros_grupo = camara.grupos_membros(id_grupo=4, data_inicio="2023-02-01")
```

Regras da API (vistas em 23/12/2026):

- Sem filtro, `camara.frentes()` traz as frentes de todas as legislaturas, da 52ª em diante (1.443).
- Sem data, a API listaria só os membros de hoje; por isso `camara.grupos_membros()` exige `data_inicio`. Vêm as participações que tocam o período.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: tabelas de referência pela API oficial

`camara.referencias()` traz os códigos e siglas aceitos nos filtros das demais tabelas da Câmara, como `cod_tipo_evento` de `camara.eventos()` e `cod_tipo_orgao` de `camara.orgaos()`. A `tabela` (valor ou lista) é uma de 13 tabelas, no formato `area/tabela`; uma de 4 áreas, com as listas que a API põe nela numa consulta; ou um dos 10 endereços curtos da API:

```python
import raspe

camara = raspe.scraper("camara")

tipos = camara.referencias(tabela="eventos/codTipoEvento")
varias = camara.referencias(tabela=["orgaos/codTipoOrgao", "proposicoes/codTema"])

# A área inteira: as listas dela, com o nome de cada uma em `lista`
deputados = camara.referencias(tabela="deputados")

# Um endereço curto: as mesmas linhas de deputados/siglaUF
ufs = camara.referencias(tabela="uf")
```

As tabelas: `deputados/codSituacao`, `deputados/codTipoProfissao`, `deputados/siglaUF`, `deputados/tipoDespesa`, `eventos/codSituacaoEvento`, `eventos/codTipoEvento`, `orgaos/codSituacao`, `orgaos/codTipoOrgao`, `proposicoes/codSituacao`, `proposicoes/codTema`, `proposicoes/codTipoAutor`, `proposicoes/codTipoTramitacao` e `proposicoes/siglaTipo`. Todas têm as colunas `cod`, `sigla`, `nome` e `descricao`, em texto; a tabela que se identifica pela sigla deixa `cod` vazio.

As áreas são `deputados`, `eventos`, `orgaos` e `proposicoes`; a de deputados não traz `tipoDespesa`, e as demais trazem todas as suas tabelas. A API dá a cada lista da área um nome, às vezes diferente do da tabela (`siglaSituacao` nos deputados, `tiposTramitacao` nas proposições), e esse nome vai para a coluna `lista`, nula nas demais consultas. Os endereços curtos são `situacoesDeputado`, `uf`, `situacoesEvento`, `tiposEvento`, `situacoesOrgao`, `tiposOrgao`, `situacoesProposicao`, `tiposAutor`, `tiposTramitacao` e `tiposProposicao`, cada um com as linhas de uma das tabelas.

### Câmara: arquivos anuais

`camara.arquivos()` baixa num pedido só um dos arquivos de dados abertos da Câmara ([lista](https://dadosabertos.camara.leg.br/swagger/arquivos.html)): é o caminho rápido para séries longas, como todos os votos de um ano, que pela API exigem uma consulta por votação.

```python
import pandas as pd
import raspe

camara = raspe.scraper("camara")

# Arquivos anuais: um ano por chamada
votos = camara.arquivos(arquivo="votacoesVotos", ano=2024)
despesas = camara.arquivos(arquivo="cotas", ano=2024)  # cota parlamentar de todos os deputados
proposicoes = pd.concat([camara.arquivos(arquivo="proposicoes", ano=ano) for ano in (2023, 2024)])

# Por legislatura e arquivos únicos
membros = camara.arquivos(arquivo="orgaosDeputados", legislatura=57)
deputados = camara.arquivos(arquivo="deputados")
```

São 33 arquivos. Por ano: `cotas`, `eventos`, `eventosOrgaos`, `eventosPresencaDeputados`, `eventosRequerimentos`, `licitacoes`, `licitacoesContratos`, `licitacoesItens`, `licitacoesPedidos`, `licitacoesPropostas`, `proposicoes`, `proposicoesAutores`, `proposicoesTemas`, `votacoes`, `votacoesObjetos`, `votacoesOrientacoes`, `votacoesProposicoes` e `votacoesVotos`. Por legislatura: `orgaosDeputados`. Únicos: `deputados`, `deputadosOcupacoes`, `deputadosProfissoes`, `frentes`, `frentesDeputados`, `funcionarios`, `grupos`, `gruposHistorico`, `gruposMembros`, `legislaturas`, `legislaturasMesas`, `orgaos`, `tecadCategorias` e `tecadTermos`.

Diferente das demais tabelas, esta não tem schema de saída, e por isso não aparece em [`docs/colunas.md`](docs/colunas.md): as colunas são as do cabeçalho de cada arquivo, em snake_case (`deputado_.siglaUf` vira `deputado_sigla_uf`), e chegam como **texto**, como estão no arquivo. Converta as que precisar (`pd.to_numeric`, `pd.to_datetime`). Nos arquivos por ano ou legislatura, a primeira coluna é `ano_arquivo` ou `legislatura_arquivo`, o valor pedido, como inteiro.

Regras dos arquivos (vistas em 24/12/2026):

- Ano sem arquivo responde 404, e o raspador levanta `ScraperError`, em vez de devolver vazio. Cada arquivo começa num ano: `votacoes` e `proposicoes` têm 1990, `votacoesVotos` não.
- Os arquivos grandes passam de 50 MB (`proposicoes` de 2024, a cota descompactada). Com `debug=True`, o padrão, o CSV fica na pasta de downloads; use `debug=False` para apagá-lo depois da leitura. Se a conexão cair no meio do arquivo, o download recomeça, em até três tentativas no total.
- A cota parlamentar vem compactada, de outro endereço (`camara.leg.br/cotas`). A coluna `cpf` dela veio vazia em 2024; `txt_cnpjcpf` traz o CNPJ ou o CPF do fornecedor, como a Câmara o publica, e `sg_uf` é `NA` nas despesas das lideranças.
- Na cota, `vlr_liquido` (o valor reembolsado) vem com o sinal trocado (negativo) em 99,8% das linhas de 2025; só as `PASSAGEM AÉREA - RPA` vêm com o sinal certo. O valor reembolsado é `-vlr_liquido`, e `vlr_liquido` nas RPA. O arquivo de 2025 não traz dois tipos que `camara.deputados_despesas()` traz: `PASSAGEM AÉREA - SIGEPA` e `COMPLEMENTAÇÃO DO AUXÍLIO-MORADIA`. Nos demais tipos, as despesas de um deputado batem com as da API.
- A Câmara atualiza os arquivos todo dia.

## 🛡️ Robustez e Validações

### Retry Automático

O raspe tenta novamente automaticamente quando encontra problemas temporários de conexão ou quando o servidor está sobrecarregado. Você não precisa fazer nada - é tudo automático.

### Parâmetros conferidos

O raspe confere os parâmetros da coleta antes de qualquer requisição. Um nome que o raspador não conhece, como `data_incio`, levanta erro com a lista dos parâmetros aceitos e, quando houver, a sugestão do nome certo; um valor de tipo errado também. Os nomes antigos do termo de busca (`texto`, `termo` e `assunto`) ainda funcionam, com aviso de descontinuação: use `pesquisa`.

### Formatos de Data Aceitos

Quando usar datas (como `data_inicio` e `data_fim`), você pode usar qualquer um destes formatos:
- `2024-01-15` (ano-mês-dia)
- `15/01/2024` (dia/mês/ano)
- `20240115` (sem separadores)

---

## ❓ Perguntas Frequentes

### "Não sei programar em Python. Consigo usar?"

**Sim!** Os exemplos acima são tudo que você precisa. Basta copiar, colar e mudar o termo de busca.

### "Quanto tempo leva para coletar os dados?"

Depende da busca. Termos genéricos podem ter milhares de resultados e levar horas. Comece testando com `paginas=range(1, 6)` para ver uma amostra rápida (no SaudeLegis, na ANS e na ANVISA, use a opção [`max_paginas`](#limite-de-páginas)).

### "Os dados vêm em que formato?"

Em tabelas (DataFrames do Pandas), que você pode exportar para Excel, CSV, ou qualquer formato que precise.

### "Preciso de internet durante a coleta?"

Sim. O raspe acessa os sites oficiais para coletar os dados em tempo real.

### "É legal usar isso?"

Sim! Todos os dados coletados são públicos e disponibilizados pelos próprios órgãos oficiais. O raspe apenas automatiza o que você faria manualmente.

### "E se der erro?"

Os erros mais comuns são:
- **"ModuleNotFoundError"**: O raspe não foi instalado corretamente. Reinstale com `pip install git+https://github.com/bdcdo/raspe.git`
- **"Timeout"**: O site demorou para responder. Tente novamente mais tarde.
- **"No results found"**: Não há resultados para sua busca. Tente outros termos.

---

## ⚖️ Precisa raspar dados de Tribunais ou comunicados do CNJ?

O raspe não possui raspadores para tribunais estaduais e federais nem para comunicações processuais do CNJ. Para isso, recomendamos o **[juscraper](https://github.com/jtrecenti/juscraper)**, um projeto Python mantido por [Julio Trecenti](https://github.com/jtrecenti) especializado em raspagem de dados do sistema judiciário brasileiro. As comunicações processuais do CNJ (antigo `raspe.cnj()`) agora vivem lá como o agregador `comunica_cnj`.

---

## 🤝 Contribuindo

Encontrou um bug? Tem uma sugestão? Abra uma [issue no GitHub](https://github.com/bdcdo/raspe/issues) ou envie um email. Para acrescentar uma tabela das APIs de Dados Abertos, veja o [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## 📄 Licença

Este projeto é de código aberto sob a Licença MIT. Isso significa que você pode usar livremente em sua pesquisa, inclusive em publicações.

---

## 📧 Contato

**Bruno da Cunha de Oliveira**
Email: bruno.dcdo@gmail.com
GitHub: [github.com/bdcdo/raspe](https://github.com/bdcdo/raspe)

---

## 📖 Citando o raspe em sua Pesquisa

Se você usar o raspe em artigos, dissertações ou teses, considere citá-lo:

```bibtex
@software{raspe2025,
  author = {Oliveira, Bruno da Cunha de},
  title = {raspe: Raspadores para Pesquisas Acadêmicas},
  year = {2025},
  url = {https://github.com/bdcdo/raspe}
}
```

**Formato ABNT:**
```
OLIVEIRA, Bruno da Cunha de. raspe: Raspadores para Pesquisas Acadêmicas. 2025.
Disponível em: https://github.com/bdcdo/raspe. Acesso em: [data].
```
