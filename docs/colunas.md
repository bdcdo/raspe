# Colunas devolvidas por cada coleta

<!-- Gerado por `python -m raspe.schemas.documentacao` a partir dos schemas de saída em `src/raspe/schemas/`. Não editar à mão. -->

Cada seção é um método do objeto que `raspe.scraper()` devolve: `camara.votos()` é o método `votos` de `raspe.scraper("camara")`. Ele devolve um `pandas.DataFrame` com exatamente estas colunas, nesta ordem, inclusive quando a busca não tem resultado. A coluna `termo_busca` repete o termo pesquisado, o que permite empilhar buscas diferentes num mesmo DataFrame. Nas tabelas das APIs de Dados Abertos sem busca por termo, quem faz esse papel são as colunas de id (`id_votacao`, `id_proposicao`...), com o id pedido. Toda quebra de linha dos textos sai como `\n`, também onde a fonte manda `\r\n` ou `\r`. Os exemplos saem das amostras usadas nos testes do pacote.

## `anatel.normas()`

Schema: `OutputAnatel`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador da resolução no portal. | 1371 |
| `tipo` | texto | `Resolução` ou `Resolução Conjunta` (com a Aneel e a ANP), que tem numeração própria. | Resolução |
| `numero` | inteiro | Número da resolução. | 717 |
| `ano` | inteiro ou nulo | Ano da resolução. | 2019 |
| `data` | texto ou nulo | Data da resolução, em YYYY-MM-DD. | 2019-12-23 |
| `titulo` | texto | Título, com o número e a data; nas revogadas, termina com `(REVOGADA)`. | Resolução Anatel nº 717, de 23 de dezembro de 2019 |
| `descricao` | texto ou nulo | Ementa. | Aprova o Regulamento de Qualidade dos Serviços de Telecomunicações - RQUAL. |
| `situacao` | texto | `Vigente` ou `Revogada`. A Anatel não marca aqui a resolução alterada: ver `alterada_por` em `anatel.normas_textos()`. | Vigente |
| `revogada_por` | inteiro ou nulo | Número da resolução que a revogou (o da série das conjuntas, se for uma delas). | 612 |
| `data_revogacao` | texto ou nulo | Data da revogação informada pela Anatel, em YYYY-MM-DD. | 2013-05-02 |
| `tema` | texto ou nulo | Tema, na classificação da Anatel. | Gestão Interna |
| `palavras_chave` | texto ou nulo | Palavras-chave da Anatel, separadas por vírgula. | Aprovação, Regimento interno, Agência Nacional de Telecomunicações (Anatel), GestaoInterna, ResolucaoRevogada |
| `data_publicacao` | texto ou nulo | Data de publicação no portal, em YYYY-MM-DD; nem sempre é a do Diário Oficial. | 2019-12-23 |
| `url` | texto ou nulo | Endereço do texto no portal. | https://informacoes.anatel.gov.br/legislacao/resolucoes/2019/1371-resolucao-717 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `anatel.normas_textos()`

Schema: `OutputAnatelNormasTextos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `url` | texto | Endereço pedido. | https://informacoes.anatel.gov.br/legislacao/resolucoes/2017/943-resolucao-682 |
| `titulo` | texto ou nulo | Título da página; nulo, como as demais colunas, se o portal não tem a página. | Resolução nº 682, de 31 de agosto de 2017 |
| `data_atualizacao` | texto ou nulo | Dia da última atualização da página, em YYYY-MM-DD. | 2026-06-18 |
| `alterada_por` | lista de textos ou nulo | Resoluções que mudaram algum dispositivo desta, como `número/ano`, lidas das notas do texto, como `(Redação dada pela Resolução nº 718, de 07 de fevereiro de 2020)`. Inclui as que só revogaram parte dela. As conjuntas e as internas saem como `Conjunta 2/2001` e `Interna 300/2024`. Lista vazia se o texto não traz nenhuma nota. | ['779/2025', '771/2024'] |
| `texto` | texto ou nulo | Texto como o portal o mostra, com ementa, notas e anexos, uma linha por parágrafo ou por linha de tabela, com as células separadas por `\|`. Inclui os trechos riscados: dispositivos revogados e redações anteriores. | Aprova o Regulamento do Processo Eletrônico na Anatel. |
| `texto_sem_riscados` | texto ou nulo | O mesmo texto sem os trechos que o portal mostra riscados. Na resolução vigente, é a redação em vigor; na revogada, costuma sobrar só a ementa e as notas. | Aprova o Regulamento do Processo Eletrônico na Anatel. |

## `ans.nip()`

Schema: `OutputANSNip`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nr_demanda` | inteiro | Identificador da demanda na ANS. | 1000001 |
| `dt_abertura_demanda` | texto | Data em que a demanda foi registrada, em YYYY-MM-DD. | 2012-07-17 |
| `ano_referencia` | inteiro | Ano do registro da demanda. | 2012 |
| `mes_referencia` | inteiro | Mês do registro da demanda. | 7 |
| `situacao_demanda` | texto ou nulo | Último evento da demanda. | Arquivamento |
| `forma_contato_ans` | texto ou nulo | Meio do registro da demanda. | Telefone |
| `assunto` | texto ou nulo | Eixo, tema e subtema da demanda, separados por `>>`. | Produto ou Plano >> Cobertura >> Reembolso |
| `registro_operadora` | texto ou nulo | Registro da operadora na ANS, em geral com seis dígitos (há poucos com cinco). | 005711 |
| `razao_social_operadora` | texto ou nulo | Razão social da operadora. | BRADESCO SAÚDE S.A. |
| `modalidade_operadora` | texto ou nulo | Modalidade da operadora. | Seguradora Especializada em Saúde |
| `tipo_plano_contratado` | texto ou nulo | Tipo de contratação do plano. | Coletivo Empresarial |
| `epoca_adesao_plano` | texto ou nulo | Se o plano é anterior ou posterior a 1999; `-` ou `NÃO INFORMADO` quando a ANS não informa. | POSTERIOR A 1999 |
| `tipos_coberturas_contratadas` | texto ou nulo | Segmentação do plano. | Ambulatorial + Hospitalar c/ Obstetrícia (A) + (H) + (OB) |
| `idade_beneficiario` | inteiro ou nulo | Idade do beneficiário, como a ANS a publica: há valores negativos e acima de 110. | 40 |
| `sexo_beneficiario` | texto ou nulo | Sexo do beneficiário: F, M e, raro, S. | F |
| `uf_beneficiario` | texto ou nulo | UF do beneficiário. | SP |
| `municipio_beneficiario` | texto ou nulo | Município do beneficiário, em maiúsculas e sem acentos. | SAO PAULO |
| `uf_local_atendimento` | texto ou nulo | UF do local de atendimento. | SP |
| `municipio_local_atendimento` | texto ou nulo | Município do local de atendimento. | SAO PAULO |
| `cd_municipio_local_atendimento` | texto ou nulo | Código do município do local de atendimento, como a ANS o publica. | 355030 |
| `classificacao_nip` | texto ou nulo | Classificação da NIP, como `INATIVA`, `NÚCLEO`, `NP` ou `RVE`. | INATIVA |
| `natureza_nip` | texto ou nulo | `Assistencial` (cobertura) ou `Não Assistencial`; nula até 2013 e em parte de 2014. | Assistencial |
| `situacao_nip` | texto ou nulo | Situação da NIP. | Demanda NIP Finalizada - Inativa |
| `dt_auto` | texto ou nulo | Data do auto de infração, em YYYY-MM-DD. | 2013-12-04 |
| `status_auto` | texto ou nulo | Situação do auto de infração. | Finalizado |
| `nr_processo` | texto ou nulo | Número do processo administrativo na ANS, só com dígitos. | 00000000000000000 |
| `resposta_beneficiario` | texto ou nulo | Resposta do beneficiário: `Sim, resolvido`, `Não resolvido`, `Cobertura dentro do prazo`, `Cobertura fora do prazo` ou `Ausência de resposta`. A falta de resposta também vem nula. | Sim, resolvido |

## `ans.normas()` e `anvisa.normas()`

Schema: `OutputDatalegis`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `url` | texto | Endereço do texto do ato, no domínio do portal do órgão. | https://anslegis.datalegis.net/acao/abrirTextoAto.php?id=12345 |
| `titulo` | texto | Tipo e número do ato. | RESOLUÇÃO NORMATIVA Nº 500/2024 |
| `descricao` | texto ou nulo | Ementa do ato, ou nulo quando o portal não a traz. | Define diretrizes para cobertura de doenças raras. |
| `situacao` | texto ou nulo | Situação do ato (vigente, revogado etc.), ou nulo quando o portal não a traz. | Em vigor |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `bcb.agencias()`

Schema: `OutputBcbAgencias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 00000000 |
| `cnpj_sequencial` | texto ou nulo | Os 4 dígitos do CNPJ que identificam a agência. | 2541 |
| `cnpj_dv` | texto ou nulo | Os 2 dígitos verificadores do CNPJ da agência. | 00 |
| `nome_if` | texto | Nome da instituição. | BANCO DO BRASIL S.A. |
| `segmento` | texto ou nulo | Tipo de instituição. | Banco Múltiplo |
| `codigo_compe` | texto ou nulo | Código da agência na compensação. | 02027 |
| `nome_agencia` | texto ou nulo | Nome da agência. | DOIS IRMAOS |
| `endereco` | texto ou nulo | Endereço, às vezes já com o número. | PRESIDENTE KENNEDY |
| `numero` | texto ou nulo | Número. | 70 |
| `complemento` | texto ou nulo | Complemento do endereço. | SALA |
| `bairro` | texto ou nulo | Bairro. | CENTRO |
| `cep` | texto ou nulo | CEP, com hífen. | 93950-000 |
| `municipio_ibge` | texto ou nulo | Código do município no IBGE (7 dígitos). | 4306403 |
| `municipio` | texto ou nulo | Município, sem acento. | DOIS IRMAOS |
| `uf` | texto ou nulo | Sigla do estado. | RS |
| `data_inicio` | texto ou nulo | Início do funcionamento (DD/MM/AAAA). | 17/10/1986 |
| `ddd` | texto ou nulo | DDD do telefone. | 51 |
| `telefone` | texto ou nulo | Telefone. | 35641102 |
| `posicao` | texto | Dia da posição dos dados (DD/MM/AAAA). | 30/12/2026 |

## `bcb.consorcios_filiais()`

Schema: `OutputBcbConsorciosFiliais`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 73235962 |
| `nome_instituicao` | texto | Nome da instituição. | BREITKOPF ADMINISTRADORA DE CONSÓRCIO LTDA. |
| `endereco` | texto ou nulo | Endereço, às vezes já com o número. | PRESIDENTE KENNEDY |
| `numero` | texto ou nulo | Número. | 70 |
| `complemento` | texto ou nulo | Complemento do endereço. | SALA |
| `bairro` | texto ou nulo | Bairro. | CENTRO |
| `cep` | texto ou nulo | CEP, com hífen. | 93950-000 |
| `municipio_ibge` | texto ou nulo | Código do município no IBGE (7 dígitos). | 4306403 |
| `municipio` | texto ou nulo | Município, sem acento. | DOIS IRMAOS |
| `uf` | texto ou nulo | Sigla do estado. | RS |
| `data_inicio` | texto ou nulo | Início do funcionamento, em YYYY-MM-DD. | 2021-01-11 |
| `ddd` | texto ou nulo | DDD do telefone. | 47 |
| `telefone` | texto ou nulo | Telefone. | 35648400 |
| `posicao` | texto | Dia da posição dos dados (DD/MM/AAAA). | 30/12/2026 |

## `bcb.correspondentes()`

Schema: `OutputBcbCorrespondentes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj_contratante` | texto | Raiz do CNPJ da instituição contratante. | 00360305 |
| `nome_contratante` | texto | Nome da instituição contratante. | CAIXA ECONOMICA FEDERAL |
| `cnpj_correspondente` | texto | Raiz do CNPJ do correspondente. | 46748581 |
| `nome_correspondente` | texto | Nome do correspondente, com o CPF mascarado (`***.456.789-**`) onde o traz. | E.S.FREITAS LTDA |
| `tipo` | texto ou nulo | Tipo do ponto: `Sede`, `Filial`, `Posto` ou `Agência`. | Sede |
| `ordem` | texto ou nulo | Ordem do ponto entre os do correspondente, como a API a escreve. | I00001 |
| `municipio_ibge` | texto ou nulo | Código do município no IBGE (7 dígitos). | 1200401 |
| `municipio` | texto ou nulo | Município, sem acento. | RIO BRANCO |
| `uf` | texto ou nulo | Sigla do estado. | AC |
| `servicos_correspondentes` | texto ou nulo | Serviços que presta, pelos incisos da norma sobre correspondentes. | Inc. I, Inc. V, Inc. VIII |
| `posicao` | texto | Dia da posição dos dados (DD/MM/AAAA). | 30/12/2026 |

## `bcb.entidades()`

Schema: `OutputBcbEntidades`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `data` | texto | Dia pedido, em YYYY-MM-DD. | 2026-11-30 |
| `codigo_identificador_bacen` | texto | Identificador da entidade no Banco Central. | Z9372356 |
| `codigo_sisbacen` | texto ou nulo | Código no Sisbacen. | 32681 |
| `sigla_iso3digitos` | texto ou nulo | País, na sigla ISO de três letras. | BRA |
| `nome_do_pais` | texto ou nulo | País. | Brasil |
| `nome_da_unidade_federativa` | texto ou nulo | Estado, por extenso. | Mato Grosso |
| `codigo_do_municipio_no_ibge` | inteiro ou nulo | Código do município no IBGE (7 dígitos). | 5107909 |
| `nome_do_municipio` | texto ou nulo | Município. | Sinop |
| `nome_entidade_interesse` | texto | Nome da entidade. | COOPERATIVA DE CRÉDITO DE LIVRE ADMISSÃO DO NORTE DE MATO GROSSO - SICOOB NORTE MT |
| `nome_entidade_interesse_nao_formatado` | texto ou nulo | Nome sem acentos nem pontuação, em parte das linhas. | COOPERATIVA DE CRÉDITO DE LIVRE ADMISSÃO DO NORTE DE MATO GROSSO - SICOOB NORTE MT |
| `cnpj` | texto ou nulo | CNPJ da entidade (14 dígitos). | 23623636000195 |
| `cnpj8` | texto ou nulo | Raiz do CNPJ (8 dígitos). | 23623636 |
| `codigo_tipo_situacao_pessoa_juridica` | inteiro ou nulo | Código da situação. | 3 |
| `descricao_tipo_situacao_pessoa_juridica` | texto ou nulo | Situação naquele dia, como `Autorizada em Atividade` ou `Em Liquidação Extrajudicial`. | Autorizada em Atividade |
| `codigo_tipo_entidade_supervisionada` | inteiro ou nulo | Código do tipo de entidade. | 9 |
| `descricao_tipo_entidade_supervisionada` | texto ou nulo | Tipo de entidade. | Cooperativa de Crédito |
| `codigo_natureza_juridica` | inteiro ou nulo | Código da natureza jurídica. | 4 |
| `descricao_natureza_juridica` | texto ou nulo | Natureza jurídica. | Sociedade Cooperativa |
| `codigo_esfera_publica` | inteiro ou nulo | Código da esfera pública. | 1 |
| `indicador_esfera_publica` | inteiro ou nulo | Campo `indicadorEsferaPublica`, que a API não explica. | 2 |
| `nome_reduzido` | texto ou nulo | Nome reduzido. | CCLA NORTE DE MATO GROSSO - SICOOB NORTE MT |
| `sigla_da_pessoa_juridica` | texto ou nulo | Sigla. | SICOOB NORTE MT |
| `nome_fantasia` | texto ou nulo | Nome fantasia. | SICOOB NORTE MARANHENSE |

## `bcb.entidades_cooperativas()`

Schema: `OutputBcbEntidadesCooperativas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `data` | texto | Dia pedido, em YYYY-MM-DD. | 2026-11-30 |
| `codigo_identificador_bacen` | texto | Identificador da entidade no Banco Central. | Z9372356 |
| `codigo_sisbacen` | texto ou nulo | Código no Sisbacen. | 32681 |
| `sigla_iso3digitos` | texto ou nulo | País, na sigla ISO de três letras. | BRA |
| `nome_do_pais` | texto ou nulo | País. | Brasil |
| `nome_da_unidade_federativa` | texto ou nulo | Estado, por extenso. | Mato Grosso |
| `codigo_do_municipio_no_ibge` | inteiro ou nulo | Código do município no IBGE (7 dígitos). | 5107909 |
| `nome_do_municipio` | texto ou nulo | Município. | Sinop |
| `nome_entidade_interesse` | texto | Nome da entidade. | COOPERATIVA DE CRÉDITO DE LIVRE ADMISSÃO DO NORTE DE MATO GROSSO - SICOOB NORTE MT |
| `nome_entidade_interesse_nao_formatado` | texto ou nulo | Nome sem acentos nem pontuação, em parte das linhas. | COOPERATIVA DE CRÉDITO DE LIVRE ADMISSÃO DO NORTE DE MATO GROSSO - SICOOB NORTE MT |
| `cnpj` | texto ou nulo | CNPJ da entidade (14 dígitos). | 23623636000195 |
| `cnpj8` | texto ou nulo | Raiz do CNPJ (8 dígitos). | 23623636 |
| `codigo_tipo_situacao_pessoa_juridica` | inteiro ou nulo | Código da situação. | 3 |
| `descricao_tipo_situacao_pessoa_juridica` | texto ou nulo | Situação naquele dia, como `Autorizada em Atividade` ou `Em Liquidação Extrajudicial`. | Autorizada em Atividade |
| `codigo_natureza_juridica` | inteiro ou nulo | Código da natureza jurídica. | 4 |
| `descricao_natureza_juridica` | texto ou nulo | Natureza jurídica. | Sociedade Cooperativa |
| `nome_reduzido` | texto ou nulo | Nome reduzido. | CCC DO NORTE DO BRASIL |
| `sigla_da_pessoa_juridica` | texto ou nulo | Sigla. | SICOOB NORTE |
| `nome_fantasia` | texto ou nulo | Nome fantasia. | CCC DO NORTE DO BRASIL - SICOOB NORTE |
| `codigo_classe_cooperativa` | inteiro ou nulo | Código da classe. | 1 |
| `descricao_classe_cooperativa` | texto ou nulo | Classe: singular, central ou confederação. | Central |
| `codigo_tipo_cooperativa` | inteiro ou nulo | Código do tipo de associação. | 21 |
| `descricao_tipo_cooperativa` | texto ou nulo | Quem pode se associar. | Empresários |
| `codigo_categoria_cooperativa` | inteiro ou nulo | Código da categoria. | 2 |
| `descricao_categoria_cooperativa` | texto ou nulo | Categoria: plena, clássica ou de capital e empréstimo. | Clássica |

## `bcb.entidades_referencias()`

Schema: `OutputBcbEntidadesReferencias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tabela` | texto | Tabela pedida. | TipoSituacaoPessoaJuridica |
| `codigo` | inteiro | Código; os negativos marcam falta de informação. | 15 |
| `descricao` | texto | Descrição do código. | Arquivada |

## `bcb.inabilitados()`

Schema: `OutputBcbInabilitados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `pas` | texto | Número do processo administrativo sancionador. | 58130 |
| `nome` | texto | Nome da pessoa. | ANTONIO CARLOS CONVERSANO |
| `cpf` | texto | CPF, só com os seis dígitos do meio. | \*\*\*.220.888-\*\* |
| `penalidade` | texto | Penalidade em cumprimento. | INABILITAÇÃO |
| `prazo_em_anos` | número ou nulo | Prazo da penalidade, em anos. | 10.0 |
| `inicio_do_cumprimento` | texto ou nulo | Início do cumprimento, em YYYY-MM-DD. | 2018-05-08 |
| `prazo_final_penalidade` | texto ou nulo | Fim do cumprimento, em YYYY-MM-DD, ou `Consolidado`, no lugar da data, em parte das linhas. | 2028-05-08 |

## `bcb.instituicoes()`

Schema: `OutputBcbInstituicoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tipo` | texto | Lista de onde veio a linha, como no parâmetro `tipo`. | BancoComMultCE |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 17351180 |
| `nome_instituicao` | texto | Nome da instituição. | BANCO TRIANGULO S.A. |
| `segmento` | texto ou nulo | Tipo de instituição, nos bancos e nas sociedades. | Banco Múltiplo |
| `endereco` | texto ou nulo | Endereço. | AV CESARIO ALVIM 2209 |
| `complemento` | texto ou nulo | Complemento do endereço. | EDIFÍCIO STATEMENT, 8, 11, 12, 13, 14 E 15 ANDARES |
| `bairro` | texto ou nulo | Bairro. | APARECIDA |
| `cep` | texto ou nulo | CEP, só com os dígitos. | 38400696 |
| `municipio` | texto ou nulo | Município. | UBERLÂNDIA |
| `uf` | texto ou nulo | Sigla do estado. | MG |
| `ddd` | texto ou nulo | DDD do telefone. | 34 |
| `telefone` | texto ou nulo | Telefone. | 32181421 |
| `carteira_comercial` | texto ou nulo | Se o banco tem carteira comercial (`Sim` ou `Não`). | Sim |
| `classe` | texto ou nulo | Classe da cooperativa: singular, central ou confederação. | Singular |
| `associacao` | texto ou nulo | Quem pode se associar à cooperativa. | Livre Admissão |
| `categcoopsing` | texto ou nulo | Categoria da cooperativa singular. | Clássica |
| `filiacao` | texto ou nulo | Central a que a cooperativa é filiada. | CREDISIS - CENTRAL DE COOPERATIVAS DE CRÉDITO |
| `email` | texto ou nulo | E-mail de contato. | COMPLIANCE@TRIBANCO.COM.BR |
| `sitio_na_internet` | texto ou nulo | Página na internet. | WWW.TRIBANCO.COM.BR |
| `municipio_ibge` | texto ou nulo | Código do município no IBGE (7 dígitos). | 3170206 |

## `bcb.instituicoes_dominios()`

Schema: `OutputBcbInstituicoesDominios`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 00000000 |
| `instituicao_financeira` | texto | Nome da instituição. | BANCO DO BRASIL S.A. |
| `dominio` | texto ou nulo | Domínio; nulo se não há domínio verificado. | bb.com.br |
| `tipo_de_dominio` | texto ou nulo | Se o domínio é próprio, de integrante do conglomerado ou se não há domínio verificado. | Dominio próprio |
| `codigo_do_conglomerado` | texto ou nulo | Código do conglomerado. | C0080329 |
| `conglomerado` | texto ou nulo | Nome do conglomerado. | BB - PRUDENCIAL |
| `proprietario_do_dominio` | texto ou nulo | Titular do registro do domínio. | BANCO DO BRASIL S.A. |
| `cnpj_no_registro_do_dominio` | texto ou nulo | Raiz do CNPJ do titular do registro. | 00000000 |

## `bcb.juros_diarios()`

Schema: `OutputBcbJurosDiarios`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `inicio_periodo` | texto | Primeiro dia da janela, em YYYY-MM-DD. | 2017-06-01 |
| `fim_periodo` | texto | Último dia da janela, em YYYY-MM-DD. | 2017-06-07 |
| `codigo_segmento` | texto | Código do segmento (`1` é pessoa física, e `2`, pessoa jurídica). | 1 |
| `segmento` | texto | Segmento. | Pessoa Física |
| `codigo_modalidade` | texto | Código da modalidade. | 204101 |
| `modalidade` | texto | Nome da modalidade. | Cartão de crédito - rotativo total - Prefixado |
| `posicao` | inteiro | Posição da instituição na modalidade e no período, da menor para a maior taxa. | 1 |
| `instituicao_financeira` | texto | Nome atual da instituição, também nas taxas antigas. | CAIXA ECONOMICA FEDERAL |
| `taxa_juros_ao_mes` | número | Taxa média ao mês, em %, com os encargos fiscais e operacionais. | 0.86 |
| `taxa_juros_ao_ano` | número | Taxa média ao ano, em %. | 10.43 |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 00360305 |

## `bcb.juros_mensais()`

Schema: `OutputBcbJurosMensais`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano_mes` | texto | Mês, em YYYY-MM. | 2024-01 |
| `mes` | texto | Mês, como o Banco Central o escreve. | Jan-2024 |
| `modalidade` | texto | Nome da modalidade. | Financiamento imobiliário com taxas de mercado - Prefixado |
| `posicao` | inteiro | Posição da instituição na modalidade e no período, da menor para a maior taxa. | 1 |
| `instituicao_financeira` | texto | Nome atual da instituição, também nas taxas antigas. | CAIXA ECONOMICA FEDERAL |
| `taxa_juros_ao_mes` | número | Taxa média ao mês, em %, com os encargos fiscais e operacionais. | 0.86 |
| `taxa_juros_ao_ano` | número | Taxa média ao ano, em %. | 10.43 |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 00360305 |

## `bcb.juros_modalidades()`

Schema: `OutputBcbJurosModalidades`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_segmento` | texto | Código do segmento (`1` é pessoa física, e `2`, pessoa jurídica). | 1 |
| `segmento` | texto | Segmento. | Pessoa Física |
| `codigo_modalidade` | texto | Código da modalidade. | 204101 |
| `modalidade` | texto | Nome da modalidade. | Cartão de crédito - rotativo total - Prefixado |
| `tipo_modalidade` | texto | `D` para as taxas diárias, e `M` para as mensais. | D |

## `bcb.juros_periodos()`

Schema: `OutputBcbJurosPeriodos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `inicio_periodo` | texto | Primeiro dia da janela, em YYYY-MM-DD. | 2017-06-01 |
| `fim_periodo` | texto | Último dia da janela, em YYYY-MM-DD. | 2017-06-07 |
| `tipo_modalidade` | texto | `D` para as taxas diárias, e `M` para as mensais. | D |

## `bcb.multas()`

Schema: `OutputBcbMultas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano_multa` | inteiro | Ano da multa. | 2020 |
| `fundamento_legal` | texto | Lei que fundamenta a multa. | Lei 4.595, de 31.12.1964 |
| `fato_gerador` | texto | Infração, com a instância entre colchetes. | [1ª Instância] Atuação indevida como instituição financeira autorizada |
| `qtde_multas` | inteiro | Número de multas. | 1 |
| `valor_total` | número | Soma das multas, em reais. | 500000.0 |

## `bcb.ouvidorias()`

Schema: `OutputBcbOuvidorias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 00360305 |
| `nome` | texto | Nome da instituição. | CAIXA ECONOMICA FEDERAL |
| `ouvidor` | texto ou nulo | Nome do ouvidor. | ANDRESSA PESSOA LODI |
| `website` | texto ou nulo | Página da instituição. | https://www.caixa.gov.br/atendimentobacen/ |
| `telefone` | texto ou nulo | Telefone da ouvidoria. | 08007257474 |
| `site` | texto ou nulo | Página da ouvidoria. | https://www.caixa.gov.br/atendimentobacen/ |

## `bcb.ouvidorias_ranking()`

Schema: `OutputBcbOuvidoriasRanking`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano. | 2021 |
| `periodo` | inteiro | Número do trimestre ou do semestre. | 4 |
| `tipo_periodo` | texto | `T` para trimestre, `S` para semestre. | T |
| `categoria` | texto | Porte do grupo em que a instituição concorre; os nomes mudaram ao longo dos anos. | Demais Bancos, Financeiras e Instituições de Pagamento |
| `tipo` | texto | `Conglomerado` ou `Banco/financeira`. | Conglomerado |
| `cnpj8` | texto ou nulo | Raiz do CNPJ da instituição; nulo no conglomerado. | 09464032 |
| `instituicao_financeira` | texto | Nome da instituição ou do conglomerado. | ABC-BRASIL |
| `numero_respostas_fornecidas` | inteiro ou nulo | Respostas que a ouvidoria deu no período. | 4 |
| `numero_respostas_atrasadas` | inteiro ou nulo | Respostas dadas fora do prazo. | 0 |
| `tempo_medio_respostas` | número ou nulo | Tempo médio de resposta, na unidade da API, que ela não informa. | 0.0 |
| `quantidade_reclamacoes_proc_qualid` | inteiro ou nulo | Campo `QuantidadeReclamacoesProcQualid`, que a API não explica. | 0 |
| `quantidade_reclamacoes_encerradas` | inteiro ou nulo | Reclamações encerradas no período. | 2 |
| `quantidade_reclamacoes_proc_ouvidoria` | inteiro ou nulo | Campo `QuantidadeReclamacoesProcOuvidoria`, que a API não explica. | 0 |
| `adesao_consumidor_gov` | texto ou nulo | Se a instituição aderiu ao consumidor.gov.br: `SIM` ou `NAO`. | SIM |
| `nota_prazo` | número ou nulo | Nota de prazo. | 0.0 |
| `nota_qualidade` | número ou nulo | Nota de qualidade. | 0.0 |
| `nota_final` | número ou nulo | Nota final. | 0.0 |

## `bcb.ouvidorias_ranking_periodos()`

Schema: `OutputBcbOuvidoriasRankingPeriodos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano. | 2021 |
| `periodo` | inteiro | Número do trimestre ou do semestre. | 4 |
| `tipo_periodo` | texto | `T` para trimestre, `S` para semestre. | T |

## `bcb.penalidades()`

Schema: `OutputBcbPenalidades`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `pas` | texto | Número do processo administrativo sancionador. | 63472 |
| `nome` | texto | Nome da pessoa ou da empresa. | CAIXA ECONOMICA FEDERAL |
| `cpf_cnpj` | texto | CNPJ sem pontuação, ou CPF só com os seis dígitos do meio. | 00360305000104 |
| `data_da_citacao` | texto ou nulo | Dia da citação, em YYYY-MM-DD. | 2014-03-25 |
| `numero_decisao_1_instancia` | texto ou nulo | Decisão de 1ª instância, do Banco Central. | DIORF - 2015 / 0189 |
| `data_da_decisao_1_instancia` | texto ou nulo | Dia da decisão de 1ª instância, em YYYY-MM-DD. | 2015-06-30 |
| `tipo_penalidade_1_instancia` | texto ou nulo | Penalidade em 1ª instância (`NÃO HOUVE PENALIDADE` se não houve). | MULTA |
| `duracao_da_pena_1_instancia` | número ou nulo | Duração da pena em 1ª instância, em anos. | 0.0 |
| `valor_da_multa_1_instancia` | número ou nulo | Valor da multa em 1ª instância. | 100000.0 |
| `apresentou_recurso` | texto ou nulo | Se houve recurso (`SIM` ou `NÃO`). | SIM |
| `numero_decisao_2_instancia` | texto ou nulo | Decisão de 2ª instância, do Conselho de Recursos do Sistema Financeiro (CRSFN). | CRSFN - 2020 / 0034 |
| `data_da_decisao_2_instancia` | texto ou nulo | Dia da decisão de 2ª instância, em YYYY-MM-DD. | 2020-04-30 |
| `tipo_penalidade_2_instancia` | texto ou nulo | Penalidade em 2ª instância. | MULTA |
| `duracao_da_pena_2_instancia` | número ou nulo | Duração da pena em 2ª instância, em anos. | 0.0 |
| `valor_da_multa_2_instancia` | número ou nulo | Valor da multa em 2ª instância. | 100000.0 |
| `situacao` | texto ou nulo | Situação da penalidade. | MULTA PAGA |

## `bcb.postos_atendimento()`

Schema: `OutputBcbPostosAtendimento`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 60746948 |
| `nome_if` | texto | Nome da instituição. | BANCO BRADESCO S.A. |
| `segmento` | texto ou nulo | Tipo de instituição. | Banco Múltiplo |
| `nome_posto` | texto ou nulo | Nome do posto. | DOIS IRMAOS |
| `tipo_posto` | texto ou nulo | Tipo do posto. | Posto de Atendimento Bancário |
| `endereco` | texto ou nulo | Endereço, às vezes já com o número. | PRESIDENTE KENNEDY |
| `numero` | texto ou nulo | Número. | 70 |
| `complemento` | texto ou nulo | Complemento do endereço. | SALA |
| `bairro` | texto ou nulo | Bairro. | CENTRO |
| `cep` | texto ou nulo | CEP, com hífen. | 93950-000 |
| `municipio_ibge` | texto ou nulo | Código do município no IBGE (7 dígitos). | 4306403 |
| `municipio` | texto ou nulo | Município, sem acento. | DOIS IRMAOS |
| `uf` | texto ou nulo | Sigla do estado. | RS |
| `ddd` | texto ou nulo | DDD do telefone. | 11 |
| `telefone` | texto ou nulo | Telefone. | 30034828 |
| `cnpj_assist` | texto ou nulo | CNPJ da instituição assistida, com pontuação; parte veio sem o zero à esquerda. | 60.701.190/0001-04 |
| `nome_assist` | texto ou nulo | Nome da instituição assistida. | ITAÚ UNIBANCO S.A. |
| `posicao` | texto | Dia da posição dos dados (DD/MM/AAAA). | 30/12/2026 |

## `bcb.postos_eletronicos()`

Schema: `OutputBcbPostosEletronicos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 60746948 |
| `nome_if` | texto | Nome da instituição. | BANCO BRADESCO S.A. |
| `segmento` | texto ou nulo | Tipo de instituição. | Banco Múltiplo |
| `nome_posto` | texto ou nulo | Nome do posto. | DOIS IRMAOS |
| `tipo_posto` | texto ou nulo | Tipo do posto. | Posto de Atendimento Bancário |
| `endereco` | texto ou nulo | Endereço, às vezes já com o número. | PRESIDENTE KENNEDY |
| `numero` | texto ou nulo | Número. | 70 |
| `complemento` | texto ou nulo | Complemento do endereço. | SALA |
| `bairro` | texto ou nulo | Bairro. | CENTRO |
| `cep` | texto ou nulo | CEP, com hífen. | 93950-000 |
| `municipio_ibge` | texto ou nulo | Código do município no IBGE (7 dígitos). | 4306403 |
| `municipio` | texto ou nulo | Município, sem acento. | DOIS IRMAOS |
| `uf` | texto ou nulo | Sigla do estado. | RS |
| `cnpj_assist` | texto ou nulo | CNPJ da instituição assistida, com pontuação; parte veio sem o zero à esquerda. | 00.000.000/0000-00 |
| `nome_assist` | texto ou nulo | Nome da instituição assistida. | SAA-PALOTINA |
| `posicao` | texto | Dia da posição dos dados (DD/MM/AAAA). | 30/12/2026 |

## `bcb.processos_autorizacao()`

Schema: `OutputBcbProcessosAutorizacao`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `mes` | texto | Mês pedido, em YYYY-MM. | 2024-06 |
| `data_base` | texto | Último dia do mês, como a API o escreve (DD/MM/AAAA). | 30/06/2024 |
| `numero_pe` | inteiro | Número do processo eletrônico. | 271208 |
| `nome_interessado` | texto | Nome do interessado. | JA DIGITAL INSTITUICAO DE PAGAMENTOS S.A. |
| `cnpj_interessado` | texto ou nulo | Raiz do CNPJ do interessado, com pontos; nulo se não informado. | 36.656.138 |
| `cpf_interessado` | texto ou nulo | CPF do interessado, com máscara; nulo se não informado. | 815.051.\*\*\*-\*\* |
| `data_protocolo` | texto ou nulo | Dia do protocolo (DD/MM/AAAA); nulo na maior parte das listas recentes. | 20/06/2024 |
| `segmento_pretendido` | texto ou nulo | Tipo de instituição pretendido. | Instituição de Pagamento |

## `bcb.processos_autorizacao_situacao()`

Schema: `OutputBcbProcessosAutorizacaoSituacao`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `numero_pe` | inteiro | Número do processo eletrônico. | 319847 |
| `situacao` | texto ou nulo | Situação do processo. | Em Agenda |
| `subunidade_responsavel` | texto ou nulo | Setor do Banco Central com o processo. | DEORF/GEOF4/DIFIN |

## `bcb.proibidos()`

Schema: `OutputBcbProibidos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `pas` | texto | Número do processo administrativo sancionador. | 133259 |
| `nome` | texto | Nome da pessoa ou da empresa. | CARLOS ALBERTO BORGES BASTOS |
| `cpf_cnpj` | texto | CNPJ sem pontuação, ou CPF só com os seis dígitos do meio. | \*\*\*.457.207-\*\* |
| `penalidade` | texto | Penalidade em cumprimento. | PROIBIÇÃO PARA ATUAR |
| `prazo_em_anos` | número ou nulo | Prazo da penalidade, em anos. | 6.0 |
| `inicio_do_cumprimento` | texto ou nulo | Início do cumprimento, em YYYY-MM-DD. | 2022-07-27 |
| `prazo_final_penalidade` | texto ou nulo | Fim do cumprimento, em YYYY-MM-DD. | 2028-07-27 |

## `bcb.regimes_resolucao()`

Schema: `OutputBcbRegimesResolucao`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj_instituicao` | texto | CNPJ da instituição (14 caracteres). | 33171211000146 |
| `cnpj_raiz` | texto | Raiz do CNPJ (8 dígitos). | 33171211 |
| `nome_instituicao` | texto | Nome da instituição. | ACQIO ADQUIRENCIA INSTITUICAO DE PAGAMENTO S.A. |
| `inicio` | texto | Início do regime, como a API o escreve (DD/MM/AAAA). | 27/03/2026 |
| `tipo` | texto | Regime. | LIQUIDAÇÃO EXTRAJUDICIAL |
| `responsavel` | texto ou nulo | Liquidante, interventor ou administrador do regime. | CASSIO HAIG VARTANIAN |
| `endereco` | texto ou nulo | Endereço do responsável. | Av. Paulista, 475 - 12º andar |
| `municipio` | texto ou nulo | Município. | São Paulo |
| `uf` | texto ou nulo | Sigla da UF. | SP |
| `cep` | texto ou nulo | CEP. | 01311-000 |
| `emails` | texto ou nulo | E-mails de contato. | liquidacao@acqio.com.br |
| `telefones` | texto ou nulo | Telefones de contato. | (11)40001829 |

## `bcb.tarifas()`

Schema: `OutputBcbTarifas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj8` | texto | Raiz do CNPJ pedida. | 00360305 |
| `pessoa` | texto | Tipo de cliente pedido: `F` ou `J`. | F |
| `codigo_servico` | texto | Código do serviço. | 1101 |
| `servico` | texto | Nome do serviço. | Confecção de cadastro para início de relacionamento - CADASTRO |
| `unidade` | texto ou nulo | Unidade da cobrança. | Por cliente |
| `data_vigencia` | texto ou nulo | Dia em que o valor passou a valer, em YYYY-MM-DD. | 2026-04-19 |
| `valor_maximo` | número ou nulo | Maior valor que a instituição cobra: em reais ou em %, conforme `tipo_valor`. | 8.5 |
| `tipo_valor` | texto ou nulo | `Real` ou `Percentual`. | Real |
| `periodicidade` | texto ou nulo | Periodicidade da cobrança. | Por evento |

## `bcb.tarifas_grupos()`

Schema: `OutputBcbTarifasGrupos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | texto | Código do grupo. | 01 |
| `nome` | texto | Nome do grupo. | Bancos privados |

## `bcb.tarifas_grupos_instituicoes()`

Schema: `OutputBcbTarifasGruposInstituicoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_grupo` | texto | Código do grupo pedido. | 01 |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 75647891 |
| `nome` | texto | Nome da instituição. | BANCO CRÉDIT AGRICOLE BRASIL S.A. |

## `bcb.tarifas_por_servico()`

Schema: `OutputBcbTarifasPorServico`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_servico` | texto | Código do serviço pedido. | 1101 |
| `codigo_grupo` | texto | Código do grupo pedido. | 01 |
| `cnpj8` | texto | Raiz do CNPJ da instituição (8 dígitos). | 00556603 |
| `razao_social` | texto | Nome da instituição. | BANCO BARI DE INVESTIMENTOS E FINANCIAMENTOS S.A. |
| `valor_maximo` | número ou nulo | Maior valor que a instituição cobra (0, com a periodicidade `-`, se ela não informa valor). | 99999.99 |
| `periodicidade` | texto ou nulo | Periodicidade da cobrança. | Por evento |

## `bcb.tarifas_servicos()`

Schema: `OutputBcbTarifasServicos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | texto | Código do serviço. | 1101 |
| `nome` | texto | Nome do serviço. | Confecção de cadastro para início de relacionamento - CADASTRO |

## `bcb.tarifas_valores()`

Schema: `OutputBcbTarifasValores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_grupo` | texto | Código do grupo pedido. | 01 |
| `pessoa` | texto | Tipo de cliente pedido: `F` ou `J`. | F |
| `codigo_servico` | texto | Código do serviço. | 1101 |
| `nome_servico` | texto | Nome do serviço. | Confecção de cadastro para início de relacionamento - CADASTRO |
| `valor_minimo` | número ou nulo | Menor tarifa do grupo (0 se alguma instituição não informa valor). | 0.0 |
| `periodicidade_valor_minimo` | texto ou nulo | Periodicidade da menor tarifa (`-` quando ela é 0). | - |
| `valor_maximo` | número ou nulo | Maior tarifa do grupo. | 99999.99 |
| `periodicidade_valor_maximo` | texto ou nulo | Periodicidade da maior tarifa. | Por Evento |
| `valor_medio` | número ou nulo | Média do grupo, em que a instituição sem valor informado conta como 0; nula na tarifa que não é por evento, em que o Banco Central não a calcula. | 3135.93 |

## `bcb.tomadores_baas()`

Schema: `OutputBcbTomadoresBaas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cnpj_instituicao_financeira` | texto | Raiz do CNPJ da instituição que presta o serviço. | 37715993 |
| `instituicao_financeira` | texto | Nome da instituição que presta o serviço. | ACCREDITO - SOCIEDADE DE CRÉDITO DIRETO S.A. |
| `cnpj_tomador_de_servicos` | texto | Raiz do CNPJ da empresa que contrata o serviço. | 30699142 |
| `tomador_de_servicos` | texto | Nome da empresa que contrata o serviço, com o CPF mascarado onde o traz. | B.FACIL SERVICOS E TECNOLOGIA S.A |
| `data_inicio_vinculo` | texto ou nulo | Início do contrato (DD/MM/AAAA). | 17/10/2024 |
| `data_fim_vinculo` | texto ou nulo | Fim do contrato (DD/MM/AAAA), ou `AINDA VIGENTE`. | AINDA VIGENTE |

## `bdtd.teses()`

Schema: `OutputBDTD`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | texto | Identificador do registro na BDTD. | PUC_MINS_e572c6e973f3a6d5a2f95e9e26d03d54 |
| `tipo` | texto | `Tese` ou `Dissertação`. | Tese |
| `titulo` | texto ou nulo | Título do trabalho, quando informado. | O ensino jurídico na pós-modernidade |
| `autor` | texto ou nulo | Autor, com o sobrenome na frente. | Ferreira, Mateus de Moura |
| `orientador` | texto ou nulo | Orientadores, separados por `; `. Nulo se o repositório não os identifica como tais. | Andrade, Vera Regina Pereira de |
| `coorientador` | texto ou nulo | Coorientadores, separados por `; `, quando o repositório os informa. | Schiocchet, Taysa |
| `ano` | inteiro ou nulo | Ano de publicação. | 2013 |
| `instituicao` | texto ou nulo | Instituição do repositório de origem. | Pontifícia Universidade Católica de Minas Gerais (PUC Minas) |
| `sigla_instituicao` | texto ou nulo | Sigla da instituição na BDTD. | PUC_MINS |
| `programa` | texto ou nulo | Programa de pós-graduação, quando o repositório o informa. | Programa de Estudos Pós-Graduados em Educação: Currículo |
| `assuntos` | texto ou nulo | Assuntos, separados por `; `. | Direito -; Educação; Extensão universitária |
| `idioma` | texto ou nulo | Idioma, no código de três letras da BDTD; mais de um, separados por `; `. | por |
| `resumo` | texto ou nulo | Resumo, ou a nota que o repositório pôs no lugar dele. | Dissertação (mestrado) - Universidade Federal de Santa Catarina, Centro de Ciências Jurídicas, Programa de Pós-Graduação em Direito, Florianópolis, 2014. |
| `link` | texto ou nulo | Endereço do trabalho no repositório de origem. | http://bib.pucminas.br/teses/Direito_FerreiraMM_1.pdf |
| `outros_links` | texto ou nulo | Os demais endereços do trabalho, separados por espaço. | http://repositorio.unb.br/handle/10482/2671 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `camara.blocos()`

Schema: `OutputCamaraBlocos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_bloco` | inteiro ou nulo | Bloco pedido em `id_bloco`, ou nulo. | 584 |
| `id` | inteiro | Identificador do bloco. | 584 |
| `uri` | texto | Endereço do bloco na API. | https://dadosabertos.camara.leg.br/api/v2/blocos/584 |
| `nome` | texto | Nome do bloco. | Federação Brasil da Esperança - Fe Brasil |
| `id_legislatura` | inteiro | Legislatura do bloco. | 57 |
| `federacao` | booleano | Se é uma federação de partidos. | True |

## `camara.blocos_partidos()`

Schema: `OutputCamaraBlocosPartidos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_bloco` | inteiro | Bloco pedido em `id_bloco`. | 589 |
| `id` | inteiro | Bloco ou federação pela qual o partido entra no bloco pedido: a API põe aqui esse id, e não o do partido. | 585 |
| `sigla` | texto | Sigla do partido. | PSDB |
| `nome` | texto | Nome do partido. | Partido da Social Democracia Brasileira |
| `uri` | texto | Endereço montado pela API com o `id` acima; não é o do partido. | https://dadosabertos.camara.leg.br/api/v2/partidos/585 |

## `camara.deputados()`

Schema: `OutputCamaraDeputados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do deputado: o `id` de `camara.deputados()` e o `id_deputado` das tabelas por deputado. | 74041 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome` | texto | Nome parlamentar. | Luiz Couto |
| `sigla_partido` | texto ou nulo | Sigla do partido, ou nulo. | PT |
| `uri_partido` | texto ou nulo | Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas diferentes do mesmo deputado. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `email` | texto ou nulo | E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual). | dep.luizcouto@camara.leg.br |

## `camara.deputados_despesas()`

Schema: `OutputCamaraDespesas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `ano` | inteiro | Ano da despesa. | 2025 |
| `mes` | inteiro | Mês da despesa. | 3 |
| `legislatura` | inteiro | Legislatura em que a despesa ocorreu. | 57 |
| `tipo_despesa` | texto | Tipo de despesa, como a Câmara o registra. | TELEFONIA |
| `cod_documento` | texto | Código do documento na Câmara ("0" quando não há). | 301709 |
| `tipo_documento` | texto | Tipo de documento fiscal. | Nota Fiscal |
| `cod_tipo_documento` | inteiro | Código do tipo de documento. | 0 |
| `data_documento` | texto ou nulo | Data de emissão do documento, em ISO 8601 sem fuso, ou nulo. | 2025-01-10T12:00:00 |
| `num_documento` | texto | Número do documento. | 9572214853237 |
| `valor_documento` | número | Valor do documento, em reais. | 1490.67 |
| `url_documento` | texto ou nulo | Endereço da imagem do documento, ou nulo. | https://www.camara.leg.br/cota-parlamentar/documentos/publ/3308/2023/7506338.pdf |
| `nome_fornecedor` | texto | Nome do fornecedor. | RAMAL |
| `cnpj_cpf_fornecedor` | texto | CNPJ ou CPF do fornecedor, só os números. Nos samples do raspe, o CPF de pessoa física é trocado por um fictício. | 00000000000006 |
| `valor_liquido` | número | Valor líquido reembolsado, em reais, com o sinal trocado, como a API o publica: negativo, menos nas `PASSAGEM AÉREA - SIGEPA`, que vêm com o sinal certo. | -353.7 |
| `valor_glosa` | número | Valor glosado (não reembolsado), em reais. | 0.0 |
| `num_ressarcimento` | texto ou nulo | Número do ressarcimento, ou nulo. | 0 |
| `cod_lote` | inteiro | Código do lote. | 0 |
| `parcela` | inteiro | Parcela do documento (0 quando não é parcelado). | 0 |

## `camara.deputados_detalhes()`

Schema: `OutputCamaraDeputadosDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `id` | inteiro | Identificador do deputado. | 74041 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome_civil` | texto | Nome civil. | LUIZ ALBUQUERQUE COUTO |
| `ultimo_status_id` | inteiro | Identificador do deputado, repetido no último status. | 74041 |
| `ultimo_status_uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `ultimo_status_nome` | texto | Nome parlamentar no último status. | Luiz Couto |
| `ultimo_status_sigla_partido` | texto ou nulo | Partido no último status, ou nulo. | PT |
| `ultimo_status_uri_partido` | texto ou nulo | Endereço do partido na API; nos detalhes, a API o deixa nulo. | None |
| `ultimo_status_sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `ultimo_status_id_legislatura` | inteiro | Legislatura do último status. | 57 |
| `ultimo_status_url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `ultimo_status_email` | texto ou nulo | E-mail no último status; a API o deixa nulo, e o do gabinete está em `ultimo_status_gabinete_email`. | None |
| `ultimo_status_data` | texto ou nulo | Dia do último status, em YYYY-MM-DD, ou nulo. | 2023-02-01 |
| `ultimo_status_nome_eleitoral` | texto | Nome eleitoral. | Luiz Couto |
| `ultimo_status_gabinete_nome` | texto ou nulo | Gabinete, ou nulo. | 442 |
| `ultimo_status_gabinete_predio` | texto ou nulo | Prédio do gabinete, ou nulo. | 4 |
| `ultimo_status_gabinete_sala` | texto ou nulo | Sala do gabinete, ou nulo. | 442 |
| `ultimo_status_gabinete_andar` | texto ou nulo | Andar do gabinete, ou nulo. | 4 |
| `ultimo_status_gabinete_telefone` | texto ou nulo | Telefone do gabinete, ou nulo. | 3215-5442 |
| `ultimo_status_gabinete_email` | texto ou nulo | E-mail do gabinete, ou nulo. | dep.luizcouto@camara.leg.br |
| `ultimo_status_situacao` | texto ou nulo | Situação no último status, ou nulo. | Exercício |
| `ultimo_status_condicao_eleitoral` | texto ou nulo | Condição eleitoral (titular ou suplente), ou nulo. | Titular |
| `ultimo_status_descricao_status` | texto ou nulo | Descrição da última mudança de status, ou nulo. | None |
| `cpf` | texto ou nulo | CPF do deputado, só os números, ou nulo. Nos samples do raspe, trocado por um fictício. | 00000000000 |
| `sexo` | texto | Sexo: M ou F. | M |
| `url_website` | texto ou nulo | Página pessoal, ou nulo. | None |
| `rede_social` | lista de textos | Endereços das redes sociais, como a API os lista. | ['https://twitter.com/acaciofavacho'] |
| `data_nascimento` | texto ou nulo | Data de nascimento, em YYYY-MM-DD, ou nulo. | 1945-02-13 |
| `data_falecimento` | texto ou nulo | Data de falecimento, em YYYY-MM-DD, ou nulo. | None |
| `uf_nascimento` | texto ou nulo | Unidade da federação de nascimento, ou nulo. | PB |
| `municipio_nascimento` | texto ou nulo | Município de nascimento, ou nulo. | Soledade |
| `escolaridade` | texto ou nulo | Escolaridade declarada, ou nulo. | Superior |

## `camara.deputados_frentes()`

Schema: `OutputCamaraDeputadosFrentes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `id` | inteiro | Identificador da frente. | 55703 |
| `uri` | texto | Endereço da frente na API. | https://dadosabertos.camara.leg.br/api/v2/frentes/55703 |
| `titulo` | texto | Nome da frente. | Frente Parlamentar Mista do Serviço Exterior Brasileiro |
| `id_legislatura` | inteiro | Legislatura da frente. | 57 |

## `camara.deputados_historico()`

Schema: `OutputCamaraDeputadosHistorico`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `id` | inteiro | Identificador do deputado. | 74041 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome` | texto | Nome parlamentar. | Luiz Couto |
| `nome_eleitoral` | texto | Nome eleitoral. | LUIZ COUTO |
| `sigla_partido` | texto ou nulo | Partido, ou nulo. | PT |
| `uri_partido` | texto ou nulo | Endereço do partido na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `email` | texto ou nulo | E-mail; a API costuma deixá-lo nulo. | None |
| `url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `data_hora` | texto | Data e hora da mudança, em ISO 8601 sem fuso. | 2023-02-01T00:00 |
| `situacao` | texto ou nulo | Situação depois da mudança, ou nulo. | Exercício |
| `condicao_eleitoral` | texto ou nulo | Condição eleitoral (titular ou suplente), ou nulo. | Titular |
| `descricao_status` | texto ou nulo | Descrição da mudança, ou nulo. | Alteração de partido |

## `camara.deputados_mandatos_externos()`

Schema: `OutputCamaraDeputadosMandatosExternos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `cargo` | texto | Cargo. | Deputado(a) Estadual |
| `sigla_uf` | texto ou nulo | Unidade da federação do cargo, ou nulo. | PB |
| `municipio` | texto ou nulo | Município do cargo, ou nulo. | Macapá |
| `ano_inicio` | texto ou nulo | Ano de início, como texto, ou nulo. | 1995 |
| `ano_fim` | texto ou nulo | Ano de fim, como texto, ou nulo. | 1999 |
| `sigla_partido_eleicao` | texto ou nulo | Partido pelo qual foi eleito, ou nulo. | PT |
| `uri_partido_eleicao` | texto ou nulo | Endereço desse partido na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |

## `camara.deputados_ocupacoes()`

Schema: `OutputCamaraDeputadosOcupacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `titulo` | texto ou nulo | Cargo ou atividade, ou nulo. | Professor |
| `entidade` | texto ou nulo | Entidade, ou nulo. | Universidade Federal da Paraíba - UFPB |
| `entidade_uf` | texto ou nulo | Unidade da federação da entidade, ou nulo. | PB |
| `entidade_pais` | texto ou nulo | País da entidade, ou nulo. | BRASIL |
| `ano_inicio` | inteiro ou nulo | Ano de início, ou nulo. | 1991 |
| `ano_fim` | inteiro ou nulo | Ano de fim, ou nulo. | 1993 |

## `camara.deputados_orgaos()`

Schema: `OutputCamaraDeputadosOrgaos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `id_orgao` | inteiro | Identificador do órgão. | 2003 |
| `uri_orgao` | texto | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `sigla_orgao` | texto | Sigla do órgão. | CCJC |
| `nome_orgao` | texto | Nome do órgão. | Comissão de Constituição e Justiça e de Cidadania |
| `nome_publicacao` | texto ou nulo | Nome do órgão na publicação, ou nulo. | Comissão de Constituição e Justiça e de Cidadania |
| `titulo` | texto | Cargo do deputado no órgão. | Titular |
| `cod_titulo` | texto | Código do cargo, como texto. | 101 |
| `data_inicio` | texto | Início da participação, em ISO 8601 sem fuso. | 2003-02-26T00:00 |
| `data_fim` | texto ou nulo | Fim da participação, em ISO 8601 sem fuso, ou nulo se ainda é membro. | 2004-02-15T23:59 |

## `camara.deputados_profissoes()`

Schema: `OutputCamaraDeputadosProfissoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `data_hora` | texto ou nulo | Data e hora da declaração, em ISO 8601 sem fuso, ou nulo. | 2018-08-14T16:36 |
| `cod_tipo_profissao` | inteiro ou nulo | Código da profissão (ver `/referencias/deputados/codTipoProfissao`), ou nulo. | 391 |
| `titulo` | texto ou nulo | Profissão, ou nulo. | Professor |

## `camara.discursos()`

Schema: `OutputCamaraDiscursos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro | Deputado pedido em `id_deputado`. | 74041 |
| `data_hora_inicio` | texto | Data e hora do início do discurso, em ISO 8601 sem fuso. | 2023-12-19T16:52 |
| `data_hora_fim` | texto ou nulo | Data e hora do fim (a API manda nulo). | None |
| `uri_evento` | texto | Endereço do evento em que o discurso foi feito; vazio quando a API não o liga a um evento. |  |
| `fase_evento_titulo` | texto ou nulo | Fase do evento em que o discurso foi feito, ou nulo. | Breves Comunicações |
| `fase_evento_data_hora_inicio` | texto ou nulo | Início da fase do evento (a API manda nulo). | None |
| `fase_evento_data_hora_fim` | texto ou nulo | Fim da fase do evento (a API manda nulo). | None |
| `tipo_discurso` | texto | Tipo do discurso. | BREVES COMUNICAÇÕES |
| `url_texto` | texto ou nulo | Endereço da página do Diário da Câmara com o discurso, ou nulo. | https://imagem.camara.gov.br/dc_20b.asp?largura=&altura=&tipoForm=diarios&selCodColecaoCsv=D&Datain=20%2F12%2F2023&txPagina=29&txSuplemento=&enviar=Pesquisar |
| `url_audio` | texto ou nulo | Endereço do áudio (a API manda nulo). | None |
| `url_video` | texto ou nulo | Endereço do vídeo (a API manda nulo). | None |
| `keywords` | texto ou nulo | Palavras-chave do discurso, separadas por vírgula, ou nulo. | Ordenação (direito canônico),Igreja,Ordem religiosa,Data comemorativa |
| `sumario` | texto ou nulo | Resumo do discurso (às vezes vazio), ou nulo. | O Deputado celebrou os 47 anos de sua ordenação presbiteral |
| `transcricao` | texto | Transcrição do discurso. | O SR. LUIZ COUTO (Bloco/PT - PB. Sem revisão do orador.) - Sr. Presidente |

## `camara.eventos()`

Schema: `OutputCamaraEventos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_deputado` | inteiro ou nulo | Deputado pedido em `id_deputado`, ou nulo. | 74041 |
| `id_orgao` | inteiro ou nulo | Órgão pedido em `id_orgao`, ou nulo. | 2003 |
| `id` | inteiro | Identificador do evento. | 73166 |
| `uri` | texto | Endereço do evento na API. | https://dadosabertos.camara.leg.br/api/v2/eventos/73166 |
| `data_hora_inicio` | texto | Data e hora do início, em ISO 8601 sem fuso. | 2024-06-03T18:00 |
| `data_hora_fim` | texto ou nulo | Data e hora do fim, ou nulo (evento não encerrado, ou sem o registro). | 2024-06-03T20:00 |
| `situacao` | texto | Situação do evento. | Encerrada (Final) |
| `descricao_tipo` | texto | Tipo de evento. | Audiência Pública |
| `descricao` | texto ou nulo | Descrição do evento: o tema, os convidados, os requerimentos que o pediram. | O impacto da reforma tributária sobre questões de gênero |
| `local_externo` | texto ou nulo | Local fora da Câmara, vazio ou nulo. | Câmara Municipal de São Paulo |
| `local_camara_nome` | texto ou nulo | Local na Câmara, ou nulo. | Anexo II, Plenário 14 |
| `local_camara_predio` | texto ou nulo | Prédio (a API manda nulo). | None |
| `local_camara_sala` | texto ou nulo | Sala (a API manda nulo). | None |
| `local_camara_andar` | texto ou nulo | Andar (a API manda nulo). | None |
| `url_registro` | texto ou nulo | Gravação em vídeo, ou nulo. | https://www.youtube.com/watch?v=9-j6A7NoNo4 |
| `orgao_id` | inteiro ou nulo | Órgão que promove o evento, o `id` de `camara.orgaos()`; nulo se o evento vier sem órgão. | 2003 |
| `orgao_uri` | texto ou nulo | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `orgao_sigla` | texto ou nulo | Sigla do órgão. | CCJC |
| `orgao_nome` | texto ou nulo | Nome do órgão. | Comissão de Constituição e Justiça e de Cidadania |
| `orgao_apelido` | texto ou nulo | Nome curto do órgão. | Constituição e Justiça e de Cidadania |
| `orgao_cod_tipo_orgao` | inteiro ou nulo | Código do tipo de órgão. | 2 |
| `orgao_tipo_orgao` | texto ou nulo | Tipo de órgão. | Comissão Permanente |
| `orgao_nome_publicacao` | texto ou nulo | Nome do órgão na publicação. | Comissão de Constituição e Justiça e de Cidadania |
| `orgao_nome_resumido` | texto ou nulo | Nome resumido do órgão. | Constituição e Justiça |

## `camara.eventos_deputados()`

Schema: `OutputCamaraEventosDeputados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_evento` | inteiro | Evento pedido em `id_evento`. | 72163 |
| `id` | inteiro | Identificador do deputado: o `id` de `camara.deputados()` e o `id_deputado` das tabelas por deputado. | 74041 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome` | texto | Nome parlamentar. | Luiz Couto |
| `sigla_partido` | texto ou nulo | Sigla do partido, ou nulo. | PT |
| `uri_partido` | texto ou nulo | Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas diferentes do mesmo deputado. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `email` | texto ou nulo | E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual). | dep.luizcouto@camara.leg.br |

## `camara.eventos_detalhes()`

Schema: `OutputCamaraEventosDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_evento` | inteiro | Evento pedido em `id_evento`. | 72163 |
| `id` | inteiro | Identificador do evento. | 73166 |
| `uri` | texto | Endereço do evento na API. | https://dadosabertos.camara.leg.br/api/v2/eventos/73166 |
| `data_hora_inicio` | texto | Data e hora do início, em ISO 8601 sem fuso. | 2024-06-03T18:00 |
| `data_hora_fim` | texto ou nulo | Data e hora do fim, ou nulo (evento não encerrado, ou sem o registro). | 2024-06-03T20:00 |
| `situacao` | texto | Situação do evento. | Encerrada (Final) |
| `descricao_tipo` | texto | Tipo de evento. | Audiência Pública |
| `descricao` | texto ou nulo | Descrição do evento: o tema, os convidados, os requerimentos que o pediram. | O impacto da reforma tributária sobre questões de gênero |
| `local_externo` | texto ou nulo | Local fora da Câmara, vazio ou nulo. | Câmara Municipal de São Paulo |
| `local_camara_nome` | texto ou nulo | Local na Câmara, ou nulo. | Anexo II, Plenário 14 |
| `local_camara_predio` | texto ou nulo | Prédio (a API manda nulo). | None |
| `local_camara_sala` | texto ou nulo | Sala (a API manda nulo). | None |
| `local_camara_andar` | texto ou nulo | Andar (a API manda nulo). | None |
| `url_registro` | texto ou nulo | Gravação em vídeo, ou nulo. | https://www.youtube.com/watch?v=9-j6A7NoNo4 |
| `orgaos` | lista de objetos | Órgãos que promovem o evento, cada um com `id`, `uri`, `sigla`, `nome`, `apelido`, `codTipoOrgao`, `tipoOrgao`, `nomePublicacao` e `nomeResumido`. A API às vezes repete o órgão; a lista sem repetição está em `camara.eventos_orgaos()`. | [{'id': 537870, 'uri': 'https://dadosabertos.camara.leg.br/api/v2/orgaos/537870', 'sigla': 'CMULHER', 'nome': 'Comissão de Defesa dos Direitos da Mulher', 'apelido': 'Defesa dos Direitos da Mulher', 'codTipoOrgao': 2, 'tipoOrgao': 'Comissão Permanente', 'nomePublicacao': 'Comissão de Defesa dos Direitos da Mulher', 'nomeResumido': 'Mulher'}] |
| `requerimentos` | lista de objetos | Requerimentos que pediram o evento, cada um com `titulo` e `uri` (da proposição). | [{'titulo': 'REQ 123/2024 CE', 'uri': 'https://dadosabertos.camara.leg.br/api/v2/proposicoes/2433033'}] |
| `url_documento_pauta` | texto ou nulo | Endereço da pauta na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/eventos/73020/pauta |
| `uri_deputados` | texto ou nulo | A API manda nulo. | None |
| `uri_convidados` | texto ou nulo | A API manda nulo. | None |
| `fases` | lista de typing.Anys ou nulo | A API manda nulo. | None |

## `camara.eventos_orgaos()`

Schema: `OutputCamaraEventosOrgaos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_evento` | inteiro | Evento pedido em `id_evento`. | 72163 |
| `id` | inteiro | Identificador do órgão. | 2003 |
| `uri` | texto | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `sigla` | texto | Sigla do órgão. | CCJC |
| `nome` | texto | Nome do órgão. | Comissão de Constituição e Justiça e de Cidadania |
| `apelido` | texto ou nulo | Nome curto do órgão, ou nulo. | Constituição e Justiça e de Cidadania |
| `cod_tipo_orgao` | inteiro | Código do tipo de órgão. | 2 |
| `tipo_orgao` | texto | Tipo de órgão. | Comissão Permanente |
| `nome_publicacao` | texto ou nulo | Nome do órgão na publicação, ou nulo. | Comissão de Constituição e Justiça e de Cidadania |
| `nome_resumido` | texto ou nulo | Nome resumido do órgão, ou nulo. | Constituição e Justiça |

## `camara.eventos_pauta()`

Schema: `OutputCamaraEventosPauta`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_evento` | inteiro | Evento pedido em `id_evento`. | 72163 |
| `ordem` | inteiro | Posição do item na pauta. | 1 |
| `topico` | texto ou nulo | Bloco da pauta. | Prioridade |
| `regime` | texto ou nulo | Regime de tramitação. | Urgência (Art. 155, RICD) |
| `cod_regime` | inteiro ou nulo | Código do regime de tramitação. | 21 |
| `titulo` | texto ou nulo | Proposição em pauta, por extenso. | PL 1366/2022 (Nº Anterior: PLS 214/2015) |
| `proposicao_id` | inteiro ou nulo | Proposição em pauta (às vezes o parecer, e não o projeto), o `id_proposicao` das tabelas de proposição; nulo se o item vier sem ela. | 2357149 |
| `proposicao_uri` | texto ou nulo | Endereço da proposição na API. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2357149 |
| `proposicao_sigla_tipo` | texto ou nulo | Sigla do tipo da proposição. | PRL |
| `proposicao_cod_tipo` | inteiro ou nulo | Código do tipo da proposição. | 190 |
| `proposicao_numero` | inteiro ou nulo | Número da proposição. | 2 |
| `proposicao_ano` | inteiro ou nulo | Ano da proposição (0 em parte dos pareceres). | 0 |
| `proposicao_ementa` | texto ou nulo | Ementa da proposição. | Parecer do Relator |
| `proposicao_data_apresentacao` | texto ou nulo | Data e hora da apresentação, ou nulo. | 2022-05-25T16:20 |
| `relator_id` | inteiro ou nulo | Relator, o `id` de `camara.deputados()`; nulo sem relator. | 178963 |
| `relator_uri` | texto ou nulo | Endereço do relator na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/178963 |
| `relator_nome` | texto ou nulo | Nome parlamentar do relator. | Covatti Filho |
| `relator_sigla_partido` | texto ou nulo | Partido do relator. | PP |
| `relator_uri_partido` | texto ou nulo | Endereço do partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/37903 |
| `relator_sigla_uf` | texto ou nulo | Unidade da federação do relator. | RS |
| `relator_id_legislatura` | inteiro ou nulo | Legislatura do relator. | 57 |
| `relator_url_foto` | texto ou nulo | Foto do relator. | https://www.camara.leg.br/internet/deputado/bandep/178963.jpg |
| `relator_email` | texto ou nulo | E-mail do relator. | dep.covattifilho@camara.leg.br |
| `texto_parecer` | texto ou nulo | Texto do parecer em pauta, ou nulo. | Parecer do Relator, Dep. Covatti Filho (PP-RS) |
| `proposicao_relacionada_id` | inteiro ou nulo | Projeto a que a proposição em pauta se refere (o PL do parecer), ou nulo. | 2324721 |
| `proposicao_relacionada_uri` | texto ou nulo | Endereço do projeto na API. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2324721 |
| `proposicao_relacionada_sigla_tipo` | texto ou nulo | Sigla do tipo do projeto. | PL |
| `proposicao_relacionada_cod_tipo` | inteiro ou nulo | Código do tipo do projeto. | 139 |
| `proposicao_relacionada_numero` | inteiro ou nulo | Número do projeto. | 1366 |
| `proposicao_relacionada_ano` | inteiro ou nulo | Ano do projeto. | 2022 |
| `proposicao_relacionada_ementa` | texto ou nulo | Ementa do projeto. | Altera a descrição |
| `proposicao_relacionada_data_apresentacao` | texto ou nulo | A API manda nulo. | None |
| `uri_votacao` | texto ou nulo | Votação do item na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/votacoes/2175977-108/ |
| `situacao_item` | texto ou nulo | O que aconteceu com o item. | Não deliberado em razão do cumprimento do prazo de vista |

## `camara.frentes()`

Schema: `OutputCamaraFrentes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador da frente. | 52171 |
| `uri` | texto | Endereço da frente na API. | https://dadosabertos.camara.leg.br/api/v2/frentes/52171 |
| `titulo` | texto | Nome da frente. | FRENTE PLURISSETORIAL EM DEFESA DAS FORÇAS ARMADAS |
| `id_legislatura` | inteiro | Legislatura da frente. | 52 |

## `camara.frentes_detalhes()`

Schema: `OutputCamaraFrentesDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_frente` | inteiro | Frente pedida em `id_frente`. | 55703 |
| `id` | inteiro | Identificador da frente. | 52171 |
| `uri` | texto | Endereço da frente na API. | https://dadosabertos.camara.leg.br/api/v2/frentes/52171 |
| `titulo` | texto | Nome da frente. | FRENTE PLURISSETORIAL EM DEFESA DAS FORÇAS ARMADAS |
| `id_legislatura` | inteiro | Legislatura da frente. | 52 |
| `telefone` | texto ou nulo | Telefone, ou nulo. | 3215-5344 |
| `email` | texto ou nulo | E-mail, ou nulo. | dep.duartejr@camara.leg.br |
| `keywords` | texto ou nulo | Palavras-chave (a API manda nulo). | None |
| `id_situacao` | inteiro ou texto ou nulo | Código da situação (a API manda nulo; o tipo não é documentado). | None |
| `situacao` | texto ou nulo | Andamento do registro da frente, em texto livre, ou nulo. | 27/10/2025 - Recebidos REQ 4415/2025, ata, estatuto e adesões. |
| `url_website` | texto ou nulo | Página da frente, ou nulo. | None |
| `url_documento` | texto ou nulo | Documento de criação, ou nulo. | https://www.camara.leg.br/internet/deputado/Frente_Parlamentar/55703-integra.pdf |
| `coordenador_id` | inteiro ou nulo | Coordenador, o `id` de `camara.deputados()`, ou nulo. | 220686 |
| `coordenador_uri` | texto ou nulo | Coordenador na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/220686 |
| `coordenador_nome` | texto ou nulo | Nome do coordenador. | Duarte Jr. |
| `coordenador_sigla_partido` | texto ou nulo | Partido do coordenador. | AVANTE |
| `coordenador_uri_partido` | texto ou nulo | Partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/36898 |
| `coordenador_sigla_uf` | texto ou nulo | Unidade da federação do coordenador. | MA |
| `coordenador_id_legislatura` | inteiro ou nulo | Legislatura do coordenador. | 57 |
| `coordenador_url_foto` | texto ou nulo | Foto do coordenador. | https://www.camara.leg.br/internet/deputado/bandep/220686.jpg |
| `coordenador_email` | texto ou nulo | E-mail do coordenador. | dep.duartejr@camara.leg.br |

## `camara.frentes_membros()`

Schema: `OutputCamaraFrentesMembros`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_frente` | inteiro | Frente pedida em `id_frente`. | 55703 |
| `id` | inteiro ou nulo | Identificador do deputado: o `id` de `camara.deputados()` e o `id_deputado` das tabelas por deputado. A API manda nulo nas frentes das legislaturas 52 e 53, que só listam o coordenador, e em alguns membros da 56. | 74041 |
| `uri` | texto ou nulo | Endereço do deputado na API, ou nulo, como o `id`. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome` | texto | Nome parlamentar. | Luiz Couto |
| `sigla_partido` | texto ou nulo | Sigla do partido, ou nulo. | PT |
| `uri_partido` | texto ou nulo | Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas diferentes do mesmo deputado. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `email` | texto ou nulo | E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual). | dep.luizcouto@camara.leg.br |
| `titulo` | texto | Papel na frente. | Coordenador |
| `cod_titulo` | inteiro | Código do papel. | 14 |
| `data_inicio` | texto ou nulo | Início (a API manda nulo). | None |
| `data_fim` | texto ou nulo | Fim (a API manda nulo). | None |

## `camara.grupos()`

Schema: `OutputCamaraGrupos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do grupo. | 4 |
| `uri` | texto | Endereço do grupo na API. | https://dadosabertos.camara.leg.br/api/v2/grupos/4 |
| `nome` | texto | Países do grupo. | Brasil/Alemanha |
| `ano_criacao` | inteiro ou nulo | Ano de criação, ou nulo. | 2013 |
| `resolucao_titulo` | texto ou nulo | Resolução que criou o grupo, ou nulo. | 34/2013 |
| `resolucao_uri` | texto ou nulo | Resolução na API (a API manda nulo). | None |
| `subvencionado` | inteiro | 1 se o grupo recebe subvenção, 0 se não. | 0 |
| `grupo_misto` | inteiro | 1 se é grupo misto (Câmara e Senado), 0 se não. | 1 |
| `ativo` | inteiro | 1 se o grupo está ativo, 0 se não. | 1 |
| `observacoes` | texto ou nulo | Observações, ou vazio. | Grupo criado por Publicação no Diário do Congresso Nacional. Não há Resolução. |
| `ultimo_status_id_legislatura` | inteiro ou nulo | Legislatura da última mudança. | 57 |
| `ultimo_status_data_status` | texto ou nulo | Data da última mudança, em ISO 8601 sem fuso. | 2023-02-02T00:00:00 |
| `ultimo_status_presidente_nome` | texto ou nulo | Presidente do grupo depois da última mudança. | JULIO CESAR RIBEIRO |
| `ultimo_status_presidente_uri` | texto ou nulo | Presidente na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204372 |
| `ultimo_status_oficio_titulo` | texto ou nulo | Ofício da mudança, ou nulo. | 2/2023 |
| `ultimo_status_oficio_uri` | texto ou nulo | Ofício na API (em geral nulo). | None |

## `camara.grupos_detalhes()`

Schema: `OutputCamaraGruposDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_grupo` | inteiro | Grupo pedido em `id_grupo`. | 4 |
| `id` | inteiro | Identificador do grupo. | 4 |
| `uri` | texto | Endereço do grupo na API. | https://dadosabertos.camara.leg.br/api/v2/grupos/4 |
| `nome` | texto | Países do grupo. | Brasil/Alemanha |
| `ano_criacao` | inteiro ou nulo | Ano de criação, ou nulo. | 2013 |
| `resolucao_titulo` | texto ou nulo | Resolução que criou o grupo, ou nulo. | 34/2013 |
| `resolucao_uri` | texto ou nulo | Resolução na API (a API manda nulo). | None |
| `subvencionado` | inteiro | 1 se o grupo recebe subvenção, 0 se não. | 0 |
| `grupo_misto` | inteiro | 1 se é grupo misto (Câmara e Senado), 0 se não. | 1 |
| `ativo` | inteiro | 1 se o grupo está ativo, 0 se não. | 1 |
| `observacoes` | texto ou nulo | Observações, ou vazio. | Grupo criado por Publicação no Diário do Congresso Nacional. Não há Resolução. |
| `ultimo_status_id_legislatura` | inteiro ou nulo | Legislatura da última mudança. | 57 |
| `ultimo_status_data_status` | texto ou nulo | Data da última mudança, em ISO 8601 sem fuso. | 2023-02-02T00:00:00 |
| `ultimo_status_presidente_nome` | texto ou nulo | Presidente do grupo depois da última mudança. | JULIO CESAR RIBEIRO |
| `ultimo_status_presidente_uri` | texto ou nulo | Presidente na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204372 |
| `ultimo_status_oficio_titulo` | texto ou nulo | Ofício da mudança, ou nulo. | 2/2023 |
| `ultimo_status_oficio_uri` | texto ou nulo | Ofício na API (em geral nulo). | None |
| `projeto_titulo` | texto ou nulo | Projeto de resolução do grupo, ou nulo. | None |
| `projeto_uri` | texto ou nulo | Projeto na API, ou nulo. | None |
| `ultimo_status_documento` | texto ou nulo | Documento da última mudança. | 236/2023 |
| `ultimo_status_oficio_autor_tipo` | texto ou nulo | Tipo de autor do ofício. | Deputado(a) |
| `ultimo_status_oficio_autor_nome` | texto ou nulo | Autor do ofício. | Julio Cesar Ribeiro |
| `ultimo_status_oficio_autor_uri` | texto ou nulo | Autor do ofício na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204372 |
| `ultimo_status_oficio_data_apresentacao` | texto ou nulo | Apresentação do ofício. | 2023-02-02T00:00:00 |
| `ultimo_status_oficio_data_publicacao` | texto ou nulo | Publicação do ofício. | 2023-02-02T00:00:00 |

## `camara.grupos_historico()`

Schema: `OutputCamaraGruposHistorico`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_grupo` | inteiro | Grupo pedido em `id_grupo`. | 4 |
| `id_legislatura` | inteiro | Legislatura da mudança. | 50 |
| `data_status` | texto | Data da mudança, em ISO 8601 sem fuso. | 1995-03-08T00:00:00 |
| `documento_sgm` | texto ou nulo | Documento da Secretaria-Geral da Mesa, ou nulo. | 236/2023 |
| `oficio_titulo` | texto ou nulo | Ofício, ou nulo. | 52/2003 |
| `oficio_autor_tipo` | texto ou nulo | Tipo de autor do ofício. | Deputado(a) |
| `oficio_autor` | texto ou nulo | Autor do ofício. | WERNER WANDERER |
| `oficio_autor_uri` | texto ou nulo | Autor na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/73792 |
| `oficio_data_apresentacao` | texto ou nulo | Apresentação do ofício. | 1995-03-08T00:00:00 |
| `oficio_data_publicacao` | texto ou nulo | Publicação do ofício. | 1995-03-11T00:00:00 |
| `presidente` | texto ou nulo | Presidente do grupo depois da mudança. | WERNER WANDERER |
| `presidente_uri` | texto ou nulo | Presidente na API, ou nulo (senador, por exemplo). | https://dadosabertos.camara.leg.br/api/v2/deputados/73792 |
| `observacao` | texto ou nulo | Observação, ou vazio. |  |

## `camara.grupos_membros()`

Schema: `OutputCamaraGruposMembros`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_grupo` | inteiro | Grupo pedido em `id_grupo`. | 4 |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `ordem_entrada` | inteiro ou nulo | Ordem de entrada no grupo, ou nulo. | 4 |
| `data_inicio` | texto | Início, em ISO 8601 sem fuso. | 2023-02-02T00:00:00 |
| `data_fim` | texto ou nulo | Fim, ou nulo se segue no grupo. | None |
| `nome` | texto | Nome do parlamentar. | JULIO CESAR RIBEIRO |
| `tipo` | texto | Tipo de parlamentar. | Deputado(a) |
| `uri` | texto ou nulo | Parlamentar na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204372 |
| `cargo` | texto ou nulo | Cargo no grupo, ou nulo. | Presidente |

## `camara.legislacao()`

Schema: `OutputCamara`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `link` | texto | Endereço da norma no portal da Câmara. | https://www2.camara.leg.br/legin/fed/decret/1910-1919/decreto-8332-3-novembro-1910-498462-norma-pe.html |
| `titulo` | texto | Tipo, número e data da norma. | Decreto nº 8.332, de 3 de Novembro de 1910 |
| `ementa` | texto ou nulo | Ementa da norma, ou nulo quando o portal não a traz. | Approva o Codigo do Processo Civil e Commercial do Distrito Federal |
| `situacao` | texto ou nulo | Situação da norma, ou nulo quando o portal não a preenche. | Revogada |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `camara.legislaturas()`

Schema: `OutputCamaraLegislaturas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_legislatura` | inteiro ou nulo | Legislatura pedida em `id_legislatura`, ou nulo. | 57 |
| `id` | inteiro | Número da legislatura. | 57 |
| `uri` | texto | Endereço da legislatura na API. | https://dadosabertos.camara.leg.br/api/v2/legislaturas/57 |
| `data_inicio` | texto | Início, AAAA-MM-DD. | 2023-02-01 |
| `data_fim` | texto | Fim, AAAA-MM-DD. | 2027-01-31 |

## `camara.lideres()`

Schema: `OutputCamaraLideres`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_legislatura` | inteiro | Legislatura pedida em `id_legislatura`. | 53 |
| `parlamentar_id` | inteiro | Deputado, o `id` de `camara.deputados()`. | 73801 |
| `parlamentar_uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/73801 |
| `parlamentar_nome` | texto | Nome parlamentar. | RENILDO CALHEIROS |
| `parlamentar_sigla_partido` | texto ou nulo | Partido do deputado. | PT |
| `parlamentar_uri_partido` | texto ou nulo | Partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `parlamentar_sigla_uf` | texto ou nulo | Unidade da federação. | SP |
| `parlamentar_id_legislatura` | inteiro ou nulo | Legislatura do deputado. | 53 |
| `parlamentar_email` | texto ou nulo | E-mail do gabinete, ou nulo. | dep.renildocalheiros@camara.leg.br |
| `parlamentar_url_foto` | texto ou nulo | Endereço da foto. | https://www.camara.leg.br/internet/deputado/bandep/73801.jpgmaior.jpg |
| `titulo` | texto | Cargo na liderança. | Líder |
| `bancada_tipo` | texto | Tipo de bancada. | Partido Político |
| `bancada_nome` | texto | Bancada. | PT |
| `bancada_uri` | texto ou nulo | Bancada na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `data_inicio` | texto | Início no cargo, AAAA-MM-DD. | 2007-02-01 |
| `data_fim` | texto ou nulo | Fim no cargo, ou nulo. | 2007-03-07 |

## `camara.mesa()`

Schema: `OutputCamaraMesa`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_legislatura` | inteiro | Legislatura pedida em `id_legislatura`. | 53 |
| `id` | inteiro | Deputado, o `id` de `camara.deputados()`. | 178947 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/178947 |
| `nome` | texto | Nome parlamentar. | Sóstenes Cavalcante |
| `sigla_partido` | texto ou nulo | Sigla do partido. | PL |
| `uri_partido` | texto ou nulo | Partido na API; nulo na 51ª legislatura. | https://dadosabertos.camara.leg.br/api/v2/partidos/37906 |
| `sigla_uf` | texto ou nulo | Unidade da federação. | RJ |
| `url_foto` | texto ou nulo | Endereço da foto; nulo na 51ª legislatura. | https://www.camara.leg.br/internet/deputado/bandep/178947.jpg |
| `email` | texto ou nulo | E-mail do gabinete (a API manda nulo). | None |
| `data_inicio` | texto | Início no cargo, AAAA-MM-DD. | 2023-02-01 |
| `data_fim` | texto ou nulo | Fim no cargo, ou nulo se segue nele. | 2025-02-01 |
| `titulo` | texto | Cargo na Mesa. | 2º Vice-Presidente |
| `cod_titulo` | inteiro | Código do cargo. | 3 |

## `camara.orgaos()`

Schema: `OutputCamaraOrgaos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do órgão. | 2003 |
| `uri` | texto | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `sigla` | texto | Sigla do órgão. | CCJC |
| `nome` | texto | Nome do órgão. | Comissão de Constituição e Justiça e de Cidadania |
| `apelido` | texto ou nulo | Nome curto do órgão, ou nulo. | Constituição e Justiça e de Cidadania |
| `cod_tipo_orgao` | inteiro | Código do tipo de órgão. | 2 |
| `tipo_orgao` | texto | Tipo de órgão. | Comissão Permanente |
| `nome_publicacao` | texto ou nulo | Nome do órgão na publicação, ou nulo. | Comissão de Constituição e Justiça e de Cidadania |
| `nome_resumido` | texto ou nulo | Nome resumido do órgão, ou nulo. | Constituição e Justiça |

## `camara.orgaos_detalhes()`

Schema: `OutputCamaraOrgaosDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_orgao` | inteiro | Órgão pedido em `id_orgao`. | 2003 |
| `id` | inteiro | Identificador do órgão. | 2003 |
| `uri` | texto | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `sigla` | texto | Sigla do órgão. | CCJC |
| `nome` | texto | Nome do órgão. | Comissão de Constituição e Justiça e de Cidadania |
| `apelido` | texto ou nulo | Nome curto do órgão, ou nulo. | Constituição e Justiça e de Cidadania |
| `cod_tipo_orgao` | inteiro | Código do tipo de órgão. | 2 |
| `tipo_orgao` | texto | Tipo de órgão. | Comissão Permanente |
| `nome_publicacao` | texto ou nulo | Nome do órgão na publicação, ou nulo. | Comissão de Constituição e Justiça e de Cidadania |
| `nome_resumido` | texto ou nulo | Nome resumido do órgão, ou nulo. | Constituição e Justiça |
| `data_inicio` | texto ou nulo | Data de criação do órgão, em ISO 8601 sem fuso, ou nulo. | 2011-03-02T00:00 |
| `data_instalacao` | texto ou nulo | Data de instalação (a mais recente, nas comissões permanentes), ou nulo. | 2026-02-10T00:00 |
| `data_fim` | texto ou nulo | Data de encerramento, ou nulo se o órgão segue ativo. | None |
| `data_fim_original` | texto ou nulo | Data de encerramento prevista, ou nulo. | None |
| `casa` | texto ou nulo | Casa do órgão (em geral vazio), ou nulo. |  |
| `sala` | texto ou nulo | Sala de reunião, ou nulo. | Anexo II, Plenário 01 |
| `url_website` | texto ou nulo | Página do órgão, ou nulo. | https://www.camara.leg.br/CCJC |

## `camara.orgaos_membros()`

Schema: `OutputCamaraOrgaosMembros`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_orgao` | inteiro | Órgão pedido em `id_orgao`. | 2003 |
| `id` | inteiro | Identificador do deputado: o `id` de `camara.deputados()` e o `id_deputado` das tabelas por deputado. | 74041 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome` | texto | Nome parlamentar. | Luiz Couto |
| `sigla_partido` | texto ou nulo | Sigla do partido, ou nulo. | PT |
| `uri_partido` | texto ou nulo | Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas diferentes do mesmo deputado. | https://dadosabertos.camara.leg.br/api/v2/partidos/134 |
| `sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `email` | texto ou nulo | E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual). | dep.luizcouto@camara.leg.br |
| `titulo` | texto | Cargo no órgão. | Presidente |
| `cod_titulo` | inteiro | Código do cargo. | 1 |
| `data_inicio` | texto | Início no cargo, AAAA-MM-DD. | 2023-03-15 |
| `data_fim` | texto ou nulo | Fim no cargo, AAAA-MM-DD, ou nulo se segue nele. | 2024-03-06 |

## `camara.orientacoes()`

Schema: `OutputCamaraOrientacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_votacao` | texto | Votação pedida em `id_votacao`. | 1713431-120 |
| `orientacao_voto` | texto | Voto recomendado pela liderança. | Não |
| `cod_tipo_lideranca` | texto | Tipo de liderança, como a API o codifica: P para partido, B para bloco, federação ou liderança como a Minoria. | P |
| `sigla_partido_bloco` | texto | Sigla do partido, bloco ou liderança que orientou. | PL |
| `cod_partido_bloco` | inteiro ou nulo | Identificador do partido ou bloco, ou nulo (blocos e lideranças de governo e minoria). | 37906 |
| `uri_partido_bloco` | texto ou nulo | Endereço do partido ou bloco na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/partidos/37906 |

## `camara.partidos()`

Schema: `OutputCamaraPartidos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do partido. | 36898 |
| `sigla` | texto | Sigla do partido. | AVANTE |
| `nome` | texto | Nome do partido. | Avante |
| `uri` | texto | Endereço do partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/36898 |

## `camara.partidos_detalhes()`

Schema: `OutputCamaraPartidosDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_partido` | inteiro | Partido pedido em `id_partido`. | 36898 |
| `id` | inteiro | Identificador do partido. | 36898 |
| `sigla` | texto | Sigla do partido. | AVANTE |
| `nome` | texto | Nome do partido. | Avante |
| `uri` | texto | Endereço do partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/36898 |
| `status_data` | texto ou nulo | Data da situação, ou nulo. | 2026-04-15T21:26 |
| `status_id_legislatura` | inteiro | Legislatura da situação. | 57 |
| `status_situacao` | texto | Situação do partido na Câmara. | Ativo |
| `status_total_posse` | inteiro | Deputados que tomaram posse pelo partido na legislatura. | 7 |
| `status_total_membros` | inteiro | Deputados do partido em exercício. | 3 |
| `status_uri_membros` | texto ou nulo | Busca dos deputados do partido na API; vazio no partido inativo. | https://dadosabertos.camara.leg.br/api/v2/deputados?idLegislatura=57&siglaPartido=AVANTE |
| `status_lider_uri` | texto ou nulo | Líder do partido na API; vazio sem líder. | https://dadosabertos.camara.leg.br/api/v2/deputados/91228 |
| `status_lider_nome` | texto ou nulo | Nome do líder, ou nulo. | Waldemar Oliveira |
| `status_lider_sigla_partido` | texto ou nulo | Partido do líder, ou nulo. | AVANTE |
| `status_lider_uri_partido` | texto ou nulo | Partido do líder na API; vazio sem líder. | https://dadosabertos.camara.leg.br/api/v2/partidos/36898 |
| `status_lider_uf` | texto ou nulo | Unidade da federação do líder, ou nulo. | PE |
| `status_lider_id_legislatura` | inteiro ou nulo | Legislatura do líder. | 57 |
| `status_lider_url_foto` | texto ou nulo | Foto do líder; vazio sem líder. | https://www.camara.leg.br/internet/deputado/bandep/91228.jpg |
| `numero_eleitoral` | inteiro ou texto ou nulo | Número eleitoral (a API manda nulo; o tipo não é documentado). | None |
| `url_logo` | texto ou nulo | Logotipo, ou nulo. | https://www.camara.leg.br/internet/Deputado/img/partidos/AVANTE.gif |
| `url_web_site` | texto ou nulo | Página do partido, ou nulo. | None |
| `url_facebook` | texto ou nulo | Página no Facebook, ou nulo. | None |

## `camara.partidos_lideres()`

Schema: `OutputCamaraPartidosLideres`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_partido` | inteiro | Partido pedido em `id_partido`. | 36898 |
| `id` | inteiro | Identificador do deputado, o `id` de `camara.deputados()`. | 178947 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/178947 |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `nome` | texto | Nome parlamentar. | Sóstenes Cavalcante |
| `sigla_partido` | texto ou nulo | Sigla do partido do deputado. | PL |
| `uri_partido` | texto ou nulo | Endereço do partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/37906 |
| `sigla_uf` | texto ou nulo | Unidade da federação. | RJ |
| `email` | texto ou nulo | E-mail do gabinete, ou nulo. | dep.sostenescavalcante@camara.leg.br |
| `url_foto` | texto ou nulo | Endereço da foto. | https://www.camara.leg.br/internet/deputado/bandep/178947.jpgmaior.jpg |
| `titulo` | texto | Cargo na liderança. | Líder |
| `cod_titulo` | inteiro | Código do cargo. | 1001 |
| `data_inicio` | texto | Início no cargo, AAAA-MM-DD. | 2025-02-01 |
| `data_fim` | texto ou nulo | Fim no cargo, ou nulo se segue nele. | None |

## `camara.partidos_membros()`

Schema: `OutputCamaraPartidosMembros`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_partido` | inteiro | Partido pedido em `id_partido`. | 36898 |
| `id` | inteiro | Identificador do deputado: o `id` de `camara.deputados()` e o `id_deputado` das tabelas por deputado. | 74041 |
| `uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `nome` | texto | Nome parlamentar. | Luiz Couto |
| `sigla_partido` | texto ou nulo | Sigla do partido, ou nulo. | PT |
| `uri_partido` | texto ou nulo | Endereço do partido na API, ou nulo. A API às vezes repete o mesmo endereço para siglas diferentes do mesmo deputado. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `sigla_uf` | texto ou nulo | Unidade da federação do mandato, ou nulo. | PB |
| `id_legislatura` | inteiro | Legislatura. | 57 |
| `url_foto` | texto ou nulo | Endereço da foto, ou nulo. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `email` | texto ou nulo | E-mail do gabinete, ou nulo (quase sempre nulo fora do mandato atual). | dep.luizcouto@camara.leg.br |

## `camara.proposicoes()`

Schema: `OutputCamaraProposicoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador da proposição na Câmara. | 2239462 |
| `uri` | texto | Endereço da proposição na API, que devolve os detalhes dela. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2239462 |
| `sigla_tipo` | texto | Sigla do tipo de proposição. | PL |
| `cod_tipo` | inteiro | Código numérico do tipo de proposição. | 139 |
| `numero` | inteiro | Número da proposição. | 696 |
| `ano` | inteiro | Ano da identificação da proposição, que pode diferir do ano de `data_apresentacao`. | 2020 |
| `ementa` | texto | Ementa da proposição. | Dispõe sobre o uso da telemedicina durante a crise causada pelo coronavírus |
| `data_apresentacao` | texto | Data e hora de apresentação, em ISO 8601 sem fuso, como a API devolve. | 2020-03-18T10:54 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `camara.proposicoes_autores()`

Schema: `OutputCamaraProposicoesAutores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro | Proposição pedida em `id_proposicao`. | 2239462 |
| `uri` | texto ou nulo | Endereço do autor na API (o deputado, o órgão...), ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204528 |
| `nome` | texto | Nome do autor. | Adriana Ventura |
| `cod_tipo` | inteiro | Código do tipo de autor. | 10000 |
| `tipo` | texto | Tipo de autor. | Deputado(a) |
| `ordem_assinatura` | inteiro | Ordem de assinatura. | 1 |
| `proponente` | inteiro | 1 se é proponente, 0 se só apoiou. | 1 |

## `camara.proposicoes_busca()`

Schema: `OutputCamaraProposicoesBusca`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador da proposição na Câmara. | 2239462 |
| `uri` | texto | Endereço da proposição na API, que devolve os detalhes dela. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2239462 |
| `sigla_tipo` | texto | Sigla do tipo de proposição. | PL |
| `cod_tipo` | inteiro | Código numérico do tipo de proposição. | 139 |
| `numero` | inteiro | Número da proposição. | 696 |
| `ano` | inteiro | Ano da identificação da proposição, que pode diferir do ano de `data_apresentacao`. | 2020 |
| `ementa` | texto | Ementa da proposição. | Dispõe sobre o uso da telemedicina durante a crise causada pelo coronavírus |
| `data_apresentacao` | texto | Data e hora de apresentação, em ISO 8601 sem fuso, como a API devolve. | 2020-03-18T10:54 |
| `titulo` | texto | Título da proposição, com a identificação anterior, se ela foi renumerada. | PL 696/2020 |
| `explicacao_ementa` | texto ou nulo | Explicação da ementa, ou nulo. | Altera a Lei nº 7.210 de 1984. |
| `palavras_chave` | texto ou nulo | Termos com que a Câmara indexou a proposição, ou nulo. | Autorização, Telemedicina, período, pandemia, coronavírus, emergência social. |
| `temas` | lista de textos | Temas da proposição no site. | ['Saúde'] |
| `situacao` | texto ou nulo | Situação no dia da coleta, por extenso, ou nulo. | Transformado em Norma Jurídica |
| `tipo_situacao` | texto ou nulo | Tipo da situação no dia da coleta, ou nulo. | Tramitando em Conjunto |
| `em_tramitacao` | booleano ou nulo | Se a proposição tramitava no dia da coleta. | True |
| `data_ultima_tramitacao` | texto ou nulo | Data e hora da última tramitação, em ISO 8601 sem fuso. | 2023-02-17T09:37 |
| `apreciacao` | texto ou nulo | Forma de apreciação, ou nulo. | Proposição Sujeita à Apreciação do Plenário |
| `regime` | texto ou nulo | Regime de tramitação, ou nulo. | Ordinário (Art. 151, III, RICD) |
| `autores` | lista de objetos | Autores, na ordem da Câmara, cada um com `id` (o do deputado na API, nulo nos demais), `nome`, `tipo`, `sigla_partido` e `sigla_uf`. | [{'id': 204528, 'nome': 'Adriana Ventura', 'tipo': 'Deputado(a)', 'sigla_partido': 'NOVO', 'sigla_uf': 'SP'}] |
| `relatores` | lista de objetos | Relatores designados, cada um com `id` (o do deputado na API), `nome`, `sigla_partido`, `sigla_uf`, `comissao` e `data_inicio`. Vazia sem relator. | [{'id': 204518, 'nome': 'Dr. Frederico', 'sigla_partido': 'PATRIOTA', 'sigla_uf': 'MG', 'comissao': 'CSAUDE', 'data_inicio': '2020-03-25T19:00'}] |
| `encontrado_em` | lista de textos | Campos em que o site destacou os termos da busca: `ementa`, `palavras_chave` e `inteiro_teor`. Vazia sem `pesquisa`, ou quando o site não destaca nada. | ['inteiro_teor'] |
| `trechos` | lista de textos | Trechos do inteiro teor com os termos da busca, como o site os corta. | ['Ademais, \ntal direito é Constitucionalmente protegido, razão pela qual o agravamento da \npena pela venda de produtos abortivos se justifica.'] |
| `url_inteiro_teor` | texto ou nulo | Endereço do inteiro teor, ou nulo se a Câmara não o tem. | https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `camara.proposicoes_detalhes()`

Schema: `OutputCamaraProposicoesDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro | Proposição pedida em `id_proposicao`. | 2239462 |
| `id` | inteiro | Identificador da proposição na Câmara. | 2239462 |
| `uri` | texto | Endereço da proposição na API, que devolve os detalhes dela. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2239462 |
| `sigla_tipo` | texto | Sigla do tipo de proposição. | PL |
| `cod_tipo` | inteiro | Código numérico do tipo de proposição. | 139 |
| `numero` | inteiro | Número da proposição. | 696 |
| `ano` | inteiro | Ano da identificação da proposição, que pode diferir do ano de `data_apresentacao`. | 2020 |
| `ementa` | texto | Ementa da proposição. | Dispõe sobre o uso da telemedicina durante a crise causada pelo coronavírus |
| `data_apresentacao` | texto | Data e hora de apresentação, em ISO 8601 sem fuso, como a API devolve. | 2020-03-18T10:54 |
| `uri_orgao_numerador` | texto ou nulo | Endereço do órgão que numerou a proposição, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/orgaos/180 |
| `status_proposicao_data_hora` | texto ou nulo | Data e hora da última tramitação, ou nulo. | 2020-08-18T00:00 |
| `status_proposicao_sequencia` | inteiro ou nulo | Número de sequência da última tramitação, ou nulo. | 39 |
| `status_proposicao_sigla_orgao` | texto ou nulo | Órgão da última tramitação, ou nulo. | MESA |
| `status_proposicao_uri_orgao` | texto ou nulo | Endereço desse órgão na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/orgaos/4 |
| `status_proposicao_uri_ultimo_relator` | texto ou nulo | Endereço do último relator na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204518 |
| `status_proposicao_regime` | texto ou nulo | Regime de tramitação, ou nulo. | Urgência (Art. 155, RICD) |
| `status_proposicao_descricao_tramitacao` | texto ou nulo | Tipo da última tramitação, ou nulo. | Recebimento |
| `status_proposicao_cod_tipo_tramitacao` | texto ou nulo | Código do tipo da última tramitação, como texto, ou nulo. | 500 |
| `status_proposicao_descricao_situacao` | texto ou nulo | Situação da proposição, ou nulo. | Transformado em Norma Jurídica |
| `status_proposicao_cod_situacao` | inteiro ou nulo | Código da situação, ou nulo. | 1140 |
| `status_proposicao_despacho` | texto ou nulo | Despacho da última tramitação, ou nulo. | Recebimento do Ofício |
| `status_proposicao_url` | texto ou nulo | Endereço do documento da última tramitação, ou nulo. | None |
| `status_proposicao_ambito` | texto ou nulo | Âmbito da tramitação, ou nulo. | Regimental |
| `status_proposicao_apreciacao` | texto ou nulo | Forma de apreciação, ou nulo. | Proposição Sujeita à Apreciação do Plenário |
| `uri_autores` | texto | Endereço dos autores na API. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2239462/autores |
| `descricao_tipo` | texto | Nome do tipo de proposição. | Projeto de Lei |
| `ementa_detalhada` | texto ou nulo | Ementa detalhada (em geral vazia), ou nulo. |  |
| `keywords` | texto ou nulo | Palavras-chave, separadas por vírgula, ou nulo. | Autorização, Telemedicina |
| `uri_prop_principal` | texto ou nulo | Endereço da proposição principal, se esta é acessória, ou nulo. | None |
| `uri_prop_anterior` | texto ou nulo | Endereço da proposição anterior, ou nulo. | None |
| `uri_prop_posterior` | texto ou nulo | Endereço da proposição posterior, ou nulo. | None |
| `url_inteiro_teor` | texto ou nulo | Endereço do inteiro teor, ou nulo. | https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127 |
| `urn_final` | texto ou nulo | URN LexML da norma gerada, ou nulo. | None |
| `texto` | texto ou nulo | Texto da proposição; a API o deixa nulo. | None |
| `justificativa` | texto ou nulo | Justificativa; a API a deixa nula. | None |

## `camara.proposicoes_inteiro_teor()`

Schema: `OutputCamaraProposicoesInteiroTeor`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro ou nulo | Proposição pedida em `id_proposicao`, ou nulo. | 2239462 |
| `url_inteiro_teor` | texto ou nulo | Endereço do inteiro teor, o pedido ou o que a API dá; nulo se a proposição não o tem. | https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127 |
| `situacao` | texto | `arquivo` (a Câmara tem o arquivo, em `conteudo`), `diario` (o texto só está no Diário digitalizado, em `url_diario`), `sem_endereco` (a API não dá o endereço) ou `nao_encontrado` (o site não acha o arquivo). | arquivo |
| `formato` | texto ou nulo | Formato visto no começo do arquivo: `pdf`, `doc`, `docx`, `rtf` ou `zip`; nulo sem arquivo. | pdf |
| `conteudo` | bytes ou nulo | O arquivo, em bytes, pronto para gravar em disco; nulo sem arquivo. | b'%PDF-1.5' |
| `url_diario` | texto ou nulo | Endereço da página do Diário digitalizado em que a proposição foi publicada, ou nulo. | http://imagem.camara.gov.br/dc_20.asp?selCodColecaoCsv=D&Datain=07/01/2000&txpagina=151&altura=650&largura=800 |

## `camara.proposicoes_relacionadas()`

Schema: `OutputCamaraProposicoesRelacionadas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro | Proposição pedida em `id_proposicao`. | 2239462 |
| `id` | inteiro | Identificador da proposição relacionada. | 2241901 |
| `uri` | texto | Endereço da proposição relacionada na API. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2241901 |
| `sigla_tipo` | texto | Sigla do tipo. | PPP |
| `cod_tipo` | texto | Código do tipo, como texto. | 192 |
| `numero` | texto | Número, como texto. | 1 |
| `ano` | texto | Ano, como texto ("0" em pareceres e outros sem ano). | 0 |
| `ementa` | texto ou nulo | Ementa, ou nulo. | Parecer proferido em Plenário |
| `data_apresentacao` | texto ou nulo | Data e hora da apresentação, em ISO 8601 sem fuso, ou nulo. | 2020-03-25T19:00 |

## `camara.proposicoes_temas()`

Schema: `OutputCamaraProposicoesTemas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro | Proposição pedida em `id_proposicao`. | 2239462 |
| `cod_tema` | inteiro | Código do tema (ver `/referencias/proposicoes/codTema`). | 56 |
| `tema` | texto | Tema. | Saúde |
| `relevancia` | inteiro ou nulo | Relevância do tema, como a API a registra, ou nulo. | 0 |

## `camara.proposicoes_tramitacoes()`

Schema: `OutputCamaraProposicoesTramitacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro | Proposição pedida em `id_proposicao`. | 2239462 |
| `data_hora` | texto | Data e hora da tramitação, em ISO 8601 sem fuso. | 2020-03-18T10:54 |
| `sequencia` | inteiro | Número de sequência (pode repetir e pular números). | 1 |
| `sigla_orgao` | texto ou nulo | Órgão em que ocorreu, ou nulo. | PLEN |
| `uri_orgao` | texto ou nulo | Endereço do órgão na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/orgaos/180 |
| `uri_ultimo_relator` | texto ou nulo | Endereço do relator na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/deputados/204518 |
| `regime` | texto ou nulo | Regime de tramitação, ou nulo. | Urgência (Art. 155, RICD) |
| `descricao_tramitacao` | texto ou nulo | Tipo de tramitação, ou nulo. | Apresentação de Proposição |
| `cod_tipo_tramitacao` | texto ou nulo | Código do tipo de tramitação, como texto, ou nulo. | 100 |
| `descricao_situacao` | texto ou nulo | Situação da proposição depois da tramitação, ou nulo. | Transformado em Norma Jurídica |
| `cod_situacao` | inteiro ou nulo | Código da situação, ou nulo. | 1140 |
| `despacho` | texto ou nulo | Despacho, ou nulo. | Apresentação do Projeto de Lei n. 696/2020 |
| `url` | texto ou nulo | Endereço do documento da tramitação, ou nulo. | https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=1867127 |
| `ambito` | texto ou nulo | Âmbito, ou nulo. | Regimental |
| `apreciacao` | texto ou nulo | Forma de apreciação, ou nulo. | Proposição Sujeita à Apreciação do Plenário |

## `camara.referencias()`

Schema: `OutputCamaraReferencias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tabela` | texto | Tabela pedida em `tabela`. | eventos/codTipoEvento |
| `cod` | texto | Código, ou vazio onde a tabela usa a sigla. | 110 |
| `sigla` | texto | Sigla, ou vazio. | A |
| `nome` | texto | Nome. | Sessão Deliberativa |
| `descricao` | texto | Descrição, quase sempre vazia. |  |
| `lista` | texto ou nulo | Na consulta de uma área (`tabela="deputados"`), a lista da área de onde veio a linha, com o nome que a API lhe dá (`siglaUF`, `siglaSituacao`); nula nas demais. | siglaUF |

## `camara.votacoes()`

Schema: `OutputCamaraVotacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_proposicao` | inteiro ou nulo | Proposição pedida em `id_proposicao`, ou nulo. | 2239462 |
| `id_orgao` | inteiro ou nulo | Órgão pedido em `id_orgao`, ou nulo. | 2003 |
| `id_evento` | inteiro ou nulo | Evento pedido em `id_evento`, ou nulo. | 85781 |
| `id` | texto | Identificador da votação. | 1713431-120 |
| `uri` | texto | Endereço da votação na API. | https://dadosabertos.camara.leg.br/api/v2/votacoes/1713431-120 |
| `data` | texto | Dia da votação, em YYYY-MM-DD. | 2023-05-30 |
| `data_hora_registro` | texto ou nulo | Data e hora do registro da votação, em ISO 8601 sem fuso, ou nulo. | 2023-05-30T15:21:30 |
| `sigla_orgao` | texto | Sigla do órgão em que a votação ocorreu. | CCJC |
| `uri_orgao` | texto | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `uri_evento` | texto ou nulo | Endereço do evento (sessão ou reunião) na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/eventos/68223 |
| `proposicao_objeto` | texto ou nulo | Proposição que foi objeto da votação, como a API a descreve, ou nulo. | REQ 25/2023 CCJC |
| `uri_proposicao_objeto` | texto ou nulo | Endereço da proposição objeto da votação, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2360801 |
| `descricao` | texto | Descrição do resultado, como a Câmara a registra. | Rejeitado o Requerimento de Retirada de Pauta. |
| `aprovacao` | inteiro ou nulo | 1 se aprovada, 0 se rejeitada, ou nulo quando a Câmara não registra. | 0 |

## `camara.votacoes_detalhes()`

Schema: `OutputCamaraVotacoesDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_votacao` | texto | Votação pedida em `id_votacao`. | 1713431-120 |
| `efeitos_registrados` | lista de objetos | Efeitos da votação registrados pela Câmara, cada um como um dicionário. | [] |
| `proposicoes_afetadas` | lista de objetos | Proposições afetadas pela votação, cada uma com `id`, `uri`, `siglaTipo`, `codTipo`, `numero`, `ano`, `ementa` e `dataApresentacao`. | [{'id': 2196833, 'uri': 'https://dadosabertos.camara.leg.br/api/v2/proposicoes/2196833', 'siglaTipo': 'PEC', 'codTipo': 136, 'numero': 45, 'ano': 2019, 'ementa': 'Altera o Sistema Tributário Nacional e dá outras providências.  NOVA EMENTA: Altera o Sistema Tributário Nacional.', 'dataApresentacao': '2019-04-03T21:31'}] |
| `id` | texto | Identificador da votação. | 1713431-120 |
| `uri` | texto | Endereço da votação na API. | https://dadosabertos.camara.leg.br/api/v2/votacoes/1713431-120 |
| `data` | texto | Dia da votação, em YYYY-MM-DD. | 2023-05-30 |
| `data_hora_registro` | texto ou nulo | Data e hora do registro da votação, em ISO 8601 sem fuso, ou nulo. | 2023-05-30T15:21:30 |
| `sigla_orgao` | texto | Sigla do órgão em que a votação ocorreu. | CCJC |
| `uri_orgao` | texto | Endereço do órgão na API. | https://dadosabertos.camara.leg.br/api/v2/orgaos/2003 |
| `id_orgao` | inteiro | Identificador do órgão. | 2003 |
| `uri_evento` | texto ou nulo | Endereço do evento na API, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/eventos/68223 |
| `id_evento` | inteiro ou nulo | Identificador do evento, ou nulo. | 68223 |
| `descricao` | texto | Descrição do resultado, como a Câmara a registra. | Rejeitado o Requerimento de Retirada de Pauta. |
| `aprovacao` | inteiro ou nulo | 1 se aprovada, 0 se rejeitada, ou nulo quando a Câmara não registra. | 0 |
| `desc_ultima_abertura_votacao` | texto ou nulo | O que estava em votação, na última abertura do painel, ou nulo. | Votação do Requerimento de Retirada de Pauta |
| `data_hora_ultima_abertura_votacao` | texto ou nulo | Data e hora da última abertura do painel, ou nulo. | 2023-05-30T15:04:08 |
| `ultima_apresentacao_proposicao_data_hora_registro` | texto ou nulo | Data e hora da última apresentação de proposição antes da votação, ou nulo. | 2023-04-25T11:06:40 |
| `ultima_apresentacao_proposicao_descricao` | texto ou nulo | Descrição da última apresentação de proposição antes da votação, ou nulo. | Parecer do Relator |
| `ultima_apresentacao_proposicao_uri_proposicao_citada` | texto ou nulo | Endereço da proposição citada nessa apresentação, ou nulo. | https://dadosabertos.camara.leg.br/api/v2/proposicoes/2372853 |
| `objetos_possiveis` | lista de objetos | Proposições que poderiam ser objeto da votação, no mesmo formato de `proposicoes_afetadas`. | [{'id': 2366097, 'uri': 'https://dadosabertos.camara.leg.br/api/v2/proposicoes/2366097', 'siglaTipo': 'RPD', 'codTipo': 328, 'numero': 11, 'ano': 0, 'ementa': 'Requerimento de Retirada de Matéria da Pauta - PL 2932/2015', 'dataApresentacao': '2023-05-30T13:32'}] |

## `camara.votos()`

Schema: `OutputCamaraVotos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_votacao` | texto | Votação pedida em `id_votacao`. | 1713431-120 |
| `tipo_voto` | texto | Voto do deputado. | Sim |
| `data_registro_voto` | texto | Data e hora do registro do voto, em ISO 8601 sem fuso. | 2023-05-30T15:21:30 |
| `deputado_id` | inteiro | Identificador do deputado. | 74041 |
| `deputado_uri` | texto | Endereço do deputado na API. | https://dadosabertos.camara.leg.br/api/v2/deputados/74041 |
| `deputado_nome` | texto | Nome parlamentar do deputado. | Luiz Couto |
| `deputado_sigla_partido` | texto | Partido do deputado na data do voto. | PT |
| `deputado_uri_partido` | texto | Endereço do partido na API. | https://dadosabertos.camara.leg.br/api/v2/partidos/36844 |
| `deputado_sigla_uf` | texto | Unidade da federação do deputado. | PB |
| `deputado_id_legislatura` | inteiro | Legislatura do mandato do deputado. | 57 |
| `deputado_url_foto` | texto | Endereço da foto do deputado. | https://www.camara.leg.br/internet/deputado/bandep/74041.jpg |
| `deputado_email` | texto ou nulo | E-mail do gabinete do deputado, ou nulo. | dep.luizcouto@camara.leg.br |

## `capes.docentes()`

Schema: `OutputCapesDocentes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `an_base` | inteiro | Ano a que o vínculo se refere, o do arquivo. | 2016 |
| `cd_area_avaliacao` | texto | Código da área de avaliação. | 26 |
| `nm_area_avaliacao` | texto | Área de avaliação do programa na CAPES. | DIREITO |
| `nm_grande_area_conhecimento` | texto | Grande área do conhecimento do programa. | CIÊNCIAS SOCIAIS APLICADAS |
| `nm_area_conhecimento` | texto | Área do conhecimento do programa. | DIREITO |
| `cd_programa_ies` | texto | Código do programa na CAPES. | 12008010002P5 |
| `nm_programa_ies` | texto | Nome do programa. | DIREITO AMBIENTAL |
| `nm_grau_programa` | texto | Graus que o programa oferece. | MESTRADO |
| `nm_modalidade_programa` | texto | Modalidade: ACADÊMICO ou PROFISSIONAL. | ACADÊMICO |
| `cd_conceito_programa` | texto | Conceito do programa, de 1 a 7, ou A. | 3 |
| `cd_entidade_capes` | texto | Código da instituição do programa na CAPES. | 12008010 |
| `cd_entidade_emec` | texto ou nulo | Código da instituição do programa no e-MEC, quando informado. | 3172 |
| `sg_entidade_ensino` | texto | Sigla da instituição do programa. | UEA |
| `nm_entidade_ensino` | texto | Instituição do programa. | UNIVERSIDADE DO ESTADO DO AMAZONAS |
| `ds_dependencia_administrativa` | texto | PÚBLICA ou PRIVADA. | PÚBLICA |
| `cs_status_juridico` | texto | Esfera da instituição: FEDERAL, ESTADUAL, MUNICIPAL, PARTICULAR ou ESTRANGEIRA. | ESTADUAL |
| `nm_municipio_programa_ies` | texto | Município do programa. | MANAUS |
| `sg_uf_programa` | texto | UF do programa; no único do exterior visto (2024), IT19. | AM |
| `nm_regiao` | texto | Região do programa. | NORTE |
| `id_pessoa` | inteiro | Identificador do docente na CAPES, o mesmo nos vários programas do ano. | 1000005 |
| `nm_docente` | texto | Nome do docente. | DOCENTE FICTÍCIO 5 |
| `an_nascimento_docente` | inteiro ou nulo | Ano de nascimento. | 1970 |
| `ds_faixa_etaria` | texto ou nulo | Faixa etária no ano do arquivo. | 45 A 49 ANOS |
| `ds_tipo_nacionalidade_docente` | texto ou nulo | BRASILEIRO ou ESTRANGEIRO. | BRASILEIRO |
| `nm_pais_nacionalidade_docente` | texto ou nulo | País de nacionalidade. | BRASIL |
| `ds_categoria_docente` | texto | Categoria no programa: PERMANENTE, COLABORADOR ou VISITANTE. | PERMANENTE |
| `ds_tipo_vinculo_docente_ies` | texto ou nulo | Vínculo com a instituição. | SERVIDOR PÚBLICO |
| `ds_regime_trabalho` | texto ou nulo | Regime de trabalho. | INTEGRAL |
| `cd_cat_bolsa_produtividade` | texto ou nulo | Nível da bolsa de produtividade do CNPq; `NA` quando não há. | NA |
| `in_doutor` | texto ou nulo | Se o docente tem doutorado: S ou N. | S |
| `an_titulacao` | inteiro ou nulo | Ano da titulação. | 2000 |
| `nm_grau_titulacao` | texto ou nulo | Grau da titulação. | DOUTORADO |
| `cd_area_basica_titulacao` | texto ou nulo | Código da área da titulação. | 60100001 |
| `nm_area_basica_titulacao` | texto ou nulo | Área da titulação. | DIREITO |
| `sg_ies_titulacao` | texto ou nulo | Sigla da instituição que titulou, quando informada. | USP |
| `nm_ies_titulacao` | texto ou nulo | Instituição que titulou. | UNIVERSIDADE DE SÃO PAULO |
| `nm_pais_ies_titulacao` | texto ou nulo | País da instituição que titulou. | BRASIL |
| `id_add_foto_programa` | inteiro | Identificador do programa na versão dos dados do ano. | 60174 |
| `id_add_foto_programa_ies` | inteiro | Identificador do programa e da instituição na versão dos dados do ano. | 124381 |
| `ds_clientela_quadrienal_2017` | texto ou nulo | Situação do programa na avaliação quadrienal de 2017; nula de 2017 em diante. | AVALIAÇÃO |

## `capes.periodicos()`

Schema: `OutputCapes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | texto | Identificador do registro, o mesmo do OpenAlex. | W4387465478 |
| `tipo` | texto | Tipo do registro. | Artigo |
| `titulo` | texto | Título do registro. | Judicialização de produtos à base de canabidiol no Brasil: uma análise de 2019 a 2022 |
| `link` | texto | Endereço da página de detalhes no portal da CAPES. | https://www.periodicos.capes.gov.br/index.php/acervo/buscador.html?task=detalhes&source=digital&id=W4387465478 |
| `autores` | texto | Autores separados por `; `. | Ronaldo Portela; Daniel Marques Mota; Paulo José Gonçalves Ferreira |
| `ano` | texto | Ano de publicação, com quatro dígitos, ou vazio. | 2023 |
| `revista` | texto | Periódico em que o registro saiu. | Cadernos de Saúde Pública |
| `instituicao` | texto | Instituição informada no card, ou vazio quando o card não traz instituição. | Escola Nacional de Saúde Pública, Fundação Oswaldo Cruz |
| `topicos` | texto | Tópico de pesquisa atribuído ao registro. | Cannabis and Cannabinoid Research |
| `resumo` | texto | Trechos do resumo que o buscador destaca, não o resumo inteiro. | ... the Center for Technical Support of the Judiciary |
| `doi` | texto | DOI, sem o prefixo `https://doi.org/`. | 10.1590/0102-311xpt024723 |
| `link_editor` | texto | Endereço do DOI na editora. | https://doi.org/10.1590/0102-311xpt024723 |
| `acesso_aberto` | booleano | O card traz o selo de acesso aberto. | True |
| `producao_nacional` | booleano | O card traz o selo de produção nacional. | True |
| `revisado_por_pares` | booleano | O card traz o selo de revisão por pares. | True |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `carf.acordaos()`

Schema: `OutputCarf`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | texto ou nulo | Identificador do acórdão no portal; nulo com `exportacao=True`. | 9000712 |
| `processo` | texto ou nulo | Número do processo. | 10925.723207/2011-49 |
| `acordao` | texto ou nulo | Número do acórdão. | 9202-009.783 |
| `secao` | texto ou nulo | Seção de julgamento. | Segunda Seção de Julgamento |
| `camara` | texto ou nulo | Câmara. | Quarta Câmara |
| `turma` | texto ou nulo | Turma. | Segunda Turma Ordinária da Quarta Câmara da Segunda Seção |
| `relator` | texto ou nulo | Relator, na grafia do portal, que varia entre acórdãos da mesma pessoa. | MARIA HELENA COTTA CARDOZO |
| `data_sessao` | texto ou nulo | Data da sessão de julgamento, em YYYY-MM-DD, como o portal a traz: há erros de cadastro, como `0001-01-01`. | 2021-08-25 |
| `data_publicacao` | texto ou nulo | Data da publicação, em YYYY-MM-DD. | 2021-10-04 |
| `ementa` | texto ou nulo | Ementa, com as quebras de linha. | PROCESSO ADMINISTRATIVO FISCAL. RECURSO ESPECIAL DE DIVERGÊNCIA. |
| `decisao` | texto ou nulo | Texto da decisão (o resultado do julgamento e a composição), com as quebras de linha. | Acordam os membros do colegiado, por unanimidade de votos, em não conhecer do Recurso Especial. |
| `texto_indexado` | booleano ou nulo | Se o portal extraiu o texto do PDF; sem isso, `pesquisa` não alcança o inteiro teor. | True |
| `sem_conteudo` | booleano ou nulo | Se o portal marca o acórdão como sem conteúdo. | False |
| `arquivo_pdf` | texto ou nulo | Nome do PDF do inteiro teor, que `carf.inteiro_teor()` recebe. | 10925723207201149_6489966.pdf |
| `url_pdf` | texto ou nulo | Endereço do PDF. O portal o entrega dentro de um invólucro que os leitores de PDF podem recusar; `carf.inteiro_teor()` o tira. | https://acordaos.economia.gov.br/documentos/10925723207201149_6489966.pdf |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `carf.inteiro_teor()`

Schema: `OutputCarfInteiroTeor`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `arquivo_pdf` | texto | Nome do PDF pedido. | 10925723207201149_6489966.pdf |
| `conteudo` | bytes ou nulo | O PDF, em bytes, pronto para gravar em disco; nulo se o portal não tem o arquivo. | b'%PDF-1.5' |

## `cfm.normas()`

Schema: `OutputCFM`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tipo` | texto | Tipo da norma (Resolução, Parecer, Emenda, Norma ou Decisão). | Resolução |
| `uf` | texto | UF do conselho que emitiu a norma. | DF |
| `numero_ano` | texto | Número e ano da norma, como `número/ano`. | 2350/2023 |
| `situacao` | texto | Situação da norma. | Em vigor |
| `ementa` | texto | Ementa da norma. | Define diretrizes para atendimento de doenças raras no SUS. |
| `link` | texto | Endereço do texto da norma, como o portal o devolve. | /normas/2350-2023.pdf |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `cgu.pedidos()`

Schema: `OutputCGUPedidos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_pedido` | inteiro | Identificador do pedido no Fala.BR. | 1000001 |
| `protocolo_pedido` | texto | Número de protocolo do pedido. | 00000000000000001 |
| `esfera` | texto ou nulo | Esfera do órgão. Desde 2020 há também órgãos estaduais e municipais, entre outros. | Federal |
| `orgao_destinatario` | texto ou nulo | Órgão que recebeu o pedido, com a sigla. | INSS – Instituto Nacional do Seguro Social |
| `situacao` | texto ou nulo | Situação do pedido. | Concluída |
| `data_registro` | texto | Data do pedido, em YYYY-MM-DD. | 2025-03-01 |
| `prazo_atendimento` | texto ou nulo | Prazo da resposta, em YYYY-MM-DD. | 2025-03-11 |
| `foi_prorrogado` | texto ou nulo | Se o prazo foi prorrogado: Sim ou Não. | Não |
| `foi_reencaminhado` | texto ou nulo | Se o pedido foi reencaminhado a outro órgão: Sim ou Não. | Não |
| `forma_resposta` | texto ou nulo | Como o solicitante quis receber a resposta. | Pelo sistema (com avisos por email) |
| `origem_solicitacao` | texto ou nulo | Canal do pedido. | Internet |
| `id_solicitante` | inteiro ou nulo | Código do solicitante, sem o nome; 0 quando ele não é identificado. | 0 |
| `assunto_pedido` | texto ou nulo | Assunto do pedido. | Assunto fictício |
| `sub_assunto_pedido` | texto ou nulo | Subassunto do pedido. | Subassunto fictício |
| `tag` | texto ou nulo | Marcadores do pedido. | Tag fictícia |
| `data_resposta` | texto ou nulo | Data da resposta, em YYYY-MM-DD. | 2025-03-06 |
| `decisao` | texto ou nulo | Decisão do órgão. | Acesso Negado |
| `especificacao_decisao` | texto ou nulo | Detalhe da decisão. Nos pedidos negados, traz o motivo em todos os anos. | Dados pessoais (art. 31 da Lei nº 12527/2011) |
| `detalhamento_decisao` | texto ou nulo | Complemento da especificação; só aparece a partir dos arquivos de 2025. | Detalhamento fictício |
| `motivo_negativa_acesso` | texto ou nulo | Justificativa da negativa, em texto livre. Só aparece em parte dos negados desde abril de 2025; para o motivo, use `especificacao_decisao`. | Motivo fictício |
| `prazo_restricao_acesso` | inteiro ou nulo | Prazo da restrição de acesso, em anos, quando informado. | 100 |
| `uf` | texto ou nulo | UF do órgão, só nos estaduais e municipais. | UF fictícia |
| `municipio` | texto ou nulo | Município do órgão, só nos estaduais e municipais. | Município fictício |

## `cgu.pedidos_textos()`

Schema: `OutputCGUPedidosTextos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_pedido` | inteiro | Identificador do pedido no Fala.BR. | 1000001 |
| `protocolo_pedido` | texto | Número de protocolo do pedido. | 00000000000000001 |
| `esfera` | texto ou nulo | Esfera do órgão. Desde 2020 há também órgãos estaduais e municipais, entre outros. | Federal |
| `orgao_destinatario` | texto ou nulo | Órgão que recebeu o pedido, com a sigla. | INSS – Instituto Nacional do Seguro Social |
| `situacao` | texto ou nulo | Situação do pedido. | Concluída |
| `data_registro` | texto | Data do pedido, em YYYY-MM-DD. | 2025-03-01 |
| `prazo_atendimento` | texto ou nulo | Prazo da resposta, em YYYY-MM-DD. | 2025-03-11 |
| `foi_prorrogado` | texto ou nulo | Se o prazo foi prorrogado: Sim ou Não. | Não |
| `foi_reencaminhado` | texto ou nulo | Se o pedido foi reencaminhado a outro órgão: Sim ou Não. | Não |
| `forma_resposta` | texto ou nulo | Como o solicitante quis receber a resposta. | Pelo sistema (com avisos por email) |
| `origem_solicitacao` | texto ou nulo | Canal do pedido. | Internet |
| `id_solicitante` | inteiro ou nulo | Código do solicitante, sem o nome; 0 quando ele não é identificado. | 0 |
| `assunto_pedido` | texto ou nulo | Assunto do pedido. | Assunto fictício |
| `sub_assunto_pedido` | texto ou nulo | Subassunto do pedido. | Subassunto fictício |
| `tag` | texto ou nulo | Marcadores do pedido. | Tag fictícia |
| `data_resposta` | texto ou nulo | Data da resposta, em YYYY-MM-DD. | 2025-03-06 |
| `decisao` | texto ou nulo | Decisão do órgão. | Acesso Negado |
| `especificacao_decisao` | texto ou nulo | Detalhe da decisão. Nos pedidos negados, traz o motivo em todos os anos. | Dados pessoais (art. 31 da Lei nº 12527/2011) |
| `detalhamento_decisao` | texto ou nulo | Complemento da especificação; só aparece a partir dos arquivos de 2025. | Detalhamento fictício |
| `motivo_negativa_acesso` | texto ou nulo | Justificativa da negativa, em texto livre. Só aparece em parte dos negados desde abril de 2025; para o motivo, use `especificacao_decisao`. | Motivo fictício |
| `prazo_restricao_acesso` | inteiro ou nulo | Prazo da restrição de acesso, em anos, quando informado. | 100 |
| `resumo_solicitacao` | texto ou nulo | Resumo do pedido. | Resumo fictício |
| `detalhamento_solicitacao` | texto ou nulo | Texto do pedido. | "Pedido" fictício |
| `resposta` | texto ou nulo | Texto da resposta do órgão. | Resposta fictícia |

## `cgu.recursos()`

Schema: `OutputCGURecursos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_recurso` | inteiro | Identificador do recurso. Repete-se em alguns recursos à CGU, um por linha de resposta (38 dos de 2020). | 2000001 |
| `id_recurso_precedente` | inteiro ou nulo | Recurso da instância anterior. | 2000001 |
| `id_pedido` | inteiro | Pedido de que se recorre. | 1000001 |
| `id_solicitante` | inteiro ou nulo | Código do solicitante, sem o nome; 0 quando ele não é identificado. | 0 |
| `protocolo_pedido` | texto | Número de protocolo do pedido. | 00000000000000001 |
| `orgao_pedido` | texto ou nulo | Órgão que recebeu o pedido, com a sigla. | INSS – Instituto Nacional do Seguro Social |
| `orgao_destinatario` | texto ou nulo | Órgão que julga o recurso: na terceira instância, a CGU. | INSS – Instituto Nacional do Seguro Social |
| `instancia` | texto ou nulo | Instância: Primeira, Segunda, CGU, CMRI, Reclamação ou Pedido de Revisão, entre outras. | Primeira Instância |
| `situacao` | texto ou nulo | Situação do recurso. | Respondido |
| `data_registro` | texto | Data do recurso, em YYYY-MM-DD. | 2025-03-01 |
| `prazo_atendimento` | texto ou nulo | Prazo da resposta, em YYYY-MM-DD. | 2025-03-11 |
| `origem_solicitacao` | texto ou nulo | Canal do recurso. | Internet |
| `tipo_recurso` | texto ou nulo | Razão do recurso. | Informação incompleta |
| `data_resposta` | texto ou nulo | Data da resposta, em YYYY-MM-DD. | 2025-03-06 |
| `tipo_resposta` | texto ou nulo | Resultado do recurso. | Indeferido |
| `especificacao_recurso` | texto ou nulo | Fundamento da resposta; vem nula nos arquivos antigos. | Pedido genérico |
| `detalhamento_recurso` | texto ou nulo | Complemento do fundamento; vem nulo nos arquivos antigos. | Detalhamento fictício |
| `informacao_concedida` | texto ou nulo | Se a resposta deu acesso à informação; vem nula nos arquivos antigos. | Não foi concedido acesso à informação. |
| `esfera` | texto ou nulo | Esfera do órgão. | Federal |
| `uf` | texto ou nulo | UF do órgão, só nos estaduais e municipais. | UF fictícia |
| `municipio` | texto ou nulo | Município do órgão, só nos estaduais e municipais. | Município fictício |

## `cgu.recursos_textos()`

Schema: `OutputCGURecursosTextos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_recurso` | inteiro | Identificador do recurso. Repete-se em alguns recursos à CGU, um por linha de resposta (38 dos de 2020). | 2000001 |
| `id_recurso_precedente` | inteiro ou nulo | Recurso da instância anterior. | 2000001 |
| `id_pedido` | inteiro | Pedido de que se recorre. | 1000001 |
| `id_solicitante` | inteiro ou nulo | Código do solicitante, sem o nome; 0 quando ele não é identificado. | 0 |
| `protocolo_pedido` | texto | Número de protocolo do pedido. | 00000000000000001 |
| `orgao_pedido` | texto ou nulo | Órgão que recebeu o pedido, com a sigla. | INSS – Instituto Nacional do Seguro Social |
| `orgao_destinatario` | texto ou nulo | Órgão que julga o recurso: na terceira instância, a CGU. | INSS – Instituto Nacional do Seguro Social |
| `instancia` | texto ou nulo | Instância: Primeira, Segunda, CGU, CMRI, Reclamação ou Pedido de Revisão, entre outras. | Primeira Instância |
| `situacao` | texto ou nulo | Situação do recurso. | Respondido |
| `data_registro` | texto | Data do recurso, em YYYY-MM-DD. | 2025-03-01 |
| `prazo_atendimento` | texto ou nulo | Prazo da resposta, em YYYY-MM-DD. | 2025-03-11 |
| `origem_solicitacao` | texto ou nulo | Canal do recurso. | Internet |
| `tipo_recurso` | texto ou nulo | Razão do recurso. | Informação incompleta |
| `data_resposta` | texto ou nulo | Data da resposta, em YYYY-MM-DD. | 2025-03-06 |
| `tipo_resposta` | texto ou nulo | Resultado do recurso. | Indeferido |
| `especificacao_recurso` | texto ou nulo | Fundamento da resposta; vem nula nos arquivos antigos. | Pedido genérico |
| `detalhamento_recurso` | texto ou nulo | Complemento do fundamento; vem nulo nos arquivos antigos. | Detalhamento fictício |
| `informacao_concedida` | texto ou nulo | Se a resposta deu acesso à informação; vem nula nos arquivos antigos. | Não foi concedido acesso à informação. |
| `desc_recurso` | texto ou nulo | Texto do recurso. | Recurso fictício |
| `resposta_recurso` | texto ou nulo | Texto da resposta. | Resposta fictícia |

## `corteidh.casos()`

Schema: `OutputCorteIDH`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_expediente` | inteiro | Número do expediente de supervisão no site da Corte. | 104 |
| `caso` | texto | Nome do caso, como a Corte o escreve; só parte dos nomes traz o país (`Vs. Chile`). | Comunidad indígena Yakye Axa |
| `pais` | texto | País condenado, em espanhol. | Paraguay |
| `situacao` | um de 'supervisao', 'supervisao_artigo_65', 'arquivado' | Lista em que o caso está: `supervisao`, `supervisao_artigo_65` (a Corte informou o descumprimento à Assembleia Geral da OEA, pelo artigo 65 da Convenção) ou `arquivado` (sentença cumprida). | supervisao |
| `data_sentenca` | texto | Data da sentença que determinou as reparações, em YYYY-MM-DD. Nos casos com sentenças separadas, a de mérito é anterior e não está nas listas. | 2005-06-17 |
| `serie_c` | inteiro ou nulo | Número da sentença na Série C da jurisprudência. | 125 |
| `url_sentenca` | texto | Endereço do PDF da sentença, em espanhol. | https://www.corteidh.or.cr/docs/casos/articulos/seriec_125_esp.pdf |
| `arquivo_sentenca` | texto ou nulo | Caminho do PDF da sentença no cache; nulo sem `baixar_pdfs` ou se o download falhou. | None |
| `resolucoes` | lista de objetos | Resoluções da Corte sobre o caso, da mais recente para a mais antiga, cada uma com `data` (YYYY-MM-DD, nula se ilegível), `url` e `arquivo` (como em `arquivo_sentenca`). Lista vazia se não há nenhuma. | [{'data': '2007-12-14', 'url': 'https://www.corteidh.or.cr/docs/supervisiones/sawhoyamaxa_14_12_07.pdf', 'arquivo': None}] |
| `url_medidas_cumpridas` | texto ou nulo | Endereço do PDF com as reparações declaradas cumpridas. | https://www.corteidh.or.cr/docs/supervisiones/SCS/paraguay/yakyeaxa/yakyeaxac.pdf |
| `url_medidas_pendentes` | texto ou nulo | Endereço do PDF com as reparações pendentes de cumprimento. | https://www.corteidh.or.cr/docs/supervisiones/SCS/paraguay/yakyeaxa/yakyeaxap.pdf |
| `url_ficha` | texto ou nulo | Endereço da ficha técnica do caso, que os casos mais recentes ainda não têm. | https://www.corteidh.or.cr/ver_ficha_tecnica.cfm?nId_Ficha=258&lang=es |
| `url_escritos` | texto ou nulo | Endereço dos escritos públicos da supervisão; nulo nos casos arquivados. | https://www.corteidh.or.cr/ver_supervision_escritos.cfm?nId_expediente=104&lang=es |

## `folha.noticias()`

Schema: `OutputFolha`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `link` | texto | Endereço da notícia. | https://www1.folha.uol.com.br/equilibrioesaude/2026/08/anvisa-aprova-novo-remedio-para-distrofia-muscular-de-duchenne.shtml |
| `titulo` | texto | Título da notícia. | Anvisa aprova novo remédio para distrofia muscular de Duchenne |
| `resumo` | texto | Resumo que a busca mostra abaixo do título. | Em 2024, a Anvisa também aprovou o Elevidys, uma terapia gênica para o tratamento da distrofia muscular de Duchenne. ... |
| `data` | texto | Data e hora de publicação, como a busca as mostra. | 13.ago.2026 às 14h20 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `ibama.autos()`

Schema: `OutputIbamaAutos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro ou nulo | Identificador do auto na base (`seq_auto_infracao`); falta em cerca de 1% dela. | 900665 |
| `auto` | texto ou nulo | Número do auto. | 900665 |
| `serie` | texto ou nulo | Série do auto; nula nos mais recentes. | E |
| `processo` | texto ou nulo | Número do processo administrativo. | 02006.000665/2018-00 |
| `situacao` | texto ou nulo | Situação do formulário do auto. | Lavrado |
| `cancelado` | booleano ou nulo | Se o auto foi cancelado. | False |
| `tipo` | texto ou nulo | Multa simples, multa diária ou advertência. | Multa simples |
| `tipo_multa` | texto ou nulo | Multa aberta ou fechada, como a base traz (há códigos soltos, como `4`). | Fechada |
| `valor` | número ou nulo | Valor do auto, como foi lançado: os antigos podem estar na moeda da época. | 5500.0 |
| `gravidade` | texto ou nulo | Gravidade da infração; só nos autos recentes. | Baixa |
| `descricao` | texto ou nulo | Descrição da infração. O nome do autuado pessoa física e os CPFs saem trocados por `[nome omitido]` e `[CPF omitido]`; nomes de outras pessoas podem ter ficado. | Descrição fictícia da infração, por EMPRESA FICTICIA LTDA, CPF 000.000.000-00 ou 00000000000. |
| `codigo_infracao` | texto ou nulo | Código da infração. | 409999 |
| `infracao` | texto ou nulo | Nome da infração. | Infração da Flora(Não Classificada-Móvel) |
| `tipo_infracao` | texto ou nulo | Tipo da infração. | Flora |
| `enquadramento_administrativo` | texto ou nulo | Dispositivos do enquadramento administrativo. | Art. 70 1°, Art. 72 II - Lei 9605/98, Art. 3 II - Decreto 6514/2008. |
| `enquadramento_nao_administrativo` | texto ou nulo | Dispositivos do enquadramento que a base chama de não administrativo. | Art. 50 § 1 - Decreto 6514/2008. |
| `enquadramento_complementar` | texto ou nulo | Outros dispositivos. | 60II 6514/2008. |
| `data_auto` | texto ou nulo | Data e hora do auto, no horário de Brasília; meia-noite nos que só têm o dia. | 2018-05-17 15:01:00 |
| `data_fato` | texto ou nulo | Data do fato, em YYYY-MM-DD. | 2023-12-05 |
| `data_ciencia` | texto ou nulo | Data em que o autuado teve ciência, em YYYY-MM-DD. | 2018-05-17 |
| `tipo_pessoa` | texto ou nulo | Autuado pessoa física (`PF`) ou jurídica (`PJ`); nulo se a base não diz. | PJ |
| `nome_infrator` | texto ou nulo | Nome do autuado pessoa jurídica; nulo nos demais. | EMPRESA FICTICIA LTDA |
| `cnpj_infrator` | texto ou nulo | CNPJ do autuado pessoa jurídica; nulo nos demais. | 00.000.000/0000-00 |
| `uf` | texto ou nulo | Estado da infração. | BA |
| `codigo_municipio` | inteiro ou nulo | Código do município no IBGE. | 2906303 |
| `municipio` | texto ou nulo | Município da infração, na grafia da base, que varia. | CANAVIEIRAS |
| `latitude` | número ou nulo | Latitude; há zeros nos autos antigos. | -15.7 |
| `longitude` | número ou nulo | Longitude; há zeros nos autos antigos. | -39.0 |
| `biomas` | texto ou nulo | Biomas atingidos. | Mata Atlantica |
| `unidade_conservacao` | texto ou nulo | Unidade de conservação; quase sempre nula. | RESEX do Alto Juruá |
| `operacao` | texto ou nulo | Operação de fiscalização. | INOPNUS BIODIVERSIDADE |
| `termos_apreensao` | texto ou nulo | Termos de apreensão ligados ao auto. | TERMO1 |
| `termos_embargo` | texto ou nulo | Termos de embargo ligados ao auto. | TERMO2 |
| `atualizado_em` | texto ou nulo | Quando o IBAMA atualizou a base, no horário de Brasília. | 2026-12-29 18:15:15 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `inpi.marcas()`

Schema: `OutputINPIMarcas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas de marcas. | 900000001 |
| `ano` | inteiro | Ano de entrada no INPI. | 2003 |
| `dt_entrada_inpi` | texto | Data do depósito no INPI ou da entrada na fase nacional, em YYYY-MM-DD. | 2003-03-01 |
| `dt_deposito` | texto | Data do primeiro depósito, em YYYY-MM-DD: no pedido que veio por tratado internacional, a da fase internacional. | 2003-03-01 |
| `tp_entrada` | texto | Via do pedido: M (direta) ou T (Protocolo de Madri). | M |
| `nm_titulo_marca` | texto ou nulo | Nome da marca; nulo na que é só figura. | MARCA FICTÍCIA 1 |
| `cd_naturez_marca` | texto | Código da natureza da marca. | 2 |
| `ds_naturez_marca` | texto | Natureza da marca. | Marca de Serviço |
| `cd_apresen_marca` | texto | Apresentação: M (mista), D (nominativa), F (figurativa), T (tridimensional) ou O. | M |

## `inpi.marcas_classes()`

Schema: `OutputINPIMarcasClasses`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas de marcas. | 900000001 |
| `cd_classe_nice` | inteiro | Classe de Nice, de 1 a 45. | 41 |
| `rev_classe_nice` | inteiro | Edição da classificação de Nice; 0 quando não há. | 11 |
| `st_classe_nice` | texto | Situação da classe: L (da lista oficial), P (provisória), Y (confirmada), I (indefinida), N (não se aplica) ou C. | Y |

## `inpi.marcas_depositantes()` e `inpi.patentes_depositantes()`

Schema: `OutputINPIDepositantes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas do mesmo ativo. | PI0300001 |
| `no_ordem` | inteiro ou nulo | Ordem no pedido; o primeiro define a origem dele. Vem vazia em boa parte das marcas. | 1 |
| `nm_complet_pfpj` | texto ou nulo | Nome, inclusive de pessoas físicas; no inventor que pediu sigilo, um aviso no lugar dele. | PESSOA FICTÍCIA 1 |
| `cd_pais_pfpj` | texto ou nulo | Sigla do país de domicílio ou sede. | BR |
| `cd_uf_pfpj` | texto ou nulo | UF, só dos residentes no Brasil. | SP |
| `nm_cidade_pfpj` | texto ou nulo | Município ou cidade. | São Paulo |
| `cd_ibge_cidade` | texto ou nulo | Código do município no IBGE; `0000000` quando não há. | 3550308 |
| `cd_tipo_pfpj` | texto ou nulo | F (pessoa física) ou J (jurídica); vazio na maioria dos estrangeiros. | J |
| `no_cnpj` | texto ou nulo | CNPJ da pessoa jurídica. O documento de pessoa física fica fora. | 11222333000181 |

## `inpi.marcas_despachos()`

Schema: `OutputINPIMarcasDespachos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas de marcas. | 900000001 |
| `no_rpi` | inteiro | Número da Revista da Propriedade Industrial (RPI). | 2000 |
| `dt_publicacao` | texto | Data da revista, em YYYY-MM-DD. | 2010-03-02 |
| `cd_despach_rpi` | texto | Código do despacho na RPI. | IPAS158 |

## `inpi.patentes()`

Schema: `OutputINPIPatentes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas do mesmo ativo. | PI0300001 |
| `ano` | inteiro | Ano de entrada no INPI. | 2003 |
| `dt_entrada_inpi` | texto | Data do depósito no INPI ou da entrada na fase nacional, em YYYY-MM-DD. | 2003-03-01 |
| `dt_deposito` | texto | Data do primeiro depósito, em YYYY-MM-DD: no pedido que veio por tratado internacional, a da fase internacional. | 2003-03-01 |
| `nm_titulo_patente` | texto ou nulo | Título do pedido. | FILTRO FICTÍCIO 1 |

## `inpi.patentes_despachos()`

Schema: `OutputINPIPatentesDespachos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas do mesmo ativo. | PI0300001 |
| `no_rpi` | inteiro | Número da Revista da Propriedade Industrial (RPI). | 2000 |
| `dt_publicacao` | texto | Data da revista, em YYYY-MM-DD. | 2010-03-02 |
| `cd_despach_rpi` | texto | Código do despacho na RPI. | 16.1 |
| `ds_tipo_despach` | texto | Descrição do código, às vezes cortada pelo INPI. | Arquivamento - Art.86 da LPI |

## `inpi.patentes_inventores()`

Schema: `OutputINPIInventores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas do mesmo ativo. | PI0300001 |
| `no_ordem` | inteiro ou nulo | Ordem no pedido; o primeiro define a origem dele. Vem vazia em boa parte das marcas. | 1 |
| `nm_complet_pfpj` | texto ou nulo | Nome, inclusive de pessoas físicas; no inventor que pediu sigilo, um aviso no lugar dele. | PESSOA FICTÍCIA 1 |
| `cd_pais_pfpj` | texto ou nulo | Sigla do país de domicílio ou sede. | BR |
| `cd_uf_pfpj` | texto ou nulo | UF, só dos residentes no Brasil. | SP |
| `nm_cidade_pfpj` | texto ou nulo | Município ou cidade. | São Paulo |
| `cd_ibge_cidade` | texto ou nulo | Código do município no IBGE; `0000000` quando não há. | 3550308 |
| `cd_anonima` | texto | S se o inventor pediu sigilo do nome, N se não. | N |

## `inpi.patentes_ipc()`

Schema: `OutputINPIPatentesIPC`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas de patentes. | 102012000001 |
| `no_ordem_classe` | inteiro | Ordem da classificação no pedido. | 1 |
| `cd_classif` | texto ou nulo | Código da IPC; nulo no pedido ainda sem classificação. | A61K 8/18 |
| `version_indicator` | texto ou nulo | Versão da IPC, em ano e mês. | 2006.01 |
| `campo_tec` | inteiro ou nulo | Campo tecnológico da OMPI, de 1 a 35 (16 é o de produtos farmacêuticos). | 14 |

## `inpi.patentes_pct()`

Schema: `OutputINPIPatentesPCT`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas de patentes. | 102012000001 |
| `no_pct` | texto ou nulo | Número do pedido internacional. | BR2010000001 |
| `dt_pct` | texto | Data do depósito internacional, em YYYY-MM-DD. | 2010-03-02 |
| `cd_ompi` | texto ou nulo | Número da publicação internacional. | 2010/000001 |
| `dt_ompi` | texto ou nulo | Data da publicação internacional, em YYYY-MM-DD. | 2010-09-02 |

## `inpi.patentes_prioridades()`

Schema: `OutputINPIPatentesPrioridades`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `no_pedido` | texto | Número do pedido, que liga as tabelas de patentes. | 102012000001 |
| `no_pedido_origem` | texto | Número do pedido no país de origem. | 10/000001 |
| `cd_pais` | texto | Sigla do país ou do escritório de origem. | US |

## `ipea.publicacoes()`

Schema: `OutputIpea`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `titulo` | texto | Título da publicação. | Regras do governo brasileiro sobre serviços de telessaúde : revisão integrativa |
| `link` | texto | Endereço da publicação no portal do IPEA. | https://www.ipea.gov.br/portal/publicacao-item?id=61d484f0-c674-4e16-a421-3e7a22e842d7 |
| `autores` | texto | Autores, como o portal os lista; vazio quando o portal deixa o campo em branco. |  |
| `data` | texto | Data de publicação, como o portal a mostra: mês abreviado e ano, ou só o ano. | Jun-2015 |
| `assuntos` | texto | Assuntos, cada um uma vez, separados por vírgula. | Economia da Saúde |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `nyt.noticias()`

Schema: `OutputNYT`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `titulo` | texto | Manchete principal. | Supreme Court Ruling on Climate Policy |
| `url` | texto | Endereço do artigo. | https://www.nytimes.com/2024/01/15/climate-ruling.html |
| `data_publicacao` | texto | Data e hora de publicação, em ISO 8601, como a API devolve. | 2024-01-15T14:00:00+0000 |
| `secao` | texto | Seção do jornal. | U.S. |
| `desk` | texto | Editoria responsável. | National |
| `tipo` | texto | Tipo de material. | News |
| `resumo` | texto | Trecho do artigo que a API devolve (`snippet`). | The court ruled 6-3 in favor of new climate regulations. |
| `autor` | texto | Assinatura do artigo. | By Jane Doe |
| `palavras` | inteiro | Número de palavras do artigo. | 1200 |
| `imagem_url` | texto | Endereço da imagem principal, ou vazio sem imagem. | https://www.nytimes.com/images/2024/01/15/climate.jpg |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `ojs.artigos()`

Schema: `OutputOJS`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_artigo` | texto | Identificador do artigo no OAI-PMH da revista. | oai:seer.ufrgs.br:article/43911 |
| `titulo` | texto ou nulo | Título em português ou, se a revista não o cadastrou, no primeiro idioma que ela informa. | Verità e giustificazione nel processo penale |
| `titulo_outros_idiomas` | texto ou nulo | Títulos nos demais idiomas, um por linha; nulo quando só há um. | Truth and justification in the criminal procedure |
| `autores` | texto ou nulo | Autores, como a revista os escreve, separados por ponto e vírgula. | Bueno, Thiago Augusto; Aguiar, Julio Cesar |
| `data` | texto ou nulo | Data de publicação do artigo no site, em YYYY-MM-DD. Em número antigo posto no ar depois, pode ser a data em que ele entrou no site; compare com `ano_edicao`. | 2017-03-11 |
| `edicao` | texto ou nulo | Edição, como a revista a escreve: nome, volume, número, ano e páginas. | Revista Brasileira de Direito Processual Penal; v. 3 n. 1 (2017); 317-342 |
| `ano_edicao` | inteiro ou nulo | Ano da edição, lido de `edicao`; nulo quando o texto dela não traz o ano. | 2017 |
| `secao` | texto ou nulo | Sigla da seção da revista (artigos, editorial, resenhas...), que cada revista define. | ART |
| `resumo` | texto ou nulo | Resumo, no idioma escolhido como em `titulo`; nulo quando a revista não o cadastrou. | Depois de esclarecer que a única verdade que o juiz criminal deve declarar é a |
| `resumo_outros_idiomas` | texto ou nulo | Resumos nos demais idiomas, um por linha; nulo quando só há um. | After clarifying that the only truth that criminal judge must declare is the |
| `palavras_chave` | texto ou nulo | Palavras-chave em todos os idiomas, cada uma uma vez, separadas por ponto e vírgula. | Bitcoin; Lavagem de dinheiro; Regulação; Money laundering; Regulation |
| `idioma` | texto ou nulo | Idioma do artigo, no código que a revista usa; mais de um, separados por ponto e vírgula. | por |
| `doi` | texto ou nulo | DOI do artigo; nulo quando a revista não o informa. | 10.22197/rbdpp.v3i1.30 |
| `link` | texto ou nulo | Página do artigo no site da revista. | https://revista.ibraspp.com.br/RBDPP/article/view/30 |
| `pdf` | texto ou nulo | Endereço para baixar o primeiro PDF do artigo; nulo quando a revista não informa um PDF. | https://revista.ibraspp.com.br/RBDPP/article/download/30/61 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `presidencia.legislacao()`

Schema: `OutputPresidencia`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome` | texto | Nome do ato, com tipo, número e ano. | Decreto nº 12.725 de 18 de novembro de 2025 |
| `link` | texto | Endereço do texto do ato, como o portal o devolve. | https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2025/decreto/d12725.htm |
| `ficha` | texto | Endereço da ficha do ato, do botão "Ficha"; vazio, com `UserWarning`, se o card não o traz. | https://legislacao.presidencia.gov.br/atos?tipo=DEC&numero=12725&ano=2025&data=18/11/2025&ato=499cXVU9UNZpWT45a |
| `revogacao` | texto | Situação de revogação informada pelo portal. | Não consta revogação expressa |
| `descricao` | texto | Ementa do ato. | Aprova a Política Nacional de Defesa, a Estratégia Nacional de Defesa e o Livro Branco de Defesa Nacional. |
| `rotulo` | texto | Selo que o portal põe ao lado do nome, como "Veto Parcial"; vazio quando não há. | Veto Parcial |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `receita.decisoes_drj()`

Schema: `OutputDRJ`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do ato no portal. | 2720831 |
| `tipo` | texto | Tipo do ato. | Acórdão |
| `unidade` | texto | Sigla da unidade que decidiu. | DRJ08 |
| `numero` | texto | Número do ato, que se repete entre unidades e anos. | 36883 |
| `data_ato` | texto | Data do ato, em YYYY-MM-DD. | 2023-03-22 |
| `ementa` | texto | Ementa inteira, com o assunto e o período de apuração, sem as marcas de HTML. | Assunto: Processo Administrativo Fiscal |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `receita.normas()`

Schema: `OutputReceita`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do ato no portal. | 113050 |
| `tipo` | texto | Tipo do ato. | Instrução Normativa |
| `sigla_tipo` | texto | Sigla do tipo do ato. | IN |
| `numero` | texto | Número do ato. | 1982 |
| `ano` | inteiro | Ano do ato, que pode diferir do ano de `data_publicacao`. | 2020 |
| `orgao` | texto | Sigla do órgão que editou o ato; no ato conjunto, as siglas separadas por ponto e vírgula. | RFB |
| `data_ato` | texto | Data do ato, em YYYY-MM-DD. | 2020-10-09 |
| `data_publicacao` | texto | Data de publicação do ato, em YYYY-MM-DD. | 2020-10-13 |
| `ementa` | texto | Ementa do ato, sem as marcas de HTML. | Altera a Instrução Normativa RFB nº 1.702, de 21 de março de 2017 |
| `vigente` | booleano | Se o ato estava vigente na data da coleta, segundo o portal. | True |
| `url` | texto | Endereço da página do ato, com o texto integral. | https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/113050 |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `receita.normas_relacoes()`

Schema: `OutputReceitaRelacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_ato` | inteiro | Ato pedido em `id_ato`, o `id` de `receita.normas()`. | 15453 |
| `direcao` | um de 'feita', 'sofrida' | `feita` quando o ato pedido altera, revoga etc. o outro; `sofrida` quando é o outro que o faz. | feita |
| `sigla` | texto | Sigla da relação no portal. | ALT |
| `relacao` | texto | Relação, por extenso. | Altera |
| `id_outro_ato` | inteiro | Identificador do outro ato no portal. | 15500 |
| `titulo_outro_ato` | texto | Tipo, órgão e número do outro ato, abreviados. | IN SRF nº 577 |
| `data_outro_ato` | texto | Data do outro ato, em YYYY-MM-DD. | 2005-12-05 |
| `data_publicacao_outro_ato` | texto | Data de publicação do outro ato, em YYYY-MM-DD. | 2005-12-20 |
| `data_vigencia` | texto ou nulo | Data em que a relação passou a valer, em YYYY-MM-DD, ou nulo quando o portal não informa. | 2020-11-01 |

## `receita.normas_textos()`

Schema: `OutputReceitaTextos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_ato` | inteiro | Ato pedido em `id_ato`, o `id` de `receita.normas()`. | 15453 |
| `titulo` | texto | Tipo, órgão, número e data do ato, por extenso. | Instrução Normativa SRF nº 537, de 18 de abril de 2005 |
| `publicacao` | texto | Onde o ato foi publicado, como o portal descreve. | Publicado(a) no DOU de 20/04/2005, seção 1, página 24 |
| `data_publicacao` | texto | Data de publicação, em YYYY-MM-DD. | 2005-04-20 |
| `data_vigencia_inicio` | texto | Data em que o ato entrou em vigor, em YYYY-MM-DD. | 2005-04-20 |
| `vigente` | booleano | Se o ato estava vigente na data da coleta, segundo o portal. | False |
| `texto_original` | texto | Texto como foi publicado, sem alterações posteriores nem anotações. | Art. 2º Esta Instrução Normativa entra em vigor na data de sua publicação. |
| `texto_compilado` | texto | Texto com a última redação de cada dispositivo, sem os que foram revogados nem anotações. No ato revogado, é a última redação antes da revogação. | Art. 2º Esta Instrução Normativa entra em vigor na data de sua publicação. |
| `texto_anotado` | texto | Todas as redações de cada dispositivo, inclusive as superadas e as revogadas, com as anotações do portal entre colchetes. | [Revogado(a) pelo(a) Instrução Normativa SRF nº 577, de 5 de dezembro de 2005] |

## `saudelegis.normas()`

Schema: `OutputSaudeLegis`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tipo_norma` | texto | Tipo da norma. | PORTARIA |
| `numero` | texto | Número e ano da norma. | 123/2024 |
| `data_pub` | texto | Data de publicação, em DD/MM/AAAA. | 15/01/2024 |
| `origem` | texto | Órgão de origem. | MS/GM |
| `ementa` | texto | Ementa da norma. | Define diretrizes para atendimento de doenças raras. |
| `link_url` | texto | Endereço do texto completo, ou vazio quando o portal não o traz. | /doc/portaria-123-2024.pdf |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `senado.atas_acionamentos()`

Schema: `OutputSenadoAtasAcionamentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_ata` | inteiro | Ata pedida em `id_ata`. | 423 |
| `id` | inteiro | Código da contratação que acionou a ata. | 510 |
| `numero` | texto | Número da contratação: da nota de empenho, na maior parte, ou do contrato. | 020001000012017NE800475 |
| `objeto` | texto ou nulo | Objeto da contratação. | fornecimento  de  medicamentos  para  uso  no  Serviço |

## `senado.atas_registro_preco()` e `senado.notas_empenho()`

Schema: `OutputSenadoAtasNotas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `status` | texto | Situação pedida em `status`. | VIGENTE |
| `id` | inteiro | Código, o dos sub-recursos do mesmo tipo na API. | 423 |
| `numero` | texto | Número da ata (ano e sequência juntos; só o código, na que não tem data de assinatura) ou da nota de empenho, que repete em algumas notas diferentes. | 20170009 |
| `empresa_nome` | texto | Nome do fornecedor ou do parceiro. | REDE BRASIL EMPREENDIMENTOS FARMACEUTICOS LTDA - ME |
| `empresa_cpf_cnpj` | texto ou nulo | CNPJ do fornecedor, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`). O estrangeiro vem com outro número ou sem nenhum. Nulo no CSV. | 03.359.898/0001-87 |
| `objeto` | texto ou nulo | Objeto. | Contratação  de  empresa especializada  para  o  fornecimento  de  medicamentos  para  uso  no  Serviço  Médico  de Emergência do Senado Federal. |
| `licitacao_numero` | texto ou nulo | Número da licitação, com o ano no fim e sem a barra. | 0000012017 |
| `licitacao_modalidade` | texto ou nulo | Modalidade da licitação. Nulo no CSV. | Pregão SRP - SF |
| `sub_especie_sigla` | texto ou nulo | Sigla da subespécie. Nulo no CSV. | RP |
| `sub_especie_nome` | texto | Nome da subespécie. | Ata de Registro de Preços |
| `data_assinatura` | texto ou nulo | Dia da assinatura (AAAA-MM-DD). | 2017-03-09 |
| `data_publicacao` | texto ou nulo | Dia da publicação. | 2017-03-13 |
| `data_inicio_vigencia` | texto ou nulo | Primeiro dia da vigência. | 2017-03-09 |
| `data_fim_vigencia` | texto ou nulo | Último dia da vigência. | 2018-03-08 |
| `fundamentacao_legal` | texto ou nulo | Fundamento legal da contratação. | Lei 10520/02, art 11º - As compras e contratações de bens e serviços comuns efetuadas pelo SRP poderão adotar a modalidade de pregão, conforme regulamento específico. |
| `processo_principal` | texto ou nulo | Número do processo administrativo, sem pontuação. Nulo no CSV. | 002000033642016 |
| `ind_mao_de_obra` | booleano | Se contrata mão de obra terceirizada. | False |
| `data_ultima_atualizacao` | texto | Dia da última atualização do registro. | 2017-03-10 |
| `orgaos_gestores` | lista de objetos ou nulo | Órgãos gestores (`sigla`, `nome`, `tipo_gestao`). Nulo no CSV, que traz só as siglas, em texto. | [{'id': 120, 'sigla': 'COPEGE', 'nome': 'COMISSÃO PERMANENTE DE GESTÃO DE CONTRATOS - SECOM', 'tipo_gestao': 'Comissão'}] |

## `senado.autores()`

Schema: `OutputSenadoAutores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_parlamentar` | inteiro | Código do parlamentar no Senado. | 4981 |
| `forma_tratamento` | texto ou nulo | Senador, Senadora, Deputado ou Deputada, com um espaço no fim, como a API manda. | Senador  |
| `nome_parlamentar` | texto | Nome parlamentar. | Acir Gurgacz |
| `uf_parlamentar` | texto ou nulo | UF do senador. | RO |
| `url_pagina_parlamentar` | texto ou nulo | Página do parlamentar no portal do Senado. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/4981 |
| `url_foto_parlamentar` | texto ou nulo | Foto oficial do parlamentar. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador4981.jpg |
| `quantidade_materias` | inteiro | Processos em tramitação de autoria do parlamentar. | 30 |

## `senado.auxilio_moradia()`

Schema: `OutputSenadoAuxilioMoradia`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome_parlamentar` | texto | Nome do senador. | ALAN RICK |
| `estado_eleito` | texto ou nulo | UF pela qual foi eleito. | AC |
| `partido_eleito` | texto ou nulo | Partido pelo qual foi eleito. | REPUBLICANOS |
| `auxilio_moradia` | texto | Se recebe auxílio-moradia (S ou N). | N |
| `imovel_funcional` | texto | Se ocupa imóvel funcional (S ou N). | S |

## `senado.blocos()`

Schema: `OutputSenadoBlocos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_bloco` | inteiro | Código do bloco. | 346 |
| `nome_bloco` | texto | Nome do bloco. | Bloco Parlamentar Aliança |
| `nome_apelido` | texto | Apelido do bloco. | BLALIANÇA |
| `data_criacao` | texto | Criação do bloco (YYYY-MM-DD). | 2023-03-20 |
| `membros` | lista de objetos | Partidos que aderiram ao bloco, com a data de adesão e, nos que saíram, a de desligamento; vazia no bloco sem partidos. | [{'Partido': {'CodigoPartido': '577', 'SiglaPartido': 'PODE', 'NomePartido': 'Podemos'}, 'DataAdesao': '2025-02-18'}] |

## `senado.blocos_detalhes()`

Schema: `OutputSenadoBlocosDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_bloco` | inteiro | Bloco pedido em `codigo_bloco`. | 346 |
| `id` | inteiro | Código do bloco, como a API o manda. | 239 |
| `id_bloco` | inteiro | Código do bloco, repetido pela API. | 239 |
| `sigla_casa` | texto | Casa do bloco: SF ou CD. | CD |
| `nome_bloco` | texto | Nome do bloco. | PMDB, PSDB, PP, PSD, PTN, PHS, PV, PTdoB |
| `nome_apelido_bloco` | texto ou nulo | Apelido do bloco (nos do Senado e em alguns da Câmara). | BLALIANÇA |
| `sigla_bloco` | texto ou nulo | Sigla do bloco (nos da Câmara). | PMDB, PSDB, PP, PSD, PTN, PHS, PV, PTdoB |
| `data_criacao` | texto | Criação do bloco, como a API a escreve (DD/MM/AAAA). | 01/02/2017 |
| `composicao_bloco` | lista de objetos | Partidos do bloco, com os dados do partido, a adesão e o desligamento; vazia sem partidos. | [{'id': '812', 'idBloco': '346', 'idPartido': '418', 'partido': {'idPartido': '418', 'siglaPartido': 'PP', 'nomePartido': 'Progressistas', 'dataCriacao': '26/02/2003', 'indicadorPartidoMate': 'S'}, 'dataAdesao': '20/03/2023', 'idComposicaoBloco': '812', 'sequenciaOrdemDia': '1'}] |
| `unidades_lideranca_bloco` | lista de objetos | Unidades de liderança do bloco, cada uma com as lideranças em `liderancas`, as encerradas também (sempre lista; vazia sem nenhuma). Em linhas, use `senado.liderancas(codigo_bloco=...)`. | [{'id': '673', 'idUnidadeLideranca': '673', 'idBloco': '239', 'sequenciaOrdem': '99', 'liderancas': []}] |

## `senado.ceaps()`

Schema: `OutputSenadoCeaps`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano pedido em `ano`, o das despesas. | 2025 |
| `id` | inteiro | Código da despesa. | 2008060348802 |
| `mes` | inteiro | Mês da despesa. | 6 |
| `cod_senador` | inteiro | Código do senador, o `codigo_parlamentar` da API legislativa. | 3433 |
| `nome_senador` | texto | Nome parlamentar do senador. | ALMEIDA LIMA |
| `tipo_despesa` | texto | Tipo de despesa da cota. | Locomoção, hospedagem, alimentação, combustíveis e lubrificantes |
| `tipo_documento` | texto ou nulo | Tipo do comprovante (nulo antes de 2009). | Fatura |
| `cpf_cnpj` | texto ou nulo | CNPJ do fornecedor, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`). | 05.120.923/0001-09 |
| `fornecedor` | texto ou nulo | Nome do fornecedor. | Aerotur Serviços |
| `documento` | texto ou nulo | Número do comprovante. | 8800006688 |
| `data` | texto ou nulo | Dia da despesa (AAAA-MM-DD). | 2025-06-24 |
| `detalhamento` | texto ou nulo | Detalhe da despesa, como o trecho e os passageiros da passagem. | Companhia Aérea: Aerotur Serviços, Localizador: SVEBEI. Passageiros: ANTONIO HAMILTON MARTINS MOURÃO (Matrícula 396397, PARLAMENTAR), Voo: 3432 - BSB/POA - 09/03/25 |
| `valor_reembolsado` | número | Valor reembolsado, em reais. | 686.66 |

## `senado.comissoes()`

Schema: `OutputSenadoComissoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro | Código do colegiado, o `id_colegiado` das demais tabelas. | 38 |
| `sigla` | texto | Sigla do colegiado. | CASRARAS |
| `nome` | texto | Nome do colegiado. | Comissão de Assuntos Econômicos |
| `data_inicio` | texto | Início do colegiado (YYYY-MM-DD). | 1900-01-01 |
| `finalidade` | texto ou nulo | Finalidade do colegiado. | Art. 25 da Resolução nº 1 de 2006-CN. |
| `publica` | texto | Se o colegiado é público (S ou N). | S |
| `codigo_tipo_colegiado` | inteiro | Código do tipo de colegiado. | 21 |
| `sigla_tipo_colegiado` | texto | Sigla do tipo de colegiado. | PERMANENTE |
| `descricao_tipo_colegiado` | texto | Tipo de colegiado, por extenso. | Comissão Permanente |
| `sigla_casa` | texto | Casa do colegiado: SF (Senado) ou CN (Congresso). | SF |

## `senado.comissoes_detalhes()`

Schema: `OutputSenadoComissoesDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_colegiado` | inteiro | Colegiado pedido em `id_colegiado`. | 34 |
| `codigo_colegiado` | inteiro | Código do colegiado. | 1664 |
| `sigla_colegiado` | texto | Sigla do colegiado. | CMO |
| `nome_colegiado` | texto | Nome do colegiado. | Comissão Mista de Planos, Orçamentos Públicos e Fiscalização |
| `descricao_subtitulo` | texto ou nulo | Subtítulo (o ato de criação). | (Resolução nº 1, de 2006-CN) |
| `finalidade` | texto ou nulo | Finalidade do colegiado. | Apreciação das matérias orçamentárias e acompanhamento e fiscalização |
| `data_inicio` | texto | Início do colegiado, como a API o escreve. | 13/03/2024 |
| `tipo_colegiado_codigo_tipo` | inteiro | Código do tipo de colegiado. | 41 |
| `tipo_colegiado_sigla_casa` | texto | Casa do colegiado: SF ou CN. | CN |
| `tipo_colegiado_tipo_colegiado` | texto | Tipo de colegiado, por extenso. | Comissão Permanente |
| `quantidades_membros_titulares` | inteiro ou nulo | Número de titulares. | 42 |
| `quantidades_membros_suplentes` | inteiro ou nulo | Número de suplentes. | 42 |
| `quantidades_membros_distribuicao_senadores` | inteiro ou nulo | Número de vagas de senadores. | 22 |
| `quantidades_membros_distribuicao_senadores_titulares` | inteiro ou nulo | Número de senadores titulares. | 11 |
| `quantidades_membros_distribuicao_senadores_suplentes` | inteiro ou nulo | Número de senadores suplentes. | 11 |
| `quantidades_membros_distribuicao_deputados` | inteiro ou nulo | Número de vagas de deputados. | 62 |
| `quantidades_membros_distribuicao_deputados_titulares` | inteiro ou nulo | Número de deputados titulares. | 31 |
| `quantidades_membros_distribuicao_deputados_suplentes` | inteiro ou nulo | Número de deputados suplentes. | 31 |
| `informacoes_secretaria_secretaria` | texto ou nulo | Secretaria. | Secretaria-Geral da Mesa |
| `informacoes_secretaria_sub_secretaria` | texto ou nulo | Subsecretaria. | NPFG |
| `informacoes_secretaria_secretario` | texto ou nulo | Secretário. | Walbinson Tavares de Araújo |
| `informacoes_secretaria_telefone_secretaria` | texto ou nulo | Telefone da secretaria. | 3216-6893 |
| `informacoes_secretaria_e_mail` | texto ou nulo | E-mail da secretaria. | cmo.decom@camara.leg.br |
| `informacoes_secretaria_local_reuniao` | texto ou nulo | Local das reuniões. | Anexo II  (Anexo Luís Magalhães) - Ala C Sala 12 - Térreo - Câmara dos Deputados |
| `cargos` | lista de objetos | Presidente, vice e demais cargos. | [{'TipoCargo': 'PRESIDENTE', 'CodigoCargo': '1', 'NomeParlamentar': 'Senador Nelsinho Trad', 'CodigoParlamentar': '5985', 'Bancada': '(PSD-MS)'}] |
| `eventos` | lista de objetos | Eventos (instalação, encerramento...). | [{'TipoEvento': 'Designação', 'DataEvento': '01/07/2021', 'OrdemImpressao': '1'}] |
| `eventos_prorrogacao` | lista de objetos | Prorrogações do prazo, com os eventos de cada uma em `Eventos`. | [{'Leitura': '07/12/1999', 'Eventos': [{'TipoEvento': 'Instalação', 'DataEvento': '19/03/2025', 'CodigoColegiado': '449'}]}] |
| `observacoes_vaga` | lista de objetos | Observações sobre as vagas. | [{'Linha': '45', 'ObservacaoParlamentar': 'Vago em 1º.04.2026, em razão do retorno do titular.'}] |
| `observacoes_comissao` | lista de objetos | Observações sobre o colegiado. | [{'Linha': '\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*', 'ObservacaoColegiado': '1 (uma) vaga compartilhada entre os Blocos Parlamentares Democracia, Pelo Brasil e Aliança, de acordo com o cálculo de proporcionalidade de 18/02/2025.'}] |
| `sub_comissao` | lista de objetos | Subcomissões, com as mesmas coleções do colegiado, sempre listas. `Requerimentos` fica como a API o manda (vazio em todos os colegiados vistos). | [{'CodigoColegiado': '1664', 'NomeColegiado': 'Relatores Setoriais do Projeto de Lei Orçamentária', 'SiglaColegiado': 'RELSETCMO', 'Requerimentos': {}, 'Cargos': [], 'Eventos': [], 'MembrosBlocoSF': [{'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}], 'MembrosBlocoCD': [{'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}], 'EventosProrrogacao': [{'Leitura': '26/12/2006', 'Eventos': []}], 'ObservacoesVaga': [], 'ObservacoesComissao': [], 'TipoColegiado': {'TipoColegiado': 'Relatores Setoriais do PLOA', 'SiglaCasa': 'CN', 'CodigoTipo': '125'}}] |
| `membros_bloco_sf` | lista de objetos | Senadores membros, agrupados por bloco ou partido, com os partidos do bloco (`PartidosBloco`) e os membros (`MembrosSF`) em listas. | [{'PartidosBloco': [], 'MembrosSF': []}] |
| `membros_bloco_cd` | lista de objetos | Deputados membros (comissões do Congresso), agrupados por partido, com os membros em `MembrosCD`. | [{'MembrosCD': []}] |
| `informacoes_secretaria_numero_fax` | texto ou nulo | Fax da secretaria. | 3303-4315 |
| `informacoes_secretaria_agenda_reuniao` | texto ou nulo | Dia e hora das reuniões. | Quartas-Feiras 10:00 horas |

## `senado.comissoes_membros()`

Schema: `OutputSenadoComissoesMembros`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_colegiado` | inteiro | Colegiado pedido em `id_colegiado`. | 34 |
| `nome_membro` | texto | Nome do membro (VAGO na vaga sem ninguém). | Alan Rick |
| `codigo_membro` | inteiro ou nulo | Código do parlamentar na base do Senado, também para deputados (nos senadores, o `codigo_parlamentar`). Nulo na vaga sem ninguém. | 5672 |
| `tipo_vaga` | texto | Titular ou Suplente. | Suplente |
| `indicador_vaga_ativa` | texto | Se a vaga está ativa (Sim ou Não). | Sim |
| `data_inicio_membro_vaga` | texto ou nulo | Início do membro na vaga (YYYY-MM-DD). | 2026-04-07 |
| `data_fim_membro_vaga` | texto ou nulo | Fim do membro na vaga (YYYY-MM-DD). | 2025-02-19 |

## `senado.comissoes_mistas()`

Schema: `OutputSenadoComissoesMistas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_colegiado` | inteiro | Código da comissão mista, como o `codigo` de `senado.comissoes()`. | 449 |
| `nome_colegiado` | texto | Nome da comissão mista. | Comissão Mista Permanente sobre Migrações Internacionais e Refugiados |
| `sigla_colegiado` | texto | Sigla da comissão mista. | CMCVM |
| `subtitulo` | texto ou nulo | Subtítulo (o ato de criação). | (Resolução nº 2, de 2013-CN - Art. 6º da Lei nº 9.883/1999) |
| `finalidade` | texto ou nulo | Finalidade da comissão mista. | Apreciação das matérias orçamentárias e acompanhamento e fiscalização das |
| `quantidades_membros_titulares` | inteiro ou nulo | Número de titulares da comissão mista. | 12 |
| `quantidades_membros_suplentes` | inteiro ou nulo | Número de suplentes da comissão mista. | 42 |
| `quantidades_membros_senadores` | inteiro ou nulo | Número de vagas de senadores na comissão mista. | 22 |
| `quantidades_membros_senadores_titulares` | inteiro ou nulo | Número de senadores titulares na comissão mista. | 6 |
| `quantidades_membros_senadores_suplentes` | inteiro ou nulo | Número de senadores suplentes na comissão mista. | 11 |
| `quantidades_membros_deputados` | inteiro ou nulo | Número de vagas de deputados na comissão mista. | 62 |
| `quantidades_membros_deputados_titulares` | inteiro ou nulo | Número de deputados titulares na comissão mista. | 6 |
| `quantidades_membros_deputados_suplentes` | inteiro ou nulo | Número de deputados suplentes na comissão mista. | 31 |
| `tipo_colegiado_codigo_tipo` | inteiro | Código do tipo da comissão mista. | 41 |
| `tipo_colegiado_sigla_casa` | texto | Casa da comissão mista (CN). | CN |
| `tipo_colegiado_tipo_colegiado` | texto | Tipo da comissão mista, por extenso. | Comissão Permanente |
| `informacoes_secretaria_secretaria` | texto ou nulo | Secretaria, ou o telefone dela, como a API o manda. | Ala Nilo Coelho, Sala 6 (Subsolo) |
| `informacoes_secretaria_secretario` | texto ou nulo | Secretário da comissão mista. | Paula de Araújo Pinto Teixeira |
| `informacoes_secretaria_telefone_secretaria` | texto ou nulo | Telefone da secretaria da comissão mista. | 61 3303-3504 |
| `informacoes_secretaria_e_mail` | texto ou nulo | E-mail da secretaria da comissão mista. | cmo.decom@camara.leg.br |
| `informacoes_secretaria_local_reuniao` | texto ou nulo | Local das reuniões da comissão mista. | Anexo II  (Anexo Luís Magalhães) - Ala C Sala 12 - Térreo - Câmara dos |
| `cargos` | lista de objetos | Cargos da comissão mista, com o parlamentar de cada um. | [{'TipoCargo': 'PRESIDENTE', 'CodigoCargo': '1', 'NomeParlamentar': 'Senador Nelsinho Trad', 'CodigoParlamentar': '5985', 'Bancada': '(PSD-MS)'}] |
| `eventos` | lista de objetos | Eventos da comissão mista (instalação, designação, eleição...). | [{'TipoEvento': 'Instalação', 'DataEvento': '2025-03-19', 'OrdemImpressao': '2'}] |
| `eventos_prorrogacao` | lista de objetos | Leituras e prorrogações, com os eventos de cada uma em `Eventos`. | [{'Leitura': '1999-12-07', 'Eventos': [{'TipoEvento': 'Instalação', 'DataEvento': '2025-03-19', 'COD_COLEGIADO': '449'}]}] |
| `observacoes_vaga` | lista de objetos | Observações sobre as vagas da comissão mista. | [{'Linha': '1', 'ObservacaoParlamentar': 'Rodízio nos termos do art. 10-A do Regimento Comum do Congresso Nacional.'}] |
| `sub_comissao` | lista de objetos | Subcomissões e comitês (só na CMO), com as mesmas coleções da comissão, sempre listas. | [{'CodigoColegiado': '1664', 'NomeColegiado': 'Relatores Setoriais do Projeto de Lei Orçamentária', 'SiglaColegiado': 'RELSETCMO', 'Membros_bloco_sf': [], 'Membros_bloco_cd': [], 'EventosProrrogacao': [{'Leitura': '2006-12-26', 'Eventos': []}], 'TipoColegiado': {'TipoColegiado': 'Comissão Permanente', 'Sigla_casa': 'CN', 'CodigoTipo': '41'}, 'Cargos': [], 'Eventos': [], 'ObservacoesVaga': []}] |
| `membros_bloco_sf` | lista de objetos | Senadores membros, por bloco ou partido, com os membros de cada um em `Membros_sf` e os partidos do bloco em `PartidosBloco`, em listas. | [{'UnidadePartidaria': 'PSDB', 'Membros_sf': [], 'PartidosBloco': []}] |
| `membros_bloco_cd` | lista de objetos | Deputados membros, por bloco ou partido, com os membros de cada um em `Membros_cd`. | [{'UnidadePartidaria': 'PL', 'Membros_cd': []}] |

## `senado.comissoes_mistas_composicao()`

Schema: `OutputSenadoComissoesMistasComposicao`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_colegiado` | inteiro | Comissão pedida em `id_colegiado`. | 1664 |
| `codigo_comissao` | inteiro | Código da comissão. | 1664 |
| `sigla_comissao` | texto | Sigla da comissão. | CCAI |
| `nome_comissao` | texto | Nome da comissão. | Comissão Mista de Planos, Orçamentos Públicos e Fiscalização |
| `sigla_casa_comissao` | texto | Casa da comissão (CN). | CN |
| `nome_casa_comissao` | texto | Casa da comissão, por extenso. | Congresso Nacional |
| `subtitulo_comissao` | texto ou nulo | Subtítulo da comissão (o ato de criação). | (Resolução nº 2, de 2013-CN - Art. 6º da Lei nº 9.883/1999) |
| `finalidade_comissao` | texto ou nulo | Finalidade da comissão. | Apreciação das matérias orçamentárias e acompanhamento e fiscalização das |
| `quantidade_membros_senadores` | inteiro ou nulo | Número de senadores titulares na composição atual. | 11 |
| `quantidade_membros_deputados` | inteiro ou nulo | Número de deputados titulares na composição atual. | 31 |
| `informacoes_secretaria_secretario` | texto ou nulo | Secretário da comissão. | Walbinson Tavares de Araújo |
| `informacoes_secretaria_telefone_secretaria` | texto ou nulo | Telefone da secretaria da comissão. | 3216-6893 |
| `informacoes_secretaria_email_secretaria` | texto ou nulo | E-mail da secretaria da comissão. | cmo.decom@camara.leg.br |
| `eventos` | lista de objetos | Eventos da composição atual (instalação, encerramento...). | [{'TipoEvento': 'Encerramento', 'DataEvento': '2026-03-31', 'OrdemImpressao': '1'}] |
| `cargos` | lista de objetos | Cargos na composição atual, com o parlamentar e o início de cada um. | [{'TipoCargo': '1º VICE-PRESIDENTE', 'CodigoTipoCargo': '4', 'NomeParlamentar': 'VAGO', 'CodigoDeputadoNaCamara': '178829', 'DataInicioMembroCargo': '2025-06-12'}] |
| `membros_senadores` | lista de objetos | Senadores, por dono da vaga (partido, bloco ou liderança), com o parlamentar e a vaga de cada um em `Membros`. | [{'CodigoProprietario': '409', 'NomeProprietario': 'Presidente da Comissão de Relações Exteriores e Defesa Nacional', 'TipoProprietario': 'Outros', 'DataInicioProprietario': '1900-01-01', 'DataFimProprietario': '2027-04-05', 'ObservacoesProprietario': {}, 'Membros': [{'Parlamentar': {'NomeParlamentar': 'Nelsinho Trad', 'CodigoParlamentar': '5985', 'Indicado': 'INDICADO', 'TratamentoParlamentar': 'Senador', 'SiglaPartidoParlamentar': 'PSD', 'SiglaUfParlamentar': 'MS', 'RamaisParlamentar': '6767 / 6768', 'DataInicioMembroVaga': '2025-02-19'}, 'Vaga': {'CodigoTipoVaga': '1', 'TipoVaga': 'Titular', 'CodigoVaga': '62821', 'NumeroOrdemVaga': '1', 'DataInicioVaga': '2025-02-19', 'ObservacoesVaga': [{'TextoObservacao': '19/02/2025: Senador Nelsinho Trad eleito Presidente da Comissão de Relações Exteriores e Defesa Nacional.', 'DataInicioObservacao': '2025-02-19'}]}}]}] |
| `membros_deputados` | lista de objetos | Deputados, por dono da vaga (partido, bloco ou liderança), com o parlamentar e a vaga de cada um em `Membros`. | [{'CodigoProprietario': '486', 'NomeProprietario': 'Deputado indicado pela Liderança da Maioria', 'TipoProprietario': 'Outros', 'DataInicioProprietario': '1900-01-01', 'DataFimProprietario': '2027-04-05', 'ObservacoesProprietario': {}, 'Membros': [{'Parlamentar': {'NomeParlamentar': 'Mário Negromonte Jr.', 'CodigoParlamentar': '5693', 'CodigoDeputadoNaCamara': '178858', 'Indicado': 'INDICADO', 'TratamentoParlamentar': 'Deputado', 'SiglaPartidoParlamentar': 'PSB', 'SiglaUfParlamentar': 'BA', 'RamaisParlamentar': '5424', 'DataInicioMembroVaga': '2023-09-12'}, 'Vaga': {'CodigoTipoVaga': '1', 'TipoVaga': 'Titular', 'CodigoVaga': '54061', 'NumeroOrdemVaga': '5', 'DataInicioVaga': '2023-02-02', 'ObservacoesVaga': [{'TextoObservacao': '12/09/2023: Designado o Deputado Mário Negromonte Jr. conforme Ofício n° 7/2023 da Liderança da Maioria na Câmara dos Deputados.', 'DataInicioObservacao': '2023-09-12'}]}}]}] |

## `senado.comissoes_mistas_membros()`

Schema: `OutputSenadoComissoesMistasMembros`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_colegiado` | inteiro | Comissão pedida em `id_colegiado`. | 449 |
| `nome_membro` | texto | Nome do membro (VAGO na vaga sem ninguém). | Alan Rick |
| `codigo_membro` | inteiro | Código do parlamentar na base do Senado, também para deputados (nos senadores, o `codigo_parlamentar`). | 6250 |
| `codigo_deputado_na_camara` | inteiro ou nulo | Código do parlamentar na Câmara (o `id` das tabelas de deputados), se tiver. | 204549 |
| `tipo_vaga` | texto | Titular ou Suplente. | Suplente |
| `sigla_casa_membro` | texto | Casa do membro: SF ou CD. | CD |
| `tipo_membro` | texto | Tipo de membro. | Parlamentar |
| `data_inicio_membro_vaga` | texto | Início do membro na vaga (YYYY-MM-DD). | 2024-04-17 |
| `data_fim_membro_vaga` | texto ou nulo | Fim do membro na vaga (YYYY-MM-DD); nulo se continua. | 2024-04-18 |

## `senado.comissoes_tipo()`

Schema: `OutputSenadoComissoesTipo`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tipo` | texto | Tipo pedido em `tipo`. | permanente |
| `codigo_colegiado` | inteiro | Código do colegiado, o `id_colegiado` das tabelas por colegiado. | 38 |
| `sigla_colegiado` | texto | Sigla do colegiado. | CTEBOLÍVIA |
| `nome_colegiado` | texto | Nome do colegiado. | Comissão de Direitos Humanos e Legislação Participativa |
| `descricao_subtitulo` | texto ou nulo | Subtítulo (o ato de criação). | Requerimentos nºs 618 e 619, de 2025 - CPIPED |
| `texto_finalidade` | texto ou nulo | Finalidade da comissão. | Investigar, no prazo de 120 dias, a situação dos brasileiros na Bolívia, |
| `data_inicio` | texto | Início da comissão (YYYY-MM-DD). | 1900-01-01 |
| `ordem` | inteiro ou nulo | Ordem da comissão na lista do tipo. | 1 |
| `indicador_distr_partidaria` | texto | Se as vagas seguem a proporção partidária (S ou N). | S |
| `codigo_tipo_colegiado` | inteiro | Código do tipo de comissão. | 21 |
| `tipocolegiado_sigla_tipo_colegiado` | texto | Sigla do tipo de comissão. | PERMANENTE |
| `tipocolegiado_descricao_tipo_colegiado` | texto | Tipo de comissão, por extenso. | Comissão Parlamentar de Inquérito |
| `tipocolegiado_sigla_casa` | texto | Casa da comissão (SF). | SF |
| `tipocolegiado_indicador_ativo` | texto | Se o tipo de comissão ainda é usado (S ou N). | S |
| `tipocolegiado_codigo_natureza_colegiado` | inteiro | Código da natureza do tipo de comissão. | 1 |

## `senado.composicoes()`

Schema: `OutputSenadoComposicoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tipo` | texto | Tipo pedido em `tipo`. | permanente |
| `codigo_colegiado` | inteiro | Código do colegiado. | 38 |
| `nome_colegiado` | texto | Nome do colegiado. | COMISSÃO DE CONSTITUIÇÃO, JUSTIÇA E CIDADANIA |
| `sigla_colegiado` | texto | Sigla do colegiado. | CTEBOLÍVIA |
| `descricao_subtitulo` | texto ou nulo | Subtítulo da comissão (o ato de criação). | ATO DO PRESIDENTE DO SENADO FEDERAL N° 1, DE 2025 - GTMTI |
| `finalidade` | texto ou nulo | Finalidade (só nas CPIs e nas temporárias). | elaborar, no prazo de 180 (cento e oitenta) dias, projeto de lei para |
| `data_inicio` | texto | Início da comissão, como a API o escreve (DD/MM/AAAA). | 01/01/1900 |
| `titulares` | inteiro ou nulo | Número de titulares da comissão. | 27 |
| `suplentes` | inteiro ou nulo | Número de suplentes da comissão. | 27 |
| `distribuicao_senadores` | inteiro ou nulo | Número de vagas (só nas temporárias). | 10 |
| `distribuicao_senadores_titulares` | inteiro ou nulo | Número de titulares (só nas temporárias). | 5 |
| `distribuicao_senadores_suplentes` | inteiro ou nulo | Número de suplentes (só nas temporárias). | 5 |
| `sigla_casa` | texto | Casa da comissão (SF). | SF |
| `codigo_tipo_colegiado` | inteiro | Código do tipo da comissão. | 21 |
| `descricao_tipo_colegiado` | texto | Tipo da comissão, por extenso. | Comissão Parlamentar de Inquérito |
| `nome_secretario` | texto ou nulo | Secretário da comissão, com o adjunto. | Lenita Cunha e Silva \| Adjuntos: Henrique Evangelista e Keny Martins |
| `nome_secretaria` | texto ou nulo | Endereço ou nome da secretaria, como a API o manda. | Ala Sen. Alexandre Costa, 19, subsolo |
| `endereco_sub_secretaria` | texto ou nulo | Endereço da secretaria. | Ala Sen. Alexandre Costa, S. 19, Subsolo |
| `numero_telefone_secretaria` | texto ou nulo | Telefone da secretaria da comissão. | (61) 3303-2315 |
| `numero_fax` | texto ou nulo | Fax da secretaria da comissão. | 3303-4315 |
| `endereco_mail` | texto ou nulo | E-mail da secretaria da comissão. | ctcivil@senado.leg.br |
| `local_reuniao` | texto ou nulo | Local das reuniões da comissão. | Ala Senador Alexandre Costa Plenário 15 |
| `descricao_agenda_reuniao` | texto ou nulo | Dia e hora das reuniões da comissão. | Quartas-Feiras 10:00 horas |
| `requerimentos` | lista de objetos | Requerimentos que criaram a comissão (CPIs e temporárias). | [{'IdentificacaoRequerimento': 'Requerimento 157, de 2024'}] |
| `cargos` | lista de objetos | Cargos da comissão: o nome do cargo em `Cargo` (uma lista de textos) e o código do parlamentar em `Http`. | [{'Cargo': ['VICE-PRESIDENTE'], 'NomeParlamentar': 'VAGO', 'NumeroOrdemImpressao': '2', 'ObservacaoCargo': '2', 'Origem': 'O'}] |
| `eventos` | lista de objetos | Eventos da comissão (só nas temporárias). | [{'DescricaoTipoEvento': 'Leitura', 'DataEvento': '22/04/2025', 'NumeroOrdemImpressao': '1'}] |
| `observacoes` | lista de objetos | Observações sobre os membros, com as publicações de cada uma em `Publicacoes`. | [{'Linha': '24', 'ObservacaoCargoParlamentar': 'Vago em 31.03.2026, em razão do retorno do titular.', 'Publicacoes': []}] |
| `observacoes_colegiado` | lista de objetos | Observações sobre a comissão. | [{'Linha': '\*\*\*', 'ObservacaoColegiado': 'Prazo final prorrogado para 22.12.2026, nos termos do Ato do Presidente do Senado Federal nº 15, de 2026.'}] |
| `sub_colegiados` | lista de objetos | Subcomissões das permanentes, com as mesmas coleções da comissão, sempre listas. | [{'CodigoColegiado': '2636', 'NomeColegiado': 'SUBCOMISSÃO PERMANENTE MUNICIPALISTA', 'DescricaoSubtitulo': 'Requerimento nº 160, de 2023/CAE - CAESM', 'SiglaColegiado': 'CAESM', 'Requerimentos': [{'IdentificacaoRequerimento': 'Requerimento 160, de 2023 - CAE'}], 'Finalidade': 'opinar sobre questões municipalistas, tais como: (a) desenvolvimento econômico-social; (b) políticas de financiamento das ações de competência municipal, inclusive mediante transferências constitucionais; (c) endividamento público; (d) política tributária; (e) viabilidade econômica e fiscal para criação, incorporação, fusão e desmembramento de municípios; (f) cooperação técnica e financeira com a União; (g) políticas de geração de emprego e renda; e (h) políticas de ordenamento territorial.', 'DataInicio': '2023-09-19', 'Titulares': '9', 'Suplentes': '9', 'MembrosBloco': [], 'SiglaCasa': 'SF', 'DescricaoTipoColegiado': 'Subcomissão Permanente', 'CodigoTipoColegiado': '66', 'Cargos': [], 'Eventos': [], 'Observacoes': [], 'ObservacoesColegiado': []}] |
| `membros_bloco` | lista de objetos | Membros, por bloco ou partido, com os partidos em `PartidosBloco` e os senadores em `Membros` (código em `Http`; na vaga vazia, sem código). | [{'UnidadePartidaria': 'Bloco Parlamentar Vanguarda', 'NumeroMembros': '2', 'Membros': [{'NomeParlamentar': '    ', 'TipoVaga': 'Titular', 'Ordem': '1', 'CodigoPartidoBloco': '0', 'Url': 'http://www25.senado.leg.br/web/senadores/senador/-/perfil/', 'Foto': 'http://www.senado.leg.br/senadores/img/fotos-oficiais/senador.jpg'}, {'NomeParlamentar': '    ', 'TipoVaga': 'Suplente', 'Ordem': '1', 'CodigoPartidoBloco': '0', 'Url': 'http://www25.senado.leg.br/web/senadores/senador/-/perfil/', 'Foto': 'http://www.senado.leg.br/senadores/img/fotos-oficiais/senador.jpg'}], 'PartidosBloco': []}] |

## `senado.composicoes_congresso()`

Schema: `OutputSenadoComposicoesCongresso`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tipo` | texto ou nulo | Tipo pedido em `tipo`; nulo com `tipo_geral`. | permanente |
| `tipo_geral` | texto ou nulo | Tipo pedido em `tipo_geral`; nulo com `tipo`. | orgaos |
| `codigo_colegiado` | inteiro | Código do colegiado. | 1664 |
| `sigla_colegiado` | texto | Sigla do colegiado. | CMO |
| `nome_colegiado` | texto | Nome do colegiado. | Comissão Mista de Planos, Orçamentos Públicos e Fiscalização |
| `descricao_subtitulo` | texto ou nulo | Subtítulo (o ato de criação). | (Resolução nº 1, de 2006-CN) |
| `finalidade` | texto ou nulo | Finalidade do colegiado. | Apreciação das matérias orçamentárias e acompanhamento e fiscalização |
| `data_inicio` | texto | Início do colegiado, como a API o escreve. | 13/03/2024 |
| `tipo_colegiado_codigo_tipo` | inteiro | Código do tipo de colegiado. | 41 |
| `tipo_colegiado_sigla_casa` | texto | Casa do colegiado: SF ou CN. | CN |
| `tipo_colegiado_tipo_colegiado` | texto | Tipo de colegiado, por extenso. | Comissão Permanente |
| `quantidades_membros_titulares` | inteiro ou nulo | Número de titulares. | 42 |
| `quantidades_membros_suplentes` | inteiro ou nulo | Número de suplentes. | 42 |
| `quantidades_membros_distribuicao_senadores` | inteiro ou nulo | Número de vagas de senadores. | 22 |
| `quantidades_membros_distribuicao_senadores_titulares` | inteiro ou nulo | Número de senadores titulares. | 11 |
| `quantidades_membros_distribuicao_senadores_suplentes` | inteiro ou nulo | Número de senadores suplentes. | 11 |
| `quantidades_membros_distribuicao_deputados` | inteiro ou nulo | Número de vagas de deputados. | 62 |
| `quantidades_membros_distribuicao_deputados_titulares` | inteiro ou nulo | Número de deputados titulares. | 31 |
| `quantidades_membros_distribuicao_deputados_suplentes` | inteiro ou nulo | Número de deputados suplentes. | 31 |
| `informacoes_secretaria_secretaria` | texto ou nulo | Secretaria. | Secretaria-Geral da Mesa |
| `informacoes_secretaria_sub_secretaria` | texto ou nulo | Subsecretaria. | NPFG |
| `informacoes_secretaria_secretario` | texto ou nulo | Secretário. | Walbinson Tavares de Araújo |
| `informacoes_secretaria_telefone_secretaria` | texto ou nulo | Telefone da secretaria. | 3216-6893 |
| `informacoes_secretaria_e_mail` | texto ou nulo | E-mail da secretaria. | cmo.decom@camara.leg.br |
| `informacoes_secretaria_local_reuniao` | texto ou nulo | Local das reuniões. | Anexo II  (Anexo Luís Magalhães) - Ala C Sala 12 - Térreo - Câmara dos Deputados |
| `cargos` | lista de objetos | Presidente, vice e demais cargos. | [{'TipoCargo': 'PRESIDENTE', 'CodigoCargo': '1', 'NomeParlamentar': 'Senador Nelsinho Trad', 'CodigoParlamentar': '5985', 'Bancada': '(PSD-MS)'}] |
| `eventos` | lista de objetos | Eventos (instalação, encerramento...). | [{'TipoEvento': 'Designação', 'DataEvento': '01/07/2021', 'OrdemImpressao': '1'}] |
| `eventos_prorrogacao` | lista de objetos | Prorrogações do prazo, com os eventos de cada uma em `Eventos`. | [{'Leitura': '07/12/1999', 'Eventos': [{'TipoEvento': 'Instalação', 'DataEvento': '19/03/2025', 'CodigoColegiado': '449'}]}] |
| `observacoes_vaga` | lista de objetos | Observações sobre as vagas, com as publicações de cada uma em `Publicacoes`. | [{'Linha': '104', 'ObservacaoParlamentar': '09/04/2025: Desligado o Deputado David Soares, conforme Ofício 14 do União.', 'Publicacoes': [{'SiglaVeiculo': 'DCN', 'DataPublicacao': '10/04/2025', 'NumeroPaginaInicial': '73', 'NumeroPaginaFinal': '73'}]}] |
| `observacoes_comissao` | lista de objetos | Observações sobre o colegiado (vazias em todos os vistos). | [] |
| `sub_comissao` | lista de objetos | Subcomissões, com as mesmas coleções do colegiado, sempre listas. `Requerimentos` fica como a API o manda (vazio em todos os colegiados vistos). | [{'CodigoColegiado': '1664', 'NomeColegiado': 'Relatores Setoriais do Projeto de Lei Orçamentária', 'SiglaColegiado': 'RELSETCMO', 'Requerimentos': {}, 'Cargos': [], 'Eventos': [], 'MembrosBlocoSF': [{'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}, {'PartidosBloco': [], 'MembrosSF': []}], 'MembrosBlocoCD': [{'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}, {'MembrosCD': []}], 'EventosProrrogacao': [{'Leitura': '26/12/2006', 'Eventos': []}], 'ObservacoesVaga': [], 'ObservacoesComissao': [], 'TipoColegiado': {'TipoColegiado': 'Relatores Setoriais do PLOA', 'SiglaCasa': 'CN', 'CodigoTipo': '125'}}] |
| `membros_bloco_sf` | lista de objetos | Senadores membros, agrupados por bloco ou partido, com os partidos do bloco (`PartidosBloco`) e os membros (`MembrosSF`) em listas. | [{'PartidosBloco': [], 'MembrosSF': []}] |
| `membros_bloco_cd` | lista de objetos | Deputados membros (comissões do Congresso), agrupados por partido, com os membros em `MembrosCD`. | [{'MembrosCD': []}] |

## `senado.contratacoes_diretas()`

Schema: `OutputSenadoContratacoesDiretas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_contratacao` | inteiro | Código da contratação: o `id` de `senado.contratos()` ou o de `senado.notas_empenho()`, conforme o endereço em `links` (`/contratos/` ou `/notas-de-empenho/`). | 7985 |
| `numero_contratacao` | texto | Subespécie, número e ano. | TA 0017/2024 |
| `status` | texto | Situação (`Vigente`, `Em Renovação`, `Encerrado`). | Vigente |
| `cnpj_cpf_fornecedor` | texto ou nulo | CNPJ do fornecedor, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`). | 33.683.111/0002-80 |
| `nome_fornecedor` | texto | Nome do fornecedor. | SERVIÇO FEDERAL DE PROCESSAMENTO DE DADOS - SERPRO. |
| `inicio_vigencia` | texto ou nulo | Primeiro dia da vigência (DD/MM/AAAA). | 14/11/2025 |
| `termino_vigencia` | texto ou nulo | Último dia da vigência (DD/MM/AAAA). | 13/11/2027 |
| `modalidade` | texto | Dispensa ou inexigibilidade de licitação. | Dispensa de Licitação |
| `fundamentacao_legal` | texto ou nulo | Fundamento legal da contratação. | Lei nº 14.133/2021 |
| `especie_valor` | texto ou nulo | O que o valor é (`Total`, `Global`, `Estimado`, `Unitário`). | Global |
| `valor` | número ou nulo | Valor na moeda de `moeda`: em reais, salvo raras contratações. Nulo na que não o informa. | 16277.1 |
| `moeda` | texto ou nulo | Moeda de `valor` (`BRL`, `USD` ou `EUR`). | BRL |
| `objeto` | texto | Objeto. | certificados digitais ICP-Brasil |
| `links` | lista de objetos | Endereços no portal da transparência (`rel`, o que é, e `href`): a página da contratação. | [{'rel': 'detalhes', 'href': 'https://www6g.senado.leg.br/transparencia/licitacoes-e-contratos/contratos/7985'}] |

## `senado.contratacoes_garantias()`

Schema: `OutputSenadoContratacoesGarantias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_contratacao` | texto | Contratação pedida em `id_contratacao`, como `<tipo>/<id>`. | contratos/9373 |
| `id` | inteiro | Código da garantia. | 2724 |
| `tipo` | texto | Tipo da garantia. | Seguro garantia |
| `valor` | número ou nulo | Valor da garantia, em reais. | 795722.11 |
| `data_vencimento` | texto ou nulo | Data de vencimento, em YYYY-MM-DD; nula em parte das garantias. | 2029-05-14 |

## `senado.contratacoes_itens()`

Schema: `OutputSenadoContratacoesItens`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_contratacao` | texto | Contratação pedida em `id_contratacao`, como `<tipo>/<id>`. | contratos/9373 |
| `id` | inteiro | Código do item. | 53444 |
| `numero` | inteiro | Número do item na contratação; pode se repetir nela. | 1 |
| `descricao` | texto | Descrição do item, com as quebras de linha da API. | Supervisor Técnico – Sistema Elétrico |
| `quantidade` | número | Quantidade contratada, que pode ser fracionada. | 2.0 |
| `data_atualizacao` | texto ou nulo | Data de atualização, em YYYY-MM-DD: em todos os itens vistos, o dia da consulta. O CSV não a traz. | 2026-12-24 |

## `senado.contratacoes_pagamentos()`

Schema: `OutputSenadoContratacoesPagamentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_contratacao` | texto | Contratação pedida em `id_contratacao`, como `<tipo>/<id>`. | contratos/9373 |
| `id` | inteiro | Código do pagamento. | 835 |
| `observacao` | texto ou nulo | Observação do pagamento. | se refere à contribuição de iluminação pública |
| `multa` | número ou nulo | Multa, em reais. | 0.0 |
| `glosa` | número ou nulo | Glosa (valor recusado), em reais. | 0.0 |
| `descricao_despesa` | texto ou nulo | Descrição da despesa. | Pagamento da COSERN, referente ao fornecimento de Energia |
| `valor_cobrado` | número ou nulo | Valor cobrado, em reais. | 19187.39 |
| `documentos_fiscais` | lista de objetos ou nulo | Documentos fiscais da contratação inteira (`id`, `numero`, `data_emissao`, `data_vencimento`), que a API repete iguais em todos os pagamentos dela. Os de cada pagamento estão em `senado.contratacoes_pagamentos_documentos()`. O CSV não os traz. | [{'id': 730, 'numero': '0001196936', 'data_emissao': None, 'data_vencimento': '2015-12-21'}] |

## `senado.contratacoes_pagamentos_documentos()`

Schema: `OutputSenadoContratacoesPagamentosDocumentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_pagamento` | texto | Pagamento pedido em `id_pagamento`, como `<tipo>/<id>/<pagamento>`. | contratos/3931/3862 |
| `id` | inteiro | Código do documento fiscal. | 4933 |
| `numero` | texto ou nulo | Número do documento, como a API o escreve. | 10601 (dez) |
| `data_emissao` | texto ou nulo | Data de emissão, em YYYY-MM-DD. | 2017-01-03 |
| `data_vencimento` | texto ou nulo | Data de vencimento, em YYYY-MM-DD. | 2017-02-08 |

## `senado.contratacoes_pagamentos_empenhos()`

Schema: `OutputSenadoContratacoesPagamentosEmpenhos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_pagamento` | texto | Pagamento pedido em `id_pagamento`, como `<tipo>/<id>/<pagamento>`. | contratos/3931/3862 |
| `id` | texto | Número da nota de empenho. | 2016NE001170 |
| `saldo` | número ou nulo | Saldo do empenho, em reais. | 0.0 |
| `natureza_despesa` | texto ou nulo | Natureza da despesa. | OUTROS SERVICOS DE TERCEIROS - PESSOA JURIDICA |
| `valor_empenhado` | número ou nulo | Valor empenhado, em reais. | 2632069.51 |
| `valor_liquidado` | número ou nulo | Valor liquidado, em reais. | 2632069.51 |

## `senado.contratos()`

Schema: `OutputSenadoContratos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `status` | texto | Situação pedida em `status`. | VIGENTE |
| `id` | inteiro | Código do contrato, o dos sub-recursos de `contratos` na API. Na ata que também está em `senado.atas_registro_preco()`, é o `id` de lá mais 10.000.000. | 5826 |
| `numero` | texto | Ano e sequência juntos; repete entre as subespécies (ver `numero_formatado`). | 20210108 |
| `empresa_nome` | texto | Nome do fornecedor ou do parceiro. | REDE BRASIL EMPREENDIMENTOS FARMACEUTICOS LTDA - ME |
| `empresa_cpf_cnpj` | texto ou nulo | CNPJ do fornecedor, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`). O estrangeiro vem com outro número ou sem nenhum. Nulo no CSV. | 03.359.898/0001-87 |
| `objeto` | texto ou nulo | Objeto. | Contratação  de  empresa especializada  para  o  fornecimento  de  medicamentos  para  uso  no  Serviço  Médico  de Emergência do Senado Federal. |
| `licitacao_numero` | texto ou nulo | Número da licitação, com o ano no fim e sem a barra. | 0000012017 |
| `licitacao_modalidade` | texto ou nulo | Modalidade da licitação. Nulo no CSV. | Pregão SRP - SF |
| `sub_especie_sigla` | texto ou nulo | Sigla da subespécie. Nulo no CSV. | RP |
| `sub_especie_nome` | texto | Nome da subespécie. | Ata de Registro de Preços |
| `data_assinatura` | texto ou nulo | Dia da assinatura (AAAA-MM-DD). | 2017-03-09 |
| `data_publicacao` | texto ou nulo | Dia da publicação. | 2017-03-13 |
| `data_inicio_vigencia` | texto ou nulo | Primeiro dia da vigência. | 2017-03-09 |
| `data_fim_vigencia` | texto ou nulo | Último dia da vigência. | 2018-03-08 |
| `fundamentacao_legal` | texto ou nulo | Fundamento legal da contratação. | Lei 10520/02, art 11º - As compras e contratações de bens e serviços comuns efetuadas pelo SRP poderão adotar a modalidade de pregão, conforme regulamento específico. |
| `processo_principal` | texto ou nulo | Número do processo administrativo, sem pontuação. Nulo no CSV. | 002000033642016 |
| `ind_mao_de_obra` | booleano | Se contrata mão de obra terceirizada. | False |
| `data_ultima_atualizacao` | texto | Dia da última atualização do registro. | 2017-03-10 |
| `numero_formatado` | texto | Número com as siglas da espécie e da subespécie; ainda repete em alguns contratos (use o `id`). | CT-CT/20210108 |
| `unidade_gestora_sigla` | texto ou nulo | Sigla da unidade gestora. Nulo no CSV. | SF |
| `unidade_gestora_nome` | texto | Nome da unidade gestora. | Senado Federal |
| `orgaos_gestores` | lista de objetos ou nulo | Órgãos gestores (`sigla`, `nome`, `tipo_gestao`); o `id` de cada um repete o do contrato. Nulo no CSV. | [{'id': 541, 'sigla': 'COPEGE', 'nome': 'COMISSÃO PERMANENTE DE GESTÃO DE CONTRATOS - SECOM', 'tipo_gestao': 'Comissão'}] |

## `senado.contratos_aditivos()`

Schema: `OutputSenadoContratosAditivos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_contrato` | inteiro | Contrato pedido em `id_contrato`. | 9373 |
| `id` | inteiro | Código do aditivo. Em sete contratos, a API repete a linha inteira, e em seis deles o código e o valor do mesmo aditivo mudam de um dia para o outro; a busca avisa. | 7545 |
| `numero` | inteiro | Número do aditivo no contrato. | 1 |
| `valor` | número ou nulo | Valor do aditivo, em reais: negativo na supressão, nulo no aditivo sem valor. | -12333.74 |
| `data_assinatura` | texto ou nulo | Data da assinatura, em YYYY-MM-DD. | 2023-05-18 |
| `data_publicacao` | texto ou nulo | Data da publicação, em YYYY-MM-DD; a API usa `9999-09-09` em alguns. | 2023-05-23 |
| `data_atualizacao` | texto ou nulo | Data da atualização, em YYYY-MM-DD. | 2024-05-15 |

## `senado.diretores_coordenadores()`

Schema: `OutputSenadoDiretoresCoordenadores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sequencia` | inteiro | Ordem do setor na lista. | 1 |
| `sequencia_grupo` | inteiro | Ordem do setor superior na lista. | 1 |
| `setor_sigla_setor_superior` | texto ou nulo | Sigla do setor superior, que agrupa a lista. | SF |
| `setor_nome_setor_superior` | texto ou nulo | Nome do setor superior. | SENADO FEDERAL |
| `setor_sigla` | texto | Sigla do setor. | TRSECR |
| `setor_nome` | texto | Nome do setor. | TERCEIRA SECRETARIA |
| `setor_telefone` | texto ou nulo | Telefone do setor. | (61)3303-1874 |
| `setor_endereco` | texto ou nulo | Endereço do setor. | SENADO FEDERAL BLOCO 02  2º PAVIMENTO   |
| `setor_codigo` | inteiro ou nulo | Código do setor (0 em todos em 24/12/2026). | 0 |
| `titular_matricula` | inteiro ou nulo | Matrícula do titular. | 400583 |
| `titular_nome` | texto ou nulo | Nome do titular. | ANA PAULA DIAS LOBATO NOVA ALVES |
| `titular_cargo` | texto ou nulo | Cargo do titular no setor. | TERCEIRO SECRETÁRIO |
| `titular_email` | texto ou nulo | E-mail do titular. | sen.anapaulalobato@senado.leg.br |
| `titular_referencia_chefia` | texto ou nulo | Nível da função de chefia. | SN01 |
| `substituto_matricula` | inteiro ou nulo | Matrícula do substituto (nula sem substituição em curso). | 225700 |
| `substituto_nome` | texto ou nulo | Nome do substituto. | ANTONIO LISBOA DE QUEIROZ |
| `substituto_data_inicio` | texto ou nulo | Início da substituição (DD/MM/AAAA). | 14/12/2026 |
| `substituto_data_fim` | texto ou nulo | Fim da substituição (DD/MM/AAAA). | 31/12/2026 |

## `senado.discursos()`

Schema: `OutputSenadoDiscursos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_pronunciamento` | inteiro | Código do pronunciamento, o de `senado.discursos_texto()`. | 452027 |
| `tipo_uso_palavra_codigo` | inteiro | Código do tipo de uso da palavra. | 4819 |
| `tipo_uso_palavra_sigla` | texto | Sigla do tipo de uso da palavra. | DIS |
| `tipo_uso_palavra_descricao` | texto | Tipo de uso da palavra (discurso, pela ordem, como relator...). | Discurso |
| `tipo_uso_palavra_indicador_ativo` | texto | Se o tipo de uso da palavra ainda é usado (Sim ou Não). | Sim |
| `data` | texto | Dia do pronunciamento (YYYY-MM-DD). | 2019-03-29 |
| `casa` | texto | Casa do pronunciamento, por extenso. | Senado Federal |
| `nome_autor` | texto | Nome do autor. | Paulo Paim |
| `tipo_autor` | texto | Tipo do autor: Senador(a), Deputado(a) ou Autor Externo. | Senador(a) |
| `funcao_autor` | texto | Função do autor na sessão. | SENADOR |
| `cargo_autor` | texto ou nulo | Cargo do autor externo; às vezes vem o texto "null", como a API o manda. | Escoteira |
| `orgao_autor` | texto ou nulo | Órgão do autor externo; às vezes vem o texto "null", como a API o manda. | União dos Escoteiros do Brasil |
| `pais_autor` | texto ou nulo | País do autor externo, raro (o único da amostra, de 25/11/2024, veio com o texto "null"). | null |
| `codigo_parlamentar` | inteiro ou nulo | Código do parlamentar autor; nulo no autor externo. No senador, é o `id_senador` das tabelas por senador; no deputado, o código dele no Senado, que não cruza com elas. | 825 |
| `partido` | texto ou nulo | Partido do parlamentar autor na data. | PT |
| `uf` | texto ou nulo | UF do parlamentar autor na data. | RS |
| `resumo` | texto ou nulo | Resumo do pronunciamento. | Registro sobre a proposta de reforma da previdência social |
| `indexacao` | texto ou nulo | Termos de indexação, separados por vírgula (às vezes em mais de uma linha). | REGISTRO, PROPOSTA, REFORMA, PREVIDENCIA SOCIAL |
| `texto_integral` | texto | Página do texto integral no site do Senado. | https://www25.senado.leg.br/web/atividade/pronunciamentos/-/p/texto/452027 |
| `texto_integral_txt` | texto | Texto integral em texto puro, na API (o de `senado.discursos_texto()`). | https://legis.senado.leg.br/dadosabertos/discurso/texto-integral/452027 |
| `url_texto_binario` | texto | Texto integral em arquivo, na API. | https://legis.senado.leg.br/dadosabertos/discurso/texto-binario/452027 |
| `publicacoes` | lista de objetos | Publicações no diário: tipo, data, fonte, páginas e endereço. | [{'TipoPublicacao': 'PUB', 'DataPublicacao': '2019-03-30', 'SiglaFonte': 'DSF', 'FontePublicacao': 'Diário do Senado Federal', 'PaginaInicial': '58', 'PaginaFinal': '60', 'UrlDiario': 'http://legis.senado.leg.br/diarios/BuscaDiario?tipDiario=1&datDiario=30/03/2019&paginaDireta=58'}] |
| `apartes` | lista de textos | Nomes de quem aparteou o pronunciamento. | ['Paulo Paim'] |
| `codigo_sessao` | inteiro | Código da sessão. | 90849 |
| `codigo_sessao_legislativa` | inteiro | Código da sessão legislativa. | 858 |
| `sigla_casa` | texto | Casa da sessão: SF (Senado) ou CN (Congresso). | SF |
| `tipo_sessao` | texto | Sigla do tipo de sessão. | NDL |
| `descricao_sessao` | texto | Tipo de sessão, por extenso. | Sessão Não Deliberativa |
| `numero_sessao` | inteiro | Número da sessão. | 38 |
| `data_sessao` | texto | Dia da sessão (YYYY-MM-DD). | 2019-03-29 |
| `hora_inicio` | texto | Hora de início da sessão. | 09:00:00 |

## `senado.discursos_arquivo()`

Schema: `OutputSenadoDiscursosArquivo`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_pronunciamento` | inteiro | Pronunciamento pedido em `codigo_pronunciamento`. | 510287 |
| `formato` | texto ou nulo | Formato do arquivo, visto no conteúdo: em geral `docx` ou `rtf` (a API chama todos de `.rtf`); também `doc`, `pdf` ou `zip`. Nulo sem o arquivo ou em outro formato. | docx |
| `conteudo` | bytes ou nulo | O arquivo inteiro, em bytes; nulo quando a API responde 404 (sem o texto). | b'{\\rtf1' |

## `senado.discursos_texto()`

Schema: `OutputSenadoDiscursosTexto`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_pronunciamento` | inteiro | Pronunciamento pedido em `codigo_pronunciamento`. | 510287 |
| `texto` | texto ou nulo | Texto integral, como a API o manda; nulo quando a API responde 404 (sem texto puro). | Primeiro homenageado, Rafael Cervone. |

## `senado.distribuicao_autoria()`

Schema: `OutputSenadoDistribuicaoAutoria`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sigla_comissao` | texto ou nulo | Comissão pedida em `sigla_comissao`, em maiúsculas, ou nulo. | CCJ |
| `id_senador` | inteiro ou nulo | Senador pedido em `id_senador`, ou nulo. | 5012 |
| `sigla` | texto | Sigla da comissão. | CCJ |
| `comissao` | texto | Nome da comissão. | Comissão de Constituição, Justiça e Cidadania |
| `codigo` | inteiro | Código do senador. | 5012 |
| `nome` | texto | Nome parlamentar do senador. | Randolfe Rodrigues |
| `sigla_partido` | texto ou nulo | Partido do senador. | PT |
| `uf` | texto ou nulo | UF do senador. | AP |
| `url` | texto ou nulo | Página do parlamentar no portal do Senado. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/5012 |
| `foto` | texto ou nulo | Foto oficial do parlamentar. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5012.jpg |
| `quantidade` | inteiro | Processos de autoria do senador em tramitação na comissão. | 4 |

## `senado.distribuicao_relatoria()`

Schema: `OutputSenadoDistribuicaoRelatoria`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sigla_comissao` | texto | Comissão pedida em `sigla_comissao`, em maiúsculas. | CCDD |
| `comissao` | texto | Nome da comissão. | Comissão de Comunicação e Direito Digital |
| `codigo_parlamentar` | inteiro | Código do senador relator. | 5953 |
| `parlamentar` | texto | Senador relator, com o tratamento. | Senador Fabiano Contarato |
| `partido` | texto ou nulo | Partido do senador. | PT |
| `uf` | lista de textos ou nulo | UF do senador, que a API repete numa lista de duas. | ['ES', 'ES'] |
| `quantidade` | inteiro | Processos da comissão relatados pelo senador que estão hoje na unidade da linha. | 2 |
| `sigla_unidade_tramitacao_atual` | texto ou nulo | Unidade em que os processos estão hoje; às vezes vazia. | PLEN |
| `unidade_tramitacao_atual` | texto ou nulo | Nome da unidade. | Plenário do Senado Federal |
| `url` | texto ou nulo | Página do parlamentar no portal do Senado. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/5953 |
| `foto` | texto ou nulo | Foto oficial do parlamentar. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5953.jpg |

## `senado.documentos()`

Schema: `OutputSenadoDocumentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_processo` | inteiro ou nulo | Processo pedido em `id_processo`; nulo na busca sem ele. | 8294609 |
| `id` | inteiro | Documento. | 9855760 |
| `identificacao` | texto ou nulo | Identificação do documento. | Ofício - SF243864240692 |
| `sigla_tipo` | texto | Sigla do tipo do documento. | REQUERIMENTO |
| `descricao_tipo` | texto | Tipo do documento. | Requerimento |
| `descricao` | texto ou nulo | Descrição. | Apoio a emenda parlamentar |
| `data_documento` | texto ou nulo | Data do documento. | 2024-11-27 |
| `data_recebimento` | texto | Recebimento, que o período filtra. | 2024-11-26 |
| `autoria` | texto ou nulo | Autoria, resumida. | Senador Alan Rick (UNIÃO/AC) |
| `autores` | lista de objetos ou nulo | Autores. | [{'autor': 'Senado Federal', 'cargo': None, 'casaEnte': 'SF', 'codigoParlamentar': None, 'descricaoTipo': 'Senado Federal', 'idEnte': 1, 'nomeEnte': 'Senado Federal', 'ordem': 1, 'outrosAutoresNaoInformados': 'Não', 'partido': None, 'sexo': None, 'siglaCargo': None, 'siglaEnte': 'SF', 'siglaPartido': None, 'siglaTipo': 'SENADO', 'uf': None}] |
| `apresentado_nos_processos` | lista de objetos ou nulo | Processos em que o documento foi apresentado. | [{'id': 8655193, 'identificacao': 'OFS 5/2024', 'papelNoProcesso': None, 'tramitando': 'Não'}] |
| `id_ente_recebedor` | inteiro ou nulo | Ente que recebeu o documento. | 55296 |
| `sigla_ente_recebedor` | texto ou nulo | Sigla do ente recebedor. | SLCN |
| `nome_ente_recebedor` | texto ou nulo | Ente recebedor. | Secretaria Legislativa do Congresso Nacional |
| `casa_ente_recebedor` | texto ou nulo | Casa do ente recebedor. | SF |
| `casa_recebedora` | texto ou nulo | Casa recebedora. | CN |
| `codigo_colegiado_recebedor` | inteiro ou nulo | Colegiado recebedor. | 1616 |
| `sigla_colegiado_recebedor` | texto ou nulo | Sigla do colegiado recebedor. | CCJ |
| `nome_colegiado_recebedor` | texto ou nulo | Colegiado recebedor. | Mesa Diretora do Congresso Nacional |
| `url_documento` | texto | Documento, em PDF. | https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/c325ff8f-833d-4eb8-8d32-9ca7a7ed0554 |

## `senado.emendas()`

Schema: `OutputSenadoEmendas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Emenda. | 9838040 |
| `id_processo` | inteiro | Processo emendado. | 8617321 |
| `identificacao` | texto | Identificação da emenda. | EMENDA 4 PLEN - PL 182/2024 |
| `numero` | texto | Número da emenda, como texto. | 4 |
| `tipo` | texto | Tipo da emenda. | EMENDA_PARCIAL |
| `turno_apresentacao` | texto | Turno de apresentação. | NORMAL |
| `data_apresentacao` | texto | Apresentação, que o período filtra. | 2024-11-04 |
| `autoria` | texto | Autoria. | Senador Alan Rick (UNIÃO/AC) |
| `casa` | texto | Casa. | SF |
| `codigo_colegiado` | inteiro | Colegiado em que a emenda foi apresentada. | 1998 |
| `sigla_colegiado` | texto | Sigla do colegiado. | CCJ |
| `nome_colegiado` | texto | Colegiado. | Plenário do Senado Federal |
| `id_documento_emenda` | inteiro | Documento da emenda (o `id` de `senado.documentos()`). | 9838038 |
| `descricao_documento_emenda` | texto ou nulo | Descrição do documento. | Emenda  ao PL 182/2024 - Setores Estratégicos |
| `url_documento_emenda` | texto | Documento da emenda, em PDF. | https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/c96657a0-9e1c-4513-aa78-0d254900a395 |
| `id_ci_emenda` | inteiro | Identificador interno da emenda. | 7588221 |
| `id_ci_emendado` | inteiro | Identificador interno do texto emendado. | 7558203 |
| `decisoes` | lista de objetos ou nulo | Decisões sobre a emenda. | [{'casa': 'SF', 'codigoColegiado': 40, 'data': '2025-10-29', 'descricaoTipo': 'Aprovada', 'idTipo': 1, 'nomeColegiado': 'Comissão de Assuntos Sociais', 'siglaColegiado': 'CAS'}] |
| `subemendas` | lista de objetos ou nulo | Subemendas. | [{'autoria': 'Comissão de Assuntos Sociais, Senadora Leila Barros (PDT/DF)', 'casa': 'SF', 'codigoColegiado': 40, 'dataApresentacao': '2025-10-29', 'decisoes': [{'casa': 'SF', 'codigoColegiado': 40, 'data': '2025-10-29', 'descricaoTipo': 'Aprovada', 'idTipo': 1, 'nomeColegiado': 'Comissão de Assuntos Sociais', 'siglaColegiado': 'CAS'}], 'descricaoDocumentoEmenda': None, 'id': 10088672, 'idCiEmenda': 7633398, 'idCiEmendado': 7587791, 'idDocumentoEmenda': 10088507, 'idProcesso': 8565454, 'identificacao': 'SUBEMENDA 1 / CAS - EMENDA 2 / CDH - PL 4974/2023', 'nomeColegiado': 'Comissão de Assuntos Sociais', 'numero': '1', 'siglaColegiado': 'CAS', 'subemendas': None, 'tipo': 'SUBEMENDA', 'turnoApresentacao': 'NORMAL', 'urlDocumentoEmenda': None}] |

## `senado.empresas_contratadas()`

Schema: `OutputSenadoEmpresasContratadas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Código da empresa. | 1401 |
| `nome` | texto | Nome da empresa. | ZURICH MINAS BRASIL S.A. |
| `cpf_cnpj` | texto ou nulo | CNPJ da empresa, ou o CPF com os dígitos do meio ocultos pela API (`123.***.***-45`). A empresa estrangeira pode não ter. | 17.197.385/0001-21 |
| `contratos` | lista de objetos ou nulo | Contratos e atas da empresa, de qualquer situação, com os campos de `senado.contratos()` e o mesmo `id`; as notas de `senado.notas_empenho()` ficam de fora. Nulo no CSV. | [] |

## `senado.escritorios_apoio()`

Schema: `OutputSenadoEscritoriosApoio`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `parlamentar_nome` | texto | Nome do senador. | ALAN RICK |
| `parlamentar_estado` | texto ou nulo | UF do senador. | AC |
| `setor_nome` | texto | Nome do escritório. | Escritório de Apoio nº 1 do Senador Alan Rick |
| `setor_endereco` | texto ou nulo | Endereço do escritório. | RIO BRANCO. |
| `setor_telefone` | texto ou nulo | Telefone do escritório. | (79) 3303-4349 |

## `senado.estagiarios()`

Schema: `OutputSenadoEstagiarios`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `curso` | texto | Curso. | Processos Gerenciais |
| `sigla_orgao` | texto | Sigla da unidade do estágio. | NGCTI |
| `nome_orgao` | texto | Unidade do estágio. | NÚCLEO DE GESTÃO DE CONTRATOS DE TECNOLOGIA DA INFORMAÇÃO |

## `senado.gabinetes()`

Schema: `OutputSenadoGabinetes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro ou nulo | Senador pedido em `id_senador`; nulo na lista completa. | 5012 |
| `codigo_parlamentar` | inteiro | Código do senador, o `id_senador` das tabelas por senador. | 5672 |
| `nome_parlamentar` | texto | Nome parlamentar, em maiúsculas. | ALAN RICK |
| `titular_suplente` | texto ou nulo | Se é o titular do mandato ou qual suplente. | Titular |
| `uf` | texto ou nulo | UF que o senador representa. | AC |
| `partido` | texto ou nulo | Partido atual. | REPUBLICANOS |
| `endereco` | texto ou nulo | Endereço do gabinete no Senado, com os espaços repetidos que a API manda. | SENADO FEDERAL ANEXO 2   ALA TEOTÔNIO VILELA GABINETE 05 |
| `telefones` | texto ou nulo | Telefones do gabinete, separados por ponto e vírgula. | (61)3303-9011; (61)3303-9014 |
| `fax` | texto ou nulo | Fax do gabinete; `-` se não há. | - |
| `data_nascimento` | texto ou nulo | Data de nascimento (DD/MM/AAAA). | 23/10/1976 |
| `email` | texto ou nulo | E-mail do gabinete. | sen.alanrick@senado.leg.br |
| `chefe_gabinete` | texto ou nulo | Nome do chefe de gabinete. | Maria Janete Sousa Dos Santos |
| `aniversario` | texto ou nulo | Dia e mês do aniversário. | 23/out |
| `mandato` | texto ou nulo | Anos de início e de fim do mandato. | 2023 / 2031 |
| `link_self` | texto ou nulo | Endereço do senador nesta API; só com `formato="hal"`. | https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/5672 |
| `link_recursos_utilizados` | texto ou nulo | Endereço dos recursos utilizados no ano corrente (os de `senado.recursos_utilizados()`); só com `formato="hal"`. | https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/5672/recursos-utilizados?ano=2026&formato=json |
| `link_perfil_legis` | texto ou nulo | Endereço do senador na API legislativa; só com `formato="hal"`. | https://legis.senado.leg.br/dadosabertos/senador/5672 |
| `link_discursos` | texto ou nulo | Endereço dos discursos na API legislativa; só com `formato="hal"`. | https://legis.senado.leg.br/dadosabertos/senador/5672/discursos |
| `link_comissoes` | texto ou nulo | Endereço das comissões na API legislativa; só com `formato="hal"`. | https://legis.senado.leg.br/dadosabertos/senador/5672/comissoes |
| `link_mandatos` | texto ou nulo | Endereço dos mandatos na API legislativa; só com `formato="hal"`. | https://legis.senado.leg.br/dadosabertos/senador/5672/mandatos |
| `link_filiacoes` | texto ou nulo | Endereço das filiações partidárias na API legislativa; só com `formato="hal"`. | https://legis.senado.leg.br/dadosabertos/senador/5672/filiacoes |
| `link_cargos` | texto ou nulo | Endereço dos cargos na API legislativa; só com `formato="hal"`. | https://legis.senado.leg.br/dadosabertos/senador/5672/cargos |

## `senado.horas_extras()`

Schema: `OutputSenadoHorasExtras`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sequencial` | inteiro | Código do servidor, o `sequencial` do cadastro de servidores (e não o da folha). | 3633225 |
| `nome` | texto | Nome do servidor. | SERVIDOR 1 |
| `valor_total` | número ou nulo | Valor pago pelas horas do mês de prestação, em reais; negativo quando é acerto. | 1331.12 |
| `mes_ano_prestacao` | texto | Mês em que as horas foram feitas (MM/AAAA). | 10/2026 |
| `mes_ano_pagamento` | texto | Mês do pagamento, o pedido (MM/AAAA). | 11/2026 |
| `horas_extras` | lista de objetos | As horas de cada dia: `dia` (DD/MM/AAAA), `quantidade` (`02h00`) e `setor_prestacao` (`sigla`, `nome`). | [{'dia': '15/10/2026', 'quantidade': '02h00', 'setor_prestacao': {'sigla': 'GSVENEZI', 'nome': 'Gabinete do Senador Veneziano Vital do Rêgo'}}] |

## `senado.legislacao()`

Schema: `OutputSenado`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `titulo` | texto | Tipo, número e data da norma e, entre parênteses, a versão do texto. | Decreto nº 10.558 de 03/12/2020 (Publicação Original) |
| `link_norma` | texto | Endereço do texto da norma nessa versão. | https://legis.senado.leg.br/norma/32956034/publicacao/32957954 |
| `link_detalhes` | texto ou nulo | Endereço da ficha da norma, ou nulo quando o resultado não traz o botão da ficha. | https://legis.senado.leg.br/norma/32956034 |
| `ementa` | texto ou nulo | Ementa da norma, inteira (a página a mostra cortada quando é longa). | Institui o Comitê Interministerial de Doenças Raras. |
| `data_norma` | texto ou nulo | Data da norma, em DD/MM/AAAA. | 03/12/2020 |
| `trecho` | texto ou nulo | Trecho do texto da norma que a busca mostra, em geral em volta do termo pesquisado. | Institui o Comitê Interministerial de Doenças Raras. |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `senado.legislaturas()`

Schema: `OutputSenadoLegislaturas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `numero_legislatura` | inteiro | Número da legislatura. | 57 |
| `data_inicio` | texto ou nulo | Início da legislatura (AAAA-MM-DD). | 2023-02-01 |
| `data_fim` | texto ou nulo | Fim da legislatura (AAAA-MM-DD). | 2027-01-31 |
| `data_eleicao` | texto ou nulo | Dia da eleição (AAAA-MM-DD). | 2022-10-02 |
| `sessoes_legislativas` | lista de objetos | Sessões legislativas (preparatórias, ordinárias, extraordinárias), com o início e o fim. | [{'NumeroSessaoLegislativa': '1', 'TipoSessaoLegislativa': 'Ordinária', 'DataInicio': '2023-02-02', 'DataFim': '2023-12-22'}] |
| `data` | texto ou nulo | Dia pedido em `data` (AAAA-MM-DD). | 2024-12-19 |

## `senado.licitacoes()`

Schema: `OutputSenadoLicitacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Código da licitação. | 202 |
| `numero` | texto | Número e ano, por modalidade. | 16/2018 |
| `objeto` | texto | Objeto. | Contratação de empresa especializada para prestação de serviços de instalação e reparação |
| `abertura` | texto | Dia da abertura (AAAA-MM-DD). | 2018-03-06 |
| `situacao` | texto ou nulo | Situação; nula em mais da metade das licitações. | HOMOLOGADA |
| `edital` | texto | Endereço do edital. | https://www6g.senado.gov.br/transparencia/licitacoes-e-contratos/licitacoes/202/edital |
| `detalhamentos` | lista de objetos ou nulo | Avisos e documentos da licitação (`tipo`, `criacao`, `descricao`, `link`), cada um com uma cópia da licitação em `licitacao`. Nulo no CSV. | [] |
| `modalidade` | texto | Modalidade. | Pregão |
| `registro_preco` | booleano | Se é para registro de preços. | True |
| `orgao_origem` | texto | Órgão que licitou. | Senado Federal |

## `senado.licitacoes_convocacoes()`

Schema: `OutputSenadoLicitacoesConvocacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Código da convocação. | 7 |
| `tipo` | texto | Tipo de convocação. | Chamamento Público |
| `numero` | texto | Número e ano. | 4/2025 |
| `objeto` | texto | Objeto. | REFORMAS PREDIAIS no Senado Federal. |
| `data_convocacao` | texto | Dia da convocação (DD/MM/AAAA). | 03/12/2025 |
| `links` | lista de objetos | Endereços no portal da transparência (`rel`, o que é, e `href`): a página e o edital. | [{'rel': 'edital', 'href': 'https://www6g.senado.leg.br/transparencia/licitacoes-e-contratos/sadcon/convocacoes-publicas/7/edital'}] |

## `senado.licitacoes_credenciamentos()`

Schema: `OutputSenadoLicitacoesCredenciamentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Código do credenciamento. | 41 |
| `numero` | texto | Número e ano. | 0001/2026 |
| `situacao` | texto | Situação. | EM ANDAMENTO |
| `objeto` | texto | Objeto. | Credenciamento, a qualquer tempo |
| `data_credenciamento` | texto | Dia do credenciamento (DD/MM/AAAA). | 24/06/2026 |
| `retificado` | booleano | Se o edital foi retificado. | False |
| `links` | lista de objetos | Endereços no portal da transparência (`rel`, o que é, e `href`): a página e o edital. | [{'rel': 'edital', 'href': 'https://www6g.senado.leg.br/transparencia/licitacoes-e-contratos/sadcon/credenciamentos/41/edital'}] |

## `senado.licitacoes_detalhamentos()`

Schema: `OutputSenadoLicitacoesDetalhamentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_licitacao` | inteiro ou nulo | Licitação pedida em `id_licitacao`. | 202 |
| `id_detalhamento` | texto ou nulo | Detalhamento pedido em `id_detalhamento`, como `<licitação>/<detalhamento>`. | 202/322 |
| `id` | inteiro | Código do detalhamento. | 322 |
| `licitacao_id` | inteiro ou nulo | Código da licitação. O CSV não o traz. | 202 |
| `licitacao_numero` | texto | Número e ano da licitação. | 16/2018 |
| `licitacao_objeto` | texto ou nulo | Objeto da licitação. O CSV não o traz. | serviços de instalação e reparação de redes telefônicas |
| `licitacao_abertura` | texto ou nulo | Data de abertura, em YYYY-MM-DD. O CSV não a traz. | 2018-03-06 |
| `licitacao_situacao` | texto ou nulo | Situação da licitação. O CSV não a traz. | HOMOLOGADA |
| `licitacao_edital` | texto ou nulo | Endereço do edital. O CSV não o traz. | https://www6g.senado.gov.br/transparencia/licitacoes-e-contratos/licitacoes/202/edital |
| `licitacao_modalidade` | texto ou nulo | Modalidade da licitação. O CSV não a traz. | Pregão |
| `licitacao_registro_preco` | booleano ou nulo | Se a licitação é para registro de preços. O CSV não o diz. | False |
| `licitacao_orgao_origem` | texto ou nulo | Órgão que fez a licitação. O CSV não o traz. | Senado Federal |
| `tipo` | texto | Comunicado, Ata ou Esclarecimento. | Comunicado |
| `criacao` | texto ou nulo | Data da publicação, em YYYY-MM-DD. | 2018-03-06 |
| `descricao` | texto ou nulo | Descrição do documento; nula em parte deles. | 4ª Análise de Planilha - CONTATO ENGENHARIA |
| `link` | texto ou nulo | Endereço do documento. | https://www6g.senado.gov.br/transparencia/licitacoes-e-contratos/licitacoes/202/detalhamento/322 |

## `senado.liderancas()`

Schema: `OutputSenadoLiderancas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro | Código da designação. | 2269 |
| `casa` | texto | Casa da liderança: SF, CD ou CN. | SF |
| `sigla_tipo_lideranca` | texto | Tipo de liderança (L, líder; V, vice-líder...). | L |
| `descricao_tipo_lideranca` | texto | Descrição do tipo de liderança. | Líder do Senado Federal |
| `id_tipo_unidade_lideranca` | inteiro | Código do tipo de unidade de liderança. | 1 |
| `sigla_tipo_unidade_lideranca` | texto | Tipo de unidade (P, partido; B, bloco; G, governo...). | P |
| `descricao_tipo_unidade_lideranca` | texto | Descrição da unidade de liderança. | Liderança de Partido no Senado Federal |
| `codigo_parlamentar` | inteiro | Código do parlamentar na base do Senado, também para deputados (nos senadores, o `codigo_parlamentar`). | 5012 |
| `codigo_deputado` | inteiro ou nulo | Código do parlamentar na Câmara (o `id` das tabelas de deputados), se tiver. | 160509 |
| `nome_parlamentar` | texto | Nome parlamentar. | Randolfe Rodrigues |
| `forma_tratamento_parlamentar` | texto | Senador, Senadora, Deputado ou Deputada. | Deputado |
| `uf` | texto ou nulo | UF do parlamentar. | AP |
| `codigo_partido_filiacao` | inteiro ou nulo | Partido de filiação do parlamentar (código na base do Senado). | 557 |
| `sigla_partido_filiacao` | texto ou nulo | Sigla do partido de filiação. | PSD |
| `nome_partido_filiacao` | texto ou nulo | Nome do partido de filiação. | Partido Social Democrático |
| `numero_ordem_vice_lider` | inteiro ou nulo | Ordem do vice-líder; nulo no líder. | 3 |
| `codigo_partido` | inteiro ou nulo | Partido liderado, na liderança de partido. | 557 |
| `sigla_partido` | texto ou nulo | Sigla do partido liderado. | PSD |
| `nome_partido` | texto ou nulo | Nome do partido liderado. | Partido Social Democrático |
| `codigo_bloco` | inteiro ou nulo | Bloco liderado, na liderança de bloco (o `codigo_bloco` dos blocos). | 274 |
| `sigla_bloco` | texto ou nulo | Sigla do bloco liderado. | Bloco |
| `nome_bloco` | texto ou nulo | Nome do bloco liderado. | Bloco Parlamentar Vanguarda |
| `data_designacao` | texto | Designação (YYYY-MM-DD). | 2011-12-21 |
| `data_termino` | texto ou nulo | Fim da liderança (YYYY-MM-DD); nulo na vigente. | 2015-01-31 |
| `observacoes` | lista de objetos ou nulo | Observações da designação; nula sem observação. | [{'codigo': 5442, 'observacao': 'Conforme Of 5/2023 LidGovCN'}] |

## `senado.menores_aprendizes()`

Schema: `OutputSenadoMenoresAprendizes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome` | texto | Nome do aprendiz. | PESSOA FICTÍCIA 1 |
| `cpf` | texto ou nulo | CPF, com os dígitos do meio ocultos pela API. | 000\*\*\*\*\*\*00 |
| `situacao` | texto | Situação do aprendiz. | Ativo |
| `fornecedor` | texto ou nulo | Entidade que contrata o aprendiz. | INSPETORIA SÃO JOÃO BOSCO - CENTRO SALESIANO DO MENOR - CESAM. |
| `orgao_sigla` | texto ou nulo | Sigla do setor em que ele trabalha. | SEMAIN |
| `orgao_nome` | texto ou nulo | Nome do setor em que ele trabalha. | SERVIÇO DE MANUTENÇÃO INDUSTRIAL |

## `senado.mesa_congresso()`

Schema: `OutputSenadoMesaCongresso`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_colegiado` | inteiro | Código da mesa do Congresso, como o `codigo` de `senado.comissoes()`. | 1616 |
| `nome_colegiado` | texto | Nome da mesa do Congresso. | Mesa Diretora do Congresso Nacional |
| `sigla_colegiado` | texto | Sigla da mesa do Congresso. | Mesa |
| `quantidades_membros_titulares` | inteiro | Número de membros da mesa do Congresso. | 7 |
| `quantidades_membros_senadores_titulares` | inteiro | Número de senadores na mesa do Congresso. | 4 |
| `quantidades_membros_deputados_titulares` | inteiro | Número de deputados na mesa do Congresso. | 3 |
| `tipo_colegiado_codigo_tipo` | inteiro | Código do tipo de colegiado da mesa do Congresso. | 111 |
| `tipo_colegiado_sigla_casa` | texto | Casa da mesa do Congresso (CN). | CN |
| `tipo_colegiado_tipo_colegiado` | texto | Tipo de colegiado da mesa do Congresso, por extenso. | Mesa |
| `cargos` | lista de objetos | Cargos da mesa do Congresso, com o parlamentar de cada um. | [{'TipoCargo': '2º SECRETÁRIO', 'CodigoCargo': '7', 'NomeParlamentar': 'Senador Confúcio Moura', 'CodigoParlamentar': '475', 'Bancada': '(MDB-RO)'}] |
| `membros_bloco_sf` | lista de objetos | Senadores da mesa do Congresso: um item por vaga, com o membro em `Membros_sf`. | [{'NumeroMembros': '1', 'Membros_sf': [{'ProprietarioVaga': '2º Secretário', 'NomeParlamentar': 'Senador Confúcio Moura', 'CodigoParlamentar': '475', 'SiglaUf': 'RO', 'Partido': 'MDB', 'Ramais': '2470 / 2163', 'TipoVaga': 'Titular', 'NumeroOrdem': '1', 'OrigemParlamentar': 'Senado'}]}] |
| `membros_bloco_cd` | lista de objetos | Deputados da mesa do Congresso: um item por vaga, com o membro em `Membros_cd`. | [{'NumeroMembros': '1', 'Membros_cd': [{'ProprietarioVaga': '1º Secretário', 'NomeParlamentar': 'Deputado Carlos Veras', 'CodigoParlamentar': '6131', 'CodigoDeputadoNaCamara': '204426', 'SiglaUf': 'PE', 'Partido': 'PT', 'Ramais': '5870', 'TipoVaga': 'Titular', 'NumeroOrdem': '1', 'OrigemParlamentar': 'Câmara'}]}] |

## `senado.mesa_senado()`

Schema: `OutputSenadoMesaSenado`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_colegiado` | inteiro | Código da mesa do Senado, como o `codigo` de `senado.comissoes()`. | 2015 |
| `nome_colegiado` | texto | Nome da mesa do Senado. | COMISSÃO DIRETORA DO SENADO FEDERAL |
| `sigla_colegiado` | texto | Sigla da mesa do Senado. | CDIR |
| `data_inicio` | texto | Início da mesa do Senado (YYYY-MM-DD). | 1900-01-01 |
| `titulares` | inteiro | Número de titulares da mesa do Senado. | 7 |
| `suplentes` | inteiro | Número de suplentes da mesa do Senado. | 4 |
| `sigla_casa` | texto | Casa da mesa (SF). | SF |
| `codigo_tipo_colegiado` | inteiro | Código do tipo de colegiado da mesa do Senado. | 109 |
| `descricao_tipo_colegiado` | texto | Tipo de colegiado da mesa do Senado, por extenso. | Mesa |
| `cargos` | lista de objetos | Cargos da mesa do Senado: o nome do cargo em `Cargo` (uma lista de textos) e o código do senador em `Http`. | [{'Cargo': ['1º SUPLENTE'], 'NomeParlamentar': 'Senador Chico Rodrigues', 'Bancada': '(PSB-RR)', 'Http': '470', 'NumeroOrdemImpressao': '8', 'Origem': 'P'}] |

## `senado.normas()`

Schema: `OutputSenadoNormas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Código da norma; é o que `senado.normas_detalhes()` recebe em `codigo`. | 33382036 |
| `tipo` | texto | Tipo da norma, com o sufixo da numeração quando há (`LEI-n`, `MPV-ss`; `AILEI` sem). | LEI-n |
| `descricao` | texto | Nome do tipo. | Lei Numerada |
| `numero` | inteiro ou nulo | Número; nulo na norma sem número. | 14133 |
| `sequencia` | inteiro ou nulo | Sequencial da assinatura no dia, na norma sem número. | 0 |
| `norma` | texto | Identificação: tipo, número e dia da assinatura. | LEI-14133-2021-04-01 |
| `norma_nome` | texto | Nome da norma. | Lei nº 14.133 de 01/04/2021 |
| `ementa` | texto ou nulo | Ementa. | Lei de Licitações e Contratos Administrativos. |
| `dataassinatura` | texto | Dia da assinatura (DD/MM/AAAA). | 01/04/2021 |
| `apelido` | texto ou nulo | Identificação seguida dos apelidos da norma, separados por vírgula. | LEI-14133-2021-04-01 , Lei de Licitações e Contratos (2021) |
| `anoassinatura` | inteiro | Ano da assinatura. | 2021 |

## `senado.normas_detalhes()`

Schema: `OutputSenadoNormasDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro ou nulo | Código pedido em `codigo`, ou nulo. | 35577651 |
| `urn` | texto ou nulo | URN pedida em `urn`, ou nula. | urn:lex:br:federal:lei:2024-12-30;15082 |
| `identificacao` | texto ou nulo | Identificação pedida em `identificacao`, ou nula. | LEI/14133/2021 |
| `id` | inteiro | Código da norma; é o que `senado.normas_detalhes()` recebe em `codigo`. | 33382036 |
| `tipo` | texto | Tipo da norma, com o sufixo da numeração quando há (`LEI-n`, `MPV-ss`; `AILEI` sem). | LEI-n |
| `descricao` | texto | Nome do tipo. | Lei Numerada |
| `numero` | inteiro ou nulo | Número; nulo na norma sem número. | 14133 |
| `sequencia` | inteiro ou nulo | Sequencial da assinatura no dia, na norma sem número. | 0 |
| `norma` | texto | Identificação: tipo, número e dia da assinatura. | LEI-14133-2021-04-01 |
| `norma_nome` | texto | Nome da norma. | Lei nº 14.133 de 01/04/2021 |
| `ementa` | texto ou nulo | Ementa. | Lei de Licitações e Contratos Administrativos. |
| `dataassinatura` | texto | Dia da assinatura (DD/MM/AAAA). | 01/04/2021 |
| `apelido` | texto ou nulo | Identificação seguida dos apelidos da norma, separados por vírgula. | LEI-14133-2021-04-01 , Lei de Licitações e Contratos (2021) |
| `url_documento` | texto ou nulo | Página da norma no normas.leg.br; na norma sem URN (os atos internacionais), termina em `urn=`. | https://normas.leg.br/?urn=urn:lex:br:federal:lei:2021-04-01;14133 |
| `observacao` | texto ou nulo | Observação sobre a norma. | 1 - A LEI 7209, DOU DE 13/07/84, ALTERA, RENUMERA E DÁ NOVA |
| `publicacoes` | lista de objetos | Publicações da norma (original, retificação, veto), com fonte, página e link. | [{'id': '39869806', 'tipo': 'ATMVACD', 'dispositivo': 'Compilação Monovigente na CD  ', 'idBinario': '39870011', 'mime': 'application/msword', 'temTexto': 'S', 'dataAtualizacao': '2026-09-25T11:32:08Z'}] |
| `vides` | lista de objetos | Normas posteriores que alteram, regulamentam ou vetam esta, com os dispositivos. Os itens trazem os campos como a API os escreve, e as listas de dentro (`itens`, `refs`) são sempre listas. | [{'codnormaposterior': '528327', 'datAssinatura': '08/05/1941', 'nomeNormaPosterior': 'Decreto-Lei nº 3.240 de 08/05/1941', 'pagina': '9160', 'coluna': '1', 'edicao': '36414254', 'tipoEdicao': '750', 'datapub': '10/05/1941', 'nomePub': 'Publicação Original   [Diário Oficial da União  de 10/05/1941] (p. 9160, col. 1)', 'comentario': 'Declaração de Legislação Correlata', 'itens': [{'dispositivo': 'Art. 312 ', 'comentario': 'Dispositivo Correlato'}]}] |
| `edivs` | lista de objetos | Normas anteriores que esta altera, com os dispositivos. Os itens trazem os campos como a API os escreve, e as listas de dentro (`itens`, `refs`) são sempre listas. | [{'codnormaAnterior': '548259', 'datAssinatura': '07/12/1976', 'nomeNormaAnterior': 'Lei nº 6.383 de 07/12/1976', 'comentario': 'Declaração de Legislação Correlata', 'itens': [{'dispositivo': 'Art. 29 ', 'comentario': 'Dispositivo Correlato'}]}] |
| `disps` | lista de objetos | Dispositivos desta norma que outras normas citam ou alteram. Os itens trazem os campos como a API os escreve, e as listas de dentro (`itens`, `refs`) são sempre listas. | [{'nomeDispositivo': 'Art. 7 [Lei nº 14.133 de 01/04/2021]', 'codItemDocumento': '41718355', 'refs': []}] |
| `catalogo` | lista de textos | Frases de catalogação, termos separados por vírgula. | [' CODIGO PENAL .'] |
| `indexacao` | lista de textos | Frases de indexação, termos separados por vírgula. | [' CODIGO PENAL .'] |
| `classes` | lista de textos | Classes temáticas, níveis separados por ` / `. | ['Jurídico / Direito de Trânsito'] |
| `data_atualizacao` | texto ou nulo | Última atualização (ISO 8601). | 2025-11-24T18:54:24Z |

## `senado.notas_taquigraficas()`

Schema: `OutputSenadoNotasTaquigraficas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_sessao` | inteiro ou nulo | Sessão pedida em `id_sessao`, ou nula. | 597365 |
| `id_reuniao` | inteiro ou nulo | Reunião pedida em `id_reuniao`, ou nula. | 15066 |
| `data` | texto | Data e hora do encontro (ISO 8601). | 2026-11-04T14:30:00-03:00 |
| `encontro_historico` | texto ou nulo | Se é encontro histórico (true ou false). | false |
| `numero` | inteiro ou nulo | Número do encontro. | 1 |
| `dados_sessao_casa` | texto ou nulo | Na sessão plenária (nula na reunião): nome da casa. | SENADO FEDERAL |
| `dados_sessao_codigo` | inteiro ou nulo | Na sessão plenária (nula na reunião): código, o `id_sessao`. | 597365 |
| `dados_sessao_codigo_encontro_anterior` | inteiro ou nulo | Na sessão plenária (nula na reunião): código da sessão que esta continua (0 se nenhuma). | 594175 |
| `dados_sessao_codigo_encontro_continuacao` | inteiro ou nulo | Na sessão plenária (nula na reunião): código da sessão que continua esta (0 se nenhuma). | 0 |
| `dados_sessao_data_encontro_anterior` | texto ou nulo | Na sessão plenária (nula na reunião): data da sessão que esta continua. | 2026-11-11T14:00:00-03:00 |
| `dados_sessao_codigo_situacao` | inteiro ou nulo | Na sessão plenária (nula na reunião): código da situação. | 40 |
| `dados_sessao_data_extenso` | texto ou nulo | Na sessão plenária (nula na reunião): data por extenso. | 12 de novembro de 2026 |
| `dados_sessao_descricao` | texto ou nulo | Na sessão plenária (nula na reunião): tipo da sessão. | Sessão Deliberativa Ordinária |
| `dados_sessao_dia_semana` | texto ou nulo | Na sessão plenária (nula na reunião): dia da semana. | quinta-feira |
| `dados_sessao_hora_extenso` | texto ou nulo | Na sessão plenária (nula na reunião): hora por extenso. | 16 horas |
| `dados_sessao_legislatura` | texto ou nulo | Na sessão plenária (nula na reunião): legislatura. | 57ª LEGISLATURA |
| `dados_sessao_numero_plenario` | inteiro ou nulo | Na sessão plenária (nula na reunião): número da sessão no plenário. | 162 |
| `dados_sessao_sessao_legislativa` | texto ou nulo | Na sessão plenária (nula na reunião): sessão legislativa. | 4ª SESSÃO LEGISLATIVA ORDINÁRIA |
| `dados_sessao_sigla_casa` | texto ou nulo | Na sessão plenária (nula na reunião): SF ou CN. | SF |
| `dados_sessao_sigla_tipo` | texto ou nulo | Na sessão plenária (nula na reunião): sigla do tipo da sessão. | DOR |
| `dados_reuniao_nomes_comissoes` | texto ou nulo | Na reunião de comissão (nula na sessão): nome das comissões. | Comissão Mista da Medida Provisória n° 1379, de 2026 |
| `dados_reuniao_numero_com` | inteiro ou nulo | Na reunião de comissão (nula na sessão): número da reunião no sistema dos taquígrafos. | 503 |
| `dados_reuniao_siglas_comissoes` | texto ou nulo | Na reunião de comissão (nula na sessão): sigla das comissões. | CMMPV 1379/2026 |
| `codigo` | inteiro | Código do quarto. | 3813373 |
| `data_inicio` | texto ou nulo | Início do quarto (ISO 8601). | 2026-11-04T14:54:00-03:00 |
| `data_fim` | texto ou nulo | Fim do quarto (ISO 8601). | 2026-11-04T14:58:00-03:00 |
| `sequencia` | inteiro ou nulo | Ordem do quarto no encontro. | 7 |
| `etapa` | inteiro ou nulo | Código da etapa da revisão do quarto. | 3 |
| `cod_status_grupo_item` | inteiro ou nulo | Código da situação do quarto. | 3 |
| `texto` | texto ou nulo | Texto do quarto, com a identificação de quem fala; falta em poucos. | O SR. PRESIDENTE (Randolfe Rodrigues. Bloco/PT - AP. Fala da Presidência.) – Havendo número regimental, declaro aberta a 1ª Reunião da Comissão Mista da Medida Provisória 1.379, de 2026. |
| `link_audio` | texto ou nulo | Endereço do áudio do quarto. | https://legis.senado.leg.br/escriba-servicosweb/sessao/audio?d=12&np=162&sc=SF&dt=20261112&hiq=174000 |
| `itens` | lista de objetos | Falas e marcações do quarto, em ordem: tipo, orador (código, nome, papel e, na sessão, partido e UF), como a API as escreve. | [{'codigo': '15386790', 'sequencia': '1', 'tipo': 'Palavra', 'codigoOrador': '1146810', 'nomeOrador': 'Randolfe Rodrigues', 'papelPalavra': 'Presidente', 'inicioEncontro': 'false', 'removerParagrafoInicial': 'false', 'isParagrafoAdicionadoFim': 'true', 'codigoReuniaoComiss': '15014', 'orador': None}] |

## `senado.orcamento_lotes()`

Schema: `OutputSenadoOrcamentoLotes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sigla_tipo_pl_orcamento` | texto | Tipo do projeto: LOA, LDO ou PPA. | LOA |
| `descricao_tipo_pl_orcamento` | texto | Nome do tipo do projeto. | Lei Orçamentária Anual |
| `numero_materia` | inteiro | Número do projeto de lei orçamentária. | 29 |
| `ano_materia` | inteiro | Ano do projeto. | 2023 |
| `ano_execucao` | inteiro | Ano em que o orçamento é executado. | 2024 |
| `codigo_autor_orcamento` | inteiro | Código do autor das emendas. | 4290 |
| `nome_autor_orcamento` | texto | Autor: parlamentar, bancada estadual ou comissão. | Abilio Brunini |
| `email_autor_orcamento` | texto ou nulo | E-mail institucional do autor; falta em parte dos lotes. | dep.abiliobrunini@camara.leg.br |
| `indicador_ativo` | texto | Se o autor está ativo (Sim ou Não). | Não |
| `quantidade_emendas` | inteiro | Emendas do lote. | 10 |
| `data_operacao` | texto | Dia da apresentação do lote (AAAA-MM-DD). | 2023-11-29 |

## `senado.orcamento_oficios()`

Schema: `OutputSenadoOrcamentoOficios`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `protocolo` | texto ou nulo | Protocolo pedido em `protocolo`, em maiúsculas, ou nulo. | CD261249149000 |
| `codigo` | inteiro ou nulo | Código pedido em `codigo`, ou nulo. | 1322 |
| `id` | inteiro | Código do ofício. | 9085 |
| `tratamento` | texto | Cargo de quem assina, como escrito no ofício (Deputado(a), Senador(a), Prefeito...). | Deputado(a) |
| `nome` | texto ou nulo | Nome de quem assina. | Igor Timo |
| `numero_protocolo_apresentacao` | texto ou nulo | Protocolo de apresentação; falta em parte dos ofícios. | CD261249149000 |
| `numero_protocolo_retirada` | texto ou nulo | Protocolo de retirada, no ofício retirado. | CD262625147800 |
| `data_inclusao` | texto | Data e hora da inclusão (ISO 8601). | 2026-12-21T18:48:12.000+00:00 |
| `emendas` | lista de objetos | Emendas apoiadas, com número, ano, autor, tipo (como RP8 ou RP9), favorecido (nome e CNPJ), órgão, unidade orçamentária, ação e nota de empenho, como a API as escreve; parte delas só com tipo, favorecido e órgão. | [{'id': 2835, 'numero': '202360110003', 'ano': '2023', 'autor': 'COM. DESENV REGIONAL E TURISMO', 'tipo': 'RP8', 'cnpjFavorecido': '17963083000117', 'nomeFavorecido': 'MUNICIPIO DE ARACUAI', 'codOrgaoUge': 56000, 'nomeOrgaoUge': 'MINISTERIO DAS CIDADES', 'codUnidadeOrcamentaria': 56101, 'nomeUnidadeOrcamentaria': 'MINISTERIO DAS CIDADES', 'acaoOrcamentaria': '00T1', 'notaEmpenho': '175004000012023NE001262'}] |

## `senado.orientacoes()`

Schema: `OutputSenadoOrientacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_votacao_sve` | inteiro | Código da votação no sistema eletrônico de votação. | 10646 |
| `sequencial_votacao` | inteiro | Sequencial da votação (o `sequencial_votacao` de `senado.votacoes()`). | 4199 |
| `descricao_votacao` | texto ou nulo | O que foi votado, ou nulo. | Escolha da Senhora GILDA MOTTA SANTOS NEVES |
| `data_inicio_votacao` | texto | Data e hora de abertura da votação, em ISO 8601 sem fuso. | 2024-12-10T16:39:46 |
| `data_termino_votacao` | texto | Data e hora de encerramento da votação. | 2024-12-10T16:52:13 |
| `sigla_tipo_materia` | texto | Sigla do tipo da matéria votada. | MSF |
| `descricao_materia` | texto | A matéria votada por extenso. | Mensagem nº 32, de 2024 - Gilda Motta Santos Neves (Turquia) |
| `numero_materia` | inteiro | Número da matéria. | 32 |
| `ano_materia` | inteiro | Ano da matéria. | 2024 |
| `dispositivo` | texto ou nulo | Dispositivo destacado em votação separada, ou nulo. | Art. 21 |
| `descricao_sessao` | texto | Descrição da sessão. | Sessão Deliberativa Ordinária, às 14 horas |
| `tipo_sessao` | texto | Tipo da sessão. | Deliberativa Ordinária |
| `numero_sessao` | inteiro | Número da sessão. | 179 |
| `presidente_sessao` | texto | Quem presidia a sessão. | Rodrigo Pacheco |
| `qtd_votos_sim` | inteiro | Votos sim. | 39 |
| `qtd_votos_nao` | inteiro | Votos não. | 1 |
| `qtd_votos_abstencao` | inteiro | Abstenções. | 1 |
| `qtd_obstrucoes` | inteiro | Obstruções. | 0 |
| `quorum_inicial` | inteiro | Quórum na abertura da votação. | 64 |
| `quorum_final` | inteiro | Quórum no encerramento da votação. | 65 |
| `orientacoes_lideranca` | lista de objetos | Um dicionário por liderança que orientou, com `partido` (partido, bloco ou liderança como Governo e Oposição), `voto` (`SIM`, `NÃO`, `LIVRE` ou nulo) e `dataHora`. Vazia quando ninguém orientou. | [{'dataHora': '2024-12-12T14:06:59', 'partido': 'PL', 'voto': 'SIM'}] |
| `votos_parlamentar` | lista de objetos | Um dicionário por senador, com `nomeParlamentar`, `partido`, `uf` e `voto` (`SIM`, `NÃO`, `ABSTENÇÃO`, `SECRETO` na votação secreta). | [{'nomeParlamentar': 'Ivete da Silveira ', 'partido': 'MDB', 'voto': 'SECRETO', 'uf': 'SC'}] |
| `votos_lideranca` | lista de objetos | Votos das lideranças, como a API os manda; vazia em todas as votações vistas. | [] |

## `senado.prazos()`

Schema: `OutputSenadoPrazos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Prazo; o que vale para vários processos sai numa linha por processo. | 7967509 |
| `id_processo` | inteiro | Processo. | 7765027 |
| `id_tipo_prazo` | inteiro | Tipo do prazo. | 41969861 |
| `tipo_prazo` | texto | Tipo do prazo. | Apresentação de Emendas a projeto terminativo em Comissão |
| `sigla_tipo_fase` | texto | Sigla da fase. | E |
| `descricao_tipo_fase` | texto | Fase. | Encerrado |
| `inicio_prazo` | texto | Início, que o período filtra. | 2019-06-21 |
| `fim_prazo` | texto | Fim. | 2019-06-27 |
| `prorrogado` | texto | Se foi prorrogado (Sim ou Não). | Não |
| `fundamento_legal` | texto | Fundamento legal. | Art. 122, II, "c", do RISF |
| `casa` | texto ou nulo | Casa. | SF |
| `codigo_colegiado` | inteiro ou nulo | Colegiado. | 834 |
| `sigla_colegiado` | texto ou nulo | Sigla do colegiado. | CE |
| `nome_colegiado` | texto ou nulo | Colegiado. | Comissão de Direitos Humanos e Legislação Participativa |

## `senado.previsao_aposentadoria()`

Schema: `OutputSenadoPrevisaoAposentadoria`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cargo` | texto | Cargo (a especialidade). | ADVOGADO |
| `categoria` | texto | Categoria do cargo. | ADVOGADO |
| `ano_direito` | inteiro | Ano em que o direito é adquirido; pode ser passado. | 2014 |
| `mes_direito` | inteiro | Mês em que o direito é adquirido. | 2 |
| `quantidade` | inteiro | Quantidade de servidores. | 1 |

## `senado.processos()`

Schema: `OutputSenadoProcessos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Identificador do processo no Senado. | 7879650 |
| `codigo_materia` | inteiro | Código da matéria no sistema anterior do Senado (MATE). | 141263 |
| `identificacao` | texto | Sigla, número e ano do processo. | PL 696/2020 |
| `apelido` | texto ou nulo | Nome pelo qual o processo ficou conhecido, ou nulo. | Marco Legal da Inteligência Artificial |
| `ementa` | texto | Ementa do processo. | Dispõe sobre o uso da telemedicina durante a crise causada pelo coronavírus |
| `tipo_documento` | texto | Tipo do documento que iniciou o processo. | Projeto de Lei Ordinária |
| `tipo_conteudo` | texto | Tipo de conteúdo do documento inicial. | Norma Geral |
| `autoria` | texto | Autor ou autores do processo. | Câmara dos Deputados |
| `objetivo` | texto ou nulo | Papel do Senado no processo (como iniciadora ou revisora), ou nulo. | Revisora |
| `casa_identificadora` | texto | Casa que identifica o processo: `SF` (Senado Federal) ou `CN` (Congresso Nacional). | SF |
| `ente_identificador` | texto | Sigla do ente (casa, comissão ou colegiado) que identifica o processo. | SF |
| `data_apresentacao` | texto | Data de apresentação, em AAAA-MM-DD. | 2020-03-26 |
| `tramitando` | texto | Se o processo ainda tramita: `Sim` ou `Não`, como a API devolve. | Não |
| `situacao_atual` | texto ou nulo | Situação atual do processo, ou nulo. | TRANSFORMADA EM NORMA JURÍDICA COM VETO PARCIAL |
| `data_situacao_atual` | texto ou nulo | Data da situação atual, em AAAA-MM-DD, ou nulo. | 2020-04-16 |
| `data_deliberacao` | texto ou nulo | Data da deliberação, em AAAA-MM-DD, ou nulo quando ainda não houve. | 2020-03-31 |
| `sigla_tipo_deliberacao` | texto ou nulo | Sigla do tipo de deliberação, ou nulo quando ainda não houve. | APROVADA_NO_PLENARIO |
| `norma_gerada` | texto ou nulo | Norma em que o processo se transformou, ou nulo. | Lei nº 13.989 de 15/04/2020 |
| `ultima_informacao_atualizada` | texto ou nulo | Tipo da última informação atualizada no processo, ou nulo. | EVENTO_LEGISLATIVO |
| `data_ultima_atualizacao` | texto ou nulo | Data e hora da última atualização, em ISO 8601 sem fuso, ou nulo. | 2026-07-01T09:07:06.075 |
| `url_documento` | texto ou nulo | Endereço do documento inicial do processo, ou nulo. | https://legis.senado.gov.br/sdleg-getter/dadosabertos/documento/aeb2ac05-c25d-40bb-ba82-710cef32ae5c |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `senado.processos_detalhes()`

Schema: `OutputSenadoProcessosDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_processo` | inteiro | Processo pedido em `id_processo`. | 8294609 |
| `id` | inteiro | Processo, o mesmo de `id_processo`. | 1392559 |
| `codigo_materia` | inteiro | Código da matéria no sistema anterior do Senado (MATE). | 1751 |
| `identificacao` | texto | Sigla, número e ano. | PRS 5/1999 |
| `sigla` | texto | Sigla do tipo do processo. | PL |
| `descricao_sigla` | texto | Tipo do processo, por extenso. | Projeto de Resolução do Senado |
| `numero` | texto | Número, como texto. | 5 |
| `ano` | inteiro | Ano. | 1999 |
| `apelido` | texto ou nulo | Apelido do processo. | Crédito Extraordinário - Enfrentamento do Coronavírus |
| `objetivo` | texto ou nulo | Objetivo do processo na Casa (Iniciadora, Revisora...). | Iniciadora |
| `observacao` | texto ou nulo | Observação. | (GOVERNO DILMA) |
| `casa_identificadora` | texto | Casa que identifica o processo: SF ou CN. | SF |
| `sigla_ente_identificador` | texto | Ente que identifica o processo. | SF |
| `tramitando` | texto | Se ainda tramita (Sim ou Não). | Não |
| `comissao_mpv` | texto | Comissão mista da medida provisória, em texto JSON, como a API manda ('{}' se não há). | {"codigo":1664,"casa":"CN","sigla":"CMO","nome":"Comissão Mista de Planos, Orçamentos Públicos e Fiscalização"} |
| `data_inicio_efetivo` | texto | Início da tramitação. | 1999-02-25 |
| `data_documento_inicial` | texto ou nulo | Data do documento inicial. | 2017-02-03T00:00:00 |
| `situacao_atual` | texto ou nulo | Situação atual. | ARQUIVADA AO FINAL DA LEGISLATURA |
| `sigla_situacao_atual` | texto ou nulo | Sigla da situação atual. | CONHECIDA |
| `data_situacao_atual` | texto ou nulo | Data da situação atual. | 2007-01-22 |
| `id_processo_casa_inicial` | inteiro ou nulo | Processo na Casa iniciadora. | 1433284 |
| `identificacao_processo_inicial` | texto ou nulo | Identificação do processo na Casa iniciadora. | PEC 14/1999 |
| `sigla_casa_iniciadora` | texto ou nulo | Casa iniciadora. | SF |
| `ultima_informacao_atualizada` | texto ou nulo | Última informação atualizada. | EVENTO_LEGISLATIVO |
| `dth_ultima_atualizacao` | texto ou nulo | Data e hora da última atualização. | 2026-12-10T16:18:25.777000 |
| `identificacao_externa_identificacao` | texto ou nulo | Identificação em outra Casa (a Câmara, o Congresso). | MSG 297/2020 |
| `identificacao_externa_sigla` | texto ou nulo | Sigla na outra Casa. | MSG |
| `identificacao_externa_numero` | texto ou nulo | Número na outra Casa. | 297 |
| `identificacao_externa_ano` | inteiro ou nulo | Ano na outra Casa. | 2020 |
| `identificacao_externa_sigla_ente` | texto ou nulo | Sigla do ente da outra Casa. | PR |
| `identificacao_externa_nome_ente` | texto ou nulo | Nome do ente da outra Casa. | Presidência da República |
| `conteudo_id` | inteiro | Conteúdo do processo. | 1392564 |
| `conteudo_id_tipo` | inteiro | Tipo do conteúdo. | 162 |
| `conteudo_sigla_tipo` | texto | Sigla do tipo do conteúdo. | NORMA_GERAL |
| `conteudo_tipo` | texto | Tipo do conteúdo. | Regimento Interno do Senado Federal e Normas Conexas |
| `conteudo_ementa` | texto | Ementa. | Dispõe sobre a Política Nacional de Gestão de Riscos Agropecuários |
| `conteudo_explicacao_ementa` | texto ou nulo | Explicação da ementa. | Dispõe sobre a Política Nacional de Gestão de Riscos Agropecuários. Estabelece que a lei entra em vigor 180 dias após a publicação oficial. |
| `conteudo_tipo_norma_indicada` | texto ou nulo | Tipo de norma indicada. | RSF |
| `conteudo_codigo_assunto_geral` | inteiro ou nulo | Código do assunto geral. | 81 |
| `conteudo_assunto_geral` | texto ou nulo | Assunto geral. | Administrativo |
| `conteudo_codigo_assunto_especifico` | inteiro ou nulo | Código do assunto específico. | 104 |
| `conteudo_assunto_especifico` | texto ou nulo | Assunto específico. | Organização político-administrativa do Estado |
| `documento_id` | inteiro | Documento inicial (o `id` de `senado.documentos()`). | 1392565 |
| `documento_sigla_tipo` | texto | Sigla do tipo do documento inicial. | PROJETO_RESOLUCAO |
| `documento_tipo` | texto | Tipo do documento inicial. | Projeto de Resolução |
| `documento_data_apresentacao` | texto | Apresentação do documento inicial. | 1999-02-25 |
| `documento_data` | texto ou nulo | Data do documento inicial. | 2017-02-03 |
| `documento_data_leitura` | texto ou nulo | Leitura do documento inicial. | 1999-02-25 |
| `documento_casa_leitura` | texto ou nulo | Casa da leitura. | SF |
| `documento_data_publicacao` | texto ou nulo | Publicação do documento inicial. | 2020-05-26 |
| `documento_resumo_autoria` | texto | Autoria, resumida. | Senador Eduardo Suplicy (PT/SP) |
| `documento_autoria` | lista de objetos | Autores do documento inicial. | [{'autor': 'Senado Federal', 'siglaTipo': 'SENADO', 'descricaoTipo': 'SENADO', 'outrosAutoresNaoInformados': 'Não'}] |
| `documento_indexacao` | texto ou nulo | Indexação (termos do assunto). | CRIAÇÃO, LEI FEDERAL, DEFINIÇÃO, POLITICA NACIONAL, GESTÃO, RISCOS, AGROPECUARIA. |
| `documento_url` | texto ou nulo | Documento inicial, em PDF. | https://legis.senado.gov.br/sdleg-getter/dadosabertos/documento/a6c53b93-7d4b-4c9e-8b7e-b17c448cc040 |
| `deliberacao_data` | texto ou nulo | Data da deliberação. | 2006-12-22 |
| `deliberacao_sigla_tipo` | texto ou nulo | Sigla do tipo da deliberação. | ARQUIVADO_FIM_LEGISLATURA |
| `deliberacao_tipo_deliberacao` | texto ou nulo | Tipo da deliberação. | Arquivada ao final da Legislatura (art. 332 do RISF) |
| `deliberacao_id_destino` | inteiro ou nulo | Destino depois da deliberação. | 4 |
| `deliberacao_sigla_destino` | texto ou nulo | Sigla do destino. | PROMULGACAO |
| `deliberacao_destino` | texto ou nulo | Destino. | Ao arquivo |
| `norma_gerada_codigo` | inteiro ou nulo | Norma gerada. | 585010 |
| `norma_gerada_sigla_tipo` | texto ou nulo | Sigla do tipo da norma. | LEI-n |
| `norma_gerada_tipo` | texto ou nulo | Tipo da norma. | Lei Numerada |
| `norma_gerada_numero` | inteiro ou nulo | Número da norma. | 13198 |
| `norma_gerada_ano_assinatura` | texto ou nulo | Ano de assinatura da norma, como texto. | 2015 |
| `norma_gerada_data_assinatura` | texto ou nulo | Assinatura da norma. | 2015-12-02 |
| `norma_gerada_data_publicacao` | texto ou nulo | Publicação da norma. | 2015-12-03 |
| `norma_gerada_descricao` | texto ou nulo | Norma, por extenso. | Lei nº 13.198 de 02/12/2015 |
| `norma_gerada_observacao` | texto ou nulo | Observação sobre a norma (veto, promulgação...). | ORIGEM: MPV 697/2015. AUTOR: PRESIDENTE DA REPÚBLICA |
| `norma_gerada_sigla_veiculo_publicacao` | texto ou nulo | Sigla do veículo de publicação. | DOU |
| `norma_gerada_veiculo_publicacao` | texto ou nulo | Veículo de publicação. | [Diário Oficial da União  de 03/12/2015] (p. 1, col. 1) |
| `data_inicio_calendario` | texto ou nulo | Início do calendário de tramitação (medidas provisórias, vetos...). | 2020-05-26 |
| `sigla_tipo_calendario` | texto ou nulo | Sigla do tipo do calendário. | TRAMITACAO_MPV |
| `descricao_calendario` | texto ou nulo | Calendário. | Calendário de tramitação de MPV para MPV 970/2020 |
| `fundamento_legal_calendario` | texto ou nulo | Fundamento legal do calendário. | Res. 1/2002-CN |
| `id_documento_calendario` | inteiro ou nulo | Documento que fixou o calendário. | 8115175 |
| `itens_calendario` | lista de objetos ou nulo | Etapas do calendário. | [{'papelItem': 'EVENTO_NEGOCIO_OCORRIDO', 'descricaoItem': 'Editada a Medida Provisória', 'eventoOcorrido': '2020-05-26'}] |
| `autoria_iniciativa` | lista de objetos ou nulo | Autores da iniciativa. | [{'autor': 'Presidência da República', 'siglaTipo': 'PRESIDENTE_REPUBLICA', 'descricaoTipo': 'PRESIDENTE_REPUBLICA', 'ordem': 1, 'outrosAutoresNaoInformados': 'Não', 'idEnte': 55126, 'siglaEnte': 'PR', 'ente': 'Presidência da República'}] |
| `classificacoes` | lista de objetos ou nulo | Classificações temáticas. | [{'codigo': 33805422, 'descricao': 'Processo Penal', 'descricaoHierarquia': 'Jurídico / Processo / Processo Penal'}] |
| `outros_numeros` | lista de objetos ou nulo | Outros números do processo. | [{'sigla': 'MSG', 'numero': '388', 'ano': 2015, 'tramitando': 'Não', 'siglaEnteIdentificador': 'PR', 'enteIdentificador': 'Presidência da República'}] |
| `autuacoes` | lista de objetos | Autuações, com as situações e os locais por que o processo passou. | [{'numero': 1, 'descricao': 'Autuação Principal', 'idEnteControleAtual': 55312, 'siglaEnteControleAtual': 'SLSF', 'nomeEnteControleAtual': 'Secretaria Legislativa do Senado Federal', 'situacoes': [{'idTipo': 175, 'sigla': 'AGDESP', 'descricao': 'AGUARDANDO DESPACHO', 'inicio': '2026-12-16', 'colegiado': {'codigo': 1998, 'casa': 'SF', 'sigla': 'PLEN', 'nome': 'Plenário do Senado Federal'}, 'enteAdministrativo': {'id': 55312, 'casa': 'SF', 'sigla': 'SLSF', 'nome': 'Secretaria Legislativa do Senado Federal'}}], 'informesLegislativos': [{'id': 2342298, 'data': '2026-12-16 19:04:19', 'colegiado': {'codigo': 1998, 'casa': 'SF', 'sigla': 'PLEN', 'nome': 'Plenário do Senado Federal'}, 'enteAdministrativo': {'id': 55312, 'casa': 'SF', 'sigla': 'SLSF', 'nome': 'Secretaria Legislativa do Senado Federal'}, 'descricao': 'Autuado e encaminhado à publicação o texto da Câmara que alterou o Projeto de Lei nº 203/2005', 'idSituacaoIniciada': 175, 'siglaSituacaoIniciada': 'AGDESP', 'documentosAssociados': [{'id': 10403360, 'tipo': 'Avulso inicial da matéria', 'siglaTipo': 'AVULSO_INICIAL', 'identificacao': 'Avulso inicial da matéria - SF264853152458', 'descricao': '-', 'data': '2026-12-16T00:00:00', 'autoria': 'Senado Federal', 'url': 'https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/79ad1dc4-d492-498a-8c97-7cc82c22805c'}, {'id': 10401335, 'tipo': 'Emenda', 'siglaTipo': 'EMENDA', 'identificacao': 'PL 6357/2026 (Substitutivo-CD)', 'descricao': 'Dispõe sobre o exercício da profissão de coletor de lixo.', 'data': '2026-12-16T13:13:19', 'autoria': 'Câmara dos Deputados', 'url': 'https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/8efc5067-e307-424d-bf33-84cb6deee135'}]}]}] |
| `despachos` | lista de objetos ou nulo | Despachos. | [{'id': 7767126, 'data': '2008-11-06', 'siglaTipoMotivacao': 'NAO_CATEGORIZADO', 'tipoMotivacao': 'Motivação não categorizada', 'cancelado': 'Não', 'encontroLegislativo': {'colegiado': {}}, 'providencias': [{'id': 7431613, 'tipo': 'ANALISE', 'descricao': 'Análise', 'ordem': 1, 'analiseTempo': 'SUCESSIVA', 'analiseConteudo': None, 'reexame': 'Não', 'unidadesDestinatarias': [{'ordem': 1, 'observacao': 'Despacho Inicial', 'colegiado': {'codigo': 32, 'sigla': 'CCJ', 'casa': 'SF', 'nome': 'COMISSÃO CONSTITUIÇÃO E JUSTIÇA'}}]}]}] |
| `ordens_do_dia` | lista de objetos ou nulo | Sessões em que o processo esteve na ordem do dia. | [{'codigoSessao': 22310, 'dataSessao': '2015-11-25T14:00:00', 'casaSessao': 'SF', 'codigoSessaoLegislativa': 850, 'siglaTipoSessao': 'DOR', 'numeroSessao': '211 ', 'tipoApreciacao': 'Discussão, em turno único', 'resultado': 'Não houve deliberação.'}] |
| `deliberacoes_mpv` | lista de objetos ou nulo | Deliberações da medida provisória. | [{'descricaoEvento': 'Deliberar MPV na Câmara dos Deputados', 'dataEvento': '12/12/2024', 'descricaoResultado': 'Aprovada a Medida Provisória'}] |
| `processos_relacionados` | lista de objetos ou nulo | Processos relacionados. | [{'idOutroProcesso': 8646298, 'tipoRelacao': 'VETO', 'sigla': 'VET', 'numero': '8', 'ano': 2024, 'tramitando': 'Não', 'casaIdentificadora': 'CN', 'siglaEnteIdentificador': 'PLEN', 'enteIdentificador': 'Plenário do Congresso Nacional'}] |
| `apensado_a` | lista de objetos ou nulo | Processos a que este foi apensado. | [{'id': 1354215, 'identificacao': 'PRS 81/1999', 'tramitando': 'Não', 'tipoApensamento': 'Tramitação conjunta', 'dataApensamento': '2001-11-20', 'dataDesapensamento': '2003-01-20'}] |
| `processos_apensados` | lista de objetos ou nulo | Processos apensados a este. | [{'id': 1433218, 'identificacao': 'PEC 17/1999', 'tramitando': 'Não', 'tipoApensamento': 'Tramitação conjunta', 'dataApensamento': '1999-06-22', 'dataDesapensamento': '2019-01-07'}] |

## `senado.processos_em_tramitacao()`

Schema: `OutputSenadoProcessosEmTramitacao`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro ou nulo | Código do colegiado; nulo nos processos fora de colegiado. | 34 |
| `sigla` | texto ou nulo | Sigla do colegiado (`PLEN` no Plenário do Senado e no do Congresso). | CCJ |
| `comissao` | texto ou nulo | Nome do colegiado. | Comissão de Constituição, Justiça e Cidadania |
| `sigla_tipo_proposicao` | texto | Sigla do tipo de processo. | PEC |
| `descricao_tipo_proposicao` | texto | Tipo de processo. | Proposta de Emenda à Constituição |
| `ano` | inteiro | Ano dos processos. | 2023 |
| `quantidade` | inteiro | Processos do tipo e do ano no colegiado. | 23 |

## `senado.quadro_cargos_efetivos()`

Schema: `OutputSenadoQuadroCargosEfetivos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `categoria` | texto | Categoria do cargo. | ADVOGADO |
| `nivel` | texto | Nível do cargo. | III |
| `especialidade` | texto | Especialidade. | ADVOGADO |
| `total_cargos_hoje` | inteiro | Total de cargos hoje. | 49 |
| `total_ocupados_ant` | inteiro | Ocupados na data anterior. | 44 |
| `total_ocupados_hoje` | inteiro | Ocupados hoje. | 48 |
| `total_vagos_ant` | inteiro | Vagos na data anterior. | 5 |
| `total_vagos_hoje` | inteiro | Vagos hoje. | 1 |
| `variacao_ocupados` | número | Variação dos ocupados, em % (0 quando não havia nenhum). | 9.1 |
| `variacao_vagos` | número | Variação dos vagos, em % (0 quando não havia nenhum). | -80.0 |

## `senado.quadro_cargos_efetivos_categorias()`

Schema: `OutputSenadoQuadroCargosEfetivosCategorias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `categoria` | texto ou nulo | Categoria do cargo; nula na linha do total geral. | ADVOGADO |
| `total_cargos_hoje` | inteiro | Total de cargos hoje. | 49 |
| `total_ocupados_ant` | inteiro | Ocupados na data anterior. | 44 |
| `total_ocupados_hoje` | inteiro | Ocupados hoje. | 48 |
| `total_vagos_ant` | inteiro | Vagos na data anterior. | 5 |
| `total_vagos_hoje` | inteiro | Vagos hoje. | 1 |
| `variacao_ocupados` | número | Variação dos ocupados, em % (0 quando não havia nenhum). | 9.1 |
| `variacao_vagos` | número | Variação dos vagos, em % (0 quando não havia nenhum). | -80.0 |
| `cargos` | lista de objetos | As especialidades da categoria, com os campos de `senado.quadro_cargos_efetivos()` como a API os escreve; vazia no total geral. | [{'categoria': 'ADVOGADO', 'nivel': 'III', 'especialidade': 'ADVOGADO', 'totalCargosHoje': 49, 'totalOcupadosAnt': 44, 'totalOcupadosHoje': 48, 'totalVagosAnt': 5, 'totalVagosHoje': 1, 'variacaoOcupados': 9.1, 'variacaoVagos': -80}] |

## `senado.quadro_estabilidade()`

Schema: `OutputSenadoQuadroEstabilidade`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cargo` | texto | Cargo. | ANALISTA LEGISLATIVO |
| `qtd_estaveis_ant` | inteiro | Estáveis na data anterior. | 717 |
| `qtd_estaveis_hoje` | inteiro | Estáveis hoje. | 846 |
| `variacao_estaveis` | número | Variação dos estáveis, em %. | 18.0 |
| `qtd_nao_estaveis_ant` | inteiro | Não estáveis na data anterior. | 528 |
| `qtd_nao_estaveis_hoje` | inteiro | Não estáveis hoje. | 452 |
| `variacao_nao_estaveis` | número | Variação dos não estáveis, em %. | -14.4 |

## `senado.quadro_funcoes_comissionadas()`

Schema: `OutputSenadoQuadroFuncoesComissionadas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `referencia` | texto | Referência da função. | FC-1 |
| `total_ano_anterior` | inteiro | Total de funções no ano anterior. | 638 |
| `total_hoje` | inteiro | Total de funções hoje. | 563 |
| `ocupadas_e_bloqueadas_hoje` | inteiro | Ocupadas e bloqueadas hoje. | 359 |
| `livre_hoje` | inteiro | Livres hoje. | 204 |

## `senado.quantitativos_cargos_funcoes()`

Schema: `OutputSenadoQuantitativosCargosFuncoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nivel` | texto | Nível da função ou do cargo. | FC-5 |
| `tab_venc` | texto | Tabela de vencimento: funções comissionadas ou cargos em comissão. | FUNCAO COMISSIONADA |
| `com_opcao` | inteiro | Ocupados com opção (a API não diz qual). | 2 |
| `sem_opcao` | inteiro | Ocupados sem opção. | 0 |
| `sem_vinculo` | inteiro | Ocupados por quem não tem vínculo. | 0 |
| `subtotal` | inteiro | Total de ocupados. | 2 |
| `vago` | inteiro | Vagos. | 0 |
| `total` | inteiro | Ocupados e vagos. | 2 |

## `senado.quantitativos_pessoal()`

Schema: `OutputSenadoQuantitativosPessoal`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `grupo` | texto | Letra do plano de carreira. | A |
| `plano_carreira` | texto | Cargos do plano de carreira. | Cargos: Consultor Legislativo, Advogado do Senado Federal |
| `padrao_nivel_referencia` | texto | Padrão, nível ou referência. | S45 |
| `nivel_escolaridade` | texto | Nível de escolaridade do cargo. | Nível III |
| `classe` | texto | Classe da carreira (`--` onde não há). | ESPECIAL |
| `estaveis` | inteiro | Servidores estáveis no padrão. | 253 |
| `nao_estaveis` | inteiro | Servidores não estáveis no padrão. | 1 |
| `subtotal` | inteiro | Servidores ativos no padrão. | 254 |
| `vagos` | inteiro | Cargos vagos do `grupo` inteiro, repetidos em cada linha dele: não some entre as linhas. | 61 |
| `total_ativo` | inteiro | Total de cargos, ocupados e vagos, do `grupo` inteiro, repetido em cada linha dele: não some entre as linhas. | 317 |
| `aposentados` | inteiro | Aposentados no padrão. | 165 |
| `instituidores_pensao` | inteiro | Instituidores de pensão no padrão. | 31 |
| `total_inativo` | inteiro | Aposentados e instituidores de pensão no padrão. | 196 |
| `beneficiarios_pensao` | inteiro | Beneficiários de pensão no padrão. | 40 |

## `senado.quantitativos_senadores()`

Schema: `OutputSenadoQuantitativosSenadores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `cargo` | texto | Cargo contado, sempre o de senador. | SENADOR DA REPÚBLICA |
| `data` | texto | Data da contagem (AAAA-MM-DD). | 2021-12-01 |
| `aposentados` | inteiro | Ex-senadores aposentados. | 67 |
| `ocupados_ativo` | inteiro | Senadores ativos na folha; pode passar das 81 cadeiras. | 85 |
| `vagos_ativo` | inteiro | Cargos vagos. | 0 |
| `total_ativo` | inteiro | Soma de ocupados e vagos. | 85 |
| `instituidores_pensao` | inteiro | Senadores falecidos que deixaram pensão. | 72 |
| `total_inativo` | inteiro | Soma de aposentados e instituidores de pensão. | 139 |
| `beneficiarios_pensao` | inteiro | Pessoas que recebem as pensões. | 83 |

## `senado.recursos_utilizados()`

Schema: `OutputSenadoRecursosUtilizados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5012 |
| `ano` | inteiro | Ano dos recursos. | 2026 |
| `parlamentar_nome` | texto | Nome do senador. | Randolfe Rodrigues |
| `parlamentar_partido` | texto ou nulo | Partido. | PT |
| `parlamentar_estado` | texto ou nulo | UF. | AP |
| `cotas_despesas` | lista de objetos | Gasto da cota parlamentar por tipo de despesa (`recurso`, `valor` em reais). | [{'recurso': 'Aluguel de imóveis para escritório político', 'valor': 67874.99}] |
| `cotas_total_valor` | número | Total da cota parlamentar, em reais. | 572548.1 |
| `gastos_nao_inclusos_despesas` | lista de objetos | Gastos fora da cota (diárias, correios, material, impulsionamento em mídias sociais), por recurso (`recurso`, `valor` em reais). | [{'recurso': 'Viagens Oficiais - Diárias', 'valor': 0}] |
| `gastos_nao_inclusos_total_valor` | número | Total dos gastos fora da cota. | 41908.8 |
| `beneficios` | lista de objetos | Uso do auxílio-moradia e do imóvel funcional (`beneficio`, `utilizacao`). | [{'beneficio': 'Auxílio-Moradia', 'utilizacao': 'Não utilizou'}] |
| `pessoal` | lista de objetos | Pessoal do gabinete e dos escritórios de apoio, com a quantidade por vínculo. | [{'local': 'Gabinete', 'quantidade': 24, 'vinculos': [{'vinculo': 'Comissionado', 'quantidade': 21}, {'vinculo': 'Efetivo', 'quantidade': 3}], 'quantidadeTotalEscritorio': 24}] |

## `senado.referencias()`

Schema: `OutputSenadoReferencias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tabela` | texto | Lista pedida em `tabela`. | processo/destinos |
| `codigo` | inteiro ou nulo | Código do item, nas listas em XML e em `processo/classes`. | 33254494 |
| `id` | inteiro ou nulo | Código do item, nas demais listas de `processo/` e de `composicao/lideranca/`. | 81 |
| `sigla` | texto ou nulo | Sigla. | PROMULGACAO |
| `nome` | texto ou nulo | Nome. | Classificação Temática Unificada |
| `descricao` | texto ou nulo | Descrição. | Ao arquivo |
| `casa` | texto ou nulo | Casa: SF, CD ou CN. | SF |
| `sigla_casa` | texto ou nulo | Casa do tipo de sessão (`plenario/tiposSessao`): SF ou CN. | CN |
| `ativo` | texto ou nulo | S ou N. | S |
| `indicador_ativo` | texto ou nulo | S ou N. O `ativo` de `senador/lista/tiposUsoPalavra`. | S |
| `data_inicio` | texto ou nulo | Início da vigência do item, ou da legislatura. | 2009-11-25 |
| `data_fim` | texto ou nulo | Fim da vigência do item, ou da legislatura; vazio no item vigente. | 2009-12-22 |
| `tipo_sessao` | texto ou nulo | Sigla do tipo de sessão (`plenario/tiposSessao`). | CNJ |
| `codigo_natureza` | inteiro ou nulo | Código da natureza do colegiado. | 1 |
| `descricao_natureza` | texto ou nulo | Natureza do colegiado (permanente, temporária...). | Permanente |
| `data_criacao` | texto ou nulo | Criação do partido. | 1990-02-22 |
| `data_extincao` | texto ou nulo | Extinção do partido; vazio no partido ativo. | 1937-12-02 |
| `iri` | texto ou nulo | Identificador do tipo no vocabulário do LexML. | http://www.lexml.gov.br/sigen#AtoDoPresidenteDaCamaraDosDeputados |
| `instanciavel` | texto ou nulo | 1 ou 0. O tipo 0 só agrupa outros, que o trazem em `codigo_pai`. | 1 |
| `codigo_pai` | inteiro ou nulo | Código do tipo que agrupa este. | 412 |
| `arvore` | texto ou nulo | Nome da classe recuado com traços conforme o nível, para mostrar a árvore. | Classificação Temática Unificada |
| `caminho` | texto ou nulo | Classes da raiz até esta, separadas por ` / `. | Classificação Temática Unificada |
| `nivel` | inteiro ou nulo | Profundidade da classe na árvore (1 na raiz). | 1 |
| `definicao` | texto ou nulo | Definição da classe. | Diz respeito a todas as modalidades de transporte aéreo de cargas e passageiros. |
| `filhos` | lista de objetos ou nulo | Subclasses (`processo/classes`), cada uma com `codigo`, `nome` e os próprios `filhos`. | [{'codigo': 33808987, 'nome': 'Cultura', 'filhos': []}] |
| `numero_legislatura` | inteiro ou nulo | Número da legislatura. | 59 |
| `data_eleicao` | texto ou nulo | Eleição da legislatura. | 2030-10-06 |
| `sessoes_legislativas` | lista de objetos ou nulo | Sessões legislativas da legislatura (número, tipo, início, fim e, em algumas, o intervalo), com as chaves da API; lista vazia na legislatura futura. | [{'NumeroSessaoLegislativa': '1', 'DataInicio': '2015-01-01', 'DataFim': '2015-01-01'}] |
| `assunto_geral` | texto ou nulo | Assunto geral do processo. | Administrativo |
| `assunto_especifico` | texto ou nulo | Assunto específico, dentro do geral. | Administrativo |
| `id_tipo_superior` | inteiro ou nulo | `id` do tipo que agrupa este, na mesma lista. | 21 |
| `sigla_tipo` | texto ou nulo | Sigla do tipo do ente. | ENTE_JURIDICO |
| `descricao_tipo` | texto ou nulo | Tipo do ente. | Ente Jurídico - não categorizado |
| `tipo_atualizacao` | texto ou nulo | Tipo de atualização de processo (`processo/tipos-atualizacao`). | ALTERACAO_GERAL |

## `senado.relatorias()`

Schema: `OutputSenadoRelatorias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id` | inteiro | Relatoria. | 9369045 |
| `id_processo` | inteiro | Processo relatado. | 8294609 |
| `codigo_materia` | inteiro | Código da matéria no sistema anterior do Senado (MATE). | 154451 |
| `identificacao_processo` | texto | Identificação do processo. | PL 2253/2022 |
| `ementa_processo` | texto | Ementa do processo. | Dispõe sobre o regime jurídico aplicável ao Banco Central. |
| `autoria_processo` | texto | Autoria do processo. | Câmara dos Deputados |
| `data_apresentacao_processo` | texto | Apresentação do processo. | 2022-08-04 15:28:28 |
| `numero_autuacao` | texto | Número da autuação. | 1 |
| `tramitando` | texto | Se o processo ainda tramita (S ou N). | N |
| `codigo_parlamentar` | inteiro | Senador relator (o `id_senador` das tabelas de senadores). | 5894 |
| `nome_parlamentar` | texto | Nome parlamentar do relator. | Flávio Bolsonaro |
| `nome_completo` | texto | Nome civil do relator. | Flávio Nantes Bolsonaro |
| `forma_tratamento_parlamentar` | texto | Forma de tratamento. | Senador |
| `sexo_parlamentar` | texto | Sexo do relator. | M |
| `sigla_partido_parlamentar` | texto | Partido do relator. | REPUBLICANOS |
| `uf_parlamentar` | texto ou nulo | UF do relator. | RJ |
| `email_parlamentar` | texto ou nulo | E-mail do relator. | sen.flaviobolsonaro@senado.leg.br |
| `url_foto_parlamentar` | texto ou nulo | Foto do relator. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5894.jpg |
| `url_pagina_parlamentar` | texto ou nulo | Página do relator. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/5894 |
| `casa_relator` | texto | Casa do relator. | SF |
| `id_tipo_relator` | inteiro | Tipo de relator. | 1 |
| `descricao_tipo_relator` | texto | Tipo de relator (Relator, Relator revisor...). | Relator |
| `data_designacao` | texto | Designação, com a hora. | 2023-05-25 08:47:22 |
| `data_destituicao` | texto ou nulo | Fim da relatoria, com a hora; nulo na em curso. | 2024-02-07 11:31:56 |
| `descricao_tipo_encerramento` | texto ou nulo | Motivo do fim da relatoria; nulo na em curso. | Deliberação da matéria |
| `codigo_colegiado` | inteiro | Colegiado da relatoria. | 2429 |
| `codigo_tipo_colegiado` | inteiro | Tipo do colegiado. | 21 |
| `sigla_colegiado` | texto | Sigla do colegiado. | CSP |
| `nome_colegiado` | texto | Colegiado. | Comissão de Segurança Pública |
| `sigla_casa` | texto | Casa do colegiado. | SF |
| `data_fim_colegiado` | texto ou nulo | Fim do colegiado, se extinto. | 2024-05-23 00:00:00 |

## `senado.remuneracoes()`

Schema: `OutputSenadoRemuneracoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `grupo` | texto | Rota pedida em `grupo`. | servidores |
| `sequencial` | inteiro | Código da pessoa na folha, o mesmo de um mês para outro. Não é o `sequencial` do cadastro de servidores nem o das horas extras: a folha só cruza com eles pelo nome. | 2240769 |
| `nome` | texto | Nome da pessoa. | SERVIDOR 1 |
| `mes` | inteiro | Mês da folha. | 11 |
| `ano` | inteiro | Ano da folha. | 2026 |
| `tipo_folha` | texto | Tipo da folha: Normal ou Suplementar. | Suplementar |
| `remuneracao_basica` | número ou nulo | Remuneração básica, em reais. | 11018.24 |
| `vantagens_pessoais` | número ou nulo | Vantagens pessoais, em reais. | 269.83 |
| `funcao_comissionada` | número ou nulo | Função ou cargo em comissão, em reais. | 0.0 |
| `gratificacao_natalina` | número ou nulo | Gratificação natalina (13º salário), em reais. | 5937.09 |
| `horas_extras` | número ou nulo | Horas extras, em reais. | 0.0 |
| `outras_eventuais` | número ou nulo | Outras remunerações eventuais, em reais. | 0.0 |
| `abono_permanencia` | número ou nulo | Abono de permanência, em reais. | 0.0 |
| `reversao_teto_constitucional` | número ou nulo | Desconto do que passa do teto constitucional, em reais. | 0.0 |
| `imposto_renda` | número ou nulo | Desconto do imposto de renda, em reais. | 0.0 |
| `previdencia` | número ou nulo | Desconto da previdência, em reais. | -407.83 |
| `faltas` | número ou nulo | Desconto de faltas, em reais. | 0.0 |
| `remuneracao_liquida` | número ou nulo | Remuneração líquida, em reais, sem as diárias, os auxílios e as vantagens indenizatórias. | 16817.33 |
| `diarias` | número ou nulo | Diárias, em reais. | 0.0 |
| `auxilios` | número ou nulo | Auxílios, em reais. | 0.0 |
| `vantagens_indenizatorias` | número ou nulo | Vantagens indenizatórias, em reais. | 0.0 |

## `senado.reunioes()`

Schema: `OutputSenadoReunioes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro | Código da reunião. | 12258 |
| `versao` | texto ou nulo | Última alteração do registro. | 2026-10-29T18:30:37.133 |
| `descricao` | texto ou nulo | Descrição curta da reunião. | 35ª, Extraordinária - Semipresencial |
| `titulo` | texto | Título da reunião. | 35ª Reunião Extraordinária Semipresencial |
| `colegiado_criador_codigo` | inteiro | Colegiado que convocou a reunião, o `codigo` de `senado.comissoes()`. | 1363 |
| `colegiado_criador_sigla` | texto | Sigla do colegiado. | CCT |
| `colegiado_criador_nome` | texto ou nulo | Nome do colegiado. | Comissão de Ciência, Tecnologia, Inovação e Informática |
| `colegiado_criador_sigla_casa` | texto ou nulo | Casa do colegiado: SF ou CN. | SF |
| `colegiado_criador_codigo_tipo` | inteiro ou nulo | Código do tipo de colegiado. | 21 |
| `colegiado_criador_descricao_tipo` | texto ou nulo | Tipo de colegiado. | Comissão Permanente |
| `colegiado_criador_codigo_colegiado_pai` | inteiro ou nulo | Colegiado de que o criador é subcomissão. | 2507 |
| `colegiado_criador_materias_originadoras` | lista de objetos | Matérias que criaram o colegiado (o requerimento da CPI, a MPV da comissão mista); vazia sem. | [{'nomeFormatado': 'OFN 4/2019', 'sigla': 'OFN', 'numero': '00004', 'ano': '2019', 'idProcesso': '7848381', 'codMateriaLegado': '140044'}] |
| `data_inicio` | texto | Início marcado da reunião (AAAA-MM-DDTHH:MM:SS.sss). | 2023-12-20T14:00:00.000 |
| `data_inicio_formatada_com_obs_horario` | texto ou nulo | Início, como o portal o escreve. | 20/12/2023 às 14h |
| `is_exibir_no_portal` | texto ou nulo | true ou false. | true |
| `confirmada` | texto ou nulo | true ou false. | false |
| `realizada` | texto ou nulo | true ou false. | true |
| `foi_agendada_apos_ter_sido_suspensa` | texto ou nulo | true ou false. | false |
| `codigo_situacao` | inteiro ou nulo | Código da situação. | 6 |
| `situacao` | texto | Situação: Realizada, Não Realizada, Suspensa ou Agendada. | Realizada |
| `status` | texto ou nulo | Situação detalhada (Cancelada, Adiada, "Continua em ..." na suspensa). | Realizada |
| `secreta` | texto ou nulo | true ou false. | false |
| `local` | texto ou nulo | Local da reunião. | Anexo II, Ala Senador Alexandre Costa, Plenário nº 7 |
| `num_reuniao` | inteiro ou nulo | Número da reunião no colegiado. | 35 |
| `url_ultima_pauta_simples_publicada` | texto ou nulo | Última pauta publicada, simples. | https://legis.senado.leg.br/sdleg-getter/documento/download/7cd3c43d-4fdf-4db7-90aa-5eafe4c3c7d7 |
| `url_ultima_pauta_cheia_publicada` | texto ou nulo | Última pauta publicada, com os documentos. | https://legis.senado.leg.br/sdleg-getter/documento/download/9b97fcd9-9221-413c-b66a-5b4a9f71efd7 |
| `url_ultimo_resultado_publicado` | texto ou nulo | Último resultado publicado. | https://legis.senado.leg.br/sdleg-getter/documento/download/6cae105e-8345-46f5-aab9-932d9a3b0c19 |
| `url_ultima_ata_publicada` | texto ou nulo | Última ata publicada. | https://legis.senado.leg.br/sdleg-getter/documento/download/7210f1bf-f6bc-4041-a15d-bf330a663cec |
| `id_ultima_publicacao_pauta_simples` | texto ou nulo | Identificador da última pauta simples. | 7cd3c43d-4fdf-4db7-90aa-5eafe4c3c7d7 |
| `id_ultima_publicacao_resultado` | texto ou nulo | Identificador do último resultado. | 6cae105e-8345-46f5-aab9-932d9a3b0c19 |
| `id_ultima_publicacao_ata` | texto ou nulo | Identificador da última ata. | 7210f1bf-f6bc-4041-a15d-bf330a663cec |
| `tipo_presenca` | texto ou nulo | Presencial, Semipresencial ou Remota. | Semipresencial |
| `continuacao_cancelada` | texto ou nulo | true ou false. | false |
| `tipo_codigo` | inteiro ou nulo | Código do tipo de reunião. | 2 |
| `tipo_descricao` | texto ou nulo | Tipo de reunião (Extraordinária, Ordinária, Conjunta...). | Extraordinária |
| `tipo_sigla` | texto ou nulo | Sigla do tipo de reunião. | EXT |
| `sessao_legislativa_codigo` | inteiro ou nulo | Código da sessão legislativa. | 868 |
| `sessao_legislativa_numero_legislatura` | inteiro ou nulo | Legislatura. | 57 |
| `sessao_legislativa_numero` | inteiro ou nulo | Número da sessão legislativa na legislatura. | 1 |
| `sessao_legislativa_descricao` | texto ou nulo | Descrição da sessão legislativa. | 57a. Legislatura (2023) - 1a. Sessão Legislativa Ordinária |
| `sessao_legislativa_inicio` | texto ou nulo | Início da sessão legislativa (AAAA-MM-DD). | 2023-02-02 |
| `sessao_legislativa_fim` | texto ou nulo | Fim da sessão legislativa (AAAA-MM-DD). | 2023-12-22 |
| `permite_presenca_app` | texto ou nulo | true ou false. | true |
| `permite_votacao_sem_presenca_fisica` | texto ou nulo | true ou false. | true |
| `possui_votacao_secreta` | texto ou nulo | true ou false. | false |
| `presidente_codigo` | inteiro ou nulo | Quem presidiu a reunião. Código do parlamentar na base do Senado, também para deputados (nos senadores, o `codigo_parlamentar`). | 5990 |
| `presidente_nome` | texto ou nulo | Nome civil de quem presidiu. | Carlos Alberto Dias Viana |
| `presidente_nome_parlamentar` | texto ou nulo | Nome parlamentar de quem presidiu. | Carlos Viana |
| `presidente_sexo` | texto ou nulo | M ou F. | M |
| `presidente_cargo` | texto ou nulo | Senador, Senadora, Deputado ou Deputada. | Senador |
| `presidente_nome_com_cargo` | texto ou nulo | Nome parlamentar com o cargo. | Senador Carlos Viana |
| `presidente_nome_com_cargo_resumido` | texto ou nulo | Nome parlamentar com o cargo abreviado. | Sen. Carlos Viana |
| `presidente_casa` | texto ou nulo | Casa de quem presidiu: SF ou CD. | SF |
| `presidente_uf_partido` | texto ou nulo | UF de quem presidiu. | MG |
| `presidente_sigla_partido` | texto ou nulo | Sigla do partido de quem presidiu. | PODEMOS |
| `presidente_partido` | texto ou nulo | Nome do partido de quem presidiu. | Podemos |
| `presidente_codigo_deputado` | inteiro ou nulo | Quem presidiu. Código do parlamentar na Câmara (o `id` das tabelas de deputados), se tiver. | 162 |
| `presidente_url_foto` | texto ou nulo | Foto de quem presidiu. | https://www.senado.gov.br/senadores/img/fotos-oficiais/senador5990.jpg |
| `presidente_url_pagina` | texto ou nulo | Página de quem presidiu. | https://www25.senado.leg.br/web/senadores/senador/-/perfil/5990 |
| `presidente_is_senador` | texto ou nulo | true ou false. | true |
| `presidente_is_deputado` | texto ou nulo | true ou false. | false |
| `presidente_data` | texto ou nulo | Dia a que se referem os dados de quem presidiu. | 2023-12-20T00:00:00.000 |
| `presidente_liderancas` | lista de objetos ou nulo | Lideranças de quem presidiu, no dia; vazia sem nenhuma, nula sem presidente. | [{'titulo': 'Vice-líder do Senado Federal'}] |
| `data_reuniao` | lista de objetos | Datas da reunião, com a hora e a situação de cada uma (a adiada traz a antiga e a nova). | [{'codigo': '61368', 'dataEvento': '2023-12-20T14:27:00.000', 'codigoSituacao': '3', 'descricaoSituacao': 'Aberta', 'realizada': 'false'}] |
| `colegiados` | lista de objetos | Colegiados da reunião (mais de um na conjunta), com o número da reunião em cada um. | [{'codigo': '767', 'nome': 'Conselho de Comunicação Social', 'sigla': 'CCS', 'siglaCasa': 'CN', 'codigoTipoColegiado': '107', 'nomeTipoColegiado': 'Conselho', 'numeroReuniao': '1', 'isSubcomissao': 'false', 'composicaoPublica': 'true', 'publicoPortal': 'true'}] |
| `partes` | lista de objetos | Partes da reunião (deliberativa, audiência pública...), com os itens de pauta, os convidados e os eventos, como a API os aninha (objeto, e não lista, quando há um só); vazia sem pauta. | [{'codigo': '16947', 'nome': 'Reunião de Trabalho', 'codigoTipo': '4', 'descricaoTipo': 'Reunião de Trabalho', 'sequencial': '1', 'sequencialFormatado': '1ª PARTE', 'isDeliberativa': 'false', 'evento': {'codigo': '9142', 'finalidade': 'Apresentar o resultado das diligências realizadas; tratar do lançamento do Documentário, do Website e da Exposição feitos em comemoração aos 200 anos da Confederação do Equador, bem como informar sobre a prorrogação do prazo para conclusão dos trabalhos da Comissão.', 'isPublicado': 'true', 'isRealizado': 'false', 'resultadoTexto': 'Apresentações e discussões realizadas'}}] |
| `local_reuniao_codigo` | inteiro ou nulo | Código do local. | 4 |
| `local_reuniao_descricao` | texto ou nulo | Local (sala ou plenário). | Anexo II, Ala Senador Alexandre Costa, Plenário nº 7 |
| `local_reuniao_ordem` | inteiro ou nulo | Ordem do local na lista do Senado. | 7 |
| `local_reuniao_suporta_sve` | texto ou nulo | Se o local tem votação eletrônica: true ou false. | true |
| `videos` | lista de objetos | Vídeos da reunião; vazia sem. | [{'codigo': '6397', 'ordem': '1', 'url': 'https://www.youtube.com/watch?v=Y4_665GG3lI', 'dataHoraReuniao': '2024-11-28T14:00:00.000'}] |
| `descricao_de_nao_realizacao` | texto ou nulo | Por que não se realizou: Cancelada, Não realizada ou Adiada. | Cancelada |
| `url_sumario_dos_pareceres` | texto ou nulo | Sumário dos pareceres aprovados. | https://sac.senado.leg.br/sac/servlet/RecuperaQuadroSinteseComissaoServlet?codigo=12258 |
| `link_ecidadania` | texto ou nulo | Página da audiência no e-Cidadania. | https://www12.senado.leg.br/ecidadania/visualizacaoaudiencia?id=27140 |
| `url_ultima_ata_publicada_diario` | texto ou nulo | Diário em que saiu a última ata. | http://legis.senado.leg.br/diarios/BuscaDiario?tipDiario=1&datDiario=03/06/2025&paginaDireta=15 |
| `observacao_horario` | texto ou nulo | Observação sobre o horário. | Após a 46ª reunião deliberativa da CMA |
| `informacao` | texto ou nulo | Informação sobre a reunião. | 1ª reunião de 2024 do Conselho de Comunicação Social do Congresso Nacional |
| `data_secreta` | texto ou nulo | Data da parte secreta. | 2026-06-10T14:30:00.000 |
| `observacao_secreta` | texto ou nulo | Observação sobre a parte secreta. | Nos termos do art. 22 da Resolução nº 2/2013-CN, a reunião será secreta. |
| `url_sumario_executivo_mpv` | texto ou nulo | Sumário executivo da medida provisória, na comissão mista. | https://www12.senado.leg.br/publicacoes/estudos-legislativos/tipos-de-estudos/sumarios-de-proposicoes/mpv873/at_download/file |
| `codigo_reuniao_anterior_suspensa` | inteiro ou nulo | Reunião suspensa de que esta é a continuação. | 8508 |
| `reuniao_de_continuacao_codigo` | inteiro ou nulo | Reunião em que a suspensa continua. | 8524 |
| `reuniao_de_continuacao_tipo` | texto ou nulo | Tipo da reunião de continuação. | Reunião |
| `reuniao_de_continuacao_data` | texto ou nulo | Dia da reunião de continuação (DD/MM/AAAA). | 14/05/2019 |
| `reuniao_de_continuacao_hora` | texto ou nulo | Hora da reunião de continuação. | 15:00 |
| `reuniao_de_continuacao_local` | texto ou nulo | Local da reunião de continuação. | Anexo II, Ala Senador Alexandre Costa, Plenário nº 7 |
| `motivo_ultima_data_reuniao` | texto ou nulo | Motivo da última mudança de data. | . |
| `num_reuniao_conjunta` | inteiro ou nulo | Número da reunião conjunta. | 16 |
| `id_reuniao` | inteiro ou nulo | Reunião pedida em `id_reuniao`, igual a `codigo`; nula na busca por período. | 12437 |

## `senado.reunioes_documentos()`

Schema: `OutputSenadoReunioesDocumentos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sigla_comissao` | texto | Comissão pedida em `sigla_comissao`. | CCJ |
| `tipo_documento` | texto | Documento pedido em `tipo_documento`. | pauta |
| `url` | texto | Endereço do documento (PDF). | https://legis.senado.leg.br/sdleg-getter/dadosabertos/documento/ |

## `senado.reunioes_notas()`

Schema: `OutputSenadoReunioesNotas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_reuniao` | inteiro | Reunião pedida em `id_reuniao`. | 15061 |
| `indicador_notas_taquigraficas` | texto | Se a reunião tem notas taquigráficas: S ou N. | S |
| `url_notas_taquigraficas` | texto ou nulo | Endereço da página das notas no portal do Senado; nulo sem notas. | https://www25.senado.leg.br/web/atividade/notas-taquigraficas/-/notas/r/15061 |

## `senado.senadores()` e `senado.senadores_afastados()`

Schema: `OutputSenadoSenadores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_parlamentar` | inteiro | Código do senador, o `id_senador` das tabelas por senador. | 5672 |
| `codigo_publico_na_leg_atual` | inteiro ou nulo | Código público do senador na legislatura atual, se tiver mandato nela. | 800 |
| `nome_parlamentar` | texto | Nome parlamentar. | Alan Rick |
| `nome_completo_parlamentar` | texto | Nome civil completo. | Alan Rick Miranda |
| `sexo_parlamentar` | texto | Sexo, por extenso. | Masculino |
| `url_foto_parlamentar` | texto ou nulo | Foto oficial. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5672.jpg |
| `url_pagina_parlamentar` | texto ou nulo | Página do senador no site do Senado. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/5672 |
| `url_pagina_particular` | texto ou nulo | Página pessoal informada pelo senador. | http://www.petecao.com.br/ |
| `email_parlamentar` | texto ou nulo | E-mail institucional. | sen.alanrick@senado.leg.br |
| `sigla_partido_parlamentar` | texto ou nulo | Partido atual, ou o último. | REPUBLICANOS |
| `uf_parlamentar` | texto ou nulo | UF do mandato atual, ou do último. | AC |
| `forma_tratamento` | texto | Forma de tratamento, como a API escreve. | Senador |
| `telefones` | lista de objetos | Telefones do gabinete. | [{'NumeroTelefone': '33036333', 'OrdemPublicacao': '1', 'IndicadorFax': 'Não'}] |
| `bloco_codigo_bloco` | inteiro ou nulo | Bloco parlamentar do senador. | 346 |
| `bloco_nome_bloco` | texto ou nulo | Nome do bloco. | Bloco Parlamentar Aliança |
| `bloco_nome_apelido` | texto ou nulo | Apelido do bloco. | BLALIANÇA |
| `bloco_data_criacao` | texto ou nulo | Criação do bloco. | 2023-03-20 |
| `membro_mesa` | texto ou nulo | Se é da Mesa (Sim ou Não). | Não |
| `membro_lideranca` | texto ou nulo | Se tem cargo de liderança (Sim ou Não). | Sim |
| `mandato_codigo_mandato` | inteiro | Código do mandato. | 596 |
| `mandato_uf_parlamentar` | texto | UF do mandato. | AC |
| `mandato_primeira_legislatura_do_mandato_numero_legislatura` | inteiro | Primeira legislatura do mandato. | 57 |
| `mandato_primeira_legislatura_do_mandato_data_inicio` | texto | Início da primeira legislatura do mandato. | 2023-02-01 |
| `mandato_primeira_legislatura_do_mandato_data_fim` | texto | Fim da primeira legislatura do mandato. | 2027-01-31 |
| `mandato_segunda_legislatura_do_mandato_numero_legislatura` | inteiro | Segunda legislatura do mandato. | 58 |
| `mandato_segunda_legislatura_do_mandato_data_inicio` | texto | Início da segunda legislatura do mandato. | 2027-02-01 |
| `mandato_segunda_legislatura_do_mandato_data_fim` | texto | Fim da segunda legislatura do mandato. | 2031-01-31 |
| `mandato_descricao_participacao` | texto | Titular ou suplente (1º Suplente, 2º Suplente). | Titular |
| `mandato_titular_codigo_parlamentar` | inteiro ou nulo | Código do titular, quando o senador é suplente. | 4605 |
| `mandato_titular_nome_parlamentar` | texto ou nulo | Nome do titular, quando o senador é suplente. | Flávio Dino |
| `mandato_titular_descricao_participacao` | texto ou nulo | Participação do titular. | Titular |

## `senado.senadores_apartes()`

Schema: `OutputSenadoSenadoresApartes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo_pronunciamento` | inteiro | Código do pronunciamento aparteado, o de `senado.discursos_texto()`. | 508337 |
| `tipo_uso_palavra_codigo` | inteiro | Código do tipo de uso da palavra. | 4819 |
| `tipo_uso_palavra_sigla` | texto | Sigla do tipo de uso da palavra. | DIS |
| `tipo_uso_palavra_descricao` | texto | Tipo de uso da palavra (discurso, pela ordem, como relator...). | Discurso |
| `tipo_uso_palavra_indicador_ativo` | texto | Se o tipo de uso da palavra ainda é usado (Sim ou Não). | Sim |
| `data_pronunciamento` | texto | Dia do pronunciamento (YYYY-MM-DD). | 2024-02-27 |
| `sigla_partido_parlamentar_na_data` | texto ou nulo | Partido na data: do senador nos discursos, do orador nos apartes. | PT |
| `uf_parlamentar_na_data` | texto ou nulo | UF na data: do senador nos discursos, do orador nos apartes. | RS |
| `sigla_casa_pronunciamento` | texto | Sigla da casa do pronunciamento. | SF |
| `nome_casa_pronunciamento` | texto | Casa do pronunciamento, por extenso. | Senado Federal |
| `texto_resumo` | texto ou nulo | Resumo do pronunciamento aparteado. | Tributo à trajetória do ex-Ministro de Estado e ex-Governador de Pernambuco, Eduardo Campos |
| `indexacao` | texto ou nulo | Termos de indexação, separados por vírgula (às vezes em mais de uma linha). | HOMENAGEM POSTUMA, EDUARDO CAMPOS, EX-DEPUTADO, EX-GOVERNADOR, ESTADO DE PERNAMBUCO (PE). |
| `url_texto` | texto | Página do texto integral no site do Senado. | https://www25.senado.leg.br/web/atividade/pronunciamentos/-/p/texto/508337 |
| `url_texto_binario` | texto | Texto integral em arquivo. | https://legis.senado.gov.br/disse/dadosabertos/arquivoTextoPronunciamento/508337 |
| `publicacoes` | lista de objetos | Publicações no diário: veículo, data, páginas, republicação e endereço. | [{'DescricaoVeiculoPublicacao': 'DSF', 'DataPublicacao': '2024-08-15', 'NumeroPagInicioPublicacao': '14', 'NumeroPagFimPublicacao': '17', 'IndicadorRepublicacao': 'Não', 'UrlDiario': 'http://legis.senado.leg.br/diarios/BuscaDiario?tipDiario=1&datDiario=15/08/2024&paginaDireta=14'}] |
| `codigo_sessao` | inteiro ou nulo | Código da sessão (nulo no pronunciamento sem sessão plenária). | 385968 |
| `sigla_casa_sessao` | texto ou nulo | Sigla da casa da sessão. | SF |
| `nome_casa_sessao` | texto ou nulo | Casa da sessão, por extenso. | Senado Federal |
| `codigo_sessao_legislativa` | inteiro ou nulo | Código da sessão legislativa. | 868 |
| `sigla_tipo_sessao` | texto ou nulo | Sigla do tipo de sessão. | DOR |
| `numero_sessao` | inteiro ou nulo | Número da sessão. | 8 |
| `data_sessao` | texto ou nulo | Dia da sessão (YYYY-MM-DD). | 2024-02-27 |
| `hora_inicio_sessao` | texto ou nulo | Hora de início da sessão. | 14:00:00 |
| `orador_codigo_parlamentar` | inteiro ou nulo | Código do orador aparteado (nulo se a API não o traz). | 5895 |
| `orador_nome_parlamentar` | texto ou nulo | Nome do orador aparteado. | Jorge Kajuru |
| `orador_sigla_partido_parlamentar_na_data` | texto ou nulo | Partido do orador na data. | PSB |
| `orador_uf_parlamentar_na_data` | texto ou nulo | UF do orador na data. | GO |

## `senado.senadores_aposentados()`

Schema: `OutputSenadoSenadoresAposentados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sequencial` | inteiro | Número que a API dá ao aposentado. | 2411601 |
| `nome` | texto | Nome do ex-senador. | NABOR TELES DA ROCHA JÚNIOR |
| `tipo` | texto | Regime da aposentadoria: `EX-SENADOR IPC` ou `EX-SENADOR PSSC`. | EX-SENADOR IPC |
| `data_inicial` | texto | Início da aposentadoria (AAAA-MM-DD). | 1983-02-01 |
| `remuneracao` | número ou nulo | Remuneração, em reais. A API não diz o mês nem se o valor é bruto. | 30416.22 |

## `senado.senadores_aposentados_regime()`

Schema: `OutputSenadoSenadoresAposentadosRegime`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `regime` | texto | Regime pedido em `regime`. | ipc |
| `nome` | texto | Nome do ex-senador. | ADEMIR GALVÃO ANDRADE |
| `tipo` | texto | O regime, como a API o escreve. | EX-SENADOR IPC |
| `data_aposentadoria` | texto | Dia da aposentadoria (DD/MM/AAAA). | 01/02/2003 |

## `senado.senadores_cargos()`

Schema: `OutputSenadoSenadoresCargos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo_comissao` | inteiro | Código da comissão. | 2583 |
| `sigla_comissao` | texto | Sigla da comissão. | FPE |
| `nome_comissao` | texto | Nome da comissão. | Frente Parlamentar Evangélica |
| `sigla_casa_comissao` | texto | Casa da comissão: SF, CN ou CD. | CN |
| `codigo_cargo` | inteiro | Código do cargo. | 248 |
| `descricao_cargo` | texto | Cargo. | Secretário |
| `data_inicio` | texto | Início no cargo. | 2023-03-15 |
| `data_fim` | texto ou nulo | Fim no cargo, se encerrado. | 2025-02-01 |

## `senado.senadores_comissoes()`

Schema: `OutputSenadoSenadoresComissoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo_comissao` | inteiro | Código da comissão. | 2583 |
| `sigla_comissao` | texto | Sigla da comissão. | FPE |
| `nome_comissao` | texto | Nome da comissão. | Frente Parlamentar Evangélica |
| `sigla_casa_comissao` | texto | Casa da comissão: SF, CN ou CD. | CN |
| `descricao_participacao` | texto | Titular ou suplente. | Titular |
| `data_inicio` | texto | Início da participação. | 2026-03-17 |
| `data_fim` | texto ou nulo | Fim da participação, se encerrada. | 2023-12-06 |

## `senado.senadores_detalhes()`

Schema: `OutputSenadoSenadoresDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo_parlamentar` | inteiro | Código do senador, o `id_senador` das tabelas por senador. | 5672 |
| `codigo_publico_na_leg_atual` | inteiro ou nulo | Código público do senador na legislatura atual, se tiver mandato nela. | 800 |
| `nome_parlamentar` | texto | Nome parlamentar. | Alan Rick |
| `nome_completo_parlamentar` | texto | Nome civil completo. | Alan Rick Miranda |
| `sexo_parlamentar` | texto | Sexo, por extenso. | Masculino |
| `url_foto_parlamentar` | texto ou nulo | Foto oficial. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5672.jpg |
| `url_pagina_parlamentar` | texto ou nulo | Página do senador no site do Senado. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/5672 |
| `url_pagina_particular` | texto ou nulo | Página pessoal informada pelo senador. | https://acirgurgacz.com.br/ |
| `email_parlamentar` | texto ou nulo | E-mail institucional. | sen.alanrick@senado.leg.br |
| `sigla_partido_parlamentar` | texto ou nulo | Partido atual, ou o último. | REPUBLICANOS |
| `uf_parlamentar` | texto ou nulo | UF do mandato atual, ou do último. | AC |
| `data_nascimento` | texto ou nulo | Data de nascimento. | 1976-10-23 |
| `data_falecimento` | texto ou nulo | Data de falecimento, se o senador morreu. | 2021-03-19 |
| `naturalidade` | texto ou nulo | Cidade de nascimento. | Rio Branco |
| `uf_naturalidade` | texto ou nulo | UF de nascimento. | AC |
| `endereco_parlamentar` | texto ou nulo | Endereço do gabinete. | Ala Teotônio Vilela Gabinete 05 |
| `telefones` | lista de objetos | Telefones do gabinete. | [{'NumeroTelefone': '33036333', 'OrdemPublicacao': '1', 'IndicadorFax': 'Não'}] |

## `senado.senadores_discursos()`

Schema: `OutputSenadoSenadoresDiscursos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo_pronunciamento` | inteiro | Código do pronunciamento, o de `senado.discursos_texto()`. | 502944 |
| `tipo_uso_palavra_codigo` | inteiro | Código do tipo de uso da palavra. | 4819 |
| `tipo_uso_palavra_sigla` | texto | Sigla do tipo de uso da palavra. | DIS |
| `tipo_uso_palavra_descricao` | texto | Tipo de uso da palavra (discurso, pela ordem, como relator...). | Discurso |
| `tipo_uso_palavra_indicador_ativo` | texto | Se o tipo de uso da palavra ainda é usado (Sim ou Não). | Sim |
| `data_pronunciamento` | texto | Dia do pronunciamento (YYYY-MM-DD). | 2024-02-27 |
| `sigla_partido_parlamentar_na_data` | texto ou nulo | Partido na data: do senador nos discursos, do orador nos apartes. | PT |
| `uf_parlamentar_na_data` | texto ou nulo | UF na data: do senador nos discursos, do orador nos apartes. | RS |
| `sigla_casa_pronunciamento` | texto | Sigla da casa do pronunciamento. | SF |
| `nome_casa_pronunciamento` | texto | Casa do pronunciamento, por extenso. | Senado Federal |
| `texto_resumo` | texto ou nulo | Resumo do pronunciamento. | Solidariedade ao povo de Maceió (AL) pela crise ambiental que enfrentam |
| `indexacao` | texto ou nulo | Termos de indexação, separados por vírgula (às vezes em mais de uma linha). | SOLIDARIEDADE, POPULAÇÃO, MACEIO (AL), DESASTRE, CALAMIDADE PUBLICA, EMPRESA DE MINERAÇÃO. |
| `url_texto` | texto | Página do texto integral no site do Senado. | https://www25.senado.leg.br/web/atividade/pronunciamentos/-/p/texto/502944 |
| `url_texto_binario` | texto | Texto integral em arquivo. | https://legis.senado.gov.br/disse/dadosabertos/arquivoTextoPronunciamento/502944 |
| `publicacoes` | lista de objetos | Publicações no diário: veículo, data, páginas, republicação e endereço. | [{'DescricaoVeiculoPublicacao': 'DSF', 'DataPublicacao': '2023-12-05', 'NumeroPagInicioPublicacao': '25', 'NumeroPagFimPublicacao': '28', 'IndicadorRepublicacao': 'Não', 'UrlDiario': 'http://legis.senado.leg.br/diarios/BuscaDiario?tipDiario=1&datDiario=05/12/2023&paginaDireta=25'}] |
| `codigo_sessao` | inteiro ou nulo | Código da sessão (nulo no pronunciamento sem sessão plenária). | 385968 |
| `sigla_casa_sessao` | texto ou nulo | Sigla da casa da sessão. | SF |
| `nome_casa_sessao` | texto ou nulo | Casa da sessão, por extenso. | Senado Federal |
| `codigo_sessao_legislativa` | inteiro ou nulo | Código da sessão legislativa. | 868 |
| `sigla_tipo_sessao` | texto ou nulo | Sigla do tipo de sessão. | DOR |
| `numero_sessao` | inteiro ou nulo | Número da sessão. | 8 |
| `data_sessao` | texto ou nulo | Dia da sessão (YYYY-MM-DD). | 2024-02-27 |
| `hora_inicio_sessao` | texto ou nulo | Hora de início da sessão. | 14:00:00 |
| `aparteantes` | lista de objetos | Quem aparteou o discurso: código e nome do parlamentar. | [{'CodigoParlamentar': '5976', 'NomeAparteante': 'Eduardo Girão'}] |

## `senado.senadores_filiacoes()`

Schema: `OutputSenadoSenadoresFiliacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `partido_codigo_partido` | inteiro ou nulo | Código do partido; falta em parte das filiações antigas. | 521 |
| `partido_sigla_partido` | texto ou nulo | Sigla do partido. | REPUBLICANOS |
| `partido_nome_partido` | texto | Nome do partido. | Republicanos |
| `data_filiacao` | texto ou nulo | Filiação; nas antigas, às vezes só o ano, em `ano_filiacao`. | 2025-11-12 |
| `data_desfiliacao` | texto ou nulo | Desfiliação, se houve. | 2025-11-10 |
| `ano_filiacao` | inteiro ou nulo | Ano da filiação, nas antigas sem data. | 1988 |
| `ano_desfiliacao` | inteiro ou nulo | Ano da desfiliação, nas antigas sem data. | 1945 |

## `senado.senadores_historico_academico()`

Schema: `OutputSenadoSenadoresHistoricoAcademico`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `nome_curso` | texto | Curso. | licenciatura e bacharelado em Historia |
| `grau_instrucao` | texto ou nulo | Grau de instrução. | Superior |
| `estabelecimento` | texto ou nulo | Instituição. | Universidade Federal do Amapá, UNIFAP |
| `local` | texto ou nulo | Cidade da instituição. | Macapá |

## `senado.senadores_legislatura()`

Schema: `OutputSenadoSenadoresLegislatura`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `legislatura` | inteiro ou nulo | Legislatura pedida em `legislatura`; nula na consulta por intervalo. | 57 |
| `codigo_parlamentar` | inteiro | Código do senador, o `id_senador` das tabelas por senador. | 5672 |
| `codigo_publico_na_leg_atual` | inteiro ou nulo | Código público do senador na legislatura atual, se tiver mandato nela. | 800 |
| `nome_parlamentar` | texto | Nome parlamentar. | Alan Rick |
| `nome_completo_parlamentar` | texto | Nome civil completo. | Alan Rick Miranda |
| `sexo_parlamentar` | texto | Sexo, por extenso. | Masculino |
| `url_foto_parlamentar` | texto ou nulo | Foto oficial. | http://www.senado.leg.br/senadores/img/fotos-oficiais/senador5672.jpg |
| `url_pagina_parlamentar` | texto ou nulo | Página do senador no site do Senado. | http://www25.senado.leg.br/web/senadores/senador/-/perfil/5672 |
| `url_pagina_particular` | texto ou nulo | Página pessoal informada pelo senador. | http://www.petecao.com.br/ |
| `email_parlamentar` | texto ou nulo | E-mail institucional. | sen.alanrick@senado.leg.br |
| `sigla_partido_parlamentar` | texto ou nulo | Partido atual, ou o último. | REPUBLICANOS |
| `uf_parlamentar` | texto ou nulo | UF do mandato atual, ou do último. | AC |
| `forma_tratamento` | texto | Forma de tratamento, como a API escreve. | Senador |
| `mandatos` | lista de objetos | Mandatos do senador na legislatura (quase sempre um) ou no intervalo, com os campos como a API os escreve; `Suplentes` e `Exercicios` são sempre listas. Os mesmos dados, em colunas, estão em `senado.senadores_mandatos()`. | [{'CodigoMandato': '570', 'UfParlamentar': 'SP', 'PrimeiraLegislaturaDoMandato': {'NumeroLegislatura': '56', 'DataInicio': '2019-02-01', 'DataFim': '2023-01-31'}, 'SegundaLegislaturaDoMandato': {'NumeroLegislatura': '57', 'DataInicio': '2023-02-01', 'DataFim': '2027-01-31'}, 'DescricaoParticipacao': '1º Suplente', 'Titular': {'DescricaoParticipacao': 'Titular', 'CodigoParlamentar': '5666', 'NomeParlamentar': 'Major Olimpio'}, 'Exercicios': [{'CodigoExercicio': '2966', 'DataInicio': '2021-03-31'}], 'Suplentes': []}] |

## `senado.senadores_licencas()`

Schema: `OutputSenadoSenadoresLicencas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo` | inteiro | Código da licença. | 27845 |
| `data_inicio` | texto | Início da licença. | 2026-10-08 |
| `data_inicio_prevista` | texto ou nulo | Início previsto. | 2026-10-08 |
| `data_fim` | texto ou nulo | Fim da licença. | 2026-10-08 |
| `data_fim_prevista` | texto ou nulo | Fim previsto. | 2026-10-08 |
| `sigla_tipo_afastamento` | texto | Tipo do afastamento. | LICENCA_ATIVIDADE_PARLAMENTAR |
| `descricao_tipo_afastamento` | texto | Descrição do tipo. | Missão política ou cultural de interesse parlamentar |

## `senado.senadores_mandatos()`

Schema: `OutputSenadoSenadoresMandatos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `codigo_mandato` | inteiro ou nulo | Código do mandato; falta nos mandatos antigos e no registro avulso. | 596 |
| `uf_parlamentar` | texto | UF do mandato. | AC |
| `primeira_legislatura_do_mandato_numero_legislatura` | inteiro | Primeira legislatura do mandato. | 57 |
| `primeira_legislatura_do_mandato_data_inicio` | texto | Início da primeira legislatura. | 2023-02-01 |
| `primeira_legislatura_do_mandato_data_fim` | texto | Fim da primeira legislatura. | 2027-01-31 |
| `segunda_legislatura_do_mandato_numero_legislatura` | inteiro | Segunda legislatura do mandato. | 58 |
| `segunda_legislatura_do_mandato_data_inicio` | texto | Início da segunda legislatura. | 2027-02-01 |
| `segunda_legislatura_do_mandato_data_fim` | texto | Fim da segunda legislatura. | 2031-01-31 |
| `descricao_participacao` | texto ou nulo | Titular ou suplente; falta nos mandatos antigos e no registro avulso. | Titular |
| `titular_codigo_parlamentar` | inteiro ou nulo | Código do titular, quando o mandato é de suplente. | 4605 |
| `titular_nome_parlamentar` | texto ou nulo | Nome do titular, quando o mandato é de suplente. | Flávio Dino |
| `titular_descricao_participacao` | texto ou nulo | Participação do titular. | Titular |
| `suplentes` | lista de objetos | Suplentes do mandato. | [{'DescricaoParticipacao': '1º Suplente', 'CodigoParlamentar': '5615', 'NomeParlamentar': 'Gilberto Piselo'}] |
| `exercicios` | lista de objetos | Períodos de exercício do mandato, com a causa do afastamento ao fim de cada um. | [{'CodigoExercicio': '2810', 'DataInicio': '2017-01-14', 'DataFim': '2023-01-31', 'SiglaCausaAfastamento': 'TER', 'DescricaoCausaAfastamento': 'Término do mandato'}] |
| `partidos` | lista de objetos | Partidos do senador durante o mandato. | [{'CodigoPartido': '20', 'Sigla': 'PDT', 'Nome': 'Partido Democrático Trabalhista', 'DataFiliacao': '2009-11-05'}] |

## `senado.senadores_pensionistas()`

Schema: `OutputSenadoSenadoresPensionistas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome` | texto | Nome do pensionista. | PENSIONISTA 1 |
| `tipo` | texto | Tipo de pensionista, igual em toda a lista. | PENSIONISTA-SENADOR |
| `data_inicio` | texto | Início da pensão (DD/MM/AAAA). | 25/12/2010 |
| `data_fim` | texto | Fim da pensão (DD/MM/AAAA), ou `---` na pensão sem data para acabar. | --- |

## `senado.senadores_profissoes()`

Schema: `OutputSenadoSenadoresProfissoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro | Senador pedido em `id_senador`. | 5672 |
| `nome_profissao` | texto | Profissão. | Empresário |
| `indicador_atividade_principal` | texto | Se é a atividade principal (Sim ou Não). | Não |

## `senado.servidores()`

Schema: `OutputSenadoServidores`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `recorte` | texto ou nulo | Recorte pedido em `recorte`, ou nulo. | ativos |
| `sequencial` | inteiro | Código no cadastro da API, que não é a matrícula. | 3016498 |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `vinculo` | texto | Vínculo: EFETIVO, COMISSIONADO, REQUISITADO, PARLAMENTAR ou EXERCICIO_PROVISORIO. | COMISSIONADO |
| `situacao` | texto ou nulo | Situação: ATIVO, APOSENTADO ou DESLIGADO. | DESLIGADO |
| `cargo_nome` | texto ou nulo | Cargo. | TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO |
| `padrao` | texto ou nulo | Padrão do cargo efetivo. | M36 |
| `especialidade` | texto ou nulo | Especialidade (igual ao cargo em todos os registros vistos). | TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO |
| `funcao_codigo` | inteiro ou nulo | Código da função. Nulo com `formato="csv"`, que não o traz. | 96 |
| `funcao_nome` | texto ou nulo | Função comissionada. | AJUDANTE PARLAMENTAR JÚNIOR |
| `lotacao_sigla` | texto ou nulo | Sigla da lotação. | NAPOSE |
| `lotacao_nome` | texto ou nulo | Lotação. | Aposentados - SEEP |
| `categoria_codigo` | texto | Código da categoria. | TL |
| `categoria_nome` | texto | Categoria. | TECNICO LEGISLATIVO |
| `cedido_tipo_cessao` | texto ou nulo | Sentido da cessão: `para SF` ou `pelo SF`. | pelo SF |
| `cedido_orgao_origem` | texto ou nulo | Órgão de origem do cedido ao Senado. | CÂMARA DOS DEPUTADOS |
| `cedido_orgao_destino` | texto ou nulo | Órgão de destino do cedido pelo Senado. | STF |
| `ano_admissao` | inteiro | Ano da admissão. | 2011 |

## `senado.servidores_aposentados()`

Schema: `OutputSenadoServidoresAposentados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `vinculo` | texto ou nulo | Vínculo pedido em `vinculo`, ou nulo. | efetivos |
| `matricula_efetivo` | inteiro ou nulo | Matrícula pedida em `matricula_efetivo`, ou nulo. | 38511 |
| `matricula_comissionado` | inteiro ou nulo | Matrícula pedida em `matricula_comissionado`, ou nulo. | 141796 |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `matricula` | inteiro | Matrícula no Senado. | 38511 |
| `categoria` | texto | Categoria. | TÉCNICO |
| `cargo` | texto ou nulo | Cargo. | TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO |
| `data_aposentadoria` | texto | Dia da aposentadoria (DD/MM/AAAA). | 20/12/2016 |
| `tipo_aposentadoria` | texto ou nulo | Tipo; a API escreve a voluntária com e sem acento. | VOLUNTARIA |

## `senado.servidores_ativos()`

Schema: `OutputSenadoServidoresAtivos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `tipo_vinculo` | texto | Vínculo: EFETIVO, COMISSIONADO ou REQUISITADO. | EFETIVO |
| `data_admissao` | texto | Dia da admissão (DD/MM/AAAA). | 02/12/2019 |
| `cargo` | texto ou nulo | Cargo; só o efetivo o tem. | TÉCNICO DE PROCESSO INDUSTRIAL GRÁFICO |
| `categoria` | texto ou nulo | Categoria; só o efetivo a tem. | TECNICO LEGISLATIVO |
| `funcao` | texto ou nulo | Função comissionada. | CHEFE DE SERVIÇO |
| `afastamento` | texto ou nulo | Afastamento em curso (férias, licença, cessão). | SERVIDOR EM FÉRIAS |
| `isencao_ponto` | texto ou nulo | Regime especial de frequência, com o ato que o concedeu. | Servidor sob regime especial de frequência |
| `jornada_semanal` | texto | Jornada semanal. | 35 Horas |
| `hierarquia_completa` | lista de objetos | Lotação, do Senado até a unidade: `nome` (sigla e nome), `prefixo` e `nivel` de cada degrau. | [{'nome': 'SF - Senado Federal', 'prefixo': '1.', 'nivel': 1}] |

## `senado.servidores_cedidos_ao_senado()`

Schema: `OutputSenadoServidoresCedidosAoSenado`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `grupo` | texto | Grupo pedido em `grupo`. | cedidos/para-senado |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `matricula` | inteiro | Matrícula no Senado. | 348603 |
| `data_exercicio` | texto | Dia do início do exercício (DD/MM/AAAA). | 15/02/2019 |
| `lotacao` | texto | Lotação no Senado. | Secretaria de Relações Internacionais |
| `orgao_origem` | texto ou nulo | Órgão de origem; só `cedidos/para-senado` o traz. | TRIBUNAL REGIONAL FEDERAL DA 1ª REGIÃO |

## `senado.servidores_cedidos_pelo_senado()`

Schema: `OutputSenadoServidoresCedidosPeloSenado`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `matricula` | inteiro | Matrícula no Senado. | 105081 |
| `cargo` | texto | Cargo no Senado. | ANALISTA DE TECNOLOGIA DA INFORMAÇÃO |
| `categoria` | texto | Categoria. | ANALISTA LEGISLATIVO |
| `orgao` | texto | Órgão de destino, pelo nome ou pela sigla. | CÂMARA DOS DEPUTADOS |

## `senado.servidores_exonerados()`

Schema: `OutputSenadoServidoresExonerados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `matricula` | inteiro | Matrícula no Senado. | 407681 |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `forma_vacancia` | texto | EXONERAÇÃO ou EXONERAÇÃO A PEDIDO. | EXONERAÇÃO |
| `data_exercicio` | texto | Dia do início do exercício (DD/MM/AAAA). | 27/03/2023 |
| `data_vacancia` | texto | Dia da exoneração (DD/MM/AAAA). | 23/12/2026 |

## `senado.servidores_pensionistas()`

Schema: `OutputSenadoServidoresPensionistas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `sequencial` | inteiro | Código no cadastro da API, que não é a matrícula. | 4221494 |
| `nome` | texto | Nome, como a API o publica. | PESSOA FICTÍCIA 1 |
| `vinculo` | texto | Vínculo do instituidor: EFETIVO, COMISSIONADO ou PARLAMENTAR. | EFETIVO |
| `fundamento` | texto | Fundamento legal da pensão. | L 8112/90-VITALICIA Art. 217, I, "c" |
| `categoria_codigo` | texto | Código da categoria do instituidor. | TL |
| `categoria_nome` | texto | Categoria do instituidor. | TECNICO LEGISLATIVO |
| `cargo_nome` | texto ou nulo | Cargo do instituidor. | ASSISTENTE DE PLENÁRIOS E PORTARIA |
| `funcao_codigo` | inteiro ou nulo | Código da função do instituidor. | 10018 |
| `funcao_nome` | texto ou nulo | Função do instituidor. | CHEFE DE SEÇÃO (APOSENTADO) |
| `nome_instituidor` | texto | Nome de quem instituiu a pensão, como a API o publica. | PESSOA FICTÍCIA 2 |
| `ano_exercicio` | inteiro | Ano em que o instituidor entrou em exercício. | 1974 |
| `data_obito` | texto ou nulo | Dia do óbito do instituidor (AAAA-MM-DD). | 2014-08-22 |
| `data_inicio_pensao` | texto | Dia do início da pensão (AAAA-MM-DD). | 2014-08-22 |

## `senado.servidores_referencias()`

Schema: `OutputSenadoServidoresReferencias`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `tabela` | texto | Lista pedida em `tabela`. | lotacoes |
| `sigla` | texto ou nulo | Sigla da lotação; nula nos cargos, que só têm nome. | ASCONT |
| `nome` | texto | Nome. Nas lotações, vem com espaços à esquerda, como a API os escreve. | ASSESSORIA AO COMITÊ DE CONTRATAÇÕES |

## `senado.sessoes()`

Schema: `OutputSenadoSessoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `dia_util` | inteiro ou nulo | Dia do mês da sessão. | 19 |
| `data` | texto | Dia da sessão (AAAA-MM-DD). | 2024-12-19 |
| `dia_semana` | texto ou nulo | Dia da semana. | quinta-feira |
| `mes` | texto ou nulo | Mês, por extenso. | Dezembro |
| `horario` | texto ou nulo | Horário, como a agenda o escreve. | 10 horas  |
| `hora` | texto ou nulo | Horário (H:MM). | 10:00 |
| `tipo_sessao` | texto ou nulo | Tipo da sessão (deliberativa, não deliberativa, especial, solene, conjunta...). | SESSÃO CONJUNTA |
| `codigo_sessao` | inteiro | Código da sessão, o `id_sessao` da pauta e do detalhe; repete na sessão de mais de um dia. | 444467 |
| `casa` | texto ou nulo | SF (Senado) ou CN (Congresso). | CN |
| `sessao_legislativa` | inteiro ou nulo | Sessão legislativa (o ano da legislatura). | 2 |
| `legislatura` | inteiro ou nulo | Número da legislatura. | 57 |
| `codigo_situacao_sessao` | inteiro ou nulo | Código da situação. | 40 |
| `situacao_sessao` | texto ou nulo | Situação da sessão (Encerrada, Cancelada, Agendada...). | Encerrada |
| `realizada_status` | texto ou nulo | Sim ou Não. | Sim |
| `oradores` | lista de objetos | Oradores, por tipo (inscritos, comunicações...), com os de cada tipo em `OradorSessao` (sempre lista); vazia sem. | [{'DescricaoTipoOrador': 'Oradores Inscritos', 'CodigoTipoOrador': '13', 'OradorSessao': [{'Ordem': '4', 'Parlamentar': 'Deputado Lindbergh Farias', 'IndicadorCancelado': 'N'}]}] |
| `materias` | lista de objetos | Matérias da pauta; vazia sem. | [{'CodigoMateria': '165205', 'Identificacao': 'PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n', 'SiglaMateria': 'PLN', 'NumeroMateria': '00026', 'AnoMateria': '2024', 'DescricaoIdentificacaoMateria': 'PLN 26/2024', 'SiglaCasaIniciadora': 'CN', 'Origem': 'nº 982 de 2024, na Casa de origem', 'Ementa': 'Estima a receita e fixa a despesa da União para o exercício financeiro de 2025.', 'Apreciacao': 'Discussão, em turno único', 'ApreciacaoPapeleta': 'Discussão, em turno único, do Projeto de Lei do Congresso Nacional nº 26, de 2024, do(a) , que ', 'EmentaPapeleta': 'estima a receita e fixa a despesa da União para o exercício financeiro de 2025.', 'Cabecalho': 'PLOA 2025', 'TipoPauta': 'O', 'DescricaoTipoPauta': 'Pauta', 'SequenciaOrdem': '1'}] |
| `numero_sessao` | texto ou nulo | Número da sessão, por extenso. | 36ª SESSÃO  |
| `local_sessao` | texto ou nulo | Local da sessão. | Plenário do Senado Federal |
| `evento_descricao_tipo_evento` | texto ou nulo | Tipo do evento (sessão especial, sessão do Congresso). | Sessão do Congresso Nacional |
| `evento_data` | texto ou nulo | Dia do evento, por extenso. | 19 de dezembro de 2024 |
| `evento_dia_semana` | texto ou nulo | Dia da semana do evento. | quinta-feira |
| `evento_horario` | texto ou nulo | Horário do evento. | às 10 horas |
| `evento_tipo_sessao` | texto ou nulo | Tipo de sessão do evento. | (SESSÃO CONJUNTA )  |
| `evento_descricao_evento` | texto ou nulo | Finalidade do evento. | Destinada à deliberação do Projeto de Lei do Congresso Nacional n° 26 de 2024 (PLOA 2025). |
| `evento_origem_autor_requerimento` | lista de objetos ou nulo | Requerimentos que pediram a sessão, com o autor; nula sem evento ou sem requerimento. | [{'Origem': 'REQUERIMENTO nº 566, de 2016', 'DataAprovacao': '2016-09-08', 'IndicadorTextoNegrito': '0'}] |
| `evento_fim_inscricao` | texto ou nulo | Prazo de inscrição dos oradores. | (Até as 13h50min de 19.12.2024) |
| `evento_indicador_publica_orador` | texto ou nulo | Se a agenda publica os oradores: 0 ou 1. | 0 |
| `comunicado` | texto ou nulo | Aviso da agenda sobre a sessão. | TODAS AS DELIBERAÇÕES LEGISLATIVAS ESTÃO SOBRESTADAS |
| `pauta_confirmada` | texto ou nulo | Sim ou Não. | Sim |
| `tipo_presenca` | texto ou nulo | P (presencial), R (remota) ou S (semipresencial). | P |
| `descricao_tipo_presenca` | texto ou nulo | Tipo de presença. | Presencial |

## `senado.sessoes_congresso()`

Schema: `OutputSenadoSessoesCongresso`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `dia_util` | inteiro ou nulo | Dia do mês da sessão. | 19 |
| `data` | texto | Dia da sessão (AAAA-MM-DD). | 2024-12-19 |
| `dia_semana` | texto ou nulo | Dia da semana. | quinta-feira |
| `mes` | texto ou nulo | Mês, por extenso. | Dezembro |
| `horario` | texto ou nulo | Horário, como a agenda o escreve. | 10 horas  |
| `hora` | texto ou nulo | Horário (H:MM). | 10:00 |
| `tipo_sessao` | texto ou nulo | Tipo da sessão (deliberativa, não deliberativa, especial, solene, conjunta...). | SESSÃO CONJUNTA |
| `codigo_sessao` | inteiro | Código da sessão, o `id_sessao` da pauta e do detalhe; repete na sessão de mais de um dia. | 444467 |
| `casa` | texto ou nulo | SF (Senado) ou CN (Congresso). | CN |
| `sessao_legislativa` | inteiro ou nulo | Sessão legislativa (o ano da legislatura). | 2 |
| `legislatura` | inteiro ou nulo | Número da legislatura. | 57 |
| `codigo_situacao_sessao` | inteiro ou nulo | Código da situação. | 40 |
| `situacao_sessao` | texto ou nulo | Situação da sessão (Encerrada, Cancelada, Agendada...). | Encerrada |
| `realizada_status` | texto ou nulo | Sim ou Não. | Sim |
| `oradores` | lista de objetos | Oradores, por tipo (inscritos, comunicações...), com os de cada tipo em `OradorSessao` (sempre lista); vazia sem. | [{'DescricaoTipoOrador': 'Oradores Inscritos', 'CodigoTipoOrador': '13', 'OradorSessao': [{'Ordem': '1', 'Parlamentar': 'Senador Telmário Mota'}, {'Ordem': '2', 'Parlamentar': 'Deputado Paes Landim'}, {'Ordem': '3', 'Parlamentar': 'Deputado Elmano Férrer'}]}] |
| `materias` | lista de objetos | Matérias da pauta, com o número sem zeros à esquerda; vazia sem. | [{'CodigoMateria': '165205', 'Identificacao': 'PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n', 'SiglaMateria': 'PLN', 'NumeroMateria': '26', 'AnoMateria': '2024', 'DescricaoIdentificacaoMateria': 'PLN 26/2024', 'SiglaCasaIniciadora': 'CN', 'Origem': 'nº 982 de 2024, na Casa de origem', 'Ementa': 'Estima a receita e fixa a despesa da União para o exercício financeiro de 2025.', 'Apreciacao': 'Discussão, em turno único', 'ApreciacaoPapeleta': 'Discussão, em turno único, do Projeto de Lei do Congresso Nacional nº 26, de 2024, do(a) , que ', 'EmentaPapeleta': 'estima a receita e fixa a despesa da União para o exercício financeiro de 2025.', 'Cabecalho': 'PLOA 2025', 'TipoPauta': 'O', 'DescricaoTipoPauta': 'Pauta', 'SequenciaOrdem': '1'}] |
| `numero_sessao` | texto ou nulo | Número da sessão no ano, por extenso. | 16ª Sessão |
| `local_sessao` | texto ou nulo | Local da sessão. | Plenário do Senado Federal |
| `evento_descricao_tipo_evento` | texto ou nulo | Tipo do evento (sessão especial, sessão do Congresso). | Sessão do Congresso Nacional |
| `evento_data` | texto ou nulo | Dia do evento, por extenso. | 19 de dezembro de 2024 |
| `evento_dia_semana` | texto ou nulo | Dia da semana do evento. | quinta-feira |
| `evento_horario` | texto ou nulo | Horário do evento. | às 10 horas |
| `evento_tipo_sessao` | texto ou nulo | Tipo de sessão do evento. | (SESSÃO CONJUNTA)  |
| `evento_descricao_evento` | texto ou nulo | Finalidade do evento. | Destinada à deliberação do Projeto de Lei do Congresso Nacional n° 26 de 2024 (PLOA 2025). |
| `evento_origem_autor_requerimento` | lista de objetos ou nulo | Requerimentos que pediram a sessão, com o autor; nula sem evento ou sem requerimento. | [{'Origem': 'Veto nº 51, de 2025', 'NomeAutor': 'Presidência da República', 'DataAprovacao': '2026-05-19', 'TextoRequerimento': '(dispositivos 4, 5, 23 e 25)', 'IndicadorTextoNegrito': '0'}] |
| `evento_fim_inscricao` | texto ou nulo | Prazo de inscrição dos oradores. | (Até as 13h50min de 19.12.2024) |
| `evento_indicador_publica_orador` | texto ou nulo | Se a agenda publica os oradores: 0 ou 1. | 0 |
| `codigo_tipo_sessao` | inteiro ou nulo | Código do tipo de sessão. | 45 |
| `sigla_tipo_sessao` | texto ou nulo | SOL (solene), CNJ (conjunta) ou SDR (deliberativa remota). | CNJ |
| `feriado` | texto ou nulo | Feriado ou recesso no dia da sessão. | Recesso Parlamentar |

## `senado.sessoes_detalhes()`

Schema: `OutputSenadoSessoesDetalhes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro | Código da sessão, o `codigo_sessao` da agenda. | 273718 |
| `data_prevista` | texto | Início previsto (AAAA-MM-DD HH:MM:SS). | 2021-12-20 14:00:00 |
| `tipo_publicidade` | texto ou nulo | P (pública) ou outra. | P |
| `sessao_legislativa_codigo` | inteiro ou nulo | Código da sessão legislativa. | 865 |
| `sessao_legislativa_numeroegislatura` | inteiro ou nulo | Número da legislatura (o nome do campo é o da API). | 56 |
| `sessao_legislativa_numero_sessao` | inteiro ou nulo | Número da sessão legislativa na legislatura. | 3 |
| `sessao_legislativa_tipo_sessao` | texto ou nulo | O (ordinária) ou E (extraordinária). | O |
| `sessao_legislativa_descricao` | texto ou nulo | Tipo da sessão legislativa. | Ordinária |
| `sessao_legislativa_data_inicio` | texto ou nulo | Início da sessão legislativa. | 2021-02-02 00:00:00 |
| `sessao_legislativa_data_fim` | texto ou nulo | Fim da sessão legislativa. | 2021-12-22 00:00:00 |
| `sessao_legislativa_data_inicio_intervalo` | texto ou nulo | Início do recesso de meio de ano. | 2021-07-20 00:00:00 |
| `sessao_legislativa_data_fim_intervalo` | texto ou nulo | Fim do recesso de meio de ano. | 2021-08-01 00:00:00 |
| `cod_sessao_ordia` | inteiro ou nulo | Código da sessão na Ordem do Dia. | 24906 |
| `tipo_sessao_codigo` | inteiro ou nulo | Código do tipo de sessão. | 71 |
| `tipo_sessao_sigla_casa` | texto ou nulo | Casa do tipo de sessão. | CN |
| `tipo_sessao_sigla` | texto ou nulo | Sigla do tipo de sessão. | SDR |
| `tipo_sessao_nome` | texto ou nulo | Tipo de sessão. | Sessão Deliberativa Remota (CN) |
| `tipo_sessao_ativo` | texto ou nulo | S ou N. | S |
| `tipo_sessao_tipo_deliberativa` | texto ou nulo | S ou N. | S |
| `tipo_sessao_iri` | texto ou nulo | IRI do tipo de sessão. | http://www.senado.leg.br/eplenario#tipo-sessao-cn-sessao-deliberativa-remota |
| `tipo_sessao_codigo_legis` | inteiro ou nulo | Código do tipo no sistema legislativo. | 205 |
| `tipo_sessao_iri_tipo_sessao_geral` | texto ou nulo | IRI do tipo geral de sessão. | http://www.senado.leg.br/eplenario#tipo-sessao-sf-sessao-especial |
| `tipo_situacao_codigo` | inteiro ou nulo | Código da situação. | 32 |
| `tipo_situacao_nome` | texto ou nulo | Situação (Encerrada, Cancelada...). | Cancelada |
| `tipo_situacao_realizada` | texto ou nulo | S ou N. | N |
| `tipo_situacao_ativo` | texto ou nulo | S ou N. | S |
| `tipo_situacao_definitiva` | texto ou nulo | S ou N. | S |
| `tipo_situacao_iri` | texto ou nulo | IRI da situação. | http://www.senado.leg.br/eplenario#tipo-situacao-sessao-cancelada |
| `tipo_situacao_codigo_legis` | inteiro ou nulo | Código da situação no sistema legislativo. | 9 |
| `horario_determinado` | texto ou nulo | S ou N. | S |
| `finalidade` | texto ou nulo | Finalidade da sessão. | Destinada à deliberação do Projeto de Lei do Congresso Nacional nº 19 de 2021 (PLOA). |
| `informacao` | texto ou nulo | Notas da sessão, em geral a finalidade; às vezes o histórico das mudanças de situação, com o usuário que as fez. | Conselho do Prêmio Trânsito Seguro - Gesto Redobrado para o Futuro. |
| `local` | texto ou nulo | Local da sessão. | Plenário da Câmara dos Deputados |
| `sigla_casa` | texto ou nulo | SF ou CN. | CN |
| `deliberativo` | texto ou nulo | S ou N. | S |
| `revisado` | texto ou nulo | S ou N. | S |
| `origem` | texto ou nulo | Origem do registro. | O |
| `dth_inclusao` | texto ou nulo | Inclusão do registro. | 2021-12-20 18:29:03 |
| `tipo_presenca` | texto ou nulo | P (presencial), R (remota) ou S (semipresencial). | R |
| `link_remoto` | texto ou nulo | Link da sessão remota. | https://senado-leg-br.zoom.us/j/97209390699 |
| `link_video` | texto ou nulo | Vídeo da sessão. | https://www.youtube.com/watch?v=2GWL1KWIVWc |
| `info_acesso_remoto` | texto ou nulo | Acesso à sessão remota. | ID da reunião: 972 0939 0699 |
| `publica_link_remoto` | texto ou nulo | S ou N. | N |
| `permite_presenca` | texto ou nulo | S ou N. | S |
| `permite_voto` | texto ou nulo | S ou N. | N |
| `contem_votacao_secreta` | texto ou nulo | S ou N. | N |
| `publica_pauta` | texto ou nulo | S ou N. | S |
| `comunicado` | texto ou nulo | Aviso sobre a sessão. | TODAS AS DELIBERAÇÕES LEGISLATIVAS ESTÃO SOBRESTADAS. |
| `leituras_materia` | lista de objetos | Matérias lidas na sessão; vazia sem. | [{'codLeituraMateria': '70994', 'sglTipoMateria': 'RQS', 'numMateria': '394', 'anoMateria': '2018', 'txtAutor': 'Senadora Vanessa Grazziotin', 'txtEmenta': 'Voto de pesar pelo falecimento do Sr. Waldir Pires ', 'txtDespacho': 'À publicação. Encaminhe-se', 'txtObservacao': None, 'codProtocolo': 'SF189455541639', 'indLeitura': 'E', 'codParteSessao': '70981', 'codLeituraLegis': '7751031', 'codItemPauta': None, 'idProcessoReferencia': None, 'txtIdentificacao': None, 'codEvento': '70993', 'evento': {'codEvento': '70993', 'dthEvento': '2018-06-28 11:28:44', 'dthRegistro': '2018-06-28 12:52:08', 'codOperador': '33352', 'indRevisado': None, 'indVerificado': None}}] |
| `oradores` | lista de objetos | Oradores inscritos; vazia sem. | [{'codigo': '70966', 'codigoEncontroLegislativo': '70961', 'sequencial': '3', 'status': '0', 'oradorOrdia': 'S', 'sequencialInscricao': '3', 'codTipoOrador': '13', 'codUsoPalavra': None, 'dthInclusao': '2019-06-18 10:42:58', 'codItemPauta': None, 'itemPauta': None, 'codParlamentarInscricao': None, 'parlamentarInscricao': None, 'cancelado': 'N', 'permuta': None, 'txtTokenAutenticacao': None, 'agente': {'codigo': '13063', 'codigoParlamentar': '558', 'parlamentar': None, 'codigoConvidado': None, 'convidado': None}, 'codEvento': None, 'evento': None, 'codTipoUsoPalavra': '4819', 'tipoUsoPalavra': {'codigo': '4819', 'ativo': 'S', 'sequencial': '2', 'iri': 'http://www.senado.leg.br/eplenario#tipo-uso-palavra-discurso', 'codigoEscriba': '2', 'descricao': 'Discurso', 'apreciacao': 'N', 'mnemonico': 'DIS', 'palavraAta': 'S', 'fundamentacao': 'Discurso, como orador inscrito, durante o período do expediente (art. 14, I)\nDiscurso como orador inscrito, após Ordem do Dia (art. 14, XI e art. 176)', 'descricaoTipoUsoPalavra': 'Para discursar'}}] |
| `segmentos` | lista de objetos | Partes da sessão de mais de um dia, uma por dia; vazia sem. | [{'codigo': '102', 'codigoEncontroLegislativo': '70643', 'dthInicioPrevista': '2018-06-26 11:00:00', 'dthTerminoPrevista': '2018-06-26 11:59:59', 'indHorarioDeterminado': 'S', 'txtInformacao': None, 'obsHorario': None, 'txtLocal': 'Plenário da Câmara dos Deputados', 'codSessaoOrdia': '70643', 'codigoEventoInicio': '70677', 'eventoInicio': {'codEvento': '70677', 'dthEvento': '2018-06-26 11:52:59', 'dthRegistro': '2018-06-26 11:54:20', 'codOperador': '16433', 'indRevisado': None, 'indVerificado': 'N'}, 'codEventoCriacao': '70791', 'eventoCriacao': {'codEvento': '70791', 'dthEvento': '2018-06-26 15:07:59', 'dthRegistro': '2018-06-26 15:28:26', 'codOperador': '33352', 'indRevisado': None, 'indVerificado': 'S'}, 'codigoEventoTermino': '70791', 'eventoTermino': {'codEvento': '70791', 'dthEvento': '2018-06-26 15:07:59', 'dthRegistro': '2018-06-26 15:28:26', 'codOperador': '33352', 'indRevisado': None, 'indVerificado': 'S'}, 'tipoSegmento': {'codigo': '1', 'nome': 'Primeira Parte'}, 'motivoTermino': {'codigo': '38', 'nome': 'Suspensa', 'realizada': 'S', 'ativo': 'S', 'definitiva': 'N', 'iri': 'http://www.senado.leg.br/eplenario#tipo-situacao-sessao-suspensa', 'codigoLegis': '4'}}] |
| `itens_pauta` | lista de objetos | Itens da pauta, os de `senado.sessoes_pauta()`, com `itensResultado` em lista; vazia sem. | [{'codigo': '39188', 'codigoEncontroLegislativo': '39183', 'codMateria': '128877', 'codigoOrdia': '56805', 'idIdentificacao': '5237763', 'sequencial': '2', 'codigoTipoApreciacao': '1', 'identificacao': 'Projeto de Resolução nº 12, de 2017\n\n', 'cabecalho': None, 'apreciacao': 'Discussão, em turno único, do Projeto de Resolução nº 12, de 2017, da Comissão Diretora, que', 'ementa': 'consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016.', 'rodape': None, 'historico': None, 'pauta': 'S', 'temporario': 'N', 'retirado': 'N', 'codigoTipoItemAnterior': None, 'adiado': 'N', 'itensRelacionado': None, 'tipoItemPauta': {'codigo': '12077', 'descricao': 'Pauta', 'iri': 'http://www.senado.leg.br/eplenario#tipo-item_pauta-pauta', 'ativo': 'S', 'iriTipoParte': 'http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia', 'tipoPautaOrdia': 'O', 'seqTipoItemPauta': '2', 'temporario': 'N'}, 'materiaLegislativa': {'codigo': '5237763', 'codMateria': '128877', 'idDocumentoManifestacao': '5237748', 'idCI': '5237755', 'idTipoCI': '361', 'codigoNatureza': '361', 'siglaTipoCI': 'FUNCIONAMENTO_SF', 'identificacao': 'PRS 12/2017', 'siglaIdentificacao': 'PRS', 'descricaoSiglaIdentificacao': 'Projeto de Resolução do Senado', 'numeroIdentificacao': '00012', 'anoIdentificacao': '2017', 'numRepublicacao': None, 'apelidoDocumento': None, 'apelido': None, 'idTipoDocumentoManifestacao': '78', 'siglaTipoDocumentoManifestacao': 'PROJETO_RESOLUCAO', 'descricaoTipoDocumentoManifestacao': 'Projeto de Resolução', 'descricaoDocumentoManifestacao': 'Consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016.', 'ementa': 'Consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016.', 'explicacaoEmenta': None, 'qualidadeAutografo': 'N', 'descricaoTipoPapelProcesso': None, 'identificacaoEnteJuridico': '13594', 'nomeEnteJuridico': 'Secretaria de Atas e Diários', 'codigoColegiado': '1998', 'identificacaoProcesso': '5237763', 'descricaoIdentificacaoProcesso': 'PRS 12/2017', 'descricaoObjetivoProcesso': None, 'idProcesso': '5237773', 'siglaIdentificacaoProcesso': 'PRS', 'numeroIdentificacaoProcesso': '00012', 'anoIdentificacaoProcesso': '2017', 'siglaMateBasica': 'PRS', 'numeroIdentBasica': '00012', 'anoIdentBasica': '2017', 'numeroRepublicacaoProcesso': None, 'numeroRepublicacaoMPV': None, 'codigoTramitacao': None, 'numeroSedol': 'SF173588147846', 'tipoEnteJuridico': '13588', 'siglaCasaLeitrura': 'SF', 'siglaCasaIdentificacao': 'SF', 'siglCasaIniciadora': 'SF', 'siglaCasaIdentBasica': 'SF', 'identificacaoExterna': None, 'descricaoIdentificacaoExterna': None, 'siglaIdentificacaoExterna': None, 'siglaMateOrigem': None, 'numeroIdentificacaoExterna': None, 'numeroOrigemExterna': None, 'anoIdentificacaoExterna': None, 'anoOrigemExterna': None, 'consolidacao': 'N', 'ehCodigo': 'N', 'orcamentaria': 'N', 'complementar': 'N', 'codigoProcessado': '0'}, 'itensResultado': []}] |
| `numeracoes_iniciais` | lista de objetos | Matérias numeradas na sessão; vazia sem. | [{'codNumeracao': '70995', 'codProtocolo': 'SF189455541639', 'sglTipoMateria': 'RQS', 'numMateria': '394', 'anoMateria': '2018', 'idDoma': '7750987', 'txtAutor': 'Senadora Vanessa Grazziotin', 'idLegis': None, 'indNaoUsado': None, 'codigoEncontroLegislativo': '70961', 'codEvento': '70993', 'evento': {'codEvento': '70993', 'dthEvento': '2018-06-28 11:28:44', 'dthRegistro': '2018-06-28 12:52:08', 'codOperador': '33352', 'indRevisado': None, 'indVerificado': None}}] |
| `encontro_realizado_codigo_encontro_legislativo` | inteiro ou nulo | Sessão realizada, igual a `codigo`; nula na não realizada. | 39183 |
| `encontro_realizado_num_encontro` | inteiro ou nulo | Número da sessão realizada. | 52 |
| `encontro_realizado_dth_termino_prevista` | texto ou nulo | Término previsto. | 2017-04-27 16:11:00 |
| `encontro_realizado_codigo_evento_inicio` | inteiro ou nulo | Evento de abertura. | 39229 |
| `encontro_realizado_evento_inicio_cod_evento` | inteiro ou nulo | Evento de abertura. | 39229 |
| `encontro_realizado_evento_inicio_dth_evento` | texto ou nulo | Abertura da sessão. | 2017-04-27 11:45:00 |
| `encontro_realizado_evento_inicio_dth_registro` | texto ou nulo | Registro da abertura. | 2017-04-27 11:45:20 |
| `encontro_realizado_evento_inicio_cod_operador` | inteiro ou nulo | Código interno de quem registrou a abertura. | 33355 |
| `encontro_realizado_evento_inicio_ind_verificado` | texto ou nulo | S ou N. | N |
| `encontro_realizado_codigo_evento_termino` | inteiro ou nulo | Evento de encerramento. | 39266 |
| `encontro_realizado_evento_termino_cod_evento` | inteiro ou nulo | Evento de encerramento. | 39266 |
| `encontro_realizado_evento_termino_dth_evento` | texto ou nulo | Encerramento da sessão. | 2017-04-27 14:38:00 |
| `encontro_realizado_evento_termino_dth_registro` | texto ou nulo | Registro do encerramento. | 2017-04-27 14:38:30 |
| `encontro_realizado_evento_termino_cod_operador` | inteiro ou nulo | Código interno de quem registrou o encerramento. | 33354 |
| `encontro_realizado_evento_termino_ind_verificado` | texto ou nulo | S ou N. | S |
| `encontro_realizado_usos_palavra` | lista de objetos ou nulo | Usos da palavra na sessão; nula na não realizada. | [{'codigo': '70748', 'resumo': None, 'idIdentificacao': None, 'txtMateria': None, 'codMateria': None, 'indApareceAta': None, 'codAgente': None, 'agente': None, 'codigoEncontroLegislativo': '70643', 'codEvento': '70747', 'evento': {'codEvento': '70747', 'dthEvento': '2018-06-26 13:16:52', 'dthRegistro': '2018-06-26 13:17:01', 'codOperador': '26298', 'indRevisado': None, 'indVerificado': 'N'}, 'codItemPauta': None, 'codParteSessao': '70704', 'parte': {'codigo': '70704', 'codigoEncontroLegislativo': '70643', 'codEventoInicio': {'codEvento': '70703', 'dthEvento': '2018-06-26 12:22:53', 'dthRegistro': '2018-06-26 12:22:56', 'codOperador': '16433', 'indRevisado': None, 'indVerificado': 'S'}, 'codEventoTermino': {'codEvento': '70790', 'dthEvento': '2018-06-26 15:07:59', 'dthRegistro': '2018-06-26 15:28:26', 'codOperador': '33352', 'indRevisado': None, 'indVerificado': None}, 'codTipoParte': '7', 'tipoParte': {'codigo': '7', 'descricao': 'Ordem do Dia', 'ativo': 'S', 'sequencial': '2', 'iri': 'http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia'}}, 'codTipoUsoPalavra': '11336', 'tipoUsoPalavra': {'codigo': '11336', 'ativo': 'S', 'sequencial': '10', 'iri': 'http://www.senado.leg.br/eplenario#tipo-uso-palavra-para-discutir', 'codigoEscriba': '4', 'descricao': 'Discussão', 'apreciacao': 'S', 'mnemonico': 'PDI', 'palavraAta': 'S', 'fundamentacao': 'Discussão de qualquer proposição (art. 14,III); de proposição em regime de urgência (art. 14, IV) e de redação final (art. 14,V)', 'descricaoTipoUsoPalavra': 'Para discutir'}}] |
| `encontro_realizado_itens_pauta` | lista de objetos ou nulo | Itens apreciados na sessão, com `itensResultado`, `usosPalavra` e `itensDiscussao` sempre listas; nula na não realizada. | [{'codigo': '39188', 'codigoEncontroLegislativo': '39183', 'codigoOrdia': '56805', 'idIdentificacao': '5237763', 'seqOrdem': '2', 'codTipoApreciacao': '1', 'txtIdentificacao': 'Projeto de Resolução nº 12, de 2017\n\n', 'txtCabecalho': None, 'txtApreciacao': 'Discussão, em turno único, do Projeto de Resolução nº 12, de 2017, da Comissão Diretora, que', 'txtEmenta': 'consolida as alterações promovidas na estrutura administrativa do Senado Federal em 2016.', 'txtRodape': None, 'txtHistorico': None, 'codMateria': '128877', 'indPauta': 'S', 'indTemporario': 'N', 'indRetirado': 'N', 'codTipoItemAnterior': None, 'indAdiado': 'N', 'itensRelacionado': None, 'itensDiscussao': [], 'tipoItemPauta': {'codigo': '12077', 'descricao': 'Pauta', 'iri': 'http://www.senado.leg.br/eplenario#tipo-item_pauta-pauta', 'ativo': 'S', 'iriTipoParte': 'http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia', 'tipoPautaOrdia': 'O', 'seqTipoItemPauta': '2', 'temporario': 'N'}, 'usosPalavra': [], 'itensResultado': []}] |
| `sessao_nao_realizada_codigo_encontro_legislativo` | inteiro ou nulo | Sessão não realizada, igual a `codigo`. | 550528 |
| `sessao_nao_realizada_ind_termo_reuniao` | texto ou nulo | S ou N. | N |
| `sessao_nao_realizada_cod_responsavel_sgm` | inteiro ou nulo | Código interno do responsável na Secretaria-Geral da Mesa. | 3519 |
| `id_sessao` | inteiro ou nulo | Sessão pedida em `id_sessao`, igual a `codigo`. | 273718 |

## `senado.sessoes_pauta()`

Schema: `OutputSenadoSessoesPauta`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro | Código do item da pauta; negativo em parte das sessões antigas. | 151306 |
| `codigo_encontro_legislativo` | inteiro | Sessão do item, o `id_sessao`. | 151303 |
| `cod_materia` | inteiro ou nulo | Código da matéria (o legado, de `senado.processos()`). | 138177 |
| `codigo_ordia` | inteiro ou nulo | Código do item na Ordem do Dia. | 63000 |
| `id_identificacao` | inteiro ou nulo | Identificação da matéria no processo. | 7790211 |
| `sequencial` | inteiro ou nulo | Ordem do item na pauta. | 1 |
| `codigo_tipo_apreciacao` | inteiro ou nulo | Código do tipo de apreciação. | 1 |
| `identificacao` | texto ou nulo | Matéria, por extenso. | Projeto de Lei de Conversão nº 27, de 2019 |
| `cabecalho` | texto ou nulo | Nota antes do item (a origem da matéria, o recurso). | (Proveniente da Medida Provisória nº 893, de 2019) |
| `apreciacao` | texto ou nulo | O que o plenário aprecia. | Discussão, em turno único, do Projeto de Lei de Conversão nº 27, de 2019, que |
| `ementa` | texto ou nulo | Ementa da matéria. | estima a receita e fixa a despesa da União para o exercício financeiro de 2022. |
| `rodape` | texto ou nulo | Pareceres e notas do item. | Pendente de parecer da CCJ. |
| `pauta` | texto ou nulo | S ou N. | S |
| `temporario` | texto ou nulo | S ou N. | N |
| `retirado` | texto ou nulo | S ou N. | N |
| `codigo_tipo_item_anterior` | inteiro ou nulo | Tipo do item antes de mudar de parte da sessão. | 12077 |
| `adiado` | texto ou nulo | S ou N. | N |
| `tipo_item_pauta_codigo` | inteiro ou nulo | Código do tipo de item. | 12077 |
| `tipo_item_pauta_descricao` | texto ou nulo | Tipo de item (Expediente, Pauta...). | Retirado de Pauta |
| `tipo_item_pauta_iri` | texto ou nulo | IRI do tipo de item. | http://www.senado.leg.br/eplenario#tipo-item_pauta-pauta |
| `tipo_item_pauta_ativo` | texto ou nulo | S ou N. | S |
| `tipo_item_pauta_iri_tipo_parte` | texto ou nulo | IRI da parte da sessão. | http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia |
| `tipo_item_pauta_tipo_pauta_ordia` | texto ou nulo | P (pauta) ou O (Ordem do Dia). | O |
| `tipo_item_pauta_seq_tipo_item_pauta` | inteiro ou nulo | Ordem do tipo de item. | 2 |
| `tipo_item_pauta_temporario` | texto ou nulo | S ou N. | N |
| `materia_legislativa_codigo` | inteiro ou nulo | Código da matéria no processo. | 7790211 |
| `materia_legislativa_cod_materia` | inteiro ou nulo | Código legado da matéria. | 138177 |
| `materia_legislativa_id_documento_manifestacao` | inteiro ou nulo | Documento da matéria. | 7992902 |
| `materia_legislativa_id_ci` | inteiro ou nulo | Classe da matéria. | 7387984 |
| `materia_legislativa_id_tipo_ci` | inteiro ou nulo | Tipo da classe. | 11 |
| `materia_legislativa_codigo_natureza` | inteiro ou nulo | Código da natureza. | 11 |
| `materia_legislativa_sigla_tipo_ci` | texto ou nulo | Natureza da matéria. | NORMA_GERAL |
| `materia_legislativa_identificacao` | texto ou nulo | Matéria (sigla número/ano). | MPV 893/2019 |
| `materia_legislativa_sigla_identificacao` | texto ou nulo | Sigla da matéria. | PL |
| `materia_legislativa_descricao_sigla_identificacao` | texto ou nulo | Sigla, por extenso. | Medida Provisória |
| `materia_legislativa_numero_identificacao` | texto ou nulo | Número, com zeros à esquerda. | 00893 |
| `materia_legislativa_ano_identificacao` | inteiro ou nulo | Ano. | 2019 |
| `materia_legislativa_apelido_documento` | texto ou nulo | Apelido do documento. | Transforma o COAF na Unidade de Inteligência Financeira |
| `materia_legislativa_apelido` | texto ou nulo | Apelido da matéria. | Transforma o COAF na Unidade de Inteligência Financeira |
| `materia_legislativa_id_tipo_documento_manifestacao` | inteiro ou nulo | Código do tipo de documento. | 65 |
| `materia_legislativa_sigla_tipo_documento_manifestacao` | texto ou nulo | Tipo de documento. | MEDIDA_PROVISORIA |
| `materia_legislativa_descricao_tipo_documento_manifestacao` | texto ou nulo | Tipo de documento, por extenso. | Medida Provisória |
| `materia_legislativa_descricao_documento_manifestacao` | texto ou nulo | Descrição do documento. | Estima a receita e fixa a despesa da União para o exercício financeiro de 2022. |
| `materia_legislativa_ementa` | texto ou nulo | Ementa. | Estima a receita e fixa a despesa da União para o exercício financeiro de 2022. |
| `materia_legislativa_explicacao_ementa` | texto ou nulo | Explicação da ementa. | Suspende o recolhimento de tributos pelos empregadores, durante a pandemia de Covid-19. |
| `materia_legislativa_qualidade_autografo` | texto ou nulo | S ou N. | N |
| `materia_legislativa_descricao_tipo_papel_processo` | texto ou nulo | Papel do documento no processo. | Texto oficial remetido ao Senado Federal |
| `materia_legislativa_identificacao_ente_juridico` | inteiro ou nulo | Código do órgão onde está a matéria. | 55296 |
| `materia_legislativa_nome_ente_juridico` | texto ou nulo | Órgão onde está a matéria. | Secretaria Legislativa do Congresso Nacional |
| `materia_legislativa_codigo_colegiado` | inteiro ou nulo | Colegiado, o `codigo` de `senado.comissoes()`. | 1616 |
| `materia_legislativa_identificacao_processo` | inteiro ou nulo | Identificação do processo. | 7790211 |
| `materia_legislativa_descricao_identificacao_processo` | texto ou nulo | Processo (sigla número/ano). | MPV 893/2019 |
| `materia_legislativa_descricao_objetivo_processo` | texto ou nulo | Papel da Casa (Iniciadora, Revisora). | Revisora |
| `materia_legislativa_id_processo` | inteiro ou nulo | Processo, o `id_processo` de `senado.processos()`. | 7790208 |
| `materia_legislativa_sigla_identificacao_processo` | texto ou nulo | Sigla do processo. | PL |
| `materia_legislativa_numero_identificacao_processo` | texto ou nulo | Número do processo, com zeros à esquerda. | 00893 |
| `materia_legislativa_ano_identificacao_processo` | inteiro ou nulo | Ano do processo. | 2019 |
| `materia_legislativa_sigla_mate_basica` | texto ou nulo | Sigla da matéria básica. | PL |
| `materia_legislativa_numero_ident_basica` | texto ou nulo | Número da matéria básica. | 00893 |
| `materia_legislativa_ano_ident_basica` | inteiro ou nulo | Ano da matéria básica. | 2019 |
| `materia_legislativa_codigo_tramitacao` | inteiro ou nulo | Código da tramitação. | 2504070 |
| `materia_legislativa_numero_sedol` | texto ou nulo | Número do documento no sistema do Senado. | SF196176280201 |
| `materia_legislativa_tipo_ente_juridico` | inteiro ou nulo | Tipo do órgão. | 13594 |
| `materia_legislativa_sigla_casa_leitrura` | texto ou nulo | Casa da leitura (o nome do campo é o da API). | SF |
| `materia_legislativa_sigla_casa_identificacao` | texto ou nulo | Casa da matéria. | CN |
| `materia_legislativa_sigl_casa_iniciadora` | texto ou nulo | Casa iniciadora (o nome do campo é o da API). | CN |
| `materia_legislativa_sigla_casa_ident_basica` | texto ou nulo | Casa da matéria básica. | CN |
| `materia_legislativa_identificacao_externa` | inteiro ou nulo | Matéria de origem, na outra Casa ou no Executivo. | 7790212 |
| `materia_legislativa_descricao_identificacao_externa` | texto ou nulo | Matéria de origem (sigla número/ano). | MSG 359/2019 |
| `materia_legislativa_sigla_identificacao_externa` | texto ou nulo | Sigla da matéria de origem. | MSG |
| `materia_legislativa_sigla_mate_origem` | texto ou nulo | Repete `materia_legislativa_sigla_identificacao_externa`. | MSG |
| `materia_legislativa_numero_identificacao_externa` | texto ou nulo | Número da matéria de origem. | 00359 |
| `materia_legislativa_numero_origem_externa` | texto ou nulo | Repete `materia_legislativa_numero_identificacao_externa`. | 00359 |
| `materia_legislativa_ano_identificacao_externa` | inteiro ou nulo | Ano da matéria de origem. | 2019 |
| `materia_legislativa_ano_origem_externa` | inteiro ou nulo | Repete `materia_legislativa_ano_identificacao_externa`. | 2019 |
| `materia_legislativa_consolidacao` | texto ou nulo | S ou N. | N |
| `materia_legislativa_eh_codigo` | texto ou nulo | S ou N. | N |
| `materia_legislativa_orcamentaria` | texto ou nulo | S ou N. | N |
| `materia_legislativa_complementar` | texto ou nulo | S ou N. | N |
| `materia_legislativa_codigo_processado` | inteiro ou nulo | Código de processamento. | 0 |
| `itens_resultado` | lista de objetos | Resultados do item (a votação, o encaminhamento); vazia sem. | [{'codItemResultado': '162293', 'codItemPauta': '162026', 'seqItemDeliberado': '2', 'txtTituloResultado': '-', 'desItemResultado': 'Projeto de Decreto Legislativo nº 88, de 2020, da Câmara dos Deputados, que', 'indNominal': 'S', 'qtdSim': '75', 'qtdNao': '0', 'qtdAbstencao': '0', 'qtdQuorum': '75', 'txtResultado': None, 'txtEncaminhamento': None, 'txtDecisao': 'Aprovado. A Presidência assina e promulga e encaminha à publicação. Será feita a comunicação à Câmara dos Deputados.', 'txtDestino': None, 'indItemPrincipal': 'S'}] |
| `id_sessao` | inteiro ou nulo | Sessão pedida em `id_sessao`, igual a `codigo_encontro_legislativo`. | 273718 |

## `senado.sessoes_proximas()`

Schema: `OutputSenadoSessoesProximas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `dtstamp` | texto ou nulo | Hora em que a API gerou o calendário (AAAAMMDDTHHMMSSZ, em UTC): a da consulta, não a da sessão. | 20261225T223440Z |
| `dtstart` | texto | Início previsto (AAAAMMDDTHHMMSS, sem fuso, na hora de Brasília). | 20270105T093000 |
| `dtend` | texto ou nulo | Fim previsto (AAAAMMDDTHHMMSS, sem fuso). | 20270105T133000 |
| `summary` | texto ou nulo | Título: o tipo da sessão e a hora. | Sessão solene  às 9:30h. |
| `location` | texto ou nulo | Local. | Plenário da Câmara dos Deputados |
| `uid` | inteiro | Código da sessão, como `codigo_sessao` de `senado.sessoes()` e `id_sessao` das tabelas por sessão. | 607290 |
| `organizer` | texto ou nulo | Casa: SF (Senado) ou CN (Congresso). | CN |
| `description` | texto ou nulo | Dia, horário, local, tipo de presença, situação e finalidade, em linhas. | Tipo de presença: Presencial  Situação: Convocada |

## `senado.sessoes_realizadas()`

Schema: `OutputSenadoSessoesRealizadas`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_encontro_legislativo` | inteiro | Sessão realizada, o `id_sessao` pedido. | 449578 |
| `num_encontro` | inteiro ou nulo | Número da sessão realizada. | 17 |
| `dth_termino_prevista` | texto ou nulo | Término previsto (AAAA-MM-DD HH:MM:SS). | 2024-12-20 13:57:42 |
| `codigo_evento_inicio` | inteiro ou nulo | Evento de abertura. | 449902 |
| `evento_inicio_cod_evento` | inteiro ou nulo | Evento de abertura. | 449902 |
| `evento_inicio_dth_evento` | texto ou nulo | Abertura da sessão (AAAA-MM-DD HH:MM:SS). | 2024-12-20 13:43:42 |
| `evento_inicio_dth_registro` | texto ou nulo | Registro da abertura. | 2024-12-20 13:58:17 |
| `evento_inicio_cod_operador` | inteiro ou nulo | Código interno de quem registrou a abertura. | 22482 |
| `evento_inicio_ind_verificado` | texto ou nulo | S ou N. | S |
| `codigo_evento_termino` | inteiro ou nulo | Evento de encerramento. | 449936 |
| `evento_termino_cod_evento` | inteiro ou nulo | Evento de encerramento. | 449936 |
| `evento_termino_dth_evento` | texto ou nulo | Encerramento da sessão (AAAA-MM-DD HH:MM:SS). | 2024-12-20 13:54:01 |
| `evento_termino_dth_registro` | texto ou nulo | Registro do encerramento. | 2024-12-20 14:04:09 |
| `evento_termino_cod_operador` | inteiro ou nulo | Código interno de quem registrou o encerramento. | 22482 |
| `evento_termino_ind_verificado` | texto ou nulo | S ou N. | S |
| `usos_palavra` | lista de objetos | Usos da palavra na sessão; vazia sem. | [{'codigo': '449907', 'resumo': None, 'idIdentificacao': None, 'txtMateria': None, 'codMateria': None, 'indApareceAta': None, 'codAgente': '75612', 'agente': {'codigo': '75612', 'codigoParlamentar': '5732', 'parlamentar': None, 'codigoConvidado': None, 'convidado': None}, 'codigoEncontroLegislativo': '449578', 'codEvento': '449906', 'evento': {'codEvento': '449906', 'dthEvento': '2024-12-20 13:43:42', 'dthRegistro': '2024-12-20 13:58:18', 'codOperador': '22482', 'indRevisado': None, 'indVerificado': None}, 'codItemPauta': None, 'codParteSessao': None, 'parte': None, 'codTipoUsoPalavra': '4824', 'tipoUsoPalavra': {'codigo': '4824', 'ativo': 'S', 'sequencial': '8', 'iri': 'http://www.senado.leg.br/eplenario#tipo-uso-palavra-fala-presidencia', 'codigoEscriba': '16', 'descricao': 'Fala da Presidência', 'apreciacao': 'N', 'mnemonico': 'FP', 'palavraAta': 'S', 'fundamentacao': 'Presidente comunica ao Plenário, a qualquer tempo, assunto de interesse do Senado e do País. (art. 48, VII)', 'descricaoTipoUsoPalavra': 'Fala da Presidência'}}] |
| `itens_pauta` | lista de objetos | Itens apreciados na sessão, com os resultados (`itensResultado`), os usos da palavra (`usosPalavra`) e as discussões (`itensDiscussao`), estes sempre listas; vazia sem. | [{'codigo': '448458', 'codigoEncontroLegislativo': '448189', 'codigoOrdia': '69017', 'idIdentificacao': '8780978', 'seqOrdem': '1', 'codTipoApreciacao': '38', 'txtIdentificacao': 'PROPOSTA DE EMENDA À CONSTITUIÇÃO Nº 54, DE 2024', 'txtCabecalho': None, 'txtApreciacao': 'Proposta de Emenda à Constituição nº 54, de 2024 (nº 31, de 2007, na Casa de origem), do Deputado Virgílio Guimarães e outros Deputados, que', 'txtEmenta': 'altera os arts. 37, 163, 165, 212, 212-A e 239 da Constituição Federal e o Ato das Disposições Constitucionais Transitórias (ADCT).', 'txtRodape': 'Parecer nº 260, de 2024, de Plenário, Relator: Senador Marcelo Castro, favorável à proposta.\n', 'txtHistorico': None, 'codMateria': '166889', 'indPauta': 'S', 'indTemporario': 'N', 'indRetirado': 'N', 'codTipoItemAnterior': '12081', 'indAdiado': 'N', 'itensRelacionado': None, 'itensDiscussao': [{'codItemPauta': '448458', 'codEventoInicio': '449015', 'seqItemDiscussao': '1', 'codEventoTermino': '449150'}, {'codItemPauta': '448458', 'codEventoInicio': '449015', 'seqItemDiscussao': '1', 'codEventoTermino': '449150'}], 'tipoItemPauta': {'codigo': '12078', 'descricao': 'Extrapauta', 'iri': 'http://www.senado.leg.br/eplenario#tipo-item_pauta-extra-pauta', 'ativo': 'S', 'iriTipoParte': 'http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia', 'tipoPautaOrdia': 'E', 'seqTipoItemPauta': '2', 'temporario': 'N'}, 'usosPalavra': [{'codigo': '449008', 'resumo': None, 'idIdentificacao': None, 'txtMateria': None, 'codMateria': None, 'indApareceAta': None, 'codAgente': '3705', 'agente': {'codigo': '3705', 'codigoParlamentar': '742', 'parlamentar': {'codigo': '742', 'siglaCasa': 'SF', 'nome': 'Marcelo Castro', 'siglaUf': 'PI', 'siglaPartido': 'MDB', 'sexo': 'M', 'ramais': '6130 / 4078', 'mnemonico': None}, 'codigoConvidado': None, 'convidado': None}, 'codigoEncontroLegislativo': '448189', 'codEvento': '449006', 'evento': {'codEvento': '449006', 'dthEvento': '2024-12-19 21:03:58', 'dthRegistro': '2024-12-19 21:04:14', 'codOperador': '57730', 'indRevisado': None, 'indVerificado': None}, 'codItemPauta': '448458', 'codParteSessao': '448293', 'parte': {'codigo': '448293', 'codigoEncontroLegislativo': '448189', 'codEventoInicio': {'codEvento': '448292', 'dthEvento': '2024-12-19 18:27:09', 'dthRegistro': '2024-12-19 18:27:11', 'codOperador': '57730', 'indRevisado': None, 'indVerificado': None}, 'codEventoTermino': {'codEvento': '449528', 'dthEvento': '2024-12-19 23:54:24', 'dthRegistro': '2024-12-20 00:04:03', 'codOperador': '26453', 'indRevisado': None, 'indVerificado': None}, 'codTipoParte': '7', 'tipoParte': {'codigo': '7', 'descricao': 'Ordem do Dia', 'ativo': 'S', 'sequencial': '2', 'iri': 'http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia'}}, 'codTipoUsoPalavra': '11339', 'tipoUsoPalavra': {'codigo': '11339', 'ativo': 'S', 'sequencial': '40', 'iri': 'http://www.senado.leg.br/eplenario#tipo-uso-palavra-para-proferir-parecer', 'codigoEscriba': '3', 'descricao': 'Como Relator - Para proferir parecer', 'apreciacao': 'S', 'mnemonico': 'PPP', 'palavraAta': 'S', 'fundamentacao': 'Para proferir parecer em Plenário (art. 140)', 'descricaoTipoUsoPalavra': 'Para proferir parecer'}}, {'codigo': '449020', 'resumo': None, 'idIdentificacao': None, 'txtMateria': None, 'codMateria': None, 'indApareceAta': None, 'codAgente': '3328', 'agente': {'codigo': '3328', 'codigoParlamentar': '5386', 'parlamentar': {'codigo': '5386', 'siglaCasa': 'SF', 'nome': 'Professora Dorinha Seabra', 'siglaUf': 'TO', 'siglaPartido': 'UNIÃO', 'sexo': 'F', 'ramais': '5990 / 5900', 'mnemonico': None}, 'codigoConvidado': None, 'convidado': None}, 'codigoEncontroLegislativo': '448189', 'codEvento': '449018', 'evento': {'codEvento': '449018', 'dthEvento': '2024-12-19 21:14:14', 'dthRegistro': '2024-12-19 21:14:23', 'codOperador': '53669', 'indRevisado': None, 'indVerificado': None}, 'codItemPauta': '448458', 'codParteSessao': '448293', 'parte': {'codigo': '448293', 'codigoEncontroLegislativo': '448189', 'codEventoInicio': {'codEvento': '448292', 'dthEvento': '2024-12-19 18:27:09', 'dthRegistro': '2024-12-19 18:27:11', 'codOperador': '57730', 'indRevisado': None, 'indVerificado': None}, 'codEventoTermino': {'codEvento': '449528', 'dthEvento': '2024-12-19 23:54:24', 'dthRegistro': '2024-12-20 00:04:03', 'codOperador': '26453', 'indRevisado': None, 'indVerificado': None}, 'codTipoParte': '7', 'tipoParte': {'codigo': '7', 'descricao': 'Ordem do Dia', 'ativo': 'S', 'sequencial': '2', 'iri': 'http://www.senado.leg.br/eplenario#tipo-parte-ordem-do-dia'}}, 'codTipoUsoPalavra': '11336', 'tipoUsoPalavra': {'codigo': '11336', 'ativo': 'S', 'sequencial': '10', 'iri': 'http://www.senado.leg.br/eplenario#tipo-uso-palavra-para-discutir', 'codigoEscriba': '4', 'descricao': 'Discussão', 'apreciacao': 'S', 'mnemonico': 'PDI', 'palavraAta': 'S', 'fundamentacao': 'Discussão de qualquer proposição (art. 14,III); de proposição em regime de urgência (art. 14, IV) e de redação final (art. 14,V)', 'descricaoTipoUsoPalavra': 'Para discutir'}}], 'itensResultado': [{'codItemResultado': '449004', 'codItemPauta': '448458', 'seqItemDeliberado': '10', 'txtTituloResultado': '-', 'desItemResultado': 'PEC 54/2024', 'indNominal': 'N', 'qtdSim': '0', 'qtdNao': '0', 'qtdAbstencao': '0', 'qtdQuorum': '0', 'txtResultado': 'Requerimento nº 975, de 2024, de autoria de Líderes, que solicita calendário especial para a Proposta.', 'txtEncaminhamento': None, 'txtDecisao': 'Aprovado o requerimento. \n', 'txtDestino': None, 'indItemPrincipal': 'N'}, {'codItemResultado': '449318', 'codItemPauta': '448458', 'seqItemDeliberado': '11', 'txtTituloResultado': '-', 'desItemResultado': 'PEC 54/2024', 'indNominal': 'S', 'qtdSim': '53', 'qtdNao': '21', 'qtdAbstencao': '0', 'qtdQuorum': '75', 'txtResultado': None, 'txtEncaminhamento': None, 'txtDecisao': 'Aprovada a proposta, em primeiro turno, com a supressão do § 4º do art. 212 e do § 4º do art. 212-A da Constituição, constantes do art. 1º da proposta, ressalvado o destaque.', 'txtDestino': None, 'indItemPrincipal': 'S'}]}] |
| `id_sessao` | inteiro ou nulo | Sessão pedida em `id_sessao`, igual a `codigo_encontro_legislativo`. | 449578 |

## `senado.sessoes_resultados()`

Schema: `OutputSenadoSessoesResultados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_sessao` | inteiro | Código da sessão, como `codigo_sessao` de `senado.sessoes()`. | 2085 |
| `numero_sessao` | inteiro ou nulo | Número da sessão. | 59 |
| `data_sessao` | texto | Dia da sessão: AAAA-MM-DD até 2018, DD/MM/AAAA desde novembro de 2022, como a API o manda. | 2011-04-28 |
| `hora_sessao` | texto ou nulo | Hora da sessão (HH:MM). | 14:00 |
| `dia_sessao` | texto ou nulo | Dia da semana. | quinta-feira |
| `tipo_sessao` | texto ou nulo | Sigla do tipo de sessão. | DOR |
| `descricao_tipo_sessao` | texto ou nulo | Tipo de sessão. | Sessão Deliberativa Ordinária |
| `sigla_casa` | texto ou nulo | SF (Senado) ou CN (Congresso). | SF |
| `codigo_item` | inteiro | Código do item, o `codigo` de `senado.sessoes_pauta()` nas sessões novas. | 38163 |
| `codigo_materia` | inteiro ou nulo | Código da matéria (o legado, de `senado.processos()`). | 84955 |
| `id_identificacao` | inteiro ou nulo | Identificação da matéria no processo (nas sessões novas). | 8717820 |
| `identificacao` | texto ou nulo | Matéria, por extenso. | PROPOSTA DE EMENDA À CONSTITUIÇÃO Nº 54, DE 2024 |
| `parecer` | texto ou nulo | Pareceres e notas do item. | Parecer nº 264, de 2024, de Plenário, Relator: Senador Eduardo Braga, favorável ao projeto. |
| `cabecalho` | texto ou nulo | Nota antes do item (a origem da matéria, o sobrestamento da pauta). | (Adiada para esta data em virtude da aprovação do RQS nº 236, de 2011) |
| `apreciacao_papeleta` | texto ou nulo | O que o plenário aprecia. | Projeto de Lei nº 4.614, de 2024, do Deputado José Guimarães, que |
| `ementa_papeleta` | texto ou nulo | Ementa da matéria. | estima a receita e fixa a despesa da União para o exercício financeiro de 2025. |
| `sigla_casa_materia` | texto ou nulo | Casa da matéria. | CD |
| `sigla_materia` | texto ou nulo | Sigla da matéria. | PL |
| `numero_materia` | texto ou nulo | Número da matéria, com zeros à esquerda. | 00052 |
| `ano_materia` | inteiro ou nulo | Ano da matéria. | 2008 |
| `descricao_objetivo_processo` | texto ou nulo | Papel da Casa (Iniciadora, Revisora). | Revisora |
| `descricao_identificacao_materia` | texto ou nulo | Matéria (sigla número/ano). | PLC 52/2008 |
| `origem_materia` | texto ou nulo | Número da matéria na Casa de origem. | nº 2374 de 2003, na Casa de origem |
| `texto_resultado` | texto ou nulo | Resultado, com o placar da votação nominal; nulo até março de 2017 e na única sessão de 2018. De abril de 2017 a outubro de 2022 a API não traz resultados (use `itens_resultado` de `senado.sessoes_pauta()`). | Resultado da matéria: Aprovado o Projeto.  A matéria vai à promulgação.    |
| `indicador_deliberacao` | texto ou nulo | Código da deliberação: S (apreciado), N (não apreciado), R (retirado), A (adiado), C (apreciação não concluída) ou P (prejudicado); sempre 0 até março de 2017 e na única sessão de 2018, sem o resultado. | 0 |
| `descricao_deliberacao` | texto ou nulo | Deliberação, por extenso; sempre "Não" até março de 2017 e na única sessão de 2018. | Não apreciado |
| `sequencial_item` | inteiro ou nulo | Ordem do item na pauta. | 2 |
| `tipo_pauta` | texto ou nulo | O (Ordem do Dia) ou outra parte. | O |
| `descricao_tipo_pauta` | texto ou nulo | Parte da sessão. | ORDEM DO DIA |
| `codigo_tipo_apreciacao` | inteiro ou nulo | Código do tipo de apreciação. | 1 |
| `descricao_tipo_apreciacao` | texto ou nulo | Tipo de apreciação (discussão em turno único...). | Discussão, em turno único |
| `autor_materia` | texto ou nulo | Autor da matéria. | Deputado Sandro Mabel |
| `indicador_revisado` | texto ou nulo | S ou N. | S |

## `senado.sessoes_resultados_congresso()`

Schema: `OutputSenadoSessoesResultadosCongresso`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_sessao` | inteiro ou nulo | Código da sessão: desde 15/08/2024, o `codigo_sessao` de `senado.sessoes_congresso()`; antes, o do sistema do Congresso, que não cruza com a agenda; nulo até 2017, salvo em duas sessões. | 25283 |
| `num_sessao` | texto ou nulo | Número da sessão no ano, como o texto o escreve. | 28ª |
| `numero_sessao` | inteiro ou nulo | Número da sessão no ano. | 28 |
| `tipo_sessao` | texto ou nulo | Tipo da sessão. | Sessão Solene |
| `sigla_tipo_sessao` | texto ou nulo | SOL (solene), CNJ (conjunta), SDR (deliberativa remota) ou EIS (evento independente de sessão). | SOL |
| `casa` | texto ou nulo | Sempre CN (Congresso). | CN |
| `dia_semana` | texto ou nulo | Dia da semana. | segunda-feira |
| `data` | texto ou nulo | Dia da sessão, por extenso. | 28 de novembro  de 2022 |
| `horario` | texto ou nulo | Horário marcado. | às 09:00 horas |
| `duracao` | texto ou nulo | Horário ou duração da sessão. | das 09:00 às 09:12 horas |
| `ordem_do_dia` | texto ou nulo | Número da sessão na Ordem do Dia. | 28ª |
| `legislatura_codigo` | inteiro ou nulo | Código da sessão legislativa. | 866 |
| `legislatura_numero_legislatura` | inteiro ou nulo | Número da legislatura. | 56 |
| `legislatura_numero_sessao` | inteiro ou nulo | Sessão legislativa (o ano da legislatura). | 4 |
| `legislatura_tipo_sessao` | texto ou nulo | Tipo da sessão legislativa: O (ordinária) ou outro. | O |
| `legislatura_descricao` | texto ou nulo | Tipo da sessão legislativa, por extenso. | Ordinária |
| `legislatura_data_inicio` | texto ou nulo | Início da sessão legislativa (DD/MM/AAAA). | 02/02/2022 |
| `legislatura_data_fim` | texto ou nulo | Fim da sessão legislativa (DD/MM/AAAA). | 22/12/2022 |
| `legislatura_data_inicio_intervalo` | texto ou nulo | Início do recesso do meio do ano (DD/MM/AAAA). | 19/07/2022 |
| `legislatura_data_fim_intervalo` | texto ou nulo | Fim do recesso do meio do ano (DD/MM/AAAA). | 31/07/2022 |
| `itens` | lista de objetos | Itens da sessão, com a matéria, a apreciação e o resultado, os avulsos (`Avulsos`), o veto (`DetalheVeto`, com os dispositivos em `Dispositivos`) e as votações (`ItensResultado`), estes sempre listas; vazia sem. | [{'num': '1', 'Codigo': '8717820', 'CodigoItem': '8717820', 'idProcesso': '8717815', 'CodMateria': '165205', 'CodigoMateria': '165205', 'Identificacao': 'PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n', 'TextoIdentificacao': 'PROJETO DE LEI DO CONGRESSO NACIONAL Nº 26, DE 2024\n\n', 'IdentificacaoMateria': 'CN PLN 26/2024', 'SiglaMateria': 'PLN', 'Cabecalho': 'PLOA 2025', 'Origem': ['nº 982 de 2024, na Casa de origem', 'MSG 00982/2024'], 'Apreciacao': 'Discussão, em turno único, do Projeto de Lei do Congresso Nacional nº 26, de 2024, do(a) , que ', 'Ementa': 'estima a receita e fixa a despesa da União para o exercício financeiro de 2025.', 'TipPauta': 'Pauta', 'TipoPauta': 'O', 'DescricaoTipoPauta': 'Pauta', 'OrdemTipoPauta': '2', 'IndApreciado': '0', 'Apreciado': 'Não', 'IndRevisado': 'S', 'Revisado': 'Revisado', 'StatusApreciacao': 'N', 'ResultadoApreciacao': 'Não apreciado', 'TextoResultado': None, 'OrdemSequencia': '1', 'NaOrigem': 'MSG 00982/2024', 'Avulsos': [], 'DetalheVeto': [], 'ItensResultado': []}] |
| `pautas` | lista de objetos | Partes da sessão (2015 e 2016), cada uma com os itens em `Itens` (sempre lista) e os avulsos de cada item em `Avulsos` (sempre lista); vazia sem. | [{'num': '1', 'TipoPauta': 'ORDEM_DIA', 'Itens': [{'num': '1', 'CodMateria': '120101', 'Identificacao': 'VETO PARCIAL Nº 5, DE 2015\n\n', 'SiglaMateria': 'VET', 'Apreciacao': 'Discussão, em turno único, do', 'Ementa': 'Veto parcial aposto ao Projeto de Lei do Senado nº 166, de 2010 (nº 8.046/2010, na Câmara dos Deputados), que institui o "Código de Processo Civil".', 'TipoRelator': ' ', 'Autor': 'Presidente da República', 'Processado': 'SCD 00166, de 2010-SF', 'TipPauta': 'O', 'Apreciado': '0', 'Resultado': None, 'SeqOrdem': '1', 'Avulsos': [{'num': '1', 'CaminhoTexto': 'https://legis.senado.leg.br/sdleg-getter/documento?mime=application/pdf&disposition=inline&dm=3706095', 'DesSubtipoTexto': 'Avulso inicial da matéria', 'SglParecer': 'VET', 'NumParecer': '5', 'AnoParecer': '2015', 'CodTextoIntegral': '162201', 'CodMateria': '120101', 'TipTexto': 'Avulso inicial da matéria', 'DataTexto': '20/03/2015', 'IdentificacaoMateria': 'VET nº 5/2015', 'IdentificacaoDocumento': '3706095', 'IdentificacaoProcesso': '3350124'}], 'URLRelatorioVeto': 'https://legis.senado.gov.br/siscon/api/portalcn/pdfResultadoNominal', 'RelatorioVeto': '/291/8860'}]}] |
| `cedulas` | lista de objetos | Cédulas de votação da sessão; vazia sem. | [{'Codigo': '446', 'CodigoSessao': '25465', 'Titulo': 'Sessão 26-04-2023'}] |
| `lista_presenca` | lista de objetos | Endereço da lista de presença no sistema do Congresso; vazia sem. | [{'CodigoSessao': '25465', 'urlServico': 'http://legis.senado.leg.br/siscon/api/portalcn/listaPresenca/25465'}] |
| `continuacao_datas` | lista de objetos ou nulo | Dias da sessão em mais de uma parte; nula na sessão de uma parte. | [{'Data': 'Realizada em 28 de maio de 2024 - 6ª Sessão Conjunta (Primeira parte)'}] |
| `data_sessao` | texto ou nulo | Dia pedido em `data_sessao` (AAAA-MM-DD). | 2022-11-28 |

## `senado.sessoes_resumo()`

Schema: `OutputSenadoSessoesResumo`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo` | inteiro | Código da sessão, o `id_sessao` pedido. | 449578 |
| `data_prevista` | texto | Início previsto (DD/MM/AAAA HH:MM:SS). | 20/12/2024 12:00:00 |
| `local` | texto ou nulo | Local da sessão. | Plenário do Senado Federal |
| `sessao_legislativa_codigo` | inteiro ou nulo | Código da sessão legislativa. | 871 |
| `sessao_legislativa_numero_legislatura` | inteiro ou nulo | Número da legislatura. | 57 |
| `sessao_legislativa_numero_sessao` | inteiro ou nulo | Sessão legislativa (o ano da legislatura). | 2 |
| `sessao_legislativa_tipo_sessao` | texto ou nulo | Tipo da sessão legislativa: O (ordinária) ou outro. | O |
| `sessao_legislativa_descricao` | texto ou nulo | Tipo da sessão legislativa, por extenso. | Ordinária |
| `sessao_legislativa_data_inicio` | texto ou nulo | Início da sessão legislativa (DD/MM/AAAA HH:MM:SS). | 02/02/2024 00:00:00 |
| `sessao_legislativa_data_fim` | texto ou nulo | Fim da sessão legislativa (DD/MM/AAAA HH:MM:SS). | 23/12/2024 00:00:00 |
| `sessao_legislativa_data_inicio_intervalo` | texto ou nulo | Início do recesso do meio do ano; nulo sem. | 18/07/2018 00:00:00 |
| `sessao_legislativa_data_fim_intervalo` | texto ou nulo | Fim do recesso do meio do ano; nulo sem. | 31/07/2018 00:00:00 |
| `tipo_sessao_codigo` | inteiro ou nulo | Código do tipo de sessão. | 44 |
| `tipo_sessao_descricao` | texto ou nulo | Tipo de sessão. | Sessão Solene |
| `tipo_sessao_ativo` | texto ou nulo | true ou false. | true |
| `tipo_sessao_iri` | texto ou nulo | Identificador do tipo de sessão na ontologia do plenário. | http://www.senado.leg.br/eplenario#tipo-sessao-cn-sessao-solene |
| `tipo_sessao_tipo_deliberativa` | texto ou nulo | S ou N. | N |
| `tipo_sessao_sigla` | texto ou nulo | Sigla do tipo de sessão. | SOL |
| `tipo_sessao_casa_legislativa_sigla` | texto ou nulo | Casa do tipo de sessão. | CN |
| `tipo_sessao_casa_legislativa_nome` | texto ou nulo | Casa do tipo de sessão, por extenso. | Congresso Nacional |
| `tipo_sessao_nome` | texto ou nulo | Nome do tipo de sessão. | Sessão Solene |
| `tipo_situacao_codigo` | inteiro ou nulo | Código da situação. | 40 |
| `tipo_situacao_descricao` | texto ou nulo | Situação da sessão. | Encerrada |
| `tipo_situacao_ativo` | texto ou nulo | true ou false. | true |
| `tipo_situacao_realizada` | texto ou nulo | Se a situação é de sessão realizada: true ou false. | true |
| `tipo_situacao_definitiva` | texto ou nulo | Se a situação é definitiva: true ou false. | true |
| `tipo_situacao_iri` | texto ou nulo | Identificador da situação na ontologia do plenário. | http://www.senado.leg.br/eplenario#tipo-situacao-sessao-encerrada |
| `casa_legislativa_sigla` | texto ou nulo | SF (Senado) ou CN (Congresso). | CN |
| `casa_legislativa_nome` | texto ou nulo | Casa, por extenso. | Congresso Nacional |
| `encontro_realizado_codigo` | inteiro ou nulo | Sessão realizada, igual a `codigo`; nula na não realizada. | 449578 |
| `encontro_realizado_numero_encontro` | inteiro ou nulo | Número da sessão realizada. | 17 |
| `encontro_realizado_evento_inicio_codigo` | inteiro ou nulo | Evento de abertura. | 449902 |
| `encontro_realizado_evento_inicio_codigo_operador` | inteiro ou nulo | Código interno de quem registrou a abertura. | 22482 |
| `encontro_realizado_evento_inicio_data_evento` | texto ou nulo | Hora da abertura (DD/MM/AAAA HH:MM:SS). | 20/12/2024 13:43:42 |
| `encontro_realizado_evento_inicio_data_registro` | texto ou nulo | Hora em que a abertura foi registrada. | 20/12/2024 13:58:17 |
| `encontro_realizado_evento_inicio_tipo_evento_codigo` | inteiro ou nulo | Código do tipo de evento. | 23 |
| `encontro_realizado_evento_inicio_tipo_evento_ativo` | texto ou nulo | true ou false. | true |
| `encontro_realizado_evento_inicio_tipo_evento_nome` | texto ou nulo | Tipo de evento. | Início da Sessão |
| `encontro_realizado_evento_inicio_tipo_evento_iri` | texto ou nulo | Identificador do tipo de evento na ontologia do plenário. | http://www.senado.leg.br/eplenario#tipo-evento-inicio-da-sessao |
| `encontro_realizado_evento_inicio_login_operador` | texto ou nulo | Login de quem registrou a abertura no painel, como a API o manda (em parte, o CPF). | claracva |
| `encontro_realizado_evento_inicio_nome_operador` | texto ou nulo | Nome de quem registrou a abertura. | Clara Caroline Vieira de Araújo |
| `encontro_realizado_evento_termino_codigo` | inteiro ou nulo | Evento de encerramento. | 449936 |
| `encontro_realizado_evento_termino_codigo_operador` | inteiro ou nulo | Código interno de quem registrou o encerramento. | 22482 |
| `encontro_realizado_evento_termino_data_evento` | texto ou nulo | Hora do encerramento (DD/MM/AAAA HH:MM:SS). | 20/12/2024 13:54:01 |
| `encontro_realizado_evento_termino_data_registro` | texto ou nulo | Hora em que o encerramento foi registrado. | 20/12/2024 14:04:09 |
| `encontro_realizado_evento_termino_tipo_evento_codigo` | inteiro ou nulo | Código do tipo de evento. | 3199 |
| `encontro_realizado_evento_termino_tipo_evento_ativo` | texto ou nulo | true ou false. | true |
| `encontro_realizado_evento_termino_tipo_evento_nome` | texto ou nulo | Tipo de evento. | Término da Sessão |
| `encontro_realizado_evento_termino_tipo_evento_iri` | texto ou nulo | Identificador do tipo de evento na ontologia do plenário. | http://www.senado.leg.br/eplenario#tipo-evento-termino-da-sessao |
| `encontro_realizado_evento_termino_login_operador` | texto ou nulo | Login de quem registrou o encerramento no painel, como a API o manda (em parte, o CPF). | claracva |
| `encontro_realizado_evento_termino_nome_operador` | texto ou nulo | Nome de quem registrou o encerramento. | Clara Caroline Vieira de Araújo |
| `encontro_realizado_partes` | lista de objetos ou nulo | Partes da sessão realizada (expediente, ordem do dia...), com a abertura e o encerramento de cada uma e quem os registrou; nula na não realizada, vazia sem. | [{'codigo': '562807', 'tipoParte': {'codigo': '6', 'descricao': 'Período do Expediente', 'ativo': 'true', 'sequencial': '1', 'iri': 'http://www.senado.leg.br/eplenario#tipo-parte-periodo-do-expediente', 'nome': 'Período do Expediente'}, 'eventoInicio': {'codigo': '562806', 'codigoOperador': '53669', 'dataEvento': '17/04/2026 10:11:28', 'dataRegistro': '17/04/2026 10:11:34', 'tipoEvento': {'codigo': '24', 'ativo': 'true', 'nome': 'Início do Período do Expediente', 'iri': 'http://www.senado.leg.br/eplenario#tipo-evento-inicio-do-periodo-do-expediente'}, 'loginOperador': '00000000000', 'nomeOperador': 'Luana Santos de Oliveira', 'instancias': None}, 'eventoTermino': {'codigo': '562823', 'codigoOperador': '53669', 'dataEvento': '17/04/2026 11:49:40', 'dataRegistro': '17/04/2026 11:49:41', 'tipoEvento': {'codigo': '3199', 'ativo': 'true', 'nome': 'Término da Sessão', 'iri': 'http://www.senado.leg.br/eplenario#tipo-evento-termino-da-sessao'}, 'loginOperador': '00000000000', 'nomeOperador': 'Luana Santos de Oliveira', 'instancias': None}}] |
| `encontro_realizado_membros_mesa` | lista de objetos ou nulo | Membros da Mesa na sessão realizada, com o cargo e o evento que os registrou; nula na não realizada, vazia sem. | [{'codigo': '449905', 'encontroRealizado': None, 'agente': {'codigo': '75612', 'parlamentar': {'codigo': '5732', 'nome': 'Rodrigo Pacheco', 'siglaCasa': None, 'siglaUf': None, 'siglaPartido': None, 'sexo': 'M', 'ramal': None, 'mnemonico': 'RPA', 'urlFoto': None, 'nomeCompleto': 'Senador Rodrigo Pacheco'}}, 'tipoCargo': {'codigo': '1', 'descricao': 'PRESIDENTE', 'ativo': 'true'}, 'evento': {'codigo': '449904', 'codigoOperador': '22482', 'dataEvento': '20/12/2024 13:43:42', 'dataRegistro': '20/12/2024 13:58:18', 'tipoEvento': {'codigo': '4114', 'ativo': 'true', 'nome': 'Composição inicial da Mesa', 'iri': 'http://www.senado.leg.br/eplenario#tipo-evento-composicao-inicial-da-mesa'}, 'loginOperador': 'claracva', 'nomeOperador': 'Clara Caroline Vieira de Araújo', 'instancias': None}, 'sequencial': '1', 'descricaoAgente': 'Senador Rodrigo Pacheco'}] |
| `numero_encontro` | inteiro ou nulo | Número da sessão; nulo na não realizada. | 17 |
| `realizado` | texto ou nulo | Se a sessão foi realizada: true ou false. | true |
| `codigo_sessao_ordia` | inteiro ou nulo | Código da sessão na Ordem do Dia. | 449578 |
| `finalidade` | texto ou nulo | Finalidade da sessão; nula na maioria das deliberativas. | Sessão Solene destinada a promulgação da Emenda Constitucional nº 135, de 2024, referente à Proposta de Emenda à Constituição nº 54, de 2024. |
| `tipo_presenca` | texto ou nulo | P (presencial), R (remota) ou S (semipresencial). | S |
| `descricao_tipo_presenca` | texto ou nulo | Tipo de presença. | Semipresencial |
| `permite_presenca` | texto ou nulo | S ou N. | N |
| `permite_voto` | texto ou nulo | S ou N. | N |
| `contem_votacao_secreta` | texto ou nulo | S ou N. | N |
| `numero_encontro_reuniao` | inteiro ou nulo | Número da sessão (o mesmo de `numero_encontro` nas vistas); nulo na não realizada. | 17 |
| `id_sessao` | inteiro ou nulo | Sessão pedida em `id_sessao`, igual a `codigo`. | 449578 |

## `senado.supridos()`

Schema: `OutputSenadoSupridos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano pedido em `ano`, o dos atos de concessão. | 2025 |
| `codigo` | texto | Código do suprido, o `codigo_suprido` dos atos de concessão. | 23927 |
| `nome` | texto | Nome do suprido. | Dacio Rogerio Rodrigues de Freitas |
| `orgao_codigo` | inteiro | Código do órgão do suprido. | 5043 |
| `orgao_nome` | texto | Nome do órgão. | SECRETARIA DE PATRIMÔNIO |
| `orgao_sigla` | texto | Sigla do órgão. | SPATR |
| `orgao_arvore` | texto ou nulo | Árvore do órgão. A API a manda sempre nula. | None |
| `atos_concessao` | lista de objetos ou nulo | O ato de concessão, numa lista de um, com os campos de `senado.supridos_atos()` como a API os escreve. Nulo no CSV. | [{'codigo_suprido': '19436', 'data': '2013-06-13', 'codigoAtoConcessao': '00052013', 'matriculaSolicitante': '34682', 'numeroProcesso': 141431305, 'ano': 2013, 'dataPublicacaoBASF': None, 'valorTotalElementosDespesa': 4000, 'valorTotalEmpenhos': 4000, 'valorTotalTransacoes': 0, 'valorTotalMovimentacoes': 1287.48, 'dataProcessamento': '2026-12-23 10:00:03', 'elementoDespesa': [], 'empenhos': [{'codigoAtoConcessao': '00052013', 'numero': '002733', 'rubrica': '339030', 'descricao': 'Material de Consumo', 'valorConcedido': 4000, 'valorExecutado': 1287.48, 'data': '2013-06-13', 'dataProcessamento': '2026-12-23 10:00:03'}], 'transacoes': None, 'movimentacoes': [{'id': 18, 'codigoAtoConcessao': '00052013', 'tipoInscricao': 'Pessoa física', 'inscricao': '24907602000195', 'fornecedor': 'Primeira Linha Coml. Rolamentos Ltda.', 'valor': 697.48, 'numero': '166357', 'rubricas': '33903025', 'tipo': 'Nota fiscal', 'data': '2013-06-28', 'dataProcessamento': '2026-12-23', 'subTipos': [{'id': 362, 'descricaoTipoDespesa': 'Material de Consumo', 'descricaoSubtipoDespesa': 'Material para manutenção de bens móveis', 'valor': 697.48, 'rubrica': '33903025'}]}], 'prazoAplicacao': 90, 'prazoComprovacao': 15, 'dataAplicacao': '2013-09-11', 'dataComprovacao': '2013-09-26', 'regimeEspecial': False}] |

## `senado.supridos_atos()`

Schema: `OutputSenadoSupridosAtos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano pedido em `ano`, o dos atos de concessão. | 2025 |
| `codigo_suprido` | texto | Código do suprido, o `codigo` de `senado.supridos()`. | 14361 |
| `data` | texto | Dia do ato (AAAA-MM-DD). | 2025-01-03 |
| `codigo_ato_concessao` | texto | Código do ato: quatro dígitos e o ano. Liga as tabelas do suprimento de fundos. | 00042025 |
| `matricula_solicitante` | texto | Matrícula de quem pediu o suprimento. | 38043 |
| `numero_processo` | inteiro | Número do processo, sem pontuação nem os zeros da esquerda. | 200000084202591 |
| `data_publicacao_basf` | texto ou nulo | Dia da publicação no boletim administrativo do Senado (AAAA-MM-DD). Nulo em quase todo ato até 2017, em alguns depois e no CSV. | 2025-01-09 |
| `valor_total_elementos_despesa` | número | Total concedido, somados os elementos de despesa, em reais. | 16000.0 |
| `valor_total_empenhos` | número | Total dos empenhos, em reais. | 16000.0 |
| `valor_total_transacoes` | número | Total das transações, em reais (0 até 2019). | 4012.43 |
| `valor_total_movimentacoes` | número | Total das movimentações, em reais (0 desde 2020). | 0.0 |
| `data_processamento` | texto | Dia e hora em que a API processou o dado. A hora difere entre o JSON (`10:00:03`) e o CSV (`22:00:03`). | 2026-12-23 10:00:03 |
| `elemento_despesa` | lista de objetos ou nulo | Elementos de despesa. A API manda a lista sempre vazia. Nulo no CSV. | [] |
| `empenhos` | lista de objetos ou nulo | Empenhos do ato, como em `senado.supridos_empenhos()`. Nulo no CSV e nos atos de que a API não publica os empenhos, mesmo com `valor_total_empenhos` maior que zero (140 em 2026; quais são varia). | [{'codigoAtoConcessao': '00612025', 'numero': '2025NE000048', 'rubrica': '449052', 'descricao': 'Equipamento e Material Permanente', 'valorConcedido': 4000, 'valorExecutado': 0, 'data': '2025-03-10', 'dataProcessamento': '2026-12-23 10:00:03'}] |
| `transacoes` | lista de objetos ou nulo | Transações do ato, com os objetos comprados, como em `senado.supridos_transacoes()`. Nulo no ato sem transações e no CSV. | [{'id': 44392, 'codigoAtoConcessao': '00872025', 'tipoInscricaoTemp': 'PESSOA_JURIDICA', 'tipoInscricao': 'Pessoa jurídica', 'inscricao': '03100826000110', 'fornecedor': 'S.C.F Produtos Gráficos LTDA - ME', 'rubricas': '33903025', 'tipo': 'NOTA_FISCAL', 'data': '2025-06-11', 'valor': 1035, 'numero': '5632', 'objetos': [{'id': 42698, 'descricaoObjeto': 'Blanqueta', 'descricaoTipoDespesa': 'Material de Consumo', 'descricaoSubtipoDespesa': 'Material para manutenção de bens móveis', 'quantidade': 3, 'valorUnitario': 345, 'valorTotal': 1035, 'rubrica': '33903025'}], 'dataProcessamento': '2026-12-23'}] |
| `movimentacoes` | lista de objetos ou nulo | Movimentações do ato, com os subtipos de despesa, como em `senado.supridos_movimentacoes()`. Nulo no ato sem movimentações e no CSV. | [{'id': 21, 'codigoAtoConcessao': '00022013', 'tipoInscricao': 'Pessoa física', 'inscricao': '09641828000101', 'fornecedor': 'Novamed Mat. Medico Hospitalar  e Representações', 'valor': 189, 'numero': '12107', 'rubricas': '33903009', 'tipo': 'Nota fiscal', 'data': '2013-05-08', 'dataProcessamento': '2026-12-23', 'subTipos': [{'id': 262, 'descricaoTipoDespesa': 'Material de Consumo', 'descricaoSubtipoDespesa': 'Material farmacológico', 'valor': 189, 'rubrica': '33903009'}]}] |
| `prazo_aplicacao` | inteiro | Prazo para aplicar o dinheiro, em dias. | 90 |
| `prazo_comprovacao` | inteiro | Prazo para comprovar as despesas, em dias. | 15 |
| `data_aplicacao` | texto | Fim do prazo de aplicação (AAAA-MM-DD). | 2025-04-03 |
| `data_comprovacao` | texto | Fim do prazo de comprovação (AAAA-MM-DD). | 2025-04-18 |
| `regime_especial` | booleano | Se o suprimento é em regime especial. | False |

## `senado.supridos_empenhos()`

Schema: `OutputSenadoSupridosEmpenhos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano pedido em `ano`, o dos atos de concessão. | 2025 |
| `codigo_ato_concessao` | texto | Código do ato de concessão. | 00012025 |
| `numero` | texto | Número do empenho. | 2025NE000008 |
| `rubrica` | texto | Código da natureza da despesa. | 339039 |
| `descricao` | texto | Nome da natureza da despesa. | Serviços de Terceiros de Pessoa Jurídica |
| `valor_concedido` | número | Valor concedido, em reais. | 10000.0 |
| `valor_executado` | número | Valor gasto, em reais. | 500.0 |
| `data` | texto ou nulo | Dia do empenho (AAAA-MM-DD). Nulo no CSV. | 2025-01-06 |
| `data_processamento` | texto ou nulo | Dia e hora em que a API processou o dado. Nulo no CSV. | 2026-12-23 10:00:03 |

## `senado.supridos_movimentacoes()`

Schema: `OutputSenadoSupridosMovimentacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano pedido em `ano`, o dos atos de concessão. De 2020 em diante a tabela sai vazia. | 2014 |
| `id` | inteiro | Código da movimentação, que se repete em cada subtipo dela. Não identifica a movimentação na série: 532 códigos de 2014 a 2018 são de duas movimentações (uma delas de 2018) e trazem os subtipos de ambas. | 1 |
| `codigo_ato_concessao` | texto | Código do ato de concessão. | 00012013 |
| `tipo_inscricao` | texto ou nulo | Tipo do fornecedor. Metade das linhas com CNPJ traz `Pessoa física`: confira pela `inscricao`. | Pessoa física |
| `inscricao` | texto ou nulo | CNPJ do fornecedor, ou o CPF da pessoa física, sem pontuação. | 72627771000114 |
| `fornecedor` | texto ou nulo | Nome do fornecedor. | ELETRO-SHOCK LTDA. |
| `valor` | número ou nulo | Valor da movimentação, em reais. Repete-se em cada subtipo: some uma vez por `ano` e `id`. | 58.0 |
| `numero` | texto ou nulo | Número do comprovante. | 1934 |
| `rubricas` | texto ou nulo | Códigos das despesas, separados por vírgula. | 33903026 |
| `tipo` | texto | Tipo do comprovante (`Nota fiscal`, `Recibo`). | Nota fiscal |
| `data` | texto ou nulo | Dia da movimentação (AAAA-MM-DD). | 2013-03-27 |
| `data_processamento` | texto | Dia em que a API processou o dado (AAAA-MM-DD). | 2026-12-23 |
| `subtipo_id` | inteiro ou nulo | Código do subtipo na movimentação. | 204 |
| `subtipo_descricao_tipo_despesa` | texto ou nulo | Natureza da despesa. | Material de Consumo |
| `subtipo_descricao_subtipo_despesa` | texto ou nulo | Subtipo da despesa. | Material elétrico e eletrônico |
| `subtipo_valor` | número ou nulo | Valor gasto no subtipo, em reais. | 58.0 |
| `subtipo_rubrica` | texto ou nulo | Código da despesa do subtipo. | 33903026 |

## `senado.supridos_transacoes()`

Schema: `OutputSenadoSupridosTransacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro | Ano pedido em `ano`, o dos atos de concessão. | 2025 |
| `id` | inteiro | Código da transação, que se repete em cada objeto dela. Sem repetição entre os anos. | 42411 |
| `codigo_ato_concessao` | texto | Código do ato de concessão. | 00012025 |
| `tipo_inscricao_temp` | texto | Tipo do fornecedor em código. A API escreve `NULL` onde falta. | PESSOA_JURIDICA |
| `tipo_inscricao` | texto ou nulo | Tipo do fornecedor por extenso. | Pessoa jurídica |
| `inscricao` | texto ou nulo | CNPJ do fornecedor, ou o CPF da pessoa física, sem pontuação. | 32252620000104 |
| `fornecedor` | texto ou nulo | Nome do fornecedor. | AMBRAC - SERVIÇOS DE MEDICINA DO TRABALHO LTDA |
| `rubricas` | texto ou nulo | Códigos das despesas da transação, separados por vírgula. Vazio (nulo no CSV) sem objetos. | 33903905 |
| `tipo` | texto | Tipo do comprovante (`NOTA_FISCAL`, `RECIBO`). A API escreve `NULL` onde falta. | NOTA_FISCAL |
| `data` | texto ou nulo | Dia da transação (AAAA-MM-DD). | 2025-01-21 |
| `valor` | número ou nulo | Valor da transação, em reais. Repete-se em cada objeto: some uma vez por `id`. | 500.0 |
| `numero` | texto ou nulo | Número do comprovante. | 16146 |
| `data_processamento` | texto | Dia em que a API processou o dado (AAAA-MM-DD). | 2026-12-23 |
| `objeto_id` | inteiro ou nulo | Código do objeto comprado. | 40667 |
| `objeto_descricao_objeto` | texto ou nulo | O que foi comprado. | DOSIMETRIA DE RUIDOS |
| `objeto_descricao_tipo_despesa` | texto ou nulo | Natureza da despesa. | Serviços de Terceiros de Pessoa Jurídica |
| `objeto_descricao_subtipo_despesa` | texto ou nulo | Subtipo da despesa. | Serviços técnicos profissionais |
| `objeto_quantidade` | inteiro ou nulo | Quantidade comprada. | 1 |
| `objeto_valor_unitario` | número ou nulo | Valor unitário, em reais. | 500.0 |
| `objeto_valor_total` | número ou nulo | Valor do objeto, em reais. | 500.0 |
| `objeto_rubrica` | texto ou nulo | Código da despesa do objeto. | 33903905 |

## `senado.terceirizados()`

Schema: `OutputSenadoTerceirizados`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_contrato` | inteiro ou nulo | Contrato pedido em `id_contrato`; nulo na lista completa (o contrato está em `cod_contrato`). | 9373 |
| `id` | inteiro | O mesmo que `cod_item`: o item do contrato, que se repete entre os terceirizados, e não a pessoa. | 42448 |
| `cpf` | texto ou nulo | CPF, com os dígitos do meio ocultos pela API. | 000.\*\*\*.\*\*\*-00 |
| `nome` | texto | Nome do terceirizado. | PESSOA FICTÍCIA 1 |
| `situacao` | texto | Situação do terceirizado. | Ativo |
| `empresa` | texto ou nulo | Empresa contratada. | VINCORA SERVIÇOS LTDA |
| `lotacao_sigla` | texto ou nulo | Sigla da lotação. | SECONTE |
| `lotacao_nome` | texto ou nulo | Nome da lotação: um setor do Senado ou a própria empresa. | SERVIÇO DE CONTROLE DE EQUIPAMENTOS |
| `cod_contrato` | inteiro | Código do contrato. | 8267 |
| `numero_contrato` | texto ou nulo | Número do contrato. | 20250042 |
| `cod_item` | inteiro ou nulo | Código do item do contrato que o terceirizado atende. | 42448 |

## `senado.termos()`

Schema: `OutputSenadoTermos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `codigo_tipo` | inteiro | Código do tipo de termo. | 9 |
| `nome_tipo` | texto | Tipo de termo (Conceito, Órgão Público, Partido Político...). | Conceito |
| `codigo` | inteiro | Código do termo. | 256553 |
| `descricao` | texto | Termo. | ABORTO |
| `termo_busca` | texto | Termo de busca que gerou a linha: o valor de `pesquisa` ou, numa busca com lista, o item da lista. | natjus |

## `senado.vetos()`

Schema: `OutputSenadoVetos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `ano` | inteiro ou nulo | Ano pedido em `ano`, ou nulo. | 2024 |
| `situacao` | texto ou nulo | Situação pedida em `situacao`, ou nulo. | aposrcn |
| `codigo` | inteiro | Código do veto. | 248 |
| `materia_codigo` | inteiro | Código da matéria do veto (VET). | 113311 |
| `materia_sigla_casa` | texto ou nulo | Casa da matéria do veto (CN). | CN |
| `materia_nome_casa` | texto ou nulo | Nome da casa. | Congresso Nacional |
| `materia_sigla` | texto ou nulo | Sigla da matéria (VET). | VET |
| `materia_numero` | inteiro ou nulo | Número do veto. | 21 |
| `materia_ano` | inteiro ou nulo | Ano do veto. | 2013 |
| `materia_em_tramitacao` | texto ou nulo | Sim ou Não. | Sim |
| `materia_ementa` | texto ou nulo | Ementa do veto. | Veto parcial aposto ao Projeto de Lei nº 7.686 de 2017 (PLS nº 487/2015, no Senado Federal), que "Regula o exercício da profissão de geofísico". |
| `materia_url_movimentacoes` | texto ou nulo | Movimentações do veto na API. | https://legis.senado.leg.br/dadosabertos/materia/movimentacoes/113311 |
| `materia_vetada_codigo` | inteiro ou nulo | Código do projeto vetado. | 112691 |
| `materia_vetada_sigla_casa` | texto ou nulo | Casa do projeto vetado. | CN |
| `materia_vetada_nome_casa` | texto ou nulo | Nome da casa. | Congresso Nacional |
| `materia_vetada_sigla` | texto ou nulo | Sigla do projeto (PL, PLP...). | PL |
| `materia_vetada_numero` | inteiro ou nulo | Número do projeto. | 10 |
| `materia_vetada_ano` | inteiro ou nulo | Ano do projeto. | 2013 |
| `materia_vetada_descricao_objetivo_processo` | texto ou nulo | Papel do Senado no projeto (Iniciadora, Revisora). | Iniciadora |
| `materia_vetada_em_tramitacao` | texto ou nulo | Sim ou Não. | Sim |
| `materia_vetada_ementa` | texto ou nulo | Ementa do projeto. | Dispõe sobre a investigação criminal conduzida pelo delegado de polícia. |
| `materia_vetada_url_movimentacoes` | texto ou nulo | Movimentações do projeto na API. | https://legis.senado.leg.br/dadosabertos/materia/movimentacoes/112691 |
| `materia_vetada_url_relatorias` | texto ou nulo | Relatorias do projeto na API. | https://legis.senado.leg.br/dadosabertos/materia/relatorias/112691 |
| `materia_vetada_norma_gerada_nome_norma` | texto ou nulo | Norma que o projeto gerou; vazio se não gerou. | Lei nº 12.833 de 20/06/2013 |
| `materia_vetada_norma_gerada_url_norma` | texto ou nulo | Página da norma. | https://legis.senado.leg.br/norma/591281 |
| `materia_vetada_norma_gerada_codigo_norma` | inteiro ou nulo | Código da norma. | 591281 |
| `materia_vetada_norma_gerada_sigla_tipo_norma` | texto ou nulo | Sigla do tipo de norma. | LEI-n |
| `materia_vetada_norma_gerada_descricao_tipo_norma` | texto ou nulo | Tipo de norma. | Lei Numerada |
| `materia_vetada_norma_gerada_numero_norma` | inteiro ou nulo | Número da norma. | 12833 |
| `materia_vetada_norma_gerada_ano_norma` | inteiro ou nulo | Ano da norma. | 2013 |
| `materia_vetada_norma_gerada_data_assinatura` | texto ou nulo | Assinatura da norma. | 2013-06-20 |
| `materia_vetada_norma_gerada_data_publicacao` | texto ou nulo | Publicação da norma. | 2013-06-21 |
| `materia_vetada_norma_gerada_sigla_veiculo_publicacao` | texto ou nulo | Veículo da publicação (DOU). | DOUE |
| `materia_vetada_norma_gerada_descricao_veiculo_publicacao` | texto ou nulo | Publicação, com página e coluna. | [Diário Oficial da União  de 21/06/2013] (p. 2, col. 3) |
| `materia_vetada_norma_gerada_observacao` | texto ou nulo | Observação sobre a norma. | AUTOR: PRESIDENTE DA REPÚBLICA - MPV 600 DE 2012 PLV 10 DE 2013. |
| `mensagem_sigla` | texto ou nulo | Sigla da mensagem do veto (MSG). | MSG |
| `mensagem_numero` | inteiro ou nulo | Número da mensagem (sem o ponto de milhar que a API às vezes põe). | 255 |
| `mensagem_ano` | inteiro ou nulo | Ano da mensagem. | 2013 |
| `mensagem_url_planalto` | texto ou nulo | Mensagem no portal do Planalto. | https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/Msg/VEP-255.htm |
| `total` | texto ou nulo | Sim no veto total, Não no parcial. | Não |
| `assunto` | texto ou nulo | Assunto do veto. | Reabertura de prazo do Refis |
| `comentario` | texto ou nulo | Resumo do que o veto atinge. | O projeto de lei, vetado em sua integralidade, dispõe sobre a criação da Universidade Federal da Fronteira Norte (Unifron) por meio da transformação do campus da Universidade Federal do Amapá (Unifap), sediado no Município de Oiapoque (AP). |
| `data_recebimento_congresso` | texto ou nulo | Recebimento no Congresso. | 2026-12-17 |
| `data_publicacao` | texto ou nulo | Publicação do veto. | 2026-12-15 |
| `data_sobrestacao_pauta` | texto ou nulo | Dia em que o veto passa a trancar a pauta. | 2027-02-26 |
| `sobrestando_pauta` | texto ou nulo | Sim ou Não. Se tranca a pauta. | Não |
| `quantidade_dispositivos` | inteiro ou nulo | Dispositivos vetados. | 32 |
| `url_dispositivos` | texto ou nulo | Resultado dos dispositivos no portal do Congresso. | https://www.congressonacional.leg.br/dados/plenario/resultado/veto/materia/277 |

## `senado.vetos_dispositivos()`

Schema: `OutputSenadoVetosDispositivos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_veto` | inteiro ou nulo | Veto pedido em `id_veto`, ou nulo. | 17011 |
| `codigo_materia` | inteiro ou nulo | Matéria pedida em `codigo_materia`, ou nulo. | 166968 |
| `codigo` | inteiro ou nulo | Código do dispositivo; vazio no veto total. | 45256 |
| `identificador` | texto | Número do dispositivo (veto.ano.item). | 50.24.001 |
| `descricao` | texto ou nulo | Dispositivo vetado. | Veto total |
| `conteudo` | texto ou nulo | Texto do dispositivo. | Para fins de incidência tributária, ficam os Créditos de Descarbonização previstos no inciso V do "caput" do art. 5º desta Lei equiparados aos valores mobiliários previstos na Lei nº 6.385, de 7 de dezembro de 1976. |
| `assunto` | texto ou nulo | Assunto do dispositivo. | Equiparação tributária dos Créditos de Descarbonização aos valores mobiliários |
| `origem` | texto ou nulo | De onde veio o dispositivo no projeto. | Parecer de Plenário na Câmara dos Deputados (Deputado Benes Leocádio – UNIÃO/RN) |
| `justificativa` | texto ou nulo | Justificativa do dispositivo. | O dispositivo em tela equipara os Créditos de Descarbonização aos valores mobiliários previstos na Lei nº 6.385, de 7 de dezembro de 1976, para fins de incidência tributária. |
| `razao_veto` | texto ou nulo | Razão do veto. | A propositura legislativa, ao dispor sobre prorrogação de benefício fiscal, cria despesas obrigatórias ao Poder Executivo, sem que se tenha indicado a respectiva fonte de custeio, ausentes ainda os demonstrativos dos respectivos impactos orçamentários e financeiros, violando assim as regras do art. 113 do ADCT, bem como do art. 14 da Lei de Responsabilidade Fiscal e ainda do art. 114 e 116 da Lei de Diretrizes Orçamentárias para 2019 (Lei nº 13.707, de 2018). |
| `situacao` | texto ou nulo | Resultado (Mantido, Rejeitado...). | Não Apreciado |
| `possui_votos` | texto ou nulo | Sim ou Não. Se houve votação nominal. | Não |
| `tipo_votacao` | texto ou nulo | Forma da votação (Painel...). | Painel |
| `data_sessao` | texto ou nulo | Sessão da votação. | 2020-08-12 |

## `senado.vetos_votacoes()`

Schema: `OutputSenadoVetosVotacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_dispositivo` | inteiro | Dispositivo pedido em `id_dispositivo`. | 32549 |
| `parte_vetada` | texto ou nulo | Dispositivo vetado. | § 1º do art. 2º |
| `tipo_votacao` | texto ou nulo | Forma da votação (Painel...). | Cédula |
| `sessao` | texto ou nulo | Sessão conjunta da votação. | 03/03/2020 - 3ª Sessão Conjunta da 2ª Sessão Legislativa Ordinária da 56ª Legislatura |
| `camara` | lista de objetos | Votos dos deputados, com nome, partido, UF e voto; lista vazia sem votação na Câmara. | [{'NomeParlamentar': 'Abílio Santana', 'PartidoParlamentar': 'PL', 'UfParlamentar': 'BA', 'TipoVoto': 'Sim'}] |
| `senado` | lista de objetos | Votos dos senadores, com nome, partido, UF e voto; lista vazia sem votação no Senado. | [{'NomeParlamentar': 'Alessandro Vieira', 'PartidoParlamentar': 'CIDADANIA', 'UfParlamentar': 'SE', 'TipoVoto': 'Sim'}] |

## `senado.videos()`

Schema: `OutputSenadoVideos`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_sessao` | inteiro ou nulo | Sessão pedida em `id_sessao`, ou nula. | 594169 |
| `id_reuniao` | inteiro ou nulo | Reunião pedida em `id_reuniao`, ou nula. | 15014 |
| `codigo` | inteiro | Código do trecho. | 3916415 |
| `data_unidade` | texto ou nulo | Início do trecho (ISO 8601). | 2026-11-04T14:54:14-03:00 |
| `hora_exibicao` | texto ou nulo | Hora do início do trecho (HH:MM:SS). | 14:54:14 |
| `descricao` | texto ou nulo | Assunto do trecho (Abertura, Discurso...). | Abertura |
| `nome_orador` | texto ou nulo | Quem fala, com cargo e partido. | Randolfe Rodrigues (Presidente Senador PT-AP) |
| `descricao_orador` | texto ou nulo | Quem fala, como a API o descreve. | Randolfe Rodrigues (Presidente Senador PT-AP) |
| `duracao_audio` | inteiro ou nulo | Duração do áudio, em segundos. | 81 |
| `duracao_video` | inteiro ou nulo | Duração do vídeo, em segundos. | 81 |
| `endereco_audio` | texto ou nulo | Endereço do áudio (MP3). | https://www12.senado.leg.br/portalcedoc/pcedoc/2026/20261104/20261104150601_2090232.MP3 |
| `endereco_video` | texto ou nulo | Endereço do vídeo (MP4). | https://www12.senado.leg.br/portalcedoc/pcedoc/2026/20261104/20261104150601_2090234.MP4 |
| `endereco_thumbnail` | texto ou nulo | Endereço da miniatura. | https://www12.senado.leg.br/portalcedoc/pcedoc/ThumbDb/000003/916/3916415u.jpg |

## `senado.votacoes()`

Schema: `OutputSenadoVotacoes`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro ou nulo | Senador pedido em `id_senador`, ou nulo. | 5672 |
| `ano` | inteiro | Ano da proposição votada. | 2019 |
| `casa_sessao` | texto | Casa da sessão: `SF` (Senado) ou `CN` (Congresso). | SF |
| `codigo_materia` | inteiro | Código da matéria no sistema anterior do Senado (MATE). | 158930 |
| `codigo_sessao` | inteiro | Código da sessão do Plenário. | 368878 |
| `codigo_sessao_legislativa` | inteiro | Código da sessão legislativa (o ano legislativo). | 868 |
| `codigo_sessao_votacao` | inteiro | Código da votação na sessão. | 6773 |
| `data_apresentacao` | texto | Dia de apresentação da proposição, em YYYY-MM-DD. | 2023-08-03 |
| `data_sessao` | texto | Dia da sessão, em YYYY-MM-DD. | 2023-11-08 |
| `descricao_votacao` | texto | O que foi votado, como o Senado descreve. | Votação nominal da Emenda nº 803 (Substitutivo) |
| `ementa` | texto | Ementa da proposição votada. | Altera o Sistema Tributário Nacional. |
| `id_processo` | inteiro | Processo votado (o `id` de `senado.processos()`). | 8503515 |
| `identificacao` | texto | Sigla, número e ano da proposição. | PEC 45/2019 |
| `informe_legislativo_casa_colegiado` | texto ou nulo | Casa do colegiado do informe legislativo da votação, ou nulo. | SF |
| `informe_legislativo_casa_ente_adm` | texto ou nulo | Casa do órgão que registrou o informe, ou nulo. | SF |
| `informe_legislativo_codigo_colegiado` | inteiro ou nulo | Código do colegiado do informe, ou nulo. | 1998 |
| `informe_legislativo_data` | texto ou nulo | Dia do informe, em YYYY-MM-DD, ou nulo. | 2023-11-08 |
| `informe_legislativo_id` | inteiro ou nulo | Identificador do informe, ou nulo. | 2169461 |
| `informe_legislativo_id_ente_adm` | inteiro ou nulo | Identificador do órgão que registrou o informe, ou nulo. | 13594 |
| `informe_legislativo_id_evento` | inteiro ou nulo | Identificador do evento do informe, ou nulo. | 10622002 |
| `informe_legislativo_nome_colegiado` | texto ou nulo | Nome do colegiado do informe, ou nulo. | Plenário do Senado Federal |
| `informe_legislativo_nome_ente_adm` | texto ou nulo | Nome do órgão que registrou o informe, ou nulo. | Secretaria de Atas e Diários |
| `informe_legislativo_numero_autuacao` | inteiro ou nulo | Número da autuação do processo no informe, ou nulo. | 1 |
| `informe_legislativo_sigla_colegiado` | texto ou nulo | Sigla do colegiado do informe, ou nulo. | PLEN |
| `informe_legislativo_sigla_ente_adm` | texto ou nulo | Sigla do órgão que registrou o informe, ou nulo. | SEADI |
| `informe_legislativo_texto` | texto ou nulo | Texto do informe legislativo (o resultado da votação, por extenso), ou nulo. | (Sessão Deliberativa Ordinária, realizada em 08/11/2023) |
| `numero` | texto | Número da proposição, como texto. | 45 |
| `numero_sessao` | inteiro | Número da sessão. | 169 |
| `resultado_votacao` | texto | Resultado: `A` (aprovada) ou `R` (rejeitada). | A |
| `sequencial_sessao` | inteiro | Sequencial da sessão no dia. | 1 |
| `sequencial_votacao` | inteiro ou nulo | Sequencial da votação, ou nulo. | 4092 |
| `sigla` | texto | Sigla do tipo da proposição. | PEC |
| `sigla_tipo_sessao` | texto | Sigla do tipo de sessão (`DOR`, deliberativa ordinária). | DOR |
| `total_votos_abstencao` | inteiro ou nulo | Total de abstenções, só nas votações secretas; nulo nas nominais (conte em `votos`). | 1 |
| `total_votos_nao` | inteiro ou nulo | Total de votos não, só nas votações secretas, ou nulo. | 2 |
| `total_votos_sim` | inteiro ou nulo | Total de votos sim, só nas votações secretas, ou nulo. | 62 |
| `votacao_secreta` | texto | `S` se a votação foi secreta, `N` se não. | N |
| `votos` | lista de objetos | Um dicionário por senador, com `codigoParlamentar`, `nomeParlamentar`, `sexoParlamentar`, `siglaPartidoParlamentar`, `siglaUFParlamentar`, `siglaVotoParlamentar` (`Sim`, `Não`, `AP`, `LS`, `Votou` na secreta...) e `descricaoVotoParlamentar`. Com `id_senador`, só o voto dele. Use `df.explode('votos')` para uma linha por voto. | [{'codigoParlamentar': 5672, 'descricaoVotoParlamentar': None, 'nomeParlamentar': 'Alan Rick', 'sexoParlamentar': 'M', 'siglaPartidoParlamentar': 'UNIÃO', 'siglaUFParlamentar': 'AC', 'siglaVotoParlamentar': 'Sim'}] |

## `senado.votacoes_comissao()`

Schema: `OutputSenadoVotacoesComissao`.

| Coluna | Tipo | Descrição | Exemplo |
| --- | --- | --- | --- |
| `id_senador` | inteiro ou nulo | Senador pedido em `id_senador`, ou nulo. | 5672 |
| `sigla_comissao` | texto ou nulo | Comissão pedida em `sigla_comissao`, em maiúsculas, ou nulo. | CCJ |
| `materia` | texto ou nulo | Matéria pedida em `materia`, em maiúsculas, ou nulo. | PEC 45/2019 |
| `codigo_votacao` | inteiro | Código da votação. | 42401 |
| `sigla_casa_colegiado` | texto | Casa da comissão: `SF` ou `CN`. | SF |
| `codigo_reuniao` | inteiro | Código da reunião da comissão. | 15077 |
| `data_hora_inicio_reuniao` | texto | Data e hora de início da reunião, em ISO 8601 sem fuso. | 2026-11-25T09:05:00 |
| `numero_reuniao_colegiado` | inteiro | Número da reunião na comissão. | 20 |
| `tipo_reuniao` | texto | Tipo da reunião. | Extraordinária |
| `codigo_colegiado` | inteiro | Código da comissão. | 34 |
| `sigla_colegiado` | texto | Sigla da comissão. | CCJ |
| `nome_colegiado` | texto | Nome da comissão. | Comissão de Constituição, Justiça e Cidadania |
| `codigo_parlamentar_presidente` | inteiro | Código do senador que presidia a reunião. | 5899 |
| `nome_parlamentar_presidente` | texto | Nome do senador que presidia a reunião. | Vanderlan Cardoso |
| `identificacao_materia` | texto ou nulo | Sigla, número e ano da matéria votada, ou nulo (votação sem matéria). | PL 1229/2024 |
| `descricao_identificacao_materia` | texto ou nulo | A matéria votada por extenso, ou nulo. | Projeto de Lei n° 1229, de 2024 |
| `descricao_votacao` | texto | O que foi votado. | PL 1229/2024 (nos termos do Parecer) |
| `votos` | lista de objetos | Um dicionário por senador, com `CodigoParlamentar`, `NomeParlamentar`, `SiglaPartidoParlamentar`, `SiglaCasaParlamentar`, `QualidadeVoto` (`S` sim, `N` não, `A` abstenção) e `VotoPresidente` (`true` ou `false`), todos como texto, como a API os manda. | [{'CodigoParlamentar': '5988', 'NomeParlamentar': 'Soraya Thronicke', 'SiglaPartidoParlamentar': 'PSB', 'SiglaCasaParlamentar': 'SF', 'QualidadeVoto': 'S', 'VotoPresidente': 'false'}] |
| `total_votos_sim` | inteiro | Total de votos sim. | 16 |
| `total_votos_nao` | inteiro | Total de votos não. | 2 |
| `total_votos_abstencao` | inteiro | Total de abstenções. | 0 |
