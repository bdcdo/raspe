# Changelog

Todas as mudanças relevantes neste projeto serão documentadas aqui.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e o projeto adota [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado
- Adicionado `raspe.ans_nip()`, com as demandas de consumidores contra operadoras de planos de saúde tratadas pela NIP,
  dos arquivos anuais de dados abertos da ANS (de 2011 em diante), com filtro de período, operadora e assunto. Os
  arquivos ficam num cache local (`~/.cache/raspe`), e só o que mudou no portal é baixado de novo (#217).
- Adicionados `raspe.cgu_pedidos()` e `raspe.cgu_recursos()`, com todos os pedidos de acesso à informação do Fala.BR e
  os recursos, dos arquivos anuais de dados abertos da CGU (de 2012 em diante), e `raspe.cgu_pedidos_textos()` e
  `raspe.cgu_recursos_textos()`, com os da Busca LAI e o texto do pedido, do recurso e da resposta (de 2015 em
  diante). Todos filtram por período e órgão e usam o mesmo cache local; os dados dos solicitantes que vêm nos arquivos
  não são lidos nem guardados (#216).
- Adicionado `raspe.capes_docentes()`, com os docentes dos programas de pós-graduação stricto sensu e a categoria do
  vínculo (permanente, colaborador ou visitante), dos arquivos anuais de dados abertos da CAPES (de 2013 em diante),
  com filtro de ano, área de avaliação, instituição, UF e categoria. O documento do docente é retirado antes de o
  arquivo entrar no cache (#215).
- Adicionados `raspe.inpi_patentes()` e `raspe.inpi_marcas()`, com os pedidos de patente e de marca de 2000 em diante dos
  microdados do INPI (BADEPI), e as tabelas ligadas a eles pelo número do pedido: `inpi_patentes_depositantes()`,
  `inpi_patentes_inventores()`, `inpi_patentes_despachos()`, `inpi_patentes_ipc()`, `inpi_patentes_pct()`,
  `inpi_patentes_prioridades()`, `inpi_marcas_depositantes()`, `inpi_marcas_despachos()` e `inpi_marcas_classes()`. Só a
  tabela pedida é baixada, uma vez por versão da base. O CPF mascarado é retirado antes de a tabela entrar no cache
  (#202).
- Adicionado `raspe.carf()`, com os acórdãos do CARF e dos antigos Conselhos de Contribuintes (ementa, decisão e
  todos os filtros do portal), e `raspe.carf_inteiro_teor()`, com o PDF do inteiro teor em bytes. `exportacao=True`
  traz até 100 mil acórdãos num pedido só. Um aviso lembra que o filtro de data deixa de fora os acórdãos que o
  portal cadastrou sem ela (#201).
- Adicionado `raspe.drj()`, com as ementas dos acórdãos das Delegacias de Julgamento da Receita Federal (DRJ) e dos
  demais atos decisórios, e todos os filtros do portal.
- Adicionada a exceção `raspe.CaptchaError`, levantada quando o portal pede captcha (hoje, em `raspe.drj()`). Ela não
  herda de `RateLimitError`, porque o captcha não passa com espera; a busca com vários termos para nela, e o que já
  foi coletado volta com aviso.
- Adicionado `raspe.senado_discursos_arquivo()`, com o arquivo formatado (DOCX ou RTF) do texto de pronunciamentos do
  Senado, em bytes, e `raspe.senado_reunioes_documentos()`, com o endereço da pauta ou do resultado da última reunião
  de uma comissão, pela API oficial de Dados Abertos (#29).
- Adicionadas as comissões por tipo e as composições pela API oficial de Dados Abertos do Senado, um colegiado por
  linha: `raspe.senado_comissoes_tipo()`, `raspe.senado_comissoes_mistas()`,
  `raspe.senado_comissoes_mistas_composicao()` (por dono da vaga), `raspe.senado_composicoes()` (as comissões do
  Senado, com as subcomissões), `raspe.senado_composicoes_congresso()` (também os conselhos),
  `raspe.senado_mesa_senado()` e `raspe.senado_mesa_congresso()` (#29).
- Adicionados os ex-senadores aposentados e os pensionistas pela API de Dados Abertos Administrativos do Senado:
  `raspe.senado_senadores_aposentados()` (com a remuneração, também por `formato="csv"`),
  `raspe.senado_senadores_aposentados_regime()` (os do IPC ou do PSSC, com a data da aposentadoria) e
  `raspe.senado_senadores_pensionistas()` (os pensionistas pelo IPC) (#29).
- Adicionado o cadastro de servidores do Senado pela API de Dados Abertos Administrativos:
  `raspe.senado_servidores()` (inteiro, com filtros ou por recorte, em JSON ou CSV),
  `raspe.senado_servidores_ativos()` (com a jornada e a lotação na hierarquia),
  `raspe.senado_servidores_aposentados()`, `raspe.senado_servidores_cedidos_ao_senado()`,
  `raspe.senado_servidores_cedidos_pelo_senado()`, `raspe.senado_servidores_exonerados()`,
  `raspe.senado_servidores_pensionistas()` (em JSON ou CSV), `raspe.senado_servidores_referencias()` (os cargos e as
  lotações) e `raspe.senado_estagiarios()` (#29).
- Adicionadas `raspe.senado_gabinetes()` (o contato do gabinete, o chefe de gabinete, o nascimento e o mandato dos
  senadores em exercício, com os links de cada um em `formato="hal"`) e `raspe.senado_quantitativos_senadores()`
  (os senadores, os aposentados e as pensões na folha de pagamento, de 2017 a 2021, em JSON ou CSV), pela API de
  Dados Abertos Administrativos do Senado (#29).
- Adicionado o suprimento de fundos do Senado pela API de Dados Abertos Administrativos, por ano, em JSON ou em CSV
  (`formato="csv"`): `raspe.senado_supridos()` (quem recebeu), `raspe.senado_supridos_atos()` (os atos de concessão),
  `raspe.senado_supridos_empenhos()`, `raspe.senado_supridos_transacoes()` (as compras desde 2020, um objeto por
  linha) e `raspe.senado_supridos_movimentacoes()` (as compras até 2019, um subtipo de despesa por linha) (#29).
- Adicionado `raspe.camara_arquivos()`, que lê como DataFrame os 33 arquivos de dados abertos da Câmara, um por
  chamada: os anuais (votações, votos, orientações, proposições, eventos, licitações e a cota parlamentar de todos os
  deputados num ano), o de órgãos por legislatura e os únicos (deputados, frentes, grupos, órgãos, funcionários). Sem
  schema de saída: as colunas são as do arquivo, em snake_case e como texto (#29).
- Adicionado `raspe.senado_reunioes_notas()`, pela API oficial de Dados Abertos do Senado: se a reunião de comissão
  tem notas taquigráficas (S ou N) e o endereço da página delas (#29).
- Adicionadas as listas de contratações do Senado pela API de Dados Abertos Administrativos:
  `raspe.senado_contratos()` (de todas as situações, também os encerrados, que a API omite sem o filtro),
  `raspe.senado_atas_registro_preco()`, `raspe.senado_notas_empenho()`, `raspe.senado_empresas_contratadas()` (com
  aviso das empresas que a API omite) e `raspe.senado_licitacoes()`, as cinco também com
  `formato="csv"`; `raspe.senado_contratacoes_diretas()`, `raspe.senado_licitacoes_convocacoes()` e
  `raspe.senado_licitacoes_credenciamentos()` (#29).
- Adicionadas a folha de pagamento e as horas extras do Senado pela API de Dados Abertos Administrativos:
  `raspe.senado_remuneracoes()` (cada parcela da remuneração, por pessoa e tipo de folha) e
  `raspe.senado_horas_extras()` (o valor pago e os dias), por `ano` e `mes`, em JSON ou CSV (#29).
- Adicionados os quadros de pessoal e a gestão do Senado pela API de Dados Abertos Administrativos:
  `raspe.senado_quantitativos_pessoal()`, `raspe.senado_quantitativos_cargos_funcoes()`,
  `raspe.senado_previsao_aposentadoria()`, `raspe.senado_quadro_estabilidade()`,
  `raspe.senado_diretores_coordenadores()`, `raspe.senado_quadro_cargos_efetivos()`,
  `raspe.senado_quadro_cargos_efetivos_categorias()` e `raspe.senado_quadro_funcoes_comissionadas()` (#29).
- Adicionados os detalhes das contratações do Senado pela API de Dados Abertos Administrativos:
  `raspe.senado_contratacoes_itens()`, `raspe.senado_contratacoes_garantias()` e
  `raspe.senado_contratacoes_pagamentos()` (por contrato, ata de registro de preços ou nota de empenho),
  `raspe.senado_contratacoes_pagamentos_documentos()` e `raspe.senado_contratacoes_pagamentos_empenhos()` (por
  pagamento), `raspe.senado_contratos_aditivos()`, `raspe.senado_atas_acionamentos()` e
  `raspe.senado_licitacoes_detalhamentos()`. O `formato="csv"` dos pagamentos avisa quando vem sem linhas (a API só
  devolve o cabeçalho), os aditivos avisam quando a API repete registros, e o id que a lista de contratos dá a uma
  ata é recusado com o id da ata na mensagem (#29).
- Adicionados o pessoal terceirizado e os menores aprendizes do Senado: `raspe.senado_terceirizados()` (todos ou por
  contrato) e `raspe.senado_menores_aprendizes()` (#29).
- Adicionado o parâmetro `formato` em `raspe.senado_ceaps()`: `formato="csv"` traz as mesmas despesas pelo CSV que
  a API publica (#29).
- Adicionado o notebook `14_cruzando_tabelas.ipynb`, que cruza as tabelas das APIs da Câmara e do Senado (#29).
- Documentado que a Câmara publica o valor líquido da cota com o sinal trocado (em `camara_despesas()` e no arquivo
  da cota) e que o arquivo da cota não traz as passagens do SIGEPA nem a complementação do auxílio-moradia (#29).
- Adicionados os gastos e benefícios dos senadores pela API de Dados Abertos Administrativos do Senado:
  `raspe.senado_ceaps()` (as despesas da cota parlamentar de um ano), `raspe.senado_recursos_utilizados()` (o resumo
  anual dos recursos de um senador em exercício), `raspe.senado_auxilio_moradia()` (auxílio-moradia e imóveis
  funcionais) e `raspe.senado_escritorios_apoio()` (os escritórios de apoio nos estados) (#29).
- Adicionadas as notas taquigráficas e os vídeos das sessões plenárias e das reuniões de comissão pela API oficial
  de Dados Abertos do Senado: `raspe.senado_notas_taquigraficas()` (o texto das notas, um quarto por linha, com as
  falas) e `raspe.senado_videos()` (os trechos de vídeo, um por fala), por `id_sessao` ou `id_reuniao` (#29).
- Adicionadas as emendas ao orçamento pela API oficial de Dados Abertos do Senado: `raspe.senado_orcamento_lotes()`
  (os lotes de emendas por autor e projeto de lei orçamentária) e `raspe.senado_orcamento_oficios()` (os ofícios de
  apoio às emendas, todos, pelo protocolo de apresentação ou pelo código, com as emendas apoiadas) (#29).
- Adicionadas as normas federais pela API oficial de Dados Abertos do Senado: `raspe.senado_normas()` (a pesquisa
  por tipo, número, ano ou dia da assinatura), `raspe.senado_normas_detalhes()` (o detalhe de uma norma, pelo
  código, pela URN ou por tipo/número/ano) e `raspe.senado_termos()` (o catálogo de termos que indexa as normas)
  (#29).
- Adicionados os vetos presidenciais pela API oficial de Dados Abertos do Senado: `raspe.senado_vetos()` (por ano
  ou situação), `raspe.senado_vetos_dispositivos()` (os dispositivos de um veto, com o resultado) e
  `raspe.senado_vetos_votacoes()` (a votação nominal de um dispositivo, com os votos da Câmara e do Senado) (#29).
- Adicionadas as contagens do que tramita hoje no Senado e no Congresso pela API oficial de Dados Abertos:
  `raspe.senado_autores()`, `raspe.senado_processos_em_tramitacao()` (por colegiado, tipo e ano, com filtros),
  `raspe.senado_distribuicao_autoria()` (por comissão ou por senador) e `raspe.senado_distribuicao_relatoria()`
  (por comissão) (#29).
- Adicionadas as listas de referência do Senado pela API oficial de Dados Abertos: `raspe.senado_referencias()`,
  com 27 listas (tipos de colegiado, de cargo e de sessão, partidos, legislaturas, tipos de norma, assuntos, siglas
  e entes dos processos), escolhidas em `tabela` (#29).
- Adicionadas as sessões plenárias do Senado e do Congresso pela API oficial de Dados Abertos:
  `raspe.senado_sessoes()`, a agenda por período (exige `data_inicio`, uma consulta por mês),
  `raspe.senado_sessoes_pauta()` e `raspe.senado_sessoes_detalhes()`, por código da sessão (`id_sessao`) (#29).
- Adicionado o resultado das sessões plenárias do Senado e do Congresso pela API oficial de Dados Abertos:
  `raspe.senado_sessoes_resultados()`, um item apreciado por linha num período (exige `data_inicio`, uma consulta
  por mês) (#29).
- Adicionados a agenda e o resultado próprios das sessões do Congresso e a legislatura de um dia pela API oficial
  de Dados Abertos do Senado: `raspe.senado_sessoes_congresso()`, a agenda por período (exige `data_inicio`, uma
  consulta só, desde maio de 2012), `raspe.senado_sessoes_resultados_congresso()`, uma sessão por linha nos dias
  dados (`data_sessao`), e `raspe.senado_legislaturas()`, pelo dia (`data`) (#29).
- Adicionados o resumo e o registro da sessão realizada das sessões plenárias pela API oficial de Dados Abertos do
  Senado: `raspe.senado_sessoes_resumo()` e `raspe.senado_sessoes_realizadas()`, por código da sessão (`id_sessao`)
  (#29).
- Adicionada a agenda do plenário do Senado e do Congresso dos próximos 30 dias, do calendário iCal da API oficial
  de Dados Abertos do Senado: `raspe.senado_sessoes_proximas()`, um evento por linha (#29).
- Adicionadas as reuniões de comissão do Senado e do Congresso pela API oficial de Dados Abertos:
  `raspe.senado_reunioes()`, por período (exige `data_inicio`, em janelas de um mês, porque a API corta a consulta
  em 31 dias) ou por código (`id_reuniao`) (#29).
- Adicionados os blocos parlamentares e as lideranças pela API oficial de Dados Abertos do Senado:
  `raspe.senado_blocos()` (os blocos do Senado em atividade), `raspe.senado_blocos_detalhes()` (também os da
  Câmara) e `raspe.senado_liderancas()` (as lideranças do Senado, da Câmara e do Congresso, as vigentes ou toda a
  história, sem filtro de período) (#29).
- Adicionadas as comissões do Senado e do Congresso pela API oficial de Dados Abertos:
  `raspe.senado_comissoes()` (os colegiados em atividade), `raspe.senado_comissoes_detalhes()`,
  `raspe.senado_comissoes_membros()` (a composição atual de cada colegiado) e
  `raspe.senado_comissoes_mistas_membros()` (quem teve vaga numa comissão mista no período, na legislatura atual,
  que exige `data_inicio`) (#29).
- Adicionados os discursos e apartes do Senado pela API oficial de Dados Abertos: `raspe.senado_discursos()` (os
  pronunciamentos das sessões de um período, com a sessão, em janelas de um mês), `raspe.senado_senadores_discursos()`
  (em janelas de 12 meses, porque a API corta o período maior que um ano), `raspe.senado_senadores_apartes()` e
  `raspe.senado_discursos_texto()`, com o texto integral (nulo quando a API não tem o texto puro). As listas por
  período exigem `data_inicio` (#29).
- Adicionados os partidos, blocos, legislaturas, frentes, grupos e tabelas de referência da Câmara pela API oficial de
  Dados Abertos: `raspe.camara_partidos()`, `raspe.camara_partidos_detalhes()`, `raspe.camara_partidos_membros()`,
  `raspe.camara_partidos_lideres()`, `raspe.camara_blocos()`, `raspe.camara_blocos_partidos()`,
  `raspe.camara_legislaturas()`, `raspe.camara_lideres()`, `raspe.camara_mesa()`, `raspe.camara_frentes()`,
  `raspe.camara_frentes_detalhes()`, `raspe.camara_frentes_membros()`, `raspe.camara_grupos()`,
  `raspe.camara_grupos_detalhes()`, `raspe.camara_grupos_historico()`, `raspe.camara_grupos_membros()` e
  `raspe.camara_referencias()`. As tabelas por item recebem o id (valor ou lista) e o devolvem como coluna;
  `camara_grupos_membros()` exige `data_inicio`, porque sem ela a API devolveria só os membros de hoje.
  `camara_referencias()` também aceita a área (`tabela="deputados"`, as listas dela, com a coluna `lista`) e os endereços
  curtos da API (`tabela="uf"`) (#29).
- Adicionado o raspador `raspe.receita()`, que lista os atos do portal de normas da Receita Federal
  (`normas.receita.fazenda.gov.br`), com os filtros `pesquisa`, `ano`, `numero`, `tipo`, `orgao`, `data_inicio`,
  `data_fim` e `apenas_vigentes` e onze colunas por ato.
- Adicionadas duas tabelas por ato do portal de normas da Receita Federal, que recebem em `id_ato` o `id` de
  `raspe.receita()` (valor ou lista): `raspe.receita_textos()`, com o texto original, o compilado e o anotado, e
  `raspe.receita_relacoes()`, com os atos que cada ato altera ou revoga e os que o alteram ou revogam.
- Adicionados os eventos da Câmara pela API oficial de Dados Abertos: `raspe.camara_eventos()` (por período, com
  `id_deputado` ou `id_orgao`, tipo de evento, situação e tipo de órgão), que exige `data_inicio` e devolve um par
  (evento, órgão) por linha, e `raspe.camara_eventos_detalhes()`, `raspe.camara_eventos_deputados()`,
  `raspe.camara_eventos_orgaos()` e `raspe.camara_eventos_pauta()`, que recebem `id_evento` (valor ou lista) (#29).
- Adicionados os órgãos da Câmara pela API oficial de Dados Abertos: `raspe.camara_orgaos()` (por `sigla`,
  `cod_tipo_orgao` e data de criação), `raspe.camara_orgaos_detalhes()` e `raspe.camara_orgaos_membros()`, que
  recebem `id_orgao` (valor ou lista). Os membros exigem `data_inicio`, porque sem ela a API devolveria só os de
  hoje; `sigla` não combina com as datas, que a API ignoraria (#29).
- Adicionados os discursos de deputados da Câmara pela API oficial de Dados Abertos: `raspe.camara_discursos()`, que
  recebe `id_deputado` (valor ou lista) e exige `data_inicio`, porque sem ela a API devolveria só os últimos sete
  dias. O período de mais de 4 anos sai em janelas de 4 anos (a API recusa 5 anos ou mais). Não há filtro de legislatura: o da
  API mistura no resultado os discursos dos últimos sete dias (#29).
- Adicionadas as tabelas por proposição da Câmara pela API oficial de Dados Abertos:
  `raspe.camara_proposicoes_detalhes()` (com o status atual), `raspe.camara_proposicoes_autores()`,
  `raspe.camara_proposicoes_relacionadas()`, `raspe.camara_proposicoes_temas()` e
  `raspe.camara_proposicoes_tramitacoes()`, que recebem `id_proposicao` (valor ou lista) e o devolvem como coluna.
  As tramitações aceitam `data_inicio` e `data_fim`; sem elas, vem o histórico inteiro. `raspe.camara_proposicoes()`
  segue como está (#29).
- Adicionados os deputados da Câmara pela API oficial de Dados Abertos: `raspe.camara_deputados()` (por legislatura,
  período, UF, partido, sexo ou nome), `raspe.camara_deputados_detalhes()`, `raspe.camara_despesas()` (cota
  parlamentar) e as tabelas por deputado `camara_deputados_frentes()`, `camara_deputados_historico()`,
  `camara_deputados_mandatos_externos()`, `camara_deputados_ocupacoes()`, `camara_deputados_orgaos()` e
  `camara_deputados_profissoes()`, que recebem `id_deputado` (valor ou lista). As despesas exigem `ano` ou
  `id_legislatura`, porque sem eles a API devolveria só os últimos meses, e o raspador pede as legislaturas do ano,
  porque a API filtra o ano só dentro da legislatura atual. Os órgãos exigem `data_inicio` (#29).
- Adicionadas as votações da Câmara pela API oficial de Dados Abertos: `raspe.camara_votacoes()` (por período ou
  por `id_proposicao`, `id_orgao` ou `id_evento`), `raspe.camara_votacoes_detalhes()`, `raspe.camara_votos()` e
  `raspe.camara_orientacoes()` (por `id_votacao`). Os ids aceitam valor ou lista e voltam como coluna. A busca por
  período exige `data_inicio`, porque sem ela a API devolveria só uma janela recente sem avisar, e sai em consultas
  de até 3 meses (por órgão, uma por ano). O filtro de data da API deixa de fora quase todas as votações do último
  dia: o raspador pede até o dia seguinte e corta pela coluna `data`. É a parte das votações da migração para as
  APIs oficiais (#29).
- Adicionadas as votações do Senado pela API oficial de Dados Abertos: `raspe.senado_votacoes()` (votações nominais
  do Plenário, por período ou por `id_senador`, `id_processo`, `codigo_sessao`, `codigo_materia`, `numero` ou `ano`),
  `raspe.senado_votacoes_comissao()` (por `id_senador`, `sigla_comissao` ou `materia`) e `raspe.senado_orientacoes()`
  (orientação das lideranças no Plenário, por período). Os votos de cada senador ficam numa coluna de listas. Sem um
  daqueles filtros, `senado_votacoes()` exige `data_inicio` e divide o período em consultas de 12 meses, porque a API
  devolveria só os últimos 12 meses sem avisar. Nas orientações, cuja data final a API trata como exclusiva, o raspador
  pede até o dia seguinte e corta pelo dia da votação (#29).
- Adicionados os senadores pela API oficial de Dados Abertos do Senado: `raspe.senado_senadores()` (em exercício,
  por `uf` e `participacao`), `raspe.senado_senadores_afastados()`, `raspe.senado_senadores_legislatura()` (por
  `legislatura`, valor ou lista, ou pelo intervalo `legislatura_inicio`/`legislatura_fim`, numa consulta) e as
  tabelas por senador `senado_senadores_detalhes()`,
  `senado_senadores_profissoes()`, `senado_senadores_mandatos()`, `senado_senadores_licencas()`,
  `senado_senadores_historico_academico()`, `senado_senadores_filiacoes()`, `senado_senadores_comissoes()` e
  `senado_senadores_cargos()`, que recebem `id_senador` (valor ou lista) (#29).
- Adicionadas as tabelas dos processos do Senado pela API oficial de Dados Abertos, que se cruzam com
  `raspe.senado_processos()` pelo id do processo: `raspe.senado_processos_detalhes()` (recebe `id_processo`, valor ou
  lista), `raspe.senado_documentos()`, `raspe.senado_emendas()`, `raspe.senado_relatorias()` e
  `raspe.senado_prazos()`. Documentos, emendas e prazos exigem `data_inicio` sem um filtro que tire o limite de
  período da API (o processo, o autor, a matéria, a data de referência...; a lista de cada tabela está no README),
  porque a API devolveria só uma janela recente, e dividem o período nas janelas que ela aceita (6 meses nos
  documentos, 12 nas demais). As relatorias não têm filtro por período, porque o da API traz só as
  designadas e encerradas nele; sem processo, matéria, senador ou `data_referencia`, vêm as em curso hoje (#29).
- Adicionado o raspador `raspe.senado_processos()`, que lista os processos legislativos do Senado Federal e do
  Congresso Nacional (projetos de lei, PECs, requerimentos) pela API oficial de Dados Abertos
  (`legis.senado.leg.br/dadosabertos/processo`), com 21 colunas por processo e os filtros `pesquisa`, `ano`,
  `sigla_tipo`, `data_inicio`, `data_fim`, `numero`, `autor`, `id_autor`, `sigla_situacao`, `tramitando`,
  `sigla_tipo_deliberacao`, `casa`, `tipo_norma`, `numero_norma` e `ano_norma`. A busca exige `data_inicio` ou um de
  `ano`, `sigla_tipo`, `numero`, `id_autor`, `numero_norma` e `ano_norma`; sem nenhum destes seis, o período sai em
  consultas de até um ano, juntadas sem repetir processo. É a segunda parte da migração para as APIs oficiais (#29);
  `raspe.senado()` segue como está.
- Adicionado o raspador `raspe.camara_proposicoes()`, que lista proposições da Câmara dos Deputados (projetos de
  lei, PECs, requerimentos) pela API oficial de Dados Abertos (`dadosabertos.camara.leg.br/api/v2/proposicoes`), com
  oito colunas por proposição e os filtros `pesquisa`, `ano`, `sigla_tipo`, `data_inicio`, `data_fim`, `numero`,
  `autor`, `id_autor`, `sigla_partido_autor`, `sigla_uf_autor` e `cod_tema`. O período de mais de 3 meses entre
  `data_inicio` e `data_fim`, que a API recusa numa consulta só, sai em consultas de até 3 meses, juntadas sem repetir
  proposição. Com `pesquisa`, `numero`, `autor` ou `id_autor`, o raspador tenta antes a consulta só com
  `data_inicio` e tira o que foi apresentado depois de `data_fim`; ela vale quando cabe em até tantas páginas quantas
  seriam as consultas de 3 meses. É a primeira parte da migração da Câmara e do Senado para as APIs oficiais (#29);
  `raspe.camara()` segue como está.
- Scraper para o Portal de Periódicos da CAPES (`raspe.capes()`).
  Coleta metadados de artigos, livros e capítulos a partir do
  buscador público (`www.periodicos.capes.gov.br/index.php/acervo/buscador.html`),
  com 15 colunas por registro (id OpenAlex, tipo, título, autores,
  ano, revista, instituição, tópicos, resumo, DOI, link editor e
  flags de acesso aberto / produção nacional / revisado por pares).
  Acompanha contratos offline em `tests/capes/` com samples
  capturados do site real (`natjus`, `saude`, busca sem resultados) e
  script de captura em `tests/fixtures/capture/capes.py`.
- Notebook exemplificativo `notebooks/05_capes.ipynb` para o scraper
  da CAPES, seguindo o padrão dos demais notebooks de demonstração.
- Cobertura de testes ≥80% em todos os módulos não-Playwright, com
  contratos offline (`responses` + samples versionados) para os 11
  scrapers e testes unitários para `base_scraper`, `abstract_scraper`,
  `utils`, `exceptions` e `scraper_manager`. Gate
  `[tool.coverage.report] fail_under = 80` ativo: a suíte agora falha se
  a cobertura cair abaixo da meta. `playwright_scraper.py` foi excluído
  do denominador (testá-lo offline exigiria mockar a API async inteira
  do Playwright).
- Adicionada a pasta `examples/` com quatro scripts reproduzíveis (busca básica, múltiplas fontes, análise temporal e pipeline completo com tratamento de erro), um README com tempo e número de requisições de cada um e, em `examples/datasets/`, as tabelas que eles geraram numa execução real.
- Adicionados os notebooks `10_pipeline_completo.ipynb`, `11_multiplas_fontes.ipynb` e `12_analise_longitudinal.ipynb`, que reaproveitam as funções de `examples/` e explicam cada etapa.
- Adicionado o parâmetro `debug` aos raspadores da Presidência, do Senado, da Câmara, da CAPES, do CFM, da Folha,
  do IPEA e do NYT, que também passa pelas funções `raspe.<fonte>()`: `raspe.ipea(debug=False)`.
- Adicionados schemas pydantic de entrada e saída em `raspe.schemas` (atributos `schema_entrada` e `schema_saida`)
  para todos os raspadores.
- Adicionado `docs/colunas.md`, com coluna, tipo, descrição e exemplo de cada fonte, gerado dos schemas por
  `python -m raspe.schemas.documentacao`.
- Adicionada a dependência `pydantic>=2.4`.
- Adicionada a coluna `rotulo` à `presidencia()`, depois de `descricao`, com o selo que o portal põe ao lado do
  nome do ato, como "Veto Parcial"; vazia quando não há.
- Adicionado o notebook `notebooks/13_anvisa.ipynb`, com exemplos do raspador da ANVISA executados ao vivo.

### Modificado
- Modificado o download de `raspe.camara_arquivos()`: o pedido que a Câmara corta (perto dos 20 segundos) continua de
  onde parou, em vez de recomeçar do zero, e segue enquanto o arquivo avançar. Vale também para as tabelas que leem os
  arquivos anuais.
- Modificadas `raspe.camara_proposicoes_autores()` e `raspe.camara_proposicoes_temas()`: a lista de 20 proposições ou
  mais usa os arquivos anuais da Câmara, com o mesmo resultado, e só pede à API o que eles não trazem.
- Modificadas `raspe.camara_votos()` e `raspe.camara_orientacoes()`: a lista de 20 votações ou mais usa os arquivos
  anuais da Câmara, com o mesmo resultado, e só pede à API o que eles não trazem. Os votos das 10.372 votações de 2024
  saem em 13 requisições (era uma por votação).
- Modificada a página de `raspe.receita()`, de 200 para 1.000 atos, o máximo da API: a coleta inteira sai com até
  cinco vezes menos requisições e as mesmas linhas. Com `paginas`, a página continua com 200 atos.
- Modificada a busca por período de `raspe.senado_reunioes()`: a consulta de um dia só vai à agenda do dia
  (`/comissao/agenda/{data}`) e a janela de um mês inteiro, à agenda do mês (`/comissao/agenda/mes/{mes}`), com o
  mesmo registro da agenda do período (#29).
- Modificada a mensagem de `data_inicio` posterior a `data_fim`: continua `ValidationError`, mas no formato das
  outras validações de parâmetro, com o método e os parâmetros aceitos. No `raspe.nyt()`, o período que o `ano`
  completa segue com a mensagem de antes (#29).
- Modificados os filtros `uf` e `revogada` de `raspe.cfm()`: aceitam só as opções do formulário do portal, ou vazio.
  `uf` aceita as 27 UFs e `BR` (o próprio CFM), e `revogada`, `S` (revogada), `N` (em vigor) e `U` (suspensa). Fora
  delas, `uf` voltava a busca vazia e `revogada`, sem filtro, sem aviso; agora levantam `ValidationError` (#29).
- Modificadas as quebras de linha dos textos de todo `raspar()`: saem como `\n`, também onde a fonte manda `\r\n`
  ou `\r`, inclusive dentro das colunas de lista e dicionário. Antes, quem juntava as tabelas ou procurava `\n`
  recebia quebras diferentes: a Câmara manda `\r\n` em `transcricao` e `keywords` (discursos), `descricao`
  (eventos), `situacao` (frentes), `observacoes` (grupos) e `ementa` (proposições), e o Senado, em parte dos textos
  das votações, pautas, vetos, reuniões, processos e contratações (#29).
- Modificado o filtro `tipo_materia` de `raspe.camara()`: aceita só os tipos do filtro de legislação federal do
  formulário da busca da Câmara, ou vazio. Um tipo fora deles, como `"PL"`, voltava a busca vazia sem aviso; agora
  levanta `ValidationError`, com o tipo mais parecido e as opções (#29).
- Modificados `raspe.senado_sessoes()`, `raspe.senado_sessoes_resultados()` e `raspe.senado_orientacoes()` na
  consulta de um dia só (`data_inicio` igual a `data_fim`): ela vai à rota de um dia da API, com os mesmos campos, em
  vez de buscar o mês inteiro (ou o período até o dia seguinte) e cortar (#29).
- Modificadas as listas de dentro das colunas de lista de `raspe.senado_senadores_legislatura()` (`Suplentes` e
  `Exercicios` de cada mandato), `raspe.senado_normas_detalhes()` (`itens` de `vides` e `edivs`, `refs` de
  `disps`), `raspe.senado_blocos_detalhes()` (`liderancas` de cada unidade), `raspe.senado_comissoes_detalhes()`
  (os membros e partidos de cada bloco, os eventos de cada prorrogação e as coleções de cada subcomissão) e
  `raspe.senado_sessoes()` (`OradorSessao` de cada tipo de orador): saem como listas, sempre listas, vazias quando
  faltam, em vez do embrulho do XML convertido (`{"Suplente": ...}`), que trazia um objeto quando havia um item só
  (#29).
- Modificada a ordem de duas colunas das normas do Senado, que passaram a sair de uma base comum: em
  `raspe.senado_normas()`, `anoassinatura` vem depois de `apelido`; em `raspe.senado_normas_detalhes()`, `ementa` vem
  antes de `dataassinatura` (#29).
- Modificada a ordem das colunas de `raspe.senado_sessoes()`: `comunicado`, `pauta_confirmada`, `tipo_presenca` e
  `descricao_tipo_presenca`, que a agenda do Congresso não traz, passam ao fim (#29).
- Modificado `raspe.senado_sessoes_resultados()`: o período que toca abril de 2017 a outubro de 2022, meses que a API
  não traz, emite `UserWarning`, que indica `itens_resultado` de `raspe.senado_sessoes_pauta()` (#29).
- Modificado o filtro de um dia em branco (`data` de `raspe.camara_legislaturas()` e `raspe.senado_normas()`,
  `data_referencia` de `raspe.senado_relatorias()` e `raspe.senado_prazos()`): passa a ser recusado com
  `ValidationError`, como os demais filtros das APIs de Dados Abertos, em vez de valer como ausente (#29).
- Modificados `raspe.senado_notas_taquigraficas()` e `raspe.senado_videos()` no encontro sem notas ou sem vídeo: em
  vez de `APIError`, saem sem linhas. A API responde 404 nos dois casos, e o raspe confere se a sessão ou a reunião
  existe; o código inexistente continua levantando `APIError` (#29).
- Modificada a lista vazia num id ou filtro das APIs de Dados Abertos (`raspar(id_votacao=[])`): devolve um DataFrame
  vazio, sem requisição, em vez de `ValidationError` (#29).
- Modificada a lista com item repetido nas APIs de Dados Abertos: cada item é consultado uma vez só (#29).
- **Quebra de compatibilidade** em `raspe.camara()`: `ementa` passou a trazer a ementa (antes trazia a situação da
  norma), a situação foi para a coluna nova `situacao`, as duas sem os rótulos `Ementa:` e `Situação:`, e `descricao`
  deixou de existir.
- **Quebra de compatibilidade** em `raspe.senado()`: `descricao` passou a se chamar `ementa`, como na Câmara, e
  `trecho_descricao` foi dividida em `data_norma` (DD/MM/AAAA) e `trecho`. `link_detalhes` passou a ser nulo, e não o
  texto `NA`, quando o resultado não traz a ficha.
- Em `raspe.camara()` e `raspe.senado()`, o item sem a marcação esperada passou a contar como item não lido (aviso, ou
  `ScraperError` quando nenhum é lido), em vez de virar coluna vazia.
- O `_paginar_por_numero` padrão do `PlaywrightScraper` passou a levantar `NotImplementedError`, em vez de clicar e
  dormir sem conferir se a página mudou. Raspador próprio com `NUMBERED_LINKS` ou `SELECT_DROPDOWN` o implementa.
- Unificado na `AbstractScraper` o `_raspar` dos raspadores HTTP e com navegador. Raspador próprio implementa
  `_download_data`, e não mais `_raspar`.
- Os raspadores HTTP pedem a página 1 uma vez só: a resposta que dá a contagem de resultados é gravada como página 1,
  em vez de a página ser pedida de novo. Quando `paginas` inclui a 1, cada busca faz uma requisição a menos. Na
  `capes()` e no `nyt()`, a requisição da contagem passa a levar o parâmetro de página (`page=1` e `page=0`).
- Modificada a coleta de `raspe.camara()` nas buscas de 41 a 300 resultados: em vez de página a página, elas saem pela
  exportação do portal, com as mesmas linhas em duas requisições (eram de 3 a 15). Se a exportação falhar ou vier
  incompleta, a coleta segue pelas páginas, e a busca com `paginas` não muda. A primeira busca deixou de visitar antes
  a página inicial e a de busca do portal: são duas requisições e de 2 a 6 segundos a menos por raspador.
- Página de `raspe.camara()` sem a lista de resultados que a contagem informa passou a levantar `ScraperError`, em vez
  de sair vazia.
- Os avisos de que a busca passou do teto da fonte na `camara()` (10.000 resultados) e na `folha()` (10.000) passaram
  de mensagem de log para `UserWarning`, como os demais avisos de resultado incompleto.
- Modificado o intervalo padrão entre requisições dos raspadores HTTP, de 2 para 1 segundo. As fontes com intervalo
  próprio não mudam: 0,5 s nas tabelas e nos arquivos de dados abertos e 12 s no `nyt()`. Para outro valor, use o
  atributo `sleep_time` do raspador.
- A espera pedida pelo header `Retry-After` de um 429 passou a ter teto de 5 minutos, configurável no atributo
  `max_retry_after` dos raspadores HTTP.
- Os logs dos raspadores saem pelo logger `raspe.<FONTE>` (antes, `<FONTE>`), filho de `raspe`, que tem o handler de
  console, configurado uma vez na importação. `logging.getLogger("raspe").setLevel(logging.WARNING)` silencia o raspe
  inteiro. `raspador.logger` passou a ser um `logging.LoggerAdapter` com o nível da instância; o resto da API de
  `Logger` (`addHandler`, `handlers`...) vai para `raspe.<FONTE>`.
- Classe `IpeaScraper` renomeada para `ScraperIpea`, alinhando ao padrão
  `Scraper{Fonte}` adotado pelos demais raspadores. Alias
  `IpeaScraper = ScraperIpea` mantido em `raspe.scrapers.ipea` por
  retrocompatibilidade — código existente continua funcionando sem
  alteração. Factory `raspe.ipea()` segue inalterada.
- Adicionado `CAPES` ao mapping de `raspe.scraper_manager.scraper()`,
  permitindo `scraper("CAPES")` além de `raspe.capes()`.
- Requisito mínimo de Python elevado de 3.10 para 3.11. O 3.10 saiu de suporte em outubro de 2026.
- **Incompatível:** renomeado para `pesquisa` o termo de busca de `cfm()` e `nyt()` (antes `texto`), de
  `saudelegis()` (antes `assunto`) e de `ans()` e `anvisa()` (antes `termo`). Os nomes antigos seguem aceitos, com
  `DeprecationWarning`; passar o antigo e `pesquisa` juntos levanta `ValidationError`.
- **Incompatível:** renomeadas as colunas do `cfm()` para snake_case ASCII: `Tipo`, `UF`, `Nº/Ano`, `Situação`,
  `Ementa` e `Link` viraram `tipo`, `uf`, `numero_ano`, `situacao`, `ementa` e `link`.
- **Incompatível:** parâmetro desconhecido em `raspar()` passou a levantar `ValidationError`, com os aceitos e o
  nome mais parecido. Antes era ignorado: `data_incio` virava uma busca sem filtro de data.
- **Incompatível:** `pesquisa` passou a ser obrigatória e não vazia em `presidencia()`, `ipea()`, `capes()`,
  `folha()`, `saudelegis()`, `ans()` e `anvisa()`. Em `cfm()` e `nyt()` segue opcional. Nos três com navegador, o
  termo vazio antes só gerava um aviso no log depois de abrir o navegador.
- **Incompatível:** o modo lista (uma busca por valor) passou a valer só para `pesquisa`. Lista em outro parâmetro,
  como `cfm().raspar(uf=["SP", "RJ"])`, levanta `ValidationError`.
- **Incompatível:** `saudelegis()`, `ans()` e `anvisa()` passaram a recusar `paginas` e lista em `pesquisa`, antes
  ignorados.
- **Incompatível:** `paginas` passou a exigir `range` crescente, não vazio e começando em 1.
- **Incompatível:** `sort` do `nyt()` passou a aceitar só `newest`, `oldest`, `relevance` e `best`.
- `cfm()` e `nyt()` passaram a devolver a coluna `termo_busca`, como os demais raspadores.
- `raspe.scraper_manager.scraper()` passou a cobrir as 11 fontes, com `CFM`, `FOLHA`, `NYT`, `SAUDELEGIS`, `ANS` e
  `ANVISA`; a mensagem de erro lista as fontes válidas e o retorno passou a ser `AbstractScraper` (com base no #42).
- `raspe.scrapers` passou a reexportar todas as classes de raspador; antes só `ScraperFolha` (com base no #42).

### Descontinuado
- Descontinuado o parâmetro `download_path` de `ScraperIpea`, que sempre foi ignorado: agora emite
  `DeprecationWarning`. Para mudar a pasta dos arquivos baixados, atribua `raspador.download_path`.

### Removido
- Removidas as classes de raspador da raiz do pacote (`raspe.ScraperCFM`, `from raspe import ScraperCFM`), que
  estavam lá sem constar do `__all__`. Use a função da fonte (`raspe.cfm()`) ou importe a classe de `raspe.scrapers`.
- Removido scraper CNJ (`comunicaCNJ`); migrado para `jtrecenti/juscraper`
  como agregador `comunica_cnj`. Quem dependia de `raspe.cnj()` deve usar
  `juscraper.scraper("comunica_cnj").listar_comunicacoes(...)`.

### Corrigido
- Corrigida a busca por lista em que nenhum valor deu resultado e o rate limit (429) parou a coleta: sobe o
  `RateLimitError`, e não o erro de um valor anterior.
- Corrigido `raspe.expand()`, que cortava em silêncio os termos de mais de uma palavra: `"inteligência artificial E
  saúde"` dava `['inteligência']`. Palavras seguidas sem operador agora formam um termo só, o que está entre aspas fica
  inteiro, e a expressão que não pode ser lida até o fim (operador sem termo, termo e parêntese sem operador entre
  eles, aspas que não fecham, texto em branco) levanta `ValueError`.
- Corrigido `raspe.extract()`, que tomava página de erro (404, 503) e PDF ou DOCX como o texto do link, não tinha
  limite de tempo e só imprimia as falhas. O link que falha continua com texto vazio, sem interromper a coleta, e agora sai um
  `UserWarning` com quantos e quais falharam, contando também os links `file://` e as linhas sem link.
- Corrigido `raspe.check()`, que dava 0 para palavra buscada com maiúscula (`SUS`) ou com pontuação encostada, como a
  vírgula que `raspe.remove_duplicates()` põe entre os termos. A coluna da contagem sai sem essa pontuação, e um
  `UserWarning` avisa quando ela toma o lugar de uma coluna de mesmo nome.
- Corrigido `raspe.remove_duplicates()`, que descartava as linhas de `link` nulo e juntava numa só as de `link` vazio,
  quando havia mais de uma: agora ficam todas.
- Corrigido `raspe.receita()` com data em branco (`data_fim=" "`), que levantava `ValueError` em vez de não filtrar.
- Corrigidas as colunas de texto que saíam `object` (no resultado vazio, quando vêm todas nulas e na busca por lista
  que junta uma dessas a uma com texto), em todas as fontes: saem com o dtype de texto do pandas (`str` no pandas 3),
  como as demais; o nulo delas passa a ser `nan`, como nas outras colunas de texto (#29).
- Corrigido o tipo declarado das colunas que a fonte manda nulas, que o schema e `docs/colunas.md` davam como sem nulo:
  `id` e `uri` de `raspe.camara_frentes_membros()` (a API não os manda para o coordenador das frentes das legislaturas
  52 e 53 e para alguns membros da 56) e as colunas que o CSV não traz em `raspe.senado_contratos()`,
  `raspe.senado_atas_registro_preco()`, `raspe.senado_notas_empenho()`, `raspe.senado_empresas_contratadas()` e
  `raspe.senado_licitacoes()`. Os valores não mudam; no JSON dessas tabelas, o registro que vier sem um desses campos
  sai com ele nulo, em vez de sair do resultado com aviso (#29).
- Corrigido o resultado vazio das tabelas das APIs de Dados Abertos (a busca sem resultados e a lista vazia, como
  `raspar(id_votacao=[])`), que saía com todas as colunas `object`: as inteiras, numéricas e booleanas saem `Int64`,
  `float64` e `boolean`, como no resultado com linhas, inclusive a coluna do id na lista vazia (#29).
- Corrigidos os filtros `uf` e `revogada` de `raspe.cfm()` escritos em minúsculas: o portal diferencia a caixa, e
  `uf="df"` voltava vazio e `revogada="n"`, sem filtro, sem aviso. Agora vão em maiúsculas (#29).
- Corrigido o filtro `tipo_materia` de `raspe.camara()` escrito em outra caixa ou sem acentos: o portal diferencia a
  grafia, e `"lei ordinária"` ou `"Lei Ordinaria"` voltavam a busca vazia, sem aviso. Agora vão na grafia do portal
  (`"Lei Ordinária"`), também quando vêm vários tipos separados por vírgula (#29).
- Corrigido o tipo da coluna que o CSV da API administrativa do Senado não traz, em `formato="csv"`: saía como
  número (`float64`) mesmo sendo de texto, e agora sai nula como texto, ou como objeto, se for lista (#29).
- Corrigida a falta de nova tentativa no erro de servidor que a API administrativa do Senado responde com HTTP
  200 e o `statusCode` 5xx no corpo (`"Erro ao gerar dados"`): as tabelas dessa API (`raspe.senado_ceaps()`,
  `raspe.senado_servidores()` e as demais) repetem o pedido, como no HTTP 5xx, e só depois da última tentativa
  levantam `APIError`, que traz a mensagem da API (#29).
- Corrigida a falta de nova tentativa quando a conexão cai no meio da resposta (`ChunkedEncodingError`): os
  raspadores HTTP repetem o pedido, como nas demais falhas de rede (#29).
- Corrigidas as siglas em minúsculas que voltavam vazias, sem aviso, nas tabelas das APIs de Dados Abertos: a API
  do Senado diferencia a caixa em `sigla_tipo` de `raspe.senado_votacoes()`, de `raspe.senado_prazos()` e de
  `raspe.senado_documentos()`, em `sigla` de `raspe.senado_documentos()`, em `sigla_tipo_lideranca` de
  `raspe.senado_liderancas()` e em `materia` de `raspe.senado_votacoes_comissao()`. As siglas que a API escreve em
  maiúsculas (tipos, UFs, comissões, situações) agora vão a ela em maiúsculas, e as colunas `sigla_comissao` e
  `materia` de `raspe.senado_votacoes_comissao()` saem em maiúsculas. `sigla_colegiado` de `raspe.senado_documentos()`
  segue como escrita, porque a API tem `Mesa` (#29).
- Corrigidas as colunas de valor em reais das APIs de Dados Abertos (`valor_documento`, `valor_liquido` e
  `valor_glosa` de `raspe.camara_deputados_despesas()`, `valor_reembolsado` de `raspe.senado_ceaps()`, os totais de
  `raspe.senado_recursos_utilizados()`): saem sempre como `float64`, mesmo quando a página só traz valores redondos, e
  o valor que não é número levanta `APIError`. `docs/colunas.md` passa a descrever o tipo como `número` (#29).
- Corrigido `raspe.camara_deputados_orgaos()` sem `data_fim`, que perdia as participações iniciadas antes de
  `data_inicio`: a data final vai com o dia de hoje (#29).
- Corrigida a mensagem de coluna inteira com valor que não é inteiro nas APIs de Dados Abertos: diz a tabela, a
  coluna e os valores (#29).
- Corrigido o filtro com valor 0 nas tabelas das APIs de Dados Abertos (`codigo_materia=0`, por exemplo): ele
  dispensava a data inicial, mas não ia à API, que devolvia a janela padrão sem o filtro. Agora vai, e texto vazio em
  qualquer filtro é recusado (#29).
- Corrigida a leitura de respostas comprimidas em Brotli ou Zstandard: os raspadores pediam `br` e `zstd` sem ter como
  descomprimir, e `raspe.camara()` falhava em toda busca com o erro de página sem contagem de resultados.
- Corrigida a ementa cortada com `...` em `raspe.senado()`; ela agora vem inteira.
- Corrigida a busca por lista em todos os raspadores HTTP, que não esperava entre um item e o seguinte: a pausa entre
  requisições agora vale para páginas, janelas de período e itens da lista.
- Corrigidos os raspadores de API JSON, que gravavam uma página de manutenção em HTML e só falhavam depois, ao ler;
  agora a coleta para na hora, com o endereço e o começo da resposta.
- Corrigido o exemplo de filtro por tipo no notebook do Senado: `LEI - Lei` é uma opção observada no portal e a busca devolveu 50 registros em cinco páginas.
- Corrigido o Senado para preservar o erro original de um item mesmo quando o diagnóstico também falha.
- Corrigida a Câmara para preparar a sessão somente na primeira requisição, depois da validação dos parâmetros.
- Corrigida a paginação por links numerados e dropdown para acusar implementação ausente antes de abrir o navegador.
- Corrigidos `camara()` e `senado()`, que aceitavam qualquer parâmetro e, com `ano=0`, buscavam sem o filtro de ano.
  Os dois ganharam schema de entrada (`InputCamara` e `InputSenado`): `ano` precisa ter quatro dígitos, e parâmetro
  desconhecido levanta `ValidationError` antes da busca, como nos demais raspadores. A busca por lista passa a valer
  só em `pesquisa`, e a coluna `termo_busca` sai também sem `pesquisa`, vazia.
- Corrigidos `camara()`, `capes()`, `cfm()`, `folha()`, `ipea()`, `presidencia()` e `senado()`, que registravam só no
  log o erro de um resultado que não conseguiam ler: com parte dos resultados da página quebrada, avisam com
  `UserWarning`; com todos, a página entra no `ScraperError` com o erro do primeiro.
- Corrigidos `ans()`, `anvisa()` e `saudelegis()`, que no Jupyter e no Colab falhavam com `RuntimeError`
  ("asyncio.run() cannot be called from a running event loop"): com um loop do asyncio já ativo, o navegador roda
  em outra thread.
- Corrigidos `ans()`, `anvisa()` e `saudelegis()`, que tratavam portal recusando o acesso (como o ANSLegis em
  "URL inválida. Acesse o sistema novamente"), em manutenção ou com layout novo como busca sem resultados: sem o
  aviso de busca vazia na página, agora levantam `ScraperError`.
- Corrigido `saudelegis()`, que falhava com `BrowserError` desde que o portal trocou o botão "Buscar" por
  "Consultar", e que lia só a primeira página de resultados: agora conta as páginas pelo rodapé da tabela
  ("Mostrando 1 a 10 de 14 registros") e percorre todas, até o limite de 50.
- Corrigido o notebook `09_saudelegis.ipynb`, que mandava instalar o Selenium (o raspador usa Playwright); agora
  traz as saídas de uma execução ao vivo.
- Corrigidos `ans()`, `anvisa()` e `saudelegis()`, que devolviam só as páginas já lidas quando não conseguiam abrir
  a página seguinte: agora levantam `ScraperError`, como os raspadores HTTP com página que falha.
- Corrigidos `ans()` e `anvisa()`, que liam uma página só quando a contagem de páginas falhava: agora contam pela
  linha "1 - 50 de 62 itens" e, sem ela, conferem o aviso de busca vazia (sem ele, `ScraperError`).
- Corrigido `saudelegis()`, que esperava 3 s fixos depois de clicar na página seguinte e podia salvar a página
  anterior de novo: agora espera o rodapé da tabela mostrar os registros da página nova.
- Corrigidos todos os raspadores, que com `debug=False` deixavam a pasta de download para trás quando a raspagem
  levantava erro: agora ela é apagada também nesse caso.
- Corrigidos `nyt()`, `ans()`, `anvisa()` e `saudelegis()`, que paravam em silêncio no teto de páginas (100 no NYT e
  no Datalegis, 50 no SaudeLegis): agora avisam com `UserWarning` que o resultado pode ficar incompleto.
- Corrigidos todos os raspadores, que, quando a leitura de uma página baixada falhava, a tratavam como página vazia e
  deixavam o erro só no log: agora o aviso de página sem linhas e o `ScraperError` de nenhuma página lida trazem a
  exceção original de cada página.
- `BaseScraper._set_query_atual` agora copia o dicionário recebido em vez
  de mutar `query_base` in-place. Bug latente (não afetava o fluxo atual
  de `_download_data`), mas vira armadilha em refactors futuros
  (paralelização, cache, uso de `old_page_name`).
- Corrigida a busca sem resultados, que devolvia um `DataFrame` sem colunas: agora traz as colunas da fonte
  (listadas no novo atributo de classe `colunas` de cada raspador), mais `termo_busca`.
- Corrigido o nível de log de um raspador, que mudava ao criar outra instância da mesma fonte (valia o `debug` da
  última): agora cada instância tem o seu, e `raspador.logger.setLevel()` também só vale para ela.
- Corrigidas as mensagens de log repetidas ao criar mais de um raspador da mesma fonte: cada instância
  acrescentava mais um handler ao logger compartilhado.
- Corrigido `raspar()` devolvendo `DataFrame` vazio quando a requisição inicial esbarra em 429 ou 5xx
  persistentes: agora levanta `RateLimitError` ou `APIError`.
- Corrigidos os raspadores da Presidência, do Senado e da CAPES, que tratavam página de manutenção ou de
  verificação anti-robô como busca sem resultados: agora levantam `ScraperError`.
- Corrigidos os raspadores da Câmara, do IPEA, do CFM e da Folha, que tratavam página de manutenção ou de
  verificação anti-robô como busca sem resultados: agora levantam `ScraperError`. O NYT levanta `APIError` quando
  a resposta não traz a contagem de resultados.
- Corrigido `raspar()`, que pulava em silêncio as páginas com erro 5xx ou de rede e gravava respostas 429 como
  páginas de resultados, truncando a coleta: cada página agora passa pelas mesmas tentativas da requisição inicial
  e, se o erro persistir, a coleta para com `RateLimitError`, `APIError` ou o erro do `requests`. As tentativas
  passam a cobrir também falhas de conexão e timeout.
- Corrigido `raspar()` devolvendo resultado vazio quando nenhuma das páginas baixadas é lida (layout novo, página
  de bloqueio): agora levanta `ScraperError`. Se só parte das páginas não render linhas, emite `UserWarning`
  com os nomes dos arquivos.
- Corrigido o modo lista de `raspar()`, em que o erro num valor descartava os já coletados: o valor que falha
  fica de fora com `UserWarning`, e os demais voltam no resultado. Se todos falharem, o primeiro erro sobe. Depois
  de um `RateLimitError`, os valores seguintes não são tentados e entram no aviso.
- Corrigida a paginação da CAPES, que lia 20 itens por página do atributo `data-per-page` (o portal serve 30) e pedia
  páginas vazias no fim: o tamanho da página agora vem dos itens da própria página 1.
- Corrigido o timeout do CFM, cujo portal leva mais de um minuto para responder: o de leitura passou de 30 s para 120 s.
- Corrigida a pasta temporária que ficava para trás depois de `raspar()` bem-sucedido com `debug=False`: além da
  pasta da busca, saem a da fonte e a raiz criada pelo `mkdtemp()`. A raiz só é criada na primeira busca. Numa
  pasta escolhida pelo usuário (`raspador.download_path = ...`), só a pasta da busca sai, como antes.
- Corrigido o raspador do Senado, que sem navegador caía sempre na verificação anti-robô do site: agora resolve
  a prova de trabalho dessa verificação (a mesma conta que o navegador faz) e repete a busca.
- Corrigida a paginação da Câmara, que supunha 10 resultados por página (o portal exibe 20) e pedia páginas além
  da 500ª, que o portal não serve: buscas com mais de 10.000 resultados param na página 500, com aviso no log.
- Corrigida a contagem de resultados do Senado acima de 999, que o separador de milhar truncava ("8.950" virava 8).
- Corrigido o `nyt()` com `ano`, que preenchia as datas depois de conferir a ordem do período:
  `ano=2024, data_fim="2023-06-01"` ia invertido à API. Agora levanta `ValidationError`.
- Corrigido o `cfm()`, que descartava em silêncio o valor de um rótulo de card desconhecido: agora emite
  `UserWarning` com o rótulo, porque ele indica mudança de layout do portal.
- Corrigido o aviso de páginas sem linhas nos raspadores com navegador, que saía atribuído ao asyncio: agora aponta
  para a linha de quem chamou `raspar()`, como nos demais raspadores.
- Corrigido o `ano` de `nyt()` e `cfm()` fora de quatro dígitos: no `nyt()`, `ano=24` dava erro de formato de
  data e `ano=0` desligava o filtro em silêncio; no `cfm()`, os dois iam ao portal. Agora levantam
  `ValidationError` dizendo que o ano precisa ter quatro dígitos.
- Corrigida a coluna `ficha` da `presidencia()`, que trazia o link do primeiro ato citado na ementa quando havia
  um: agora vem do botão "Ficha" do próprio ato. Card sem esse botão deixa a coluna vazia, com `UserWarning`.
- Corrigido o `nome` da `presidencia()`, que trazia o selo "Veto Parcial" grudado ao nome do ato: o selo agora
  vai para a coluna `rotulo`.
- Corrigida a coluna `assuntos` do `ipea()`, que vinha com "Temas:", quebras de linha e temas repetidos: agora
  traz cada tema uma vez, separado por vírgula.
- Corrigidas as colunas `titulo`, `resumo`, `instituicao` e `revista` de `raspe.capes()`, que não traziam o espaço que
  o navegador exibe em volta do termo buscado (o portal o destaca com `<b>`). O título colava palavras (`E-NATJUSNA
  JUDICIALIZAÇÃO` agora sai `E-NATJUS NA JUDICIALIZAÇÃO`), e o resumo inventava espaço (`e- NatJus` e `( NatJus )`
  agora saem `e-NatJus` e `(NatJus)`) e mantinha quebras de linha do HTML. `<br>` e mudança de parágrafo viram espaço.
  Na instituição, o destaque colava palavras (`MINISTÉRIO DASAÚDE`), e a revista trazia só o termo destacado (`SAÚDE`
  no lugar de `Epidemiologia e Serviços de Saúde`) (#40).
- Corrigido o card de `raspe.capes()` sem instituição, que punha a revista em `instituicao` (`| Revista de
  Epidemiologia e Saúde Pública - RESP`) e deixava `revista` vazia: agora a revista vai para `revista` e `instituicao`
  fica vazia.
- Corrigida a busca por lista (`raspar(pesquisa=[...])`), que abortava com `FileExistsError` quando dois termos
  caíam no mesmo segundo, como acontece com termos sem resultado (#43). O diretório de download de cada busca
  continua em `{download_path}/{nome_buscador}/`, mas o nome passa de `AAAAMMDDHHMMSS` para
  `AAAAMMDDHHMMSS_<sufixo aleatório>`. Como vem do `tempfile.mkdtemp()`, a pasta de cada busca é criada só com
  permissão para o dono (`0o700`), mesmo num `download_path` escolhido pelo usuário.

## [0.1.0] - 2025-05-15

### Adicionado
- Scrapers iniciais: Presidência da República, Câmara dos Deputados,
  Senado Federal, CNJ (comunicaCNJ) e IPEA.
- Scraper CFM (Conselho Federal de Medicina) para normas médicas.
- Scraper Folha de São Paulo, com filtros por tipo de site e período,
  e aviso quando a busca atinge o limite de 10.000 resultados.
- Scraper New York Times usando a Article Search API oficial (requer
  API key), com validação antecipada de chave.
- Scrapers via Playwright para fontes com proteção anti-bot:
  SaudeLegis (Ministério da Saúde), ANS e ANVISA (Datalegis).
- Hierarquia de exceções customizadas a partir de `ScraperError`
  (`APIError`, `APIKeyError`, `BrowserError`,
  `DriverNotInstalledError`, `RateLimitError`, `ValidationError`).
- Notebooks de exemplo para cada raspador, com outputs.
- Configuração de pre-commit (trailing whitespace, isort, pylint,
  flake8, mypy, pyright) seguindo o padrão do `juscraper`.
- Suporte a `pytest-cov` e arquivo `LICENSE` (MIT).

### Modificado
- Projeto renomeado de `braScraper` para `RasPe` / `raspe`; URLs
  padronizadas em minúsculas.
- Método principal renomeado de `scrape()` para `raspar()`
  (mantido alias `scrape()` por retrocompatibilidade).
- Automação de navegador migrada de Selenium para Playwright
  (alias `SeleniumError` mantido).
- Requisito mínimo de Python reduzido de 3.11 para 3.10
  (compatibilidade com Google Colab).
- Scraper NYT refatorado para usar a API oficial.

### Corrigido
- Erro de SSL no scraper da Presidência.
- Paginação dos scrapers Datalegis (ANS/ANVISA).
- Compatibilidade com a nova API do NYT.

[Não lançado]: https://github.com/bdcdo/raspe/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/bdcdo/raspe/releases/tag/v0.1.0
