# raspe - Raspadores para Pesquisas Acadêmicas 🔍📊

**Coleta automática de dados de fontes oficiais brasileiras para pesquisa empírica**

---

## 📖 Para quem é esta ferramenta?

O **raspe** foi desenvolvido para **pesquisadores** que precisam coletar grandes volumes de dados de fontes oficiais brasileiras, mas têm pouco ou nenhum conhecimento de programação.

**Exemplo prático:** Imagine que você precisa analisar todas as publicações sobre "políticas públicas" dos últimos anos. Fazer isso manualmente levaria semanas. Com o raspe, você consegue em minutos.

---

## 🎯 O que o raspe faz?

O raspe automatiza a coleta de dados de 13 fontes:

**Legislação federal**
- 🏛️ **Presidência da República** - Leis, decretos e legislação federal
- 📋 **Câmara dos Deputados** - Legislação federal na busca da Câmara
- 📜 **Senado Federal** - Legislação federal na busca do Senado
- ⚖️ **CARF** - Acórdãos do Conselho Administrativo de Recursos Fiscais, com o inteiro teor em PDF
- 🧾 **Receita Federal** - Instruções normativas, portarias, soluções de consulta e outros atos, e as ementas dos acórdãos das Delegacias de Julgamento (DRJ)

**Saúde**
- 🩺 **CFM** - Normas do Conselho Federal de Medicina e dos CRMs
- 💊 **SaudeLegis** - Normas sanitárias do Ministério da Saúde
- 🏥 **ANS** - Atos da Agência Nacional de Saúde Suplementar
- 🧪 **ANVISA** - Atos da Agência Nacional de Vigilância Sanitária

**Pesquisa acadêmica**
- 📊 **IPEA** - Estudos e pesquisas econômicas aplicadas
- 🎓 **CAPES** - Metadados acadêmicos do Portal de Periódicos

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

# 2. Criar um raspador para a Presidência da República
presidencia = raspe.presidencia()

# 3. Buscar dados (isso pode levar alguns minutos)
dados = presidencia.raspar(pesquisa="meio ambiente")

# 4. Salvar os resultados em Excel
dados.to_excel("leis_meio_ambiente.xlsx", index=False)

# Pronto! Agora você tem um arquivo Excel com todos os resultados
```

### Exemplo 2: Buscar legislação federal sobre "educação" na Câmara

```python
import raspe

camara = raspe.camara()
dados = camara.raspar(pesquisa="educação")

# Salvar em Excel
dados.to_excel("camara_educacao.xlsx", index=False)
```

### Exemplo 3: Buscar múltiplos temas de uma vez

```python
import raspe

# Buscar três temas, um depois do outro
senado = raspe.senado()
dados = senado.raspar(pesquisa=["educação", "saúde", "segurança"])

# O resultado terá uma coluna 'termo_busca' identificando cada tema
dados.to_excel("senado_multiplos.xlsx", index=False)
```

### Exemplo 4: Limitar o número de páginas (para testes rápidos)

```python
import raspe

# Buscar apenas as primeiras 5 páginas (para testar rapidamente)
senado = raspe.senado()
dados = senado.raspar(pesquisa="reforma tributária", paginas=range(1, 6))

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

Há também um notebook por fonte, de [`01_presidencia.ipynb`](notebooks/01_presidencia.ipynb) a [`09_saudelegis.ipynb`](notebooks/09_saudelegis.ipynb), mais [`13_anvisa.ipynb`](notebooks/13_anvisa.ipynb), para dez das 13 fontes (a ANS, o CARF e a Receita ainda não têm).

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

Todas as fontes seguem o mesmo padrão: crie o raspador e chame `.raspar(pesquisa=...)`. O que cada coluna do resultado significa está em [`docs/colunas.md`](docs/colunas.md).

| Fonte | Comando | O que busca |
|-------|---------|-------------|
| Presidência | `raspe.presidencia()` | Leis, decretos e legislação federal |
| Câmara | `raspe.camara()` | Legislação federal na busca da Câmara |
| Câmara (proposições) | `raspe.camara_proposicoes()` | Projetos de lei, PECs e demais proposições, pela API oficial de Dados Abertos |
| Câmara (proposições, detalhes) | `raspe.camara_proposicoes_detalhes()`, `camara_proposicoes_autores()`, `camara_proposicoes_relacionadas()`, `camara_proposicoes_temas()`, `camara_proposicoes_tramitacoes()` | Status, autores, proposições relacionadas, temas e tramitação de cada proposição, pela API oficial de Dados Abertos |
| Senado | `raspe.senado()` | Legislação federal na busca do Senado |
| Senado (processos) | `raspe.senado_processos()` | Projetos de lei, PECs e demais processos legislativos, pela API oficial de Dados Abertos |
| Câmara (votações) | `raspe.camara_votacoes()`, `camara_votacoes_detalhes()`, `camara_votos()`, `camara_orientacoes()` | Votações, voto de cada deputado e orientação de cada partido, pela API oficial de Dados Abertos |
| Câmara (deputados) | `raspe.camara_deputados()`, `camara_despesas()` e outras seis tabelas por deputado | Deputados, dados pessoais, despesas da cota parlamentar, frentes, órgãos e carreira, pela API oficial de Dados Abertos |
| Câmara (discursos) | `raspe.camara_discursos()` | Discursos de deputados, com transcrição, resumo e palavras-chave, pela API oficial de Dados Abertos |
| Câmara (órgãos) | `raspe.camara_orgaos()`, `camara_orgaos_detalhes()`, `camara_orgaos_membros()` | Comissões e demais órgãos, com os membros de cada um, pela API oficial de Dados Abertos |
| Câmara (eventos) | `raspe.camara_eventos()`, `camara_eventos_detalhes()`, `camara_eventos_deputados()`, `camara_eventos_orgaos()`, `camara_eventos_pauta()` | Sessões, reuniões e audiências, com a presença de deputados, os órgãos e a pauta, pela API oficial de Dados Abertos |
| Câmara (partidos e blocos) | `raspe.camara_partidos()`, `camara_partidos_detalhes()`, `camara_partidos_membros()`, `camara_partidos_lideres()`, `camara_blocos()`, `camara_blocos_partidos()` | Partidos, seus deputados e líderes, blocos e federações, pela API oficial de Dados Abertos |
| Câmara (legislaturas, líderes e Mesa) | `raspe.camara_legislaturas()`, `camara_lideres()`, `camara_mesa()` | Legislaturas, líderes de bancada e Mesa Diretora de cada uma, pela API oficial de Dados Abertos |
| Câmara (frentes e grupos) | `raspe.camara_frentes()`, `camara_grupos()` e mais cinco tabelas por frente ou grupo | Frentes parlamentares e grupos interparlamentares, com os membros, pela API oficial de Dados Abertos |
| Câmara (arquivos anuais) | `raspe.camara_arquivos()` | Os arquivos de dados abertos da Câmara, um por chamada: votações, votos, orientações, proposições, eventos e licitações de um ano, a cota parlamentar de todos os deputados num ano, deputados, órgãos, frentes e funcionários |
| Câmara (referências) | `raspe.camara_referencias()` | Códigos e siglas aceitos nos filtros das demais tabelas da Câmara (tipos de evento, de órgão, temas, situações), pela API oficial de Dados Abertos |
| Senado (votações) | `raspe.senado_votacoes()`, `senado_votacoes_comissao()`, `senado_orientacoes()` | Votações do Plenário e das comissões, com o voto de cada senador e a orientação das lideranças, pela API oficial de Dados Abertos |
| Senado (senadores) | `raspe.senado_senadores()`, `senado_senadores_legislatura()` e outras nove tabelas por senador | Senadores em exercício, afastados ou por legislatura, dados pessoais, mandatos, licenças, filiações, comissões e cargos, pela API oficial de Dados Abertos |
| Senado (tabelas dos processos) | `raspe.senado_processos_detalhes()`, `senado_documentos()`, `senado_emendas()`, `senado_relatorias()`, `senado_prazos()` | Detalhes, documentos, emendas, relatores e prazos dos processos do Senado, pela API oficial de Dados Abertos |
| Senado (discursos) | `raspe.senado_discursos()`, `senado_senadores_discursos()`, `senado_senadores_apartes()`, `senado_discursos_texto()`, `senado_discursos_arquivo()` | Pronunciamentos nas sessões do Senado e do Congresso, discursos e apartes de cada senador e o texto integral, puro ou no arquivo formatado, pela API oficial de Dados Abertos |
| Senado (comissões) | `raspe.senado_comissoes()`, `senado_comissoes_detalhes()`, `senado_comissoes_membros()`, `senado_comissoes_mistas_membros()` | Colegiados do Senado e do Congresso em atividade, os detalhes de cada um, a composição atual de cada um e os membros das comissões mistas num período, pela API oficial de Dados Abertos |
| Senado (composições) | `raspe.senado_comissoes_tipo()`, `senado_comissoes_mistas()`, `senado_comissoes_mistas_composicao()`, `senado_composicoes()`, `senado_composicoes_congresso()`, `senado_mesa_senado()`, `senado_mesa_congresso()` | As comissões do Senado e do Congresso por tipo, com a composição atual e as subcomissões, e as mesas diretoras, pela API oficial de Dados Abertos |
| Senado (blocos e lideranças) | `raspe.senado_blocos()`, `senado_blocos_detalhes()`, `senado_liderancas()` | Blocos parlamentares do Senado e os detalhes de cada bloco (também os da Câmara), e as lideranças do Senado, da Câmara e do Congresso, pela API oficial de Dados Abertos |
| Senado (reuniões de comissão) | `raspe.senado_reunioes()`, `senado_reunioes_documentos()` | Reuniões das comissões do Senado e do Congresso num período ou por código, com a situação, o presidente e a pauta, e o endereço da pauta ou do resultado da última reunião de uma comissão, pela API oficial de Dados Abertos |
| Senado (sessões plenárias) | `raspe.senado_sessoes()`, `senado_sessoes_pauta()`, `senado_sessoes_detalhes()`, `senado_sessoes_resumo()`, `senado_sessoes_realizadas()`, `senado_sessoes_resultados()`, `senado_sessoes_congresso()`, `senado_sessoes_resultados_congresso()`, `senado_sessoes_proximas()`, `senado_legislaturas()` | Agenda do plenário do Senado e do Congresso num período e a dos próximos 30 dias, a pauta, o registro, o resumo e a sessão realizada de cada sessão, o resultado dos itens apreciados, a agenda e o resultado próprios do Congresso e a legislatura de um dia, pela API oficial de Dados Abertos |
| Senado (referências) | `raspe.senado_referencias()` | Tipos, siglas, classes e códigos que as demais tabelas do Senado usam (tipos de colegiado, de cargo e de sessão, partidos, legislaturas, tipos de norma, assuntos e entes dos processos), pela API oficial de Dados Abertos |
| Senado (o que tramita hoje) | `raspe.senado_autores()`, `senado_processos_em_tramitacao()`, `senado_distribuicao_autoria()`, `senado_distribuicao_relatoria()` | Autores de processos em tramitação, processos em cada colegiado por tipo e ano, e a distribuição da autoria e da relatoria pelas comissões, pela API oficial de Dados Abertos |
| Senado (vetos) | `raspe.senado_vetos()`, `senado_vetos_dispositivos()`, `senado_vetos_votacoes()` | Vetos presidenciais por ano ou situação, os dispositivos de cada veto com o resultado e a votação nominal de cada dispositivo no Congresso, pela API oficial de Dados Abertos |
| Senado (normas) | `raspe.senado_normas()`, `senado_normas_detalhes()`, `senado_termos()` | Pesquisa de normas federais, o detalhe de cada norma (publicações, alterações feitas e sofridas, indexação) e o catálogo de termos que as indexa, pela API oficial de Dados Abertos |
| Senado (orçamento) | `raspe.senado_orcamento_lotes()`, `senado_orcamento_oficios()` | Lotes de emendas ao orçamento por autor e projeto de lei orçamentária, e os ofícios de apoio às emendas, com as emendas apoiadas, pela API oficial de Dados Abertos |
| Senado (notas taquigráficas e vídeos) | `raspe.senado_notas_taquigraficas()`, `senado_videos()`, `senado_reunioes_notas()` | O texto das notas taquigráficas e os trechos de vídeo das sessões plenárias e das reuniões de comissão, e se a reunião tem notas, pela API oficial de Dados Abertos |
| Senado (gastos e gabinetes dos senadores) | `raspe.senado_ceaps()`, `senado_recursos_utilizados()`, `senado_auxilio_moradia()`, `senado_escritorios_apoio()`, `senado_gabinetes()`, `senado_quantitativos_senadores()` | As despesas da cota parlamentar (CEAPS), o resumo anual dos recursos de cada senador em exercício, o auxílio-moradia e os imóveis funcionais, os escritórios de apoio, o contato dos gabinetes e a contagem de senadores e ex-senadores na folha, pela API de Dados Abertos Administrativos |
| Senado (contratações) | `raspe.senado_contratos()`, `senado_atas_registro_preco()`, `senado_notas_empenho()`, `senado_empresas_contratadas()`, `senado_licitacoes()`, `senado_contratacoes_diretas()`, `senado_licitacoes_convocacoes()`, `senado_licitacoes_credenciamentos()` | Contratos, atas, notas de empenho, empresas, licitações, contratações diretas, convocações e credenciamentos do Senado, pela API de Dados Abertos Administrativos |
| Senado (ex-senadores aposentados) | `raspe.senado_senadores_aposentados()`, `senado_senadores_aposentados_regime()`, `senado_senadores_pensionistas()` | Os ex-senadores aposentados com a remuneração, os de cada regime (IPC, PSSC) com a data da aposentadoria e os pensionistas pelo IPC, pela API de Dados Abertos Administrativos |
| Senado (servidores) | `raspe.senado_servidores()`, `senado_servidores_ativos()`, `senado_servidores_aposentados()`, `senado_servidores_cedidos_ao_senado()`, `senado_servidores_cedidos_pelo_senado()`, `senado_servidores_exonerados()`, `senado_servidores_pensionistas()`, `senado_servidores_referencias()`, `senado_estagiarios()` | O cadastro de servidores, os ativos com jornada e lotação, os aposentados, os cedidos, as exonerações, os pensionistas, as listas de cargos e lotações e os estagiários, pela API de Dados Abertos Administrativos |
| Senado (suprimento de fundos) | `raspe.senado_supridos()`, `senado_supridos_atos()`, `senado_supridos_empenhos()`, `senado_supridos_transacoes()`, `senado_supridos_movimentacoes()` | Os adiantamentos a servidores para despesas: quem recebeu, os atos de concessão, os empenhos e as compras, pela API de Dados Abertos Administrativos |
| Senado (quadros e gestão) | `raspe.senado_quantitativos_pessoal()`, `senado_quantitativos_cargos_funcoes()`, `senado_previsao_aposentadoria()`, `senado_quadro_estabilidade()`, `senado_diretores_coordenadores()`, `senado_quadro_cargos_efetivos()`, `senado_quadro_cargos_efetivos_categorias()`, `senado_quadro_funcoes_comissionadas()` | Contagens de servidores, cargos e funções, a previsão de aposentadoria e os titulares de cada setor, pela API de Dados Abertos Administrativos |
| Senado (detalhes das contratações) | `raspe.senado_contratacoes_itens()`, `senado_contratacoes_garantias()`, `senado_contratacoes_pagamentos()`, `senado_contratacoes_pagamentos_documentos()`, `senado_contratacoes_pagamentos_empenhos()`, `senado_contratos_aditivos()`, `senado_atas_acionamentos()`, `senado_licitacoes_detalhamentos()` | O que cada contrato, ata de registro de preços, nota de empenho ou licitação traz: itens, garantias, pagamentos, aditivos, acionamentos e documentos publicados, pela API de Dados Abertos Administrativos |
| Senado (terceirizados e aprendizes) | `raspe.senado_terceirizados()`, `senado_menores_aprendizes()` | Os terceirizados, todos ou por contrato, e os menores aprendizes do Senado, pela API de Dados Abertos Administrativos |
| IPEA | `raspe.ipea()` | Publicações e estudos do IPEA |
| CARF | `raspe.carf()`, `carf_inteiro_teor()` | Acórdãos do Conselho Administrativo de Recursos Fiscais e dos antigos Conselhos de Contribuintes, com ementa e decisão, e o PDF do inteiro teor |
| CFM | `raspe.cfm()` | Normas do Conselho Federal de Medicina e dos CRMs |
| Folha | `raspe.folha()` | Notícias da Folha de São Paulo |
| Receita Federal | `raspe.receita()` | Atos do portal de normas da Receita: instruções normativas, portarias, soluções de consulta e outros |
| Receita Federal (por ato) | `raspe.receita_textos()`, `receita_relacoes()` | Texto integral de cada ato e os atos que ele altera ou revoga, ou que o alteram ou revogam |
| Receita Federal (julgamentos) | `raspe.drj()` | Ementas dos acórdãos das Delegacias de Julgamento (DRJ), das câmaras e turmas recursais e do CEJUL, e das soluções de consulta e de divergência |
| CAPES | `raspe.capes()` | Metadados de artigos do Portal de Periódicos da CAPES |
| NYT | `raspe.nyt(api_key="...")` | Artigos do New York Times (requer API key) |
| **SaudeLegis** | `raspe.saudelegis()` | Normas do Ministério da Saúde (requer browser) |
| **ANS** | `raspe.ans()` | Atos da Agência Nacional de Saúde (requer browser) |
| ANS (reclamações) | `raspe.ans_nip()` | Demandas de consumidores contra operadoras de planos de saúde tratadas pela NIP, de 2011 em diante, pelos dados abertos da ANS |
| CGU (Fala.BR) | `raspe.cgu_pedidos()`, `raspe.cgu_recursos()` | Todos os pedidos de acesso à informação e os recursos, de 2012 em diante, pelos dados abertos da CGU |
| CGU (Busca LAI) | `raspe.cgu_pedidos_textos()`, `raspe.cgu_recursos_textos()` | Os pedidos e recursos publicados na Busca LAI, com o texto do pedido e da resposta, de 2015 em diante |
| CAPES (docentes da pós-graduação) | `raspe.capes_docentes()` | Os docentes de cada programa de mestrado e doutorado, com a categoria do vínculo, de 2013 em diante, pelos dados abertos da CAPES |
| INPI | `raspe.inpi_patentes()`, `raspe.inpi_marcas()` e as tabelas ligadas a elas | Pedidos de patente e de marca de 2000 em diante, com depositantes, inventores, despachos e classificações, pelos microdados do INPI (BADEPI) |
| **ANVISA** | `raspe.anvisa()` | Atos da Agência de Vigilância Sanitária (requer browser) |

**Paginação e vários termos.** Os raspadores HTTP de busca por termo aceitam `paginas`, um `range` com as páginas a coletar (ex.: `paginas=range(1, 6)`), e uma **lista** em `pesquisa`: o raspador faz uma busca por termo e junta os resultados, e a coluna `termo_busca` diz de qual busca veio cada linha. SaudeLegis, ANS e ANVISA recusam os dois: coletam todas as páginas até um limite interno e recebem um termo por chamada.

### Escolhendo a fonte pelo nome

Se o nome da fonte vier de uma variável (de um arquivo de configuração, de um laço), use `raspe.scraper_manager.scraper()`:

```python
from raspe.scraper_manager import scraper

resultados = {}
for fonte in ["presidencia", "cfm", "capes"]:
    resultados[fonte] = scraper(fonte).raspar(pesquisa="doença rara", paginas=range(1, 2))
```

O nome é o da factory (`"cfm"` para `raspe.cfm()`) e não diferencia maiúsculas de minúsculas. Parâmetros do construtor são repassados ao raspador, como em `scraper("nyt", api_key="...")` e `scraper("ans", headless=False)`.

### Presidência, Câmara, Senado e IPEA

```python
import raspe

df = raspe.presidencia().raspar(pesquisa="meio ambiente")
df = raspe.camara().raspar(pesquisa="educação")
df = raspe.senado().raspar(pesquisa="reforma tributária")
df = raspe.ipea().raspar(pesquisa="desigualdade")
```

A Câmara e o Senado aceitam `ano`, com quatro dígitos, e `tipo_materia`, com o tipo de norma escrito como no filtro de cada site: `"Lei Ordinária"` na Câmara, `"LEI - Lei"` no Senado. Na Câmara, o tipo vale em qualquer caixa e com ou sem acentos, e vários vão separados por vírgula (`"Lei Ordinária,Decreto"`). Parâmetro desconhecido, ano inválido ou tipo fora das opções do filtro da Câmara levanta `ValidationError` antes da busca:

```python
df = raspe.camara().raspar(pesquisa="saúde", ano=2023, tipo_materia="Lei Ordinária")
df = raspe.senado().raspar(pesquisa="saúde", ano=2023, tipo_materia="LEI - Lei")
```

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: proposições pela API oficial

`raspe.camara_proposicoes()` consulta a [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html) e lista proposições (projetos de lei, PECs, requerimentos), tenham virado norma ou não. Para a legislação já publicada, use `raspe.camara()`.

```python
import raspe

df = raspe.camara_proposicoes().raspar(pesquisa="telemedicina")
df = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", ano=2020, sigla_tipo="PL")
df = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", data_inicio="2020-03-01", data_fim="2020-03-31")
df = raspe.camara_proposicoes().raspar(ano=2023, sigla_tipo="PL", sigla_partido_autor="PT,PSOL", cod_tema=56)
df = raspe.camara_proposicoes().raspar(autor="Adriana Ventura")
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

Cinco tabelas detalham cada proposição e se cruzam com a lista pelo id (`id` em `camara_proposicoes()`, `id_proposicao` nas demais):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_proposicoes_detalhes()` | proposição, com o status atual | `id_proposicao` |
| `raspe.camara_proposicoes_autores()` | autor da proposição | `id_proposicao` |
| `raspe.camara_proposicoes_relacionadas()` | proposição relacionada (parecer, requerimento, apensada) | `id_proposicao` |
| `raspe.camara_proposicoes_temas()` | área temática | `id_proposicao` |
| `raspe.camara_proposicoes_tramitacoes()` | tramitação | `id_proposicao`; `data_inicio`, `data_fim` |

```python
lista = raspe.camara_proposicoes().raspar(pesquisa="telemedicina", ano=2020)
ids = lista["id"].tolist()
autores = raspe.camara_proposicoes_autores().raspar(id_proposicao=ids)
tramitacoes = raspe.camara_proposicoes_tramitacoes().raspar(id_proposicao=ids, data_inicio="2020-03-01")
```

Com 20 proposições ou mais na lista, `camara_proposicoes_autores()` e `camara_proposicoes_temas()` leem os arquivos anuais da Câmara (até 45 MB por ano) e só pedem à API o que falta neles, com o mesmo resultado. Com `debug=True`, os arquivos ficam na pasta de downloads.

Sem data, `camara_proposicoes_tramitacoes()` traz o histórico inteiro; as datas contam dias inteiros. As votações de uma proposição estão em `raspe.camara_votacoes().raspar(id_proposicao=...)`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: processos pela API oficial

`raspe.senado_processos()` consulta a [API de Dados Abertos do Senado](https://legis.senado.leg.br/dadosabertos/api-docs/swagger-ui/index.html) e lista os processos legislativos (projetos de lei, PECs, requerimentos) do Senado e do Congresso Nacional, tenham virado norma ou não. Para a legislação já publicada, use `raspe.senado()`.

```python
import raspe

df = raspe.senado_processos().raspar(pesquisa="telemedicina", ano=2020)
df = raspe.senado_processos().raspar(pesquisa="telemedicina", ano=2020, sigla_tipo="PL")
df = raspe.senado_processos().raspar(pesquisa="inteligência artificial", data_inicio="2023-01-01", data_fim="2024-12-31")
df = raspe.senado_processos().raspar(id_autor=5008, tramitando=True)
df = raspe.senado_processos().raspar(numero_norma=13989, ano_norma=2020)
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

`raspe.receita()` consulta o [portal de normas da Receita Federal](https://normas.receita.fazenda.gov.br) e lista instruções normativas, portarias, atos declaratórios, soluções de consulta e os demais atos publicados, inclusive os revogados.

```python
import raspe

df = raspe.receita().raspar(pesquisa="drawback", ano=2020)
df = raspe.receita().raspar(tipo="IN", orgao="RFB", data_inicio="2024-01-01", data_fim="2024-12-31")
df = raspe.receita().raspar(numero="2121", ano=2022, tipo="IN")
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
| `raspe.receita_textos()` | ato | `id_ato` |
| `raspe.receita_relacoes()` | relação entre o ato pedido e outro | `id_ato` |

```python
import raspe

atos = raspe.receita().raspar(pesquisa="drawback", ano=2020)
ids = atos["id"].tolist()
textos = raspe.receita_textos().raspar(id_ato=ids)
relacoes = raspe.receita_relacoes().raspar(id_ato=ids)

completo = atos.merge(textos.drop(columns=["data_publicacao", "vigente"]), left_on="id", right_on="id_ato")
```

`id_ato` aceita um valor ou uma lista, com uma consulta por ato, e volta como coluna. O texto vem em três versões:

- `texto_original`: como foi publicado.
- `texto_compilado`: a última redação de cada dispositivo, sem os revogados. No ato revogado, é a última redação antes da revogação.
- `texto_anotado`: todas as redações, com as anotações do portal entre colchetes (`[Redação dada pelo(a) ...]`).

Tabela em HTML entra com o texto dela; anexo em PDF, Word ou imagem, só com o nome do arquivo. Nas relações, `direcao` diz se o ato pedido fez (`feita`) ou sofreu (`sofrida`) a alteração, revogação ou retificação; a mesma relação aparece nos dois atos, e quem pede os dois recebe duas linhas.

O ato que o portal não abre fica fora do resultado, e um aviso diz qual foi. Alguns atos muito longos demoram minutos: se um deles passar do limite, aumente-o antes da coleta, com `raspador.timeout = (10, 600)`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Receita Federal: atos decisórios (DRJ)

`raspe.drj()` consulta a [pesquisa de ementas dos atos decisórios da Receita](https://atosdecisorios.receita.fazenda.gov.br/consultaweb/index.jsf): acórdãos das Delegacias de Julgamento (DRJ), das câmaras e turmas recursais e do CEJUL, decisões e soluções de consulta e de divergência.

```python
import raspe

df = raspe.drj().raspar(pesquisa='"stock options"', data_fim="2023-04-18")
df = raspe.drj().raspar(tipo="Solução de Divergência")
df = raspe.drj().raspar(unidade="DRJ08", assunto="IRPF", ano=2023)
```

- `pesquisa`: palavras da ementa. As aspas buscam a frase exata, e as palavras soltas têm de aparecer todas: `stock options` é o mesmo que `stock AND options`. No site da Receita, elas se somam (qualquer uma serve); para isso, escreva `stock OR options`. `-termo` tira os atos com o termo, `termo*` busca pelo começo da palavra, e os parênteses agrupam: `(ações OR quotas) renda`. Com `AND` e `OR` juntos, o `AND` vale antes. Os operadores só valem em maiúsculas. Se o texto tem dígitos, o portal traz também os atos com aquele número.
- A busca que o portal não entende (aspas ou parênteses que não fecham, operador sem termo, parte só com negação, `:`, `[ ]` ou `{ }` fora das aspas) levanta `ValidationError`: ele responderia zero atos, sem avisar.
- `data_inicio` e `data_fim`: data do ato. Há também `ano` e `numero`, este só com dígitos.
- `paginas`: páginas de 100 atos, como no site. Sem ele, a busca vem inteira, em pedidos de 1.000 atos.
- `tipo`, `unidade` e `assunto`: o nome ou a sigla que o formulário do portal usa, sem diferenciar maiúsculas nem acentos. As delegacias têm duas séries de siglas, as por cidade (`DRJ/SPO`) e as numeradas (`DRJ08`).

A busca precisa de `pesquisa` ou de algum filtro. A coluna `ementa` traz a ementa inteira. O inteiro teor fica de fora, porque o portal pede captcha para abrir cada ato.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### ANS: demandas de consumidores (NIP)

`raspe.ans_nip()` lê os [arquivos anuais da ANS](https://dadosabertos.ans.gov.br/FTP/PDA/demandas_dos_consumidores_nip/) com as reclamações de beneficiários tratadas pela Notificação de Intermediação Preliminar (NIP). Não precisa de navegador.

```python
import raspe

df = raspe.ans_nip().raspar(data_inicio="2013-01-01", data_fim="2018-10-31")
df = raspe.ans_nip().raspar(data_inicio="2024-01-01", operadora="unimed", assunto="reembolso")
df = raspe.ans_nip().raspar(data_inicio="2024-01-01", operadora="326305")
```

- `data_inicio` (obrigatória) e `data_fim`: data de abertura da demanda.
- `operadora`: o registro na ANS, só com dígitos, ou parte da razão social. `assunto`: parte do assunto. Os dois ignoram caixa, acentos e espaços repetidos.
- **Cache.** Os arquivos têm de 11 a 193 MB por ano e ficam em `~/.cache/raspe`; para usar outra pasta, `raspe.ans_nip(pasta_cache="...")`. Cada busca lê a listagem da pasta da ANS e só baixa o ano que falta ou que mudou. A pasta pode ser apagada a qualquer momento.
- **Os números mudam.** A ANS refaz também os arquivos de anos fechados, e a contagem de um ano antigo pode diferir da publicada na época. Guarde a data da coleta.
- **Lacunas.** `natureza_nip` vem nula até 2013 e em parte de 2014. `idade_beneficiario` vem como a ANS a publica, com valores impossíveis (negativos e acima de 110).
- **Resposta do beneficiário.** `resposta_beneficiario` nula e `Ausência de resposta` querem dizer o mesmo: conte as duas ao calcular a taxa de resposta.
- **Dados pessoais.** As linhas não trazem nome nem CPF, mas trazem idade, sexo, município e o número do processo. Em município pequeno, essa combinação pode identificar a pessoa: ao publicar, agregue ou retire essas colunas.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### CGU: pedidos de acesso à informação (Fala.BR)

Quatro tabelas dos [arquivos anuais da CGU](https://buscalai.cgu.gov.br/DownloadDados/DownloadDados), uma linha por pedido ou recurso:

```python
import raspe

# Todos os pedidos e recursos, sem os textos (de 2012 em diante)
pedidos = raspe.cgu_pedidos().raspar(data_inicio="2012-01-01", data_fim="2016-12-31")
recursos = raspe.cgu_recursos().raspar(data_inicio="2024-01-01", orgao="inss")

# Os da Busca LAI, com o texto do pedido, do recurso e da resposta (de 2015 em diante)
pedidos = raspe.cgu_pedidos_textos().raspar(data_inicio="2025-01-01", data_fim="2025-12-31", orgao="ministério da saúde")
recursos = raspe.cgu_recursos_textos().raspar(data_inicio="2025-01-01", data_fim="2025-12-31")
```

- `data_inicio` (obrigatória) e `data_fim`: data de registro do pedido ou do recurso.
- `orgao`: parte da sigla ou do nome do órgão que recebeu o pedido, sem contar caixa e acentos. Nos recursos, também é o órgão do pedido, e não o que julgou.
- **Virada do ano.** Se o arquivo do ano corrente ainda não saiu, a busca avisa e devolve os outros anos.
- **Motivo da negativa.** Filtre `decisao == "Acesso Negado"` e use `especificacao_decisao`, que traz o motivo em todos os anos. `motivo_negativa_acesso` só aparece em parte dos negados, desde abril de 2025, em texto livre.
- **Estados e municípios.** Desde 2020 `cgu_pedidos()` inclui pedidos a órgãos estaduais e municipais. Para comparar com anos anteriores, filtre `esfera == "Federal"`.
- **A Busca LAI é parte do total:** 71.116 dos 102.423 pedidos de 2015. Para contar, use `cgu_pedidos()`. O ZIP do ano tem 48 MB em 2015 e 92 MB em 2025 e serve às duas tabelas de textos.
- **Cache.** Os arquivos ficam em `~/.cache/raspe`; para usar outra pasta, passe `pasta_cache="..."`. A CGU os refaz todo dia, também os de anos fechados: a cópia vale por 12 horas e depois só é baixada de novo se mudou. Guarde a data da coleta.
- **Captcha.** O portal pede captcha depois de umas dezenas de pedidos em poucos minutos, e a busca levanta `RateLimitError`. Espere uns 10 minutos e rode de novo: os anos já baixados estão no cache.
- **Dados pessoais.** A CGU publica, no mesmo ZIP, nascimento, gênero, escolaridade, profissão e município dos solicitantes. O raspador não lê essa tabela e a retira antes de guardar o arquivo. Os textos da Busca LAI podem trazer dados pessoais que a CGU não tirou: reveja-os antes de publicar.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: votações pela API oficial

Três tabelas da [API de Dados Abertos do Senado](https://legis.senado.leg.br/dadosabertos/api-docs/swagger-ui/index.html), uma linha por votação, com os votos de cada senador numa coluna de listas (`df.explode("votos")` dá uma linha por voto):

```python
import raspe

# Plenário: votações nominais
df = raspe.senado_votacoes().raspar(data_inicio="2023-01-01", data_fim="2024-12-31")
df = raspe.senado_votacoes().raspar(id_senador=5672)          # só o voto dele, em toda a série
df = raspe.senado_votacoes().raspar(id_processo=8503515)      # o id de raspe.senado_processos()

# Comissões
df = raspe.senado_votacoes_comissao().raspar(sigla_comissao="CCJ", data_inicio="2024-01-01")
df = raspe.senado_votacoes_comissao().raspar(materia="PEC 45/2019")
df = raspe.senado_votacoes_comissao().raspar(id_senador=[5672, 5982])

# Orientação das lideranças no Plenário
df = raspe.senado_orientacoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")
```

Regras da API (vistas em 23/12/2026):

- `senado_votacoes()` só traz votações nominais; a secreta vem com os totais. Sem `id_senador`, `id_processo`, `codigo_sessao`, `codigo_materia`, `numero` ou `ano`, a API devolveria só os últimos 12 meses e aceita no máximo 12 meses por consulta. Por isso, sem um desses filtros, a busca exige `data_inicio` (sem `data_fim`, vai até hoje) e o raspe divide o período em janelas de 12 meses. `ano` é o da proposição votada, e não o da votação. Com `id_senador`, cada votação traz só o voto dele.
- `senado_votacoes_comissao()` pede um de `id_senador`, `sigla_comissao` ou `materia` (`"PEC 45/2019"`), com valor ou lista. Sem datas, vem o histórico inteiro. A API ignora `data_fim` sem `data_inicio`; o raspe corta as votações posteriores a ela.
- `senado_orientacoes()` pede `data_inicio`. A API trata a data final como exclusiva; o raspe pede até o dia seguinte e devolve só o período pedido. A consulta de um dia só vai à rota de um dia. A série começa em outubro de 2018.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: senadores pela API oficial

Onze tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do senador (`codigo_parlamentar` nas listas, `id_senador` nas demais e em `raspe.senado_votacoes()`):

```python
import raspe

# Listas
df = raspe.senado_senadores().raspar()                                # em exercício hoje
df = raspe.senado_senadores().raspar(uf="SP", participacao="S")       # suplentes em exercício por SP
df = raspe.senado_senadores_afastados().raspar()                      # afastados hoje
df = raspe.senado_senadores_legislatura().raspar(legislatura=[56, 57], exercicio="S")
df = raspe.senado_senadores_legislatura().raspar(legislatura_inicio=55, legislatura_fim=57)  # um registro por senador

# Tabelas por senador (id_senador aceita valor ou lista)
ids = list(df["codigo_parlamentar"].unique())
raspe.senado_senadores_detalhes().raspar(id_senador=ids)              # nascimento, naturalidade, contato
raspe.senado_senadores_mandatos().raspar(id_senador=ids)              # com suplentes, exercícios e partidos
raspe.senado_senadores_licencas().raspar(id_senador=ids, data_inicio="2023-02-01")
raspe.senado_senadores_filiacoes().raspar(id_senador=ids)
raspe.senado_senadores_comissoes().raspar(id_senador=ids, ativo="S")  # ou sigla_comissao="CCJ"
raspe.senado_senadores_cargos().raspar(id_senador=ids)
raspe.senado_senadores_profissoes().raspar(id_senador=ids)
raspe.senado_senadores_historico_academico().raspar(id_senador=ids)
```

Regras da API (vistas em 23/12/2026):

- `senado_senadores_legislatura()` traz titulares e suplentes com mandato na legislatura, em exercício ou não; com uma lista de legislaturas, o senador de mandato que atravessa duas aparece uma vez em cada, e a coluna `legislatura` diz de qual veio. Com o intervalo (`legislatura_inicio` e `legislatura_fim`), a consulta é uma só, cada senador vem uma vez, com os mandatos de todo o intervalo, e `legislatura` fica nula.
- Código de senador inexistente não dá erro: a tabela sai vazia.
- As licenças filtram pelo dia de início, com as duas pontas incluídas; sem datas, vêm todas.
- Os valores vêm como a API os escreve, inclusive `"Sim"`/`"Não"` e o espaço no fim de `forma_tratamento` (`"Senador "`) na lista de senadores em exercício.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: detalhes, documentos, emendas, relatorias e prazos dos processos

Cinco tabelas da API de Dados Abertos do Senado, que se cruzam com `raspe.senado_processos()` pelo id do processo (`id` lá e nos detalhes, `id_processo` nas demais):

```python
import raspe

ids = list(raspe.senado_processos().raspar(pesquisa="inteligência artificial", ano=2023)["id"])
raspe.senado_processos_detalhes().raspar(id_processo=ids)   # ementa, situação, norma gerada, despachos
raspe.senado_documentos().raspar(id_processo=ids)           # pareceres, emendas, requerimentos, ofícios
raspe.senado_emendas().raspar(id_processo=ids)
raspe.senado_relatorias().raspar(id_processo=ids)
raspe.senado_prazos().raspar(id_processo=ids)

# Sem id do processo
raspe.senado_documentos().raspar(sigla_colegiado="CCJ", sigla_tipo="PARECER", data_inicio="2024-01-01")
raspe.senado_emendas().raspar(id_autor=5672)                # emendas de um senador
raspe.senado_relatorias().raspar(id_senador=[5672, 5012])   # relatorias de senadores, com as em curso
raspe.senado_relatorias().raspar(data_referencia="2024-11-12", sigla_tipo="PEC")
raspe.senado_prazos().raspar(data_inicio="2024-01-01", data_fim="2024-12-31")
```

Regras da API (vistas em 23/12/2026):

- Documentos, emendas e prazos: sem um filtro que tire o limite, a API devolveria só uma janela recente sem avisar e limita o período de cada consulta (6 meses nos documentos, 12 nas emendas e nos prazos). Nesse caso, a busca exige `data_inicio` (sem `data_fim`, vai até hoje) e o raspe divide o período em janelas. Tiram o limite: nos documentos, `id_processo`, `id_documento`, `codigo_materia`, `id_autor` e `id_ente_autor`; nas emendas, qualquer outro filtro; nos prazos, `id_processo`, `codigo_materia` e `data_referencia` (esta sem as datas). O período filtra pelo recebimento (documentos), pela apresentação (emendas) e pelo início do prazo, com as duas pontas incluídas.
- Relatorias: com `id_processo`, `codigo_materia` ou `id_senador`, vem o histórico inteiro; com `data_referencia`, as em curso naquele dia; sem nenhum deles, as em curso hoje. O raspe não oferece o período da API, que traz só as relatorias designadas **e encerradas** nele; para as designadas num período, busque por senador ou processo e filtre `data_designacao`. O filtro `numero` da API devolve sempre vazio e também fica de fora.
- O mesmo prazo pode valer para vários processos (o de sanção, por exemplo): sai numa linha por processo, com o mesmo `id`.
- Processo inexistente em `senado_processos_detalhes()` dá erro (a API responde 404); numa lista, o raspe avisa e segue com os outros.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: discursos e apartes

Cinco tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do pronunciamento (`codigo_pronunciamento`) e, com as tabelas de senadores, pelo código do senador:

```python
import raspe

# Pronunciamentos das sessões do período, de senadores e de autores externos, com a sessão
discursos = raspe.senado_discursos().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")
raspe.senado_discursos().raspar(sigla_casa="CN", data_inicio="2024-12-01")   # só as sessões do Congresso

# Discursos e apartes de senadores
raspe.senado_senadores_discursos().raspar(id_senador=825, data_inicio="2019-02-01")
raspe.senado_senadores_apartes().raspar(id_senador=[825, 5672])               # sem datas, a carreira inteira

# Texto integral
raspe.senado_discursos_texto().raspar(codigo_pronunciamento=list(discursos["codigo_pronunciamento"]))

# O mesmo texto no arquivo formatado, para gravar em disco
arquivo = raspe.senado_discursos_arquivo().raspar(codigo_pronunciamento=510287).iloc[0]
with open(f"510287.{arquivo['formato']}", "wb") as saida:
    saida.write(arquivo["conteudo"])
```

Regras da API (vistas em 24/12/2026):

- `senado_discursos()` exige `data_inicio` (sem `data_fim`, vai até hoje) e divide o período em janelas de um mês, o máximo que a API aceita. Vêm só as sessões com pronunciamento, uma linha por pronunciamento.
- `senado_senadores_discursos()` exige `data_inicio` e divide o período em janelas de 12 meses: sem datas a API não devolve nada, e com período maior que um ano devolve só o último ano, sem avisar. `senado_senadores_apartes()` não tem limite: sem datas vêm todos.
- Nos apartes, cada linha é o pronunciamento aparteado, e o partido e a UF na data são os do orador (`orador_*`), não os do senador pedido.
- `senado_discursos_texto()` traz o texto puro como a API o manda. O pronunciamento sem texto puro (16 de 707 no fim de dezembro de 2024, todos de duas sessões do Congresso) responde 404, como o código inexistente, e a linha sai com `texto` nulo. Em `senado_discursos_arquivo()`, o mesmo vale para `formato` e `conteudo`.
- `senado_discursos_arquivo()` traz o arquivo inteiro na memória: os vistos têm de 16 KB a 260 KB. A API chama todos de `.rtf`, mas parte é DOCX, e a coluna `formato` diz qual é.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: comissões

Quatro tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do colegiado (`codigo` na lista, `id_colegiado` nas demais):

```python
import raspe

# Colegiados em atividade (comissões, subcomissões, conselhos, frentes, comissões de MP), do Senado e do Congresso
comissoes = raspe.senado_comissoes().raspar()

# Cada colegiado, com cargos, eventos e a composição por bloco em listas
raspe.senado_comissoes_detalhes().raspar(id_colegiado=[34, 449])

# Composição atual (CCJ e CAE)
raspe.senado_comissoes_membros().raspar(id_colegiado=[34, 38])

# Quem teve vaga numa comissão do Congresso no período (a CCAI em 2025)
raspe.senado_comissoes_mistas_membros().raspar(id_colegiado=449, data_inicio="2025-01-01", data_fim="2025-12-31")
```

Regras da API (vistas em 24/12/2026):

- `senado_comissoes()` traz os 219 colegiados em atividade (77 do Senado, 142 do Congresso). Em 23 deles a API não tem os detalhes, e `senado_comissoes_detalhes()` sai vazia, como no código inexistente.
- `senado_comissoes_membros()` só traz a composição atual (na comissão encerrada, a última), de colegiados das duas Casas: 131 dos 219 têm membros, e os outros, como os Plenários, saem vazios. A vaga sem ninguém costuma vir como `VAGO`, sem código, mas nem sempre: na CAE faltam duas.
- `senado_comissoes_mistas_membros()` exige `data_inicio` (sem `data_fim`, vai até hoje) e só traz as comissões mistas permanentes (CCAI, CMO e afins) na legislatura atual: o período antes de 01/02/2023 sai vazio. A composição de hoje é a do período de hoje.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: composições por tipo

As listas prontas da API de Dados Abertos do Senado, um colegiado por linha, com cargos e membros em listas. Trazem só o que está em atividade hoje; para uma tabela com uma vaga por linha, use `senado_comissoes_membros()`:

```python
import raspe

# As comissões do Senado por tipo: só a lista, ou com membros, vagas vazias e subcomissões
raspe.senado_comissoes_tipo().raspar(tipo=["permanente", "cpi", "temporaria"])
raspe.senado_composicoes().raspar(tipo="permanente")

# Os colegiados do Congresso: comissões permanentes, de medida provisória, e os conselhos
raspe.senado_composicoes_congresso().raspar(tipo=["permanente", "mpv"])
raspe.senado_composicoes_congresso().raspar(tipo_geral="orgaos")

# As comissões mistas permanentes, e a composição de uma delas por dono da vaga
raspe.senado_comissoes_mistas().raspar()
raspe.senado_comissoes_mistas_composicao().raspar(id_colegiado=[449, 1664])

# As mesas diretoras
raspe.senado_mesa_senado().raspar()
raspe.senado_mesa_congresso().raspar()
```

Regras da API (vistas em 26/12/2026):

- `/composicao/lista/{tipo}` responde em dois formatos. As comissões do Senado (`permanente`, `cpi`, `temporaria`) estão em `senado_composicoes()`; os conselhos (`orgaos`) e as CPMIs (`cpmi`), em `senado_composicoes_congresso(tipo_geral=...)`, com as colunas de `senado_comissoes_detalhes()`, menos o fax e a agenda da secretaria, que a API não mandou em nenhum deles.
- Os tipos sem colegiado em atividade saem sem linhas: hoje, `orgaos` em `senado_comissoes_tipo()`, e `cpmi`, `veto`, `mistaEspecial`, `trabalhoCCS` e `representativa` no Congresso.
- Em `senado_composicoes()` e `senado_mesa_senado()`, o código do parlamentar vem no campo `Http` dos cargos e dos membros.
- As datas vêm em AAAA-MM-DD numas tabelas e em DD/MM/AAAA noutras, como a API as escreve.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: blocos e lideranças

Três tabelas da API de Dados Abertos do Senado, que se cruzam pelo código do bloco (`codigo_bloco`) e, com as tabelas de senadores, pelo código do parlamentar:

```python
import raspe

# Blocos do Senado em atividade, com os partidos que aderiram e os que saíram
blocos = raspe.senado_blocos().raspar()

# Cada bloco, com a composição e as lideranças em listas (o 239 é um bloco da Câmara)
raspe.senado_blocos_detalhes().raspar(codigo_bloco=[346, 239])

# Lideranças: as vigentes, a história do Senado e a de um senador
raspe.senado_liderancas().raspar()
raspe.senado_liderancas().raspar(casa="SF", vigente=["S", "N"])
raspe.senado_liderancas().raspar(codigo_parlamentar=5012)
```

Regras da API (vistas em 24/12/2026):

- `senado_blocos()` traz só os blocos em atividade no Senado (6). `senado_blocos_detalhes()` responde também a 83 blocos da Câmara, de 2015 em diante; o bloco inexistente sai vazio.
- `senado_liderancas()` sem filtro de código (`casa` e os de tipo não contam) traz só as lideranças vigentes. `vigente=["S", "N"]` faz duas consultas e traz a história inteira, desde 1995; `codigo_parlamentar`, `codigo_partido` e `codigo_bloco` trazem vigentes e encerradas.
- Não há filtro de período nas lideranças: com datas, a API só devolve a liderança contida inteira no período (da designação ao término, ou a hoje) e recusa mais de um ano. Para um período, pegue a história e filtre `data_designacao`.
- As mesas do Senado e do Congresso estão em `senado_mesa_senado()` e `senado_mesa_congresso()`, com os cargos, e `senado_comissoes_membros()` traz a composição.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: reuniões de comissão

Uma tabela da API de Dados Abertos do Senado, uma reunião por linha, que cruza com as comissões pelo código do colegiado (`colegiado_criador_codigo`, o `codigo` de `senado_comissoes()`):

```python
import raspe

# As reuniões de um período (exige data_inicio; sem data_fim, vai até hoje)
reunioes = raspe.senado_reunioes().raspar(data_inicio="2024-11-01", data_fim="2024-11-30")

# As reuniões de códigos dados, com o mesmo registro
raspe.senado_reunioes().raspar(id_reuniao=[8508, 8524])

# O endereço do PDF da pauta (ou "pautacheia", "resultado") da última reunião de cada comissão
raspe.senado_reunioes_documentos().raspar(sigla_comissao=["CCJ", "CAE"], tipo_documento="pauta")
```

Regras da API (vistas em 24/12/2026):

- A agenda por período corta a consulta em 31 dias depois do início, sem avisar: o raspador divide o período em janelas de um mês. A agenda começa em 2011.
- A consulta de um dia só vai à agenda do dia, e a janela do dia 1 ao último dia de um mês, à agenda do mês, com o mesmo registro da agenda do período (vistas em 26/12/2026).
- Os objetos da reunião (colegiado, tipo, sessão legislativa, presidente, local) viram colunas com prefixo; os colegiados, as datas, as partes da pauta e os vídeos ficam em listas. As coleções de dentro delas (os itens de pauta de cada parte) vêm como a API as manda, objeto quando há um só. Sem presidente, `presidente_liderancas` fica nula.
- O código inexistente sai sem linhas (a API responde 200 com corpo vazio).
- `senado_reunioes_documentos()` devolve só o endereço, sem baixar o PDF; a comissão inexistente, ou sem o documento pedido, sai sem linhas. A sigla vai escrita como em `senado_comissoes()` (`CEsp`), porque a API diferencia maiúsculas. O endereço dos documentos das demais reuniões está nas colunas `url_*` de `senado_reunioes()`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: sessões plenárias

Nove tabelas da API de Dados Abertos do Senado, que cruzam pelo código da sessão (`codigo_sessao` nas agendas e nos resultados, `id_sessao` nas tabelas por sessão), e a das legislaturas:

```python
import raspe

# A agenda do plenário num período, do Senado (SF) e do Congresso (CN); exige data_inicio
sessoes = raspe.senado_sessoes().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")

# Os itens da pauta e o registro das sessões (a pauta, os oradores, os usos da palavra)
pauta = raspe.senado_sessoes_pauta().raspar(id_sessao=sessoes["codigo_sessao"].unique().tolist())
raspe.senado_sessoes_detalhes().raspar(id_sessao=448189)

# O resumo (quem abriu e encerrou a sessão no painel, as partes, a Mesa) e o registro da sessão realizada
raspe.senado_sessoes_resumo().raspar(id_sessao=448189)
raspe.senado_sessoes_realizadas().raspar(id_sessao=448189)

# O resultado dos itens apreciados num período, um item por linha
resultados = raspe.senado_sessoes_resultados().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")

# A agenda do Congresso num período (desde maio de 2012), com o código e a sigla do tipo de sessão
congresso = raspe.senado_sessoes_congresso().raspar(data_inicio="2024-12-01", data_fim="2024-12-31")

# O resultado das sessões do Congresso nos dias dados, uma sessão por linha, com os itens em lista
raspe.senado_sessoes_resultados_congresso().raspar(data_sessao=congresso["data"].unique().tolist())

# A agenda do plenário dos próximos 30 dias, do calendário iCal; uid é o código da sessão
raspe.senado_sessoes_proximas().raspar()

# A legislatura de um dia, com as sessões legislativas
raspe.senado_legislaturas().raspar(data="2024-12-19")
```

Regras da API (vistas em 24/12/2026):

- A agenda e os resultados vêm por mês: uma consulta por mês do calendário, cortada em `data_fim`. A agenda começa em dezembro de 2014.
- Os resultados começam em fevereiro de 2004, mas só trazem a deliberação (`indicador_deliberacao`, `texto_resultado`) desde novembro de 2022: até 2018, o item vem sem ela, e de abril de 2017 a outubro de 2022 a API não traz nada (ali, o resultado está em `itens_resultado` de `senado_sessoes_pauta()`). A consulta que toca essa lacuna avisa (`UserWarning`). A data da sessão vem em AAAA-MM-DD até 2018 e em DD/MM/AAAA depois, como a API a manda. A sessão de mais de um dia repete os itens em cada dia: para contar deliberações, tire as repetidas por `codigo_sessao` e `codigo_item`.
- A sessão que passa da meia-noite aparece uma vez em cada dia, com o mesmo código: a linha da agenda é a sessão num dia (`codigo_sessao` e `data`).
- A consulta de um dia só (`data_inicio` igual a `data_fim`) vai às rotas de um dia da agenda e do resultado, que trazem os mesmos campos, sem buscar o mês inteiro.
- A sessão sem pauta (as solenes, as não deliberativas) sai sem linhas em `senado_sessoes_pauta()`, e a sessão inexistente levanta `APIError` (a API responde 404); numa lista de sessões, ela fica de fora do resultado, com um aviso.
- A agenda do Congresso vai numa consulta só, com os dois dias inclusive. Traz as sessões do Congresso da agenda do mês, com o código e a sigla do tipo de sessão e o feriado, e o texto em outra grafia (`16ª Sessão`, o número da matéria sem zeros à esquerda).
- O resultado do Congresso é de um dia (`data_sessao`, um ou uma lista), num formato que mudou com os anos: até 2017 a sessão vem sem código nem legislatura, e em 2015 e 2016 os itens vêm por parte da sessão (`pautas`). O código da sessão só cruza com o da agenda desde 15/08/2024. De abril de 2017 a 2019 a API não traz nada, e de 2020 a 2022 falta parte dos dias; o dia sem resultado sai sem linhas.
- O resumo traz o login e o nome de quem registrou a abertura, o encerramento, as partes e a Mesa no painel, como a API os publica (o login é, em parte, o CPF). A sessão realizada (`senado_sessoes_realizadas()`) traz as colunas `encontro_realizado_*` do detalhe, sem o prefixo; a não realizada sai sem linhas.
- As próximas sessões (`senado_sessoes_proximas()`) vêm do calendário iCal dos 30 dias seguintes ao da consulta: as colunas são as propriedades do evento (`dtstart`, `dtend`, `summary`, `location`, `organizer`, `description`), com as datas em AAAAMMDDTHHMMSS, sem fuso. Para um período qualquer, com mais campos, use `senado_sessoes()`.
- No detalhe, as coleções (a pauta, os oradores, as leituras, os segmentos dos dias, os usos da palavra) ficam em listas. Sem sessão realizada, as colunas `encontro_realizado_*` ficam nulas. A coluna `informacao` às vezes traz o histórico das mudanças de situação com o usuário do servidor que as fez, como a API o publica.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: listas de referência

`raspe.senado_referencias()` traz os tipos, siglas, classes e códigos que as demais tabelas do Senado usam. A `tabela` é uma de 27 listas (valor ou lista), pelo caminho na API:

```python
import raspe

siglas = raspe.senado_referencias().raspar(tabela="processo/siglas")
varias = raspe.senado_referencias().raspar(tabela=["composicao/lista/partidos", "plenario/lista/legislaturas"])
```

Regras da API (vistas em 24/12/2026):

- Cada lista tem colunas próprias, e a tabela junta todas: a coluna que a lista não traz fica vazia. As listas de `processo/` e de `composicao/lideranca/` têm o código em `id`, e as demais (e `processo/classes`), em `codigo`; as de siglas, como `processo/destinos`, não têm código.
- As sessões legislativas de cada legislatura (`sessoes_legislativas`) e a árvore de `processo/classes` (`filhos`) ficam em listas, com as chaves da API.
- `processo/entes` é a maior lista (12 mil entes, 2,5 MB).
- `senador/partidos` e `composicao/lista/partidos` redirecionam ao mesmo arquivo e dão as mesmas linhas (visto em 26/12/2026). `plenario/legislatura/{data}`, uma linha de `plenario/lista/legislaturas`, é `raspe.senado_legislaturas()`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: o que tramita hoje

Quatro contagens da API de Dados Abertos do Senado, retratos do dia da consulta (sem período):

```python
import raspe

# Os autores de processos em tramitação, com quantos processos de cada um tramitam
autores = raspe.senado_autores().raspar()

# Quantos processos estão em cada colegiado, por tipo e ano (filtros opcionais)
pecs = raspe.senado_processos_em_tramitacao().raspar(sigla_tipo="PEC")

# Quantos processos de cada senador estão em cada comissão: por comissão ou por senador
raspe.senado_distribuicao_autoria().raspar(sigla_comissao="CCJ")
raspe.senado_distribuicao_autoria().raspar(id_senador=5012)

# Quantos processos de uma comissão cada senador relata, pela unidade em que estão hoje
raspe.senado_distribuicao_relatoria().raspar(sigla_comissao=["CCJ", "CAE"])
```

Regras da API (vistas em 24/12/2026):

- O parlamentar autor por mais de um mandato (deputado e depois senador) vem uma vez por forma de tratamento em `senado_autores()`.
- Em `senado_processos_em_tramitacao()`, os processos fora de colegiado vêm sem código nem sigla, e há dois `PLEN`, o do Senado (1998) e o do Congresso (1999).
- `senado_distribuicao_autoria()` exige `sigla_comissao` ou `id_senador`: sem nenhum dos dois, a API devolve a lista vazia.
- Na relatoria, o mesmo senador vem uma vez por unidade em que estão os processos que relata, e a unidade às vezes falta.
- Comissão, sigla ou ano sem processo devolvem a tabela vazia, sem erro.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: vetos presidenciais

Três tabelas da API de Dados Abertos do Senado (os vetos são do Congresso Nacional), que cruzam pelo código do veto (`codigo` nos vetos, `id_veto` nos dispositivos) e do dispositivo (`codigo` nos dispositivos, `id_dispositivo` nas votações):

```python
import raspe

# Os vetos de um ano, ou de uma situação (encerrados, aposrcn, antesrcn)
vetos = raspe.senado_vetos().raspar(ano=2024)
tramitando = raspe.senado_vetos().raspar(situacao=["aposrcn", "antesrcn"])

# Os dispositivos de cada veto, com a razão do veto e o resultado
dispositivos = raspe.senado_vetos_dispositivos().raspar(id_veto=vetos["codigo"].tolist())

# A votação nominal de um dispositivo, com os votos da Câmara e do Senado em listas
raspe.senado_vetos_votacoes().raspar(id_dispositivo=32549)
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

# A pesquisa, por tipo, número, ano ou dia da assinatura
leis = raspe.senado_normas().raspar(tipo="LEI", ano=2024)
raspe.senado_normas().raspar(data="2024-12-30")

# O detalhe, pelo código, pela URN ou por tipo/número/ano
detalhes = raspe.senado_normas_detalhes().raspar(codigo=leis["id"].tolist())
raspe.senado_normas_detalhes().raspar(identificacao="LEI/14133/2021")

# O catálogo de termos que indexa as normas
raspe.senado_termos().raspar(pesquisa="saude")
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

# Os lotes de emendas, um por autor e projeto
lotes = raspe.senado_orcamento_lotes().raspar()

# Os ofícios de apoio às emendas: todos, pelo protocolo de apresentação ou, sem protocolo, pelo código
oficios = raspe.senado_orcamento_oficios().raspar()
raspe.senado_orcamento_oficios().raspar(protocolo="CD261249149000")
raspe.senado_orcamento_oficios().raspar(codigo=1322)
```

Regras da API (vistas em 24/12/2026):

- As duas listas vêm inteiras, sem filtro nem paginação: 7.513 lotes (2,5 MB) e 1.558 ofícios (8,6 MB).
- O detalhe do ofício vai pelo protocolo de apresentação. Cerca de um em cada cinco ofícios não tem protocolo e vai pelo `id`, em `codigo`; o ofício com protocolo não sai pelo `id`. O protocolo ou código inexistente responde 404, e o raspe levanta `APIError`; numa lista, o que falta fica de fora, com um aviso.
- As emendas de cada ofício ficam numa lista de objetos, como a API as escreve. Parte delas vem só com tipo, favorecido e órgão, sem número nem autor. O favorecido quase sempre é pessoa jurídica, mas algumas emendas trazem um CPF no campo `cnpjFavorecido`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: notas taquigráficas e vídeos

Três tabelas da API de Dados Abertos do Senado, pela sessão plenária (`id_sessao`, o `codigo_sessao` de `senado_sessoes()`) ou pela reunião de comissão (`id_reuniao`, o `codigo` de `senado_reunioes()`):

```python
import raspe

# O texto das notas, um quarto (trecho de cerca de 4 minutos) por linha, com as falas em lista
raspe.senado_notas_taquigraficas().raspar(id_sessao=597365)
raspe.senado_notas_taquigraficas().raspar(id_reuniao=[15066, 15014])

# Os trechos de vídeo, um por fala, com os endereços do vídeo e do áudio
raspe.senado_videos().raspar(id_reuniao=15014)

# Se a reunião tem notas (S ou N), com o endereço da página delas
raspe.senado_reunioes_notas().raspar(id_reuniao=[15061, 15032])
```

Regras da API (vistas em 24/12/2026):

- O encontro sem notas ou sem vídeo responde 404, igual ao código inexistente. Parte das sessões e reuniões recentes não tem um ou outro; nas sessões de 2015 vistas, há vídeo e não há notas. O raspe confere se a sessão ou a reunião existe (uma consulta a mais, só no 404): o encontro que existe sai sem linhas, e o código que não existe levanta `APIError` (numa lista, fica de fora, com um aviso).
- As notas repetem em cada quarto a data e o número do encontro e os dados da sessão (`dados_sessao_`) ou da reunião (`dados_reuniao_`). As falas do quarto (orador, papel e, na sessão, partido e UF) ficam numa lista de objetos, como a API as escreve.
- A reunião inexistente sai sem linhas em `senado_reunioes_notas()`, porque a API responde 200 sem corpo.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: gastos, benefícios e gabinetes dos senadores

Seis tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

# As despesas da cota parlamentar (CEAPS) de um ano, uma por linha
ceaps = raspe.senado_ceaps().raspar(ano=2025)
ceaps = raspe.senado_ceaps().raspar(ano=2025, formato="csv")  # as mesmas despesas, pelo CSV da API

# O resumo anual dos recursos de um senador em exercício: cota, gastos fora dela, benefícios e pessoal
raspe.senado_recursos_utilizados().raspar(id_senador=5012, ano=2024)
raspe.senado_recursos_utilizados().raspar(id_senador=[5012, 5672])  # sem ano, o ano corrente

# Quem recebe auxílio-moradia ou ocupa imóvel funcional, e os escritórios de apoio nos estados
raspe.senado_auxilio_moradia().raspar()
raspe.senado_escritorios_apoio().raspar()

# O gabinete de cada senador em exercício: contato, chefe de gabinete, nascimento e mandato
raspe.senado_gabinetes().raspar()
raspe.senado_gabinetes().raspar(id_senador=[5012, 5672])
raspe.senado_gabinetes().raspar(formato="hal")  # a mesma lista, com os links de cada senador

# Quantos senadores, aposentados e pensões constam da folha de pagamento, por data
raspe.senado_quantitativos_senadores().raspar()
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
| `raspe.senado_contratos()` | contrato, acordo, credenciamento ou ata | `status`, `ano`, `numero`, `fornecedor`, `cnpj_cpf`, `sub_especie`, `objeto`, `mao_de_obra`, `obra_engenharia` |
| `raspe.senado_atas_registro_preco()` | ata de registro de preços | `status`, `ano`, `numero`, `fornecedor`, `cnpj_cpf`, `objeto`, `obra_engenharia` |
| `raspe.senado_notas_empenho()` | nota de empenho | os mesmos das atas |
| `raspe.senado_empresas_contratadas()` | empresa, com os contratos e as atas dela em lista | `nome`, `cnpj_cpf`, `status`, `mao_de_obra` |
| `raspe.senado_licitacoes()` | licitação, com os avisos e documentos em lista | `numero`, `objeto` |
| `raspe.senado_contratacoes_diretas()` | dispensa ou inexigibilidade, com o valor | `ano`, `vigentes` |
| `raspe.senado_licitacoes_convocacoes()` | chamamento, audiência pública ou manifestação de interesse | nenhum |
| `raspe.senado_licitacoes_credenciamentos()` | edital de credenciamento | nenhum |

```python
import raspe

contratos = raspe.senado_contratos().raspar()  # de todas as situações, na coluna status
vigentes = raspe.senado_contratos().raspar(status="VIGENTE", sub_especie="CT")
notas = raspe.senado_notas_empenho().raspar(ano=2024, formato="csv")  # pelo CSV da API, com menos colunas
diretas = raspe.senado_contratacoes_diretas().raspar(ano=2024)

licitacoes = raspe.senado_licitacoes().raspar()
de_2024 = licitacoes[licitacoes["abertura"].str.startswith("2024")]
```

Regras da API (vistas em 24/12/2026):

- Sem situação, a API devolve só os 2.421 contratos vigentes e em renovação e omite os 6.109 encerrados. O raspe pede as três situações por padrão, uma consulta cada, e põe a situação na coluna `status`, que a API não traz na linha. Nas atas e notas de empenho, `status` é `VIGENTE` ou `ENCERRADO`, e o padrão pede as duas.
- Cada lista tem a sua numeração: o `id` 6433 é um acordo em `senado_contratos()` e uma ata de outra empresa em `senado_atas_registro_preco()`. As 713 atas estão também nos contratos (`sub_especie="RP"`), com o `id` mais 10.000.000: ao juntar as duas tabelas, tire a repetição. Quatro notas de empenho de 2008 e 2009 só estão nos contratos (`sub_especie="NE"`).
- O objeto diferencia maiúsculas, minúsculas e acentos (`medicamentos` acha, `MEDICAMENTOS` não). Nas atas e notas, escreva o `fornecedor` em maiúsculas; nos contratos e nas empresas, a API passa o termo para maiúsculas, e não acha os fornecedores cadastrados com minúsculas (80 dos 8.530 contratos, como os da UpToDate, Inc.): para não perdê-los, busque por `cnpj_cpf` ou filtre a tabela inteira. O `cnpj_cpf` vale com ou sem pontuação. O `ano` é o da numeração, e não o da assinatura.
- `senado_empresas_contratadas()` traz os fornecedores de contratos, cartas-contrato, atas e notas de empenho. Quem só tem acordo, convênio ou credenciamento não está na lista da API. A lista também omite algumas empresas, sem dizer quais (5 de 3.000, quase todas estrangeiras sem CNPJ), que às vezes aparecem numa busca por `nome`. O raspe avisa disso em toda busca, salvo a que acha a empresa pelo `cnpj_cpf`; confira a que faltar em `senado_contratos()`.
- O filtro de data das licitações não funciona na API (responde 404 a qualquer período), e o raspe não o oferece: as 2.786 licitações vêm inteiras, e o corte é pela coluna `abertura`.
- Em `senado_contratacoes_diretas()`, `id_contratacao` é o `id` do contrato ou o da nota de empenho, conforme o endereço em `links`. O raspe separa o valor, que a API manda em texto (`16.277,10 BRL`), em `valor` (número) e `moeda`: três das 2.129 contratações estão em dólar ou euro.
- `formato="csv"` vale nas cinco primeiras tabelas. As linhas são as mesmas; faltam colunas como o CNPJ, o processo e a modalidade nos contratos, atas e notas, e as listas nas empresas e licitações, que saem nulas.
- O fornecedor pessoa física vem com o CPF mascarado pela API (`123.***.***-45`) e com o nome.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: ex-senadores aposentados e pensionistas

Três tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

# Os ex-senadores aposentados, com a remuneração
aposentados = raspe.senado_senadores_aposentados().raspar()
aposentados = raspe.senado_senadores_aposentados().raspar(formato="csv")  # as mesmas linhas, pelo CSV da API

# Os de um regime, com a data da aposentadoria: IPC (Instituto de Previdência dos Congressistas) ou
# PSSC (Plano de Seguridade Social dos Congressistas)
raspe.senado_senadores_aposentados_regime().raspar(regime="ipc")
raspe.senado_senadores_aposentados_regime().raspar(regime=["ipc", "pssc"])

# Os pensionistas de ex-senadores, pelo IPC
raspe.senado_senadores_pensionistas().raspar()
```

Regras da API (vistas em 24/12/2026):

- As listas vêm inteiras, sem filtro.
- A remuneração sai como número, em reais (a API manda o texto `30.416,22`). A API não diz o mês a que ela se refere nem se é bruta.
- As duas tabelas de aposentados não batem por um nome: a primeira traz 59 (37 do IPC e 22 do PSSC), e a por regime, 37 e 21. Os 58 desta estão na outra, com as mesmas datas; o que falta é um do PSSC, aposentado em 2018.
- As datas mudam de formato: AAAA-MM-DD em `senado_senadores_aposentados()`, DD/MM/AAAA nas outras duas.
- Dos 71 pensionistas, 70 têm `data_fim` `---` (sem data para acabar); `pd.to_datetime(df["data_fim"], format="%d/%m/%Y", errors="coerce")` deixa essas nulas. A lista não diz de qual ex-senador é a pensão, e a API não tem a do PSSC.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: cadastro de servidores

Nove tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

# O cadastro de quem tem ou teve vínculo com o Senado: inteiro, filtrado ou por recorte
raspe.senado_servidores().raspar()
raspe.senado_servidores().raspar(situacao="ATIVO", vinculo="EFETIVO", cargo="ADVOGADO")
raspe.senado_servidores().raspar(recorte="ativos", formato="csv")

# Os ativos, com o dia da admissão, a jornada, o afastamento e a lotação na hierarquia
raspe.senado_servidores_ativos().raspar()

# Os aposentados, por vínculo ou por matrícula
raspe.senado_servidores_aposentados().raspar(vinculo=["efetivos", "comissionados"])
raspe.senado_servidores_aposentados().raspar(matricula_efetivo=38511)

# Os cedidos ao Senado e pelo Senado
raspe.senado_servidores_cedidos_ao_senado().raspar(grupo=["cedidos/para-senado", "cedidos/infraero-para-senado"])
raspe.senado_servidores_cedidos_pelo_senado().raspar()

# As exonerações, os pensionistas, as listas de cargos e lotações e os estagiários
raspe.senado_servidores_exonerados().raspar()
raspe.senado_servidores_pensionistas().raspar()
raspe.senado_servidores_referencias().raspar(tabela="lotacoes")
raspe.senado_estagiarios().raspar()
```

Regras da API (vistas em 24/12/2026):

- Cada lista vem inteira, sem paginação. O cadastro tem 23.129 registros (9,8 MB em JSON, 4,2 MB em CSV), entre ativos, aposentados e desligados, e inclui os parlamentares.
- Os recortes `ativos`, `inativos`, `comissionados` e `efetivos` são filtros prontos do cadastro. A API ignora os outros filtros neles, e o raspe recusa a combinação. `inativos` são os aposentados (a situação `APOSENTADO`; nenhum registro tem a situação `INATIVO`); `comissionados` e `efetivos` incluem os desligados. Um recorte de situação e um de vínculo na mesma lista repetem registros: tire a repetição por `sequencial`, que é único no cadastro.
- `cargo` casa o nome inteiro, e `lotacao`, a sigla. O filtro que não acha nada sai vazio.
- `formato="csv"` vale no cadastro e nos pensionistas, com os mesmos registros e valores do JSON. No cadastro, falta só o código da função.
- `senado_servidores_ativos()` não traz os parlamentares: são 6.613, contra 6.697 no recorte `ativos`.
- `cedidos/para-senado` (175) não inclui os da Infraero (53). `exercicio-provisorio` veio vazio, e o Swagger não descreve os campos dele: as colunas são as do cabeçalho do CSV que a API publica.
- As exonerações começam em 2022, e a mesma pessoa pode ter várias. A lista de cargos repete nomes, e a de lotações só tem parte das siglas do cadastro.
- As datas vêm em AAAA-MM-DD nos pensionistas e em DD/MM/AAAA nas demais tabelas.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: suprimento de fundos

Cinco tabelas da API de Dados Abertos Administrativos do Senado sobre o suprimento de fundos, o adiantamento a um servidor para despesas que não esperam a contratação normal. Todas pedem `ano`, um por vez:

```python
import raspe

# Quem recebeu suprimento de fundos e os atos de concessão
raspe.senado_supridos().raspar(ano=2025)
raspe.senado_supridos_atos().raspar(ano=2025)

# Os empenhos dos atos
raspe.senado_supridos_empenhos().raspar(ano=2025)

# As compras: transações desde 2020, movimentações até 2019
compras = raspe.senado_supridos_transacoes().raspar(ano=2025)
total = compras.drop_duplicates("id")["valor"].sum()  # o valor se repete em cada objeto da transação
antigas = raspe.senado_supridos_movimentacoes().raspar(ano=2018)
total = antigas.drop_duplicates(["ano", "id"])["valor"].sum()  # o id se repete entre os anos

# Qualquer uma delas, pelo CSV da API
raspe.senado_supridos_transacoes().raspar(ano=2025, formato="csv")
```

Regras da API (vistas em 24/12/2026):

- A série começa em 2013. O ano fora dela sai vazio, como as transações até 2019 e as movimentações de 2020 em diante.
- `codigo_ato_concessao` liga as tabelas; `codigo_suprido`, nos atos, é o `codigo` dos supridos. `senado_supridos()` traz uma linha por ato, e quem recebeu vários se repete (198 linhas e 60 pessoas em 2025).
- As transações saem com uma linha por objeto comprado, e as movimentações, com uma por subtipo de despesa, como no CSV da API. Os campos da compra, inclusive o `valor`, se repetem nessas linhas. A transação sem objetos (três na série) fica com uma linha.
- **Subtipos trocados nas movimentações.** A API usa o mesmo código para movimentações diferentes (532 códigos, sempre com uma de 2018 e outra de 2014 a 2018) e dá às duas os subtipos de ambas: são 1.064 das 3.230 movimentações. O `valor` da movimentação não é afetado; as colunas `subtipo_*` são. Em três códigos, as duas são de 2018, e a API traz uma delas duas vezes e deixa a outra de fora: o total certo do ato é o `valor_total_movimentacoes` de `senado_supridos_atos()`. Para achar os códigos repetidos, baixe os anos de 2014 a 2018.
- Em 141 atos (140 de 2026), `empenhos` vem nulo mesmo com `valor_total_empenhos` maior que zero, e o ato também falta em `senado_supridos_empenhos()`. Quais são muda de um dia para o outro.
- O CSV traz as mesmas linhas, com menos colunas nas três primeiras tabelas: faltam o ato (nos supridos), as listas e a publicação no boletim (nos atos) e as datas (nos empenhos), que saem nulos.
- A API publica o CPF do fornecedor pessoa física sem máscara (em `inscricao` e, às vezes, no nome do microempreendedor), e o raspe não o altera.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: folha de pagamento e horas extras

```python
import raspe

# A folha de um mês, uma linha por pessoa e tipo de folha (Normal ou Suplementar)
raspe.senado_remuneracoes().raspar(ano=2026, mes=11)
raspe.senado_remuneracoes().raspar(ano=2025, mes=list(range(1, 13)))  # o ano inteiro, uma consulta por mês
raspe.senado_remuneracoes().raspar(ano=2026, mes=11, formato="csv")   # as mesmas linhas, pelo CSV da API

# As horas extras pagas num mês, uma linha por servidor e mês de prestação, com os dias em lista
raspe.senado_horas_extras().raspar(ano=2026, mes=11)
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

raspe.senado_quantitativos_pessoal().raspar()              # efetivos, aposentados e pensões por padrão da carreira
raspe.senado_quantitativos_cargos_funcoes().raspar()       # cargos em comissão e funções por nível
raspe.senado_previsao_aposentadoria().raspar()             # servidores por mês em que adquirem o direito
raspe.senado_quadro_estabilidade().raspar()                # estáveis e não estáveis por cargo
raspe.senado_diretores_coordenadores().raspar()            # titular e substituto de cada setor
raspe.senado_quadro_cargos_efetivos().raspar()             # cargos ocupados e vagos por especialidade
raspe.senado_quadro_cargos_efetivos_categorias().raspar()  # os totais por categoria e o geral
raspe.senado_quadro_funcoes_comissionadas().raspar()       # funções ocupadas e livres por referência
```

Regras da API (vistas em 24/12/2026):

- Os dois quantitativos aceitam `formato="csv"`, com as mesmas linhas.
- Em `senado_quantitativos_pessoal()`, `vagos` e `total_ativo` são do `grupo` inteiro e se repetem em cada linha dele: não os some entre as linhas.
- Nos quadros que comparam duas datas (`_ant` e `_hoje`), a API não diz qual é a data anterior.
- Os diretores e coordenadores têm também a rota agrupada por setor superior, que `formato="agrupado"` escolhe: as linhas são as mesmas.
- Em `senado_quadro_cargos_efetivos_categorias()`, a última linha é o total geral, com `categoria` nula: tire-a antes de somar.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Senado: detalhes das contratações, terceirizados e aprendizes

Dez tabelas da API de Dados Abertos Administrativos do Senado (`adm.senado.gov.br`):

```python
import raspe

# Por contratação: o tipo (contratos, atas_registro_preco ou notas_empenho) e o id, valor ou lista
raspe.senado_contratacoes_itens().raspar(id_contratacao=["contratos/9373", "notas_empenho/7593"])
raspe.senado_contratacoes_garantias().raspar(id_contratacao="contratos/9373")
pagamentos = raspe.senado_contratacoes_pagamentos().raspar(id_contratacao="contratos/3931")

# Por pagamento: a contratação e o id do pagamento
ids = (pagamentos["id_contratacao"] + "/" + pagamentos["id"].astype(str)).tolist()
raspe.senado_contratacoes_pagamentos_documentos().raspar(id_pagamento=ids[:3])
raspe.senado_contratacoes_pagamentos_empenhos().raspar(id_pagamento="contratos/3931/3862")

# Por contrato, ata e licitação
raspe.senado_contratos_aditivos().raspar(id_contrato=9373)
raspe.senado_atas_acionamentos().raspar(id_ata=423)
raspe.senado_licitacoes_detalhamentos().raspar(id_licitacao=202)
raspe.senado_licitacoes_detalhamentos().raspar(id_detalhamento="202/322")  # um só, com a licitação dele

# Terceirizados (todos ou de um contrato) e menores aprendizes
raspe.senado_terceirizados().raspar()
raspe.senado_terceirizados().raspar(id_contrato=9373, situacao="ATIVO", formato="csv")
raspe.senado_menores_aprendizes().raspar()
```

Regras da API (vistas em 24/12/2026):

- Contratos, atas e notas de empenho repetem números entre si, e por isso `id_contratacao` leva o tipo na frente. A lista de contratos da API inclui 114 atas com o id somado a 10.000.000: com esse id nada é encontrado, e o raspe levanta `ValidationError` com o id da ata, que se usa como `atas_registro_preco/<id>`.
- A contratação sem registros sai vazia, como o id inexistente: a API não distingue os dois.
- Só seis contratos têm pagamentos (2412, 3729, 3734, 3740, 3842 e 3931). O campo `documentos_fiscais` de cada pagamento traz os documentos da contratação inteira, iguais em todos; os de cada pagamento estão em `senado_contratacoes_pagamentos_documentos()`.
- `formato="csv"` traz as mesmas linhas. O CSV dos itens não tem a data de atualização, e o dos detalhamentos só traz o número da licitação. O CSV dos pagamentos vem só com o cabeçalho, mesmo nos seis contratos que os têm (visto em 25/12/2026): `senado_contratacoes_pagamentos()` sai vazio com um `UserWarning`, e o JSON, o padrão, traz os pagamentos.
- Em sete contratos (6244, 6245, 6246, 6446, 6447, 6448 e 7251), parte dos aditivos sai em duas linhas iguais, como a API as manda, com um `UserWarning` que cita os contratos. Tire a repetição com `drop_duplicates()` antes de somar, mas confira esses contratos em outra fonte: em seis deles a API tem dois registros do mesmo aditivo, com `id` e valor diferentes, e mostra um só, que muda de um dia para o outro (o aditivo 2 do 6245 veio com 57.240,00 em 24/12/2026 e sem valor em 25/12/2026).
- Os 3.278 terceirizados têm o CPF mascarado pela API, como os 89 aprendizes. O `id` do terceirizado é o do item do contrato, e se repete: não identifica a pessoa. `situacao` só vale com `id_contrato`, e todos vistos estão `Ativo`.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### CAPES (Portal de Periódicos)

```python
import raspe

df = raspe.capes().raspar(pesquisa="natjus")
df.to_excel("artigos_capes.xlsx", index=False)
```

### CAPES: docentes da pós-graduação

Uma linha por vínculo entre docente e programa em cada ano, dos [dados abertos da CAPES](https://dadosabertos.capes.gov.br):

```python
df = raspe.capes_docentes().raspar(ano_inicio=2016, ano_fim=2024, area_avaliacao="direito")
permanentes = df[df["ds_categoria_docente"] == "PERMANENTE"]
permanentes.groupby("an_base")["id_pessoa"].nunique()  # pessoas, e não vínculos
```

- **Filtros.** `ano_inicio` é obrigatório; sem `ano_fim`, vai até o último ano publicado (2024, em dezembro de 2026). `area_avaliacao` aceita parte do nome; `instituicao`, a sigla inteira ou palavras seguidas do nome; `uf`, a do programa; `categoria`, `"permanente"`, `"colaborador"` ou `"visitante"`.
- **Vínculos e pessoas.** Quem atua em dois programas aparece em duas linhas. Para contar pessoas, use `id_pessoa`.
- **De 2004 a 2012** a CAPES publica um arquivo só, com outras colunas. O raspador não o lê.
- **Cache.** Cada ano tem de 37 a 52 MB, baixados na primeira busca e guardados em `~/.cache/raspe`; para usar outra pasta, passe `pasta_cache="..."`. O arquivo só é baixado de novo quando a data dele muda no catálogo.
- **Dados pessoais.** A tabela traz nome, ano de nascimento e nacionalidade dos docentes. O CPF mascarado e o número do passaporte, que vêm no arquivo da CAPES, são retirados antes de ele entrar no cache.

### INPI: patentes e marcas

Os microdados do INPI (BADEPI) saem uma vez por ano. Cada tabela é uma fábrica, e `no_pedido` liga umas às outras:

| Patentes | Marcas | O que traz | Filtros, além de `no_pedido` |
|---|---|---|---|
| `inpi_patentes()` | `inpi_marcas()` | Um pedido por linha: título, ano e datas | `ano_inicio`, `ano_fim`, `titulo` |
| `inpi_patentes_depositantes()` | `inpi_marcas_depositantes()` | Nome, domicílio e CNPJ | `nome`, `uf` |
| `inpi_patentes_inventores()` | | Nome e domicílio | `nome`, `uf` |
| `inpi_patentes_despachos()` | `inpi_marcas_despachos()` | Código, data e número da RPI | `codigo_despacho`, `data_inicio`, `data_fim` |
| `inpi_patentes_ipc()` | `inpi_marcas_classes()` | Classificação (IPC ou Nice) | `ipc` ou `classe_nice` |
| `inpi_patentes_pct()` | | Pedido e publicação internacionais, só da numeração de 2012 em diante | |
| `inpi_patentes_prioridades()` | | Número e país do pedido de origem, só da numeração de 2012 em diante | |

```python
# Depósitos de patente por ano
pedidos = raspe.inpi_patentes().raspar(ano_inicio=2010, ano_fim=2013)
pedidos["ano"].value_counts()

# As marcas de um depositante: a lista de pedidos é lida de uma vez
clube = raspe.inpi_marcas_depositantes().raspar(nome="sociedade esportiva palmeiras")
marcas = raspe.inpi_marcas().raspar(no_pedido=clube["no_pedido"].tolist())
```

- **Só pedidos de 2000 em diante.** A contagem de depósitos por ano sai certa. O número de concessões por ano e o tempo até a concessão saem **menores que os reais**, sobretudo nos primeiros anos, porque faltam os pedidos feitos antes de 2000. Em 2010, a base tem 3.073 concessões, e um artigo que usou a estatística do INPI conta 3.609. A busca por `codigo_despacho="16.1"`, a concessão, avisa disso.
- **Filtro.** As tabelas têm até milhões de linhas, e a busca pede ao menos um filtro. As de PCT e de prioridades dispensam.
- **Número do pedido.** Na grafia do INPI, sem `BR`, espaços nem dígito verificador: `102012000290`, `PI0300001`.
- **Cache.** A primeira busca baixa só a tabela pedida, de 3 a 146 MB, e a guarda em `~/.cache/raspe`; para usar outra pasta, passe `pasta_cache="..."`. A página do INPI é conferida uma vez por dia, e a tabela só é baixada de novo quando a versão da base ou o endereço muda. Se o INPI corrigir o arquivo sem mudar nenhum dos dois, apague a pasta `inpi` do cache.
- **Dados pessoais.** As tabelas de depositantes e inventores trazem o nome de pessoas físicas. O CPF, que o INPI publica mascarado, é retirado antes de o arquivo entrar no cache; fica só o CNPJ.
- **Ainda fora.** Desenhos industriais, contratos, programas de computador, indicações geográficas, topografias e a base de PI e gênero.

### CARF (Conselho Administrativo de Recursos Fiscais)

`raspe.carf()` consulta a [pesquisa de acórdãos do CARF](https://acordaos.economia.gov.br), que inclui os antigos Conselhos de Contribuintes e a Câmara Superior de Recursos Fiscais. `raspe.carf_inteiro_teor()` baixa os PDFs.

```python
from pathlib import Path

import raspe

df = raspe.carf().raspar(pesquisa='"stock options"', data_fim="2023-04-20")
df = raspe.carf().raspar(pesquisa='"stock options" OR "opção de compra de ações"', relator="Maria Helena Cotta Cardozo")

# O inteiro teor, um pedido por acórdão
pdfs = raspe.carf_inteiro_teor().raspar(arquivo_pdf=list(df["arquivo_pdf"].dropna()))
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

### CFM (Conselho Federal de Medicina)

Normas do CFM e dos Conselhos Regionais de Medicina (CRMs): resoluções, pareceres, emendas, normas e decisões.

```python
import raspe

df = raspe.cfm().raspar(pesquisa="doença rara", uf="SP")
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

# Buscar atos normativos sobre doenças raras
df = raspe.ans().raspar(pesquisa="doença rara")
df.to_excel("atos_ans.xlsx", index=False)
```

### Exemplo: ANVISA (Agência de Vigilância Sanitária)

```python
import raspe

# Buscar atos normativos sobre medicamentos
df = raspe.anvisa().raspar(pesquisa="medicamento órfão")
df.to_excel("atos_anvisa.xlsx", index=False)
```

### Exemplo: SaudeLegis (Ministério da Saúde)

```python
import raspe

# Buscar normas sanitárias
df = raspe.saudelegis().raspar(pesquisa="doença rara")
df.to_excel("normas_saude.xlsx", index=False)
```

### Dados retornados (ANS/ANVISA)

As colunas estão em [`docs/colunas.md`](docs/colunas.md#raspeans-e-raspeanvisa).

### Modo visual (debug)

Se precisar visualizar o navegador durante a coleta (útil para debug):

```python
# Executa com navegador visível
df = raspe.ans(headless=False).raspar(pesquisa="doença rara")
```

---

## 📰 Folha de São Paulo

O raspador da Folha de São Paulo permite buscar notícias por termo de pesquisa, filtrar por tipo de conteúdo e período.

### Exemplo de uso

```python
import raspe

# Criar raspador
folha = raspe.folha()

# Busca simples
dados = folha.raspar(pesquisa="educação")

# Busca com filtros
dados = folha.raspar(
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

# Criar raspador com sua API key
nyt = raspe.nyt(api_key="sua-api-key-aqui")

# Busca simples
dados = nyt.raspar(pesquisa="climate change", ano=2024)

# Busca com intervalo de datas
dados = nyt.raspar(
    pesquisa="Brazil",
    data_inicio="2024-01-01",
    data_fim="2024-06-30"
)

# Busca com filtros avançados (seção específica)
dados = nyt.raspar(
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
| `raspe.camara_votacoes()` | votação | `data_inicio` e `data_fim`; ou `id_proposicao`, `id_orgao` ou `id_evento` |
| `raspe.camara_votacoes_detalhes()` | votação, com efeitos e proposições afetadas | `id_votacao` |
| `raspe.camara_votos()` | voto de um deputado numa votação nominal | `id_votacao` |
| `raspe.camara_orientacoes()` | orientação de um partido ou bloco numa votação | `id_votacao` |

```python
import raspe

votacoes = raspe.camara_votacoes().raspar(data_inicio="2024-01-01", data_fim="2024-06-30")
da_pec = raspe.camara_votacoes().raspar(id_proposicao=2196833)          # PEC 45/2019
da_ccjc = raspe.camara_votacoes().raspar(id_orgao=2003, data_inicio="2023-05-01", data_fim="2023-05-31")
votos = raspe.camara_votos().raspar(id_votacao=da_pec["id"].tolist())
orientacoes = raspe.camara_orientacoes().raspar(id_votacao=da_pec["id"].tolist())
```

Os ids aceitam um valor ou uma lista: o raspe faz uma consulta por item e põe o id pedido numa coluna de mesmo nome (`id_votacao`, `id_proposicao`...), que diz de onde veio cada linha. Essas tabelas não têm `pesquisa` nem `termo_busca`. Regras da API:

- Sem `data_inicio`, a API devolveria só uma janela recente (os últimos meses, ou o ano corrente na busca por órgão) sem avisar. Por isso a busca por período e a por `id_orgao` exigem `data_inicio`; sem `data_fim`, vão até hoje.
- A busca por período sai em consultas de até 3 meses, e a por órgão, numa consulta por ano. O raspe junta as votações sem repetir.
- O filtro de data da API deixa de fora quase todas as votações do último dia do período. O raspe pede até o dia seguinte e tira do resultado o que passa de `data_fim`.
- `id_proposicao` e `id_evento` trazem todas as votações de uma vez e não aceitam filtro de data: filtre o DataFrame depois.
- Votação simbólica não tem votos registrados: `camara_votos()` devolve um DataFrame vazio para ela.
- Com 20 votações ou mais na lista, `camara_votos()` e `camara_orientacoes()` leem os arquivos anuais da Câmara (o de votos, a partir de 50 votações nominais no ano) e só pedem à API o que falta neles: os votos de todas as votações de um ano saem em segundos. O resultado é o mesmo. Com `debug=True`, os arquivos (até 110 MB por ano) ficam na pasta de downloads.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: deputados e despesas pela API oficial

Tabelas da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html) que se cruzam pelo id do deputado (`id` na lista, `id_deputado` nas demais):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_deputados()` | deputado, legislatura e partido | `id_legislatura`, `data_inicio` e `data_fim`, `sigla_uf`, `sigla_partido`, `sigla_sexo`, `nome` |
| `raspe.camara_deputados_detalhes()` | deputado, com dados pessoais e último status | `id_deputado` |
| `raspe.camara_despesas()` | despesa da cota parlamentar | `id_deputado` com `ano` ou `id_legislatura`; `mes`, `cnpj_cpf_fornecedor` |
| `raspe.camara_deputados_orgaos()` | participação do deputado num órgão | `id_deputado` com `data_inicio`; `data_fim` |
| `raspe.camara_deputados_frentes()` | frente parlamentar do deputado | `id_deputado` |
| `raspe.camara_deputados_historico()` | mudança no exercício do mandato | `id_deputado` |
| `raspe.camara_deputados_mandatos_externos()` | outro cargo eletivo | `id_deputado` |
| `raspe.camara_deputados_ocupacoes()` | emprego ou atividade declarada | `id_deputado` |
| `raspe.camara_deputados_profissoes()` | profissão declarada | `id_deputado` |

```python
import raspe

paraibanos = raspe.camara_deputados().raspar(id_legislatura=57, sigla_uf="PB")
ids = paraibanos["id"].unique().tolist()
despesas = raspe.camara_despesas().raspar(id_deputado=ids, ano=2024)
comissoes = raspe.camara_deputados_orgaos().raspar(id_deputado=ids, data_inicio="2023-02-01")
```

Regras da API:

- Sem `id_legislatura` nem datas, `camara_deputados()` lista só os deputados em exercício hoje. O deputado que trocou de partido na legislatura aparece uma vez com cada sigla.
- Sem `ano` nem `id_legislatura`, a API devolveria só os últimos meses de despesas; por isso `camara_despesas()` exige um dos dois. A API filtra o ano só dentro da legislatura pedida (sem ela, a atual): com `ano`, o raspe pede as legislaturas que têm dias naquele ano. Em 2023, janeiro é da 56ª legislatura e o resto do ano, da 57ª.
- Sem data, a API listaria só os órgãos de que o deputado é membro hoje; por isso `camara_deputados_orgaos()` exige `data_inicio`. Sem `data_fim`, vai até hoje.
- `camara_deputados_detalhes()` traz o CPF do deputado, como a API o publica.
- Em `camara_despesas()`, `valor_liquido` (o valor reembolsado) vem com o sinal trocado, menos nas `PASSAGEM AÉREA - SIGEPA` (visto em 2025). O raspe não o corrige: o valor reembolsado é `-valor_liquido`, e `valor_liquido` nas SIGEPA. `valor_documento` menos `valor_glosa` erra os reembolsos parciais.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: órgãos pela API oficial

Comissões, Mesa, Plenário e demais órgãos da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` da lista é o `id_orgao` das demais tabelas e o de `raspe.camara_votacoes(id_orgao=...)`:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_orgaos()` | órgão | `sigla`, `cod_tipo_orgao`; `data_inicio` e `data_fim` (data de criação) |
| `raspe.camara_orgaos_detalhes()` | órgão, com datas, sala e página | `id_orgao` |
| `raspe.camara_orgaos_membros()` | deputado, cargo e período no órgão | `id_orgao` com `data_inicio`; `data_fim` |

```python
import raspe

comissoes = raspe.camara_orgaos().raspar(cod_tipo_orgao=2)          # comissões permanentes
cpis = raspe.camara_orgaos().raspar(cod_tipo_orgao=4, data_inicio="2019-02-01")
membros = raspe.camara_orgaos_membros().raspar(id_orgao=2003, data_inicio="2023-02-01")
```

Regras da API (vistas em 23/12/2026):

- Sem data, `camara_orgaos()` traz só os órgãos sem data de fim: os ativos e os que não têm data nenhuma (comissões de medida provisória, unidades administrativas). Com data, só os órgãos com data de criação, e as datas filtram pela criação, não pelo período de atividade: a CCJC, criada em 2011, não vem com `data_inicio="2024-01-01"`. Para a lista mais completa, junte a busca sem data com a de `data_inicio="1900-01-01"`.
- Com `sigla`, a API ignora as datas; o raspe recusa os dois juntos.
- Sem data, a API listaria só os membros de hoje; por isso `camara_orgaos_membros()` exige `data_inicio`. Vêm as participações que tocam o período.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: eventos pela API oficial

Sessões do Plenário, reuniões e audiências de comissões e demais eventos da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` da lista é o `id_evento` das demais tabelas e o de `raspe.camara_votacoes(id_evento=...)`:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_eventos()` | evento e órgão que o promove | `data_inicio` (obrigatória), `data_fim`; um de `id_deputado` e `id_orgao`; sem id, `cod_tipo_evento`, `cod_situacao` e `cod_tipo_orgao`; com `id_orgao`, `cod_tipo_evento` |
| `raspe.camara_eventos_detalhes()` | evento, com os órgãos e os requerimentos em lista | `id_evento` |
| `raspe.camara_eventos_deputados()` | deputado presente no evento | `id_evento` |
| `raspe.camara_eventos_orgaos()` | órgão do evento | `id_evento` |
| `raspe.camara_eventos_pauta()` | item da pauta, com a proposição e o relator | `id_evento` |

```python
import raspe

audiencias = raspe.camara_eventos().raspar(cod_tipo_evento=120, data_inicio="2024-06-01", data_fim="2024-06-30")
ccjc = raspe.camara_eventos().raspar(id_orgao=2003, data_inicio="2024-01-01", data_fim="2024-12-31")
pauta = raspe.camara_eventos_pauta().raspar(id_evento=ccjc["id"].tolist())
```

Regras da API (vistas em 23/12/2026):

- Sem data inicial, a API devolveria só os eventos em volta de hoje; por isso `camara_eventos()` exige `data_inicio`. Sem `data_fim`, vêm também os eventos já marcados para depois de hoje.
- A API conta e pagina vínculos entre evento e órgão, não eventos, e o cadastro repete vínculos. O raspe devolve um par (evento, órgão) por linha, sem repetição: a audiência conjunta de duas comissões sai em duas linhas. Com `id_orgao`, sai só o órgão pedido; os demais estão em `camara_eventos_orgaos()`.
- A lista e os detalhes podem dar horas de início diferentes para o mesmo evento (a audiência 73020 começa às 14:28 na lista e às 14:00 nos detalhes).
- `camara_eventos_detalhes()` às vezes repete o órgão em `orgaos`; `camara_eventos_orgaos()` traz a lista sem repetição.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: discursos pela API oficial

`raspe.camara_discursos()` traz os discursos de deputados (`id_deputado`, valor ou lista), um por linha, com a transcrição, o resumo, as palavras-chave, o tipo e a fase do evento, pela [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html).

```python
import raspe

df = raspe.camara_discursos().raspar(id_deputado=[74041, 160541], data_inicio="2023-02-01")
df = raspe.camara_discursos().raspar(id_deputado=160541, data_inicio="2015-01-01", data_fim="2023-12-31")
```

Regras da API:

- Sem data inicial, a API devolveria só os discursos dos últimos sete dias; por isso `camara_discursos()` exige `data_inicio`. Sem `data_fim`, vai até hoje.
- A API recusa período de 5 anos ou mais; o raspe divide o período de mais de 4 anos em janelas de 4 anos e junta os discursos.
- Não há filtro de legislatura: o da API mistura no resultado os discursos dos últimos sete dias (visto em 23/12/2026). Use as datas: a legislatura N vai de 1º de fevereiro de `1795 + 4 * N` a 31 de janeiro, quatro anos depois (a 57ª, de `2023-02-01` a `2027-01-31`).
- `data_hora_fim`, `url_audio`, `url_video` e as datas da fase do evento vêm sempre nulos; `uri_evento` vem vazio quando a API não liga o discurso a um evento.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: partidos e blocos pela API oficial

Partidos, blocos partidários e federações da [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` de `raspe.camara_partidos()` é o `id_partido` das demais tabelas de partido; o de `raspe.camara_blocos()`, o `id_bloco`:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_partidos()` | partido | `sigla`, `id_legislatura`, `data_inicio` e `data_fim` |
| `raspe.camara_partidos_detalhes()` | partido, com a situação, o líder e as páginas | `id_partido` |
| `raspe.camara_partidos_membros()` | deputado do partido hoje | `id_partido` |
| `raspe.camara_partidos_lideres()` | líder ou vice-líder do partido na legislatura atual | `id_partido` |
| `raspe.camara_blocos()` | bloco ou federação | `id_legislatura`; ou `id_bloco` |
| `raspe.camara_blocos_partidos()` | partido de um bloco em vigor | `id_bloco` |

```python
import raspe

partidos = raspe.camara_partidos().raspar(id_legislatura=57)
membros = raspe.camara_partidos_membros().raspar(id_partido=partidos["id"].tolist())
blocos = raspe.camara_blocos().raspar(id_legislatura=57)
```

Regras da API (vistas em 23/12/2026):

- Sem filtro, `camara_partidos()` traz só os partidos com deputados em exercício hoje; com `id_legislatura`, os da legislatura; com datas, os que tiveram deputados no período (67 desde 1990).
- `camara_partidos_membros()` traz só os deputados de hoje: as datas e a legislatura da API não trazem quem saiu e ficam de fora. Para quem passou pelo partido numa legislatura, use `raspe.camara_deputados().raspar(id_legislatura=..., sigla_partido=...)`.
- `camara_partidos_lideres()` só tem a legislatura atual; os líderes de outras estão em `raspe.camara_lideres()`.
- Sem filtro, `camara_blocos()` traz os blocos em vigor; com `id_legislatura`, todos os da legislatura, da 52ª em diante.
- `camara_blocos_partidos()` só tem os blocos em vigor. Nas colunas `id` e `uri` vem o bloco ou a federação pela qual o partido entra, e não o partido (a federação PSDB-Cidadania, 585, dentro do bloco 589).

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: legislaturas, líderes e Mesa pela API oficial

As legislaturas e, de cada uma, os líderes e a Mesa Diretora, pela [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html):

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_legislaturas()` | legislatura, com início e fim | `data` (a legislatura em curso no dia); ou `id_legislatura` |
| `raspe.camara_lideres()` | líder, vice-líder ou representante, por cargo e período | `id_legislatura` |
| `raspe.camara_mesa()` | deputado da Mesa Diretora, por cargo e período | `id_legislatura` |

```python
import raspe

legislaturas = raspe.camara_legislaturas().raspar()
lideres = raspe.camara_lideres().raspar(id_legislatura=57)
mesa = raspe.camara_mesa().raspar(id_legislatura=[56, 57])
```

Os líderes e a Mesa só existem da 52ª legislatura (2003) em diante. O cadastro de líderes repete algumas linhas inteiras (35 na 56ª legislatura, vistas em 23/12/2026); `camara_lideres()` as devolve uma vez só. As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: frentes e grupos pela API oficial

Frentes parlamentares e grupos interparlamentares (de cooperação com parlamentos de outros países), pela [API de Dados Abertos da Câmara](https://dadosabertos.camara.leg.br/swagger/api.html). O `id` da lista é o `id_frente` ou o `id_grupo` das demais tabelas:

| Comando | Uma linha por | Filtros |
| --- | --- | --- |
| `raspe.camara_frentes()` | frente | `id_legislatura` |
| `raspe.camara_frentes_detalhes()` | frente, com o coordenador e o contato | `id_frente` |
| `raspe.camara_frentes_membros()` | deputado da frente | `id_frente` |
| `raspe.camara_grupos()` | grupo | nenhum |
| `raspe.camara_grupos_detalhes()` | grupo, com o ofício da última mudança | `id_grupo` |
| `raspe.camara_grupos_historico()` | mudança de estado do grupo | `id_grupo` |
| `raspe.camara_grupos_membros()` | parlamentar do grupo, por cargo e período | `id_grupo` com `data_inicio`; `data_fim` |

```python
import raspe

frentes = raspe.camara_frentes().raspar(id_legislatura=57)
membros = raspe.camara_frentes_membros().raspar(id_frente=55703)
grupos = raspe.camara_grupos().raspar()
membros_grupo = raspe.camara_grupos_membros().raspar(id_grupo=4, data_inicio="2023-02-01")
```

Regras da API (vistas em 23/12/2026):

- Sem filtro, `camara_frentes()` traz as frentes de todas as legislaturas, da 52ª em diante (1.443).
- Sem data, a API listaria só os membros de hoje; por isso `camara_grupos_membros()` exige `data_inicio`. Vêm as participações que tocam o período.

As colunas estão em [`docs/colunas.md`](docs/colunas.md).

### Câmara: tabelas de referência pela API oficial

`raspe.camara_referencias()` traz os códigos e siglas aceitos nos filtros das demais tabelas da Câmara, como `cod_tipo_evento` de `raspe.camara_eventos()` e `cod_tipo_orgao` de `raspe.camara_orgaos()`. A `tabela` (valor ou lista) é uma de 13 tabelas, no formato `area/tabela`; uma de 4 áreas, com as listas que a API põe nela numa consulta; ou um dos 10 endereços curtos da API:

```python
import raspe

tipos = raspe.camara_referencias().raspar(tabela="eventos/codTipoEvento")
varias = raspe.camara_referencias().raspar(tabela=["orgaos/codTipoOrgao", "proposicoes/codTema"])

# A área inteira: as listas dela, com o nome de cada uma em `lista`
deputados = raspe.camara_referencias().raspar(tabela="deputados")

# Um endereço curto: as mesmas linhas de deputados/siglaUF
ufs = raspe.camara_referencias().raspar(tabela="uf")
```

As tabelas: `deputados/codSituacao`, `deputados/codTipoProfissao`, `deputados/siglaUF`, `deputados/tipoDespesa`, `eventos/codSituacaoEvento`, `eventos/codTipoEvento`, `orgaos/codSituacao`, `orgaos/codTipoOrgao`, `proposicoes/codSituacao`, `proposicoes/codTema`, `proposicoes/codTipoAutor`, `proposicoes/codTipoTramitacao` e `proposicoes/siglaTipo`. Todas têm as colunas `cod`, `sigla`, `nome` e `descricao`, em texto; a tabela que se identifica pela sigla deixa `cod` vazio.

As áreas são `deputados`, `eventos`, `orgaos` e `proposicoes`; a de deputados não traz `tipoDespesa`, e as demais trazem todas as suas tabelas. A API dá a cada lista da área um nome, às vezes diferente do da tabela (`siglaSituacao` nos deputados, `tiposTramitacao` nas proposições), e esse nome vai para a coluna `lista`, nula nas demais consultas. Os endereços curtos são `situacoesDeputado`, `uf`, `situacoesEvento`, `tiposEvento`, `situacoesOrgao`, `tiposOrgao`, `situacoesProposicao`, `tiposAutor`, `tiposTramitacao` e `tiposProposicao`, cada um com as linhas de uma das tabelas.

### Câmara: arquivos anuais

`raspe.camara_arquivos()` baixa num pedido só um dos arquivos de dados abertos da Câmara ([lista](https://dadosabertos.camara.leg.br/swagger/arquivos.html)): é o caminho rápido para séries longas, como todos os votos de um ano, que pela API exigem uma consulta por votação.

```python
import pandas as pd
import raspe

arquivos = raspe.camara_arquivos()

# Arquivos anuais: um ano por chamada
votos = arquivos.raspar(arquivo="votacoesVotos", ano=2024)
despesas = arquivos.raspar(arquivo="cotas", ano=2024)  # cota parlamentar de todos os deputados
proposicoes = pd.concat([arquivos.raspar(arquivo="proposicoes", ano=ano) for ano in (2023, 2024)])

# Por legislatura e arquivos únicos
membros = arquivos.raspar(arquivo="orgaosDeputados", legislatura=57)
deputados = arquivos.raspar(arquivo="deputados")
```

São 33 arquivos. Por ano: `cotas`, `eventos`, `eventosOrgaos`, `eventosPresencaDeputados`, `eventosRequerimentos`, `licitacoes`, `licitacoesContratos`, `licitacoesItens`, `licitacoesPedidos`, `licitacoesPropostas`, `proposicoes`, `proposicoesAutores`, `proposicoesTemas`, `votacoes`, `votacoesObjetos`, `votacoesOrientacoes`, `votacoesProposicoes` e `votacoesVotos`. Por legislatura: `orgaosDeputados`. Únicos: `deputados`, `deputadosOcupacoes`, `deputadosProfissoes`, `frentes`, `frentesDeputados`, `funcionarios`, `grupos`, `gruposHistorico`, `gruposMembros`, `legislaturas`, `legislaturasMesas`, `orgaos`, `tecadCategorias` e `tecadTermos`.

Diferente das demais tabelas, esta não tem schema de saída, e por isso não aparece em [`docs/colunas.md`](docs/colunas.md): as colunas são as do cabeçalho de cada arquivo, em snake_case (`deputado_.siglaUf` vira `deputado_sigla_uf`), e chegam como **texto**, como estão no arquivo. Converta as que precisar (`pd.to_numeric`, `pd.to_datetime`). Nos arquivos por ano ou legislatura, a primeira coluna é `ano_arquivo` ou `legislatura_arquivo`, o valor pedido, como inteiro.

Regras dos arquivos (vistas em 24/12/2026):

- Ano sem arquivo responde 404, e o raspador levanta `ScraperError`, em vez de devolver vazio. Cada arquivo começa num ano: `votacoes` e `proposicoes` têm 1990, `votacoesVotos` não.
- Os arquivos grandes passam de 50 MB (`proposicoes` de 2024, a cota descompactada). Com `debug=True`, o padrão, o CSV fica na pasta de downloads; use `debug=False` para apagá-lo depois da leitura. Se a conexão cair no meio do arquivo, o download recomeça, em até três tentativas no total.
- A cota parlamentar vem compactada, de outro endereço (`camara.leg.br/cotas`). A coluna `cpf` dela veio vazia em 2024; `txt_cnpjcpf` traz o CNPJ ou o CPF do fornecedor, como a Câmara o publica, e `sg_uf` é `NA` nas despesas das lideranças.
- Na cota, `vlr_liquido` (o valor reembolsado) vem com o sinal trocado (negativo) em 99,8% das linhas de 2025; só as `PASSAGEM AÉREA - RPA` vêm com o sinal certo. O valor reembolsado é `-vlr_liquido`, e `vlr_liquido` nas RPA. O arquivo de 2025 não traz dois tipos que `camara_despesas()` traz: `PASSAGEM AÉREA - SIGEPA` e `COMPLEMENTAÇÃO DO AUXÍLIO-MORADIA`. Nos demais tipos, as despesas de um deputado batem com as da API.
- A Câmara atualiza os arquivos todo dia.

## 🛡️ Robustez e Validações

### Retry Automático

O raspe tenta novamente automaticamente quando encontra problemas temporários de conexão ou quando o servidor está sobrecarregado. Você não precisa fazer nada - é tudo automático.

### Parâmetros conferidos

O raspe confere os parâmetros de `raspar()` antes de qualquer requisição. Um nome que o raspador não conhece, como `data_incio`, levanta erro com a lista dos parâmetros aceitos e, quando houver, a sugestão do nome certo; um valor de tipo errado também. Os nomes antigos do termo de busca (`texto`, `termo` e `assunto`) ainda funcionam, com aviso de descontinuação: use `pesquisa`.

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

Depende da busca. Termos genéricos podem ter milhares de resultados e levar horas. Comece testando com `paginas=range(1, 6)` para ver uma amostra rápida (SaudeLegis, ANS e ANVISA não aceitam `paginas`).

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
