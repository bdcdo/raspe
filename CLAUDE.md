# Diretrizes para o Projeto raspe

## Idioma

- **Docstrings**: Sempre em português brasileiro
- **Comentários no código**: Português brasileiro
- **Mensagens de erro**: Português brasileiro
- **Nomes de variáveis e funções**: Podem ser em português ou inglês, mas manter consistência dentro do mesmo arquivo
- **README e documentação**: Português brasileiro

## Estilo de Código

- Usar type hints em todas as funções públicas
- Docstrings no formato Google (Args, Returns, Raises, Examples)
- Exceções customizadas devem herdar de `ScraperError`

## Estrutura de Scrapers

Novos scrapers devem:
1. Herdar de `BaseScraper` (e `HTMLScraper` se necessário)
2. Implementar as propriedades abstratas: `api_base`, `type`, `query_page_name`, `api_method`
3. Implementar os métodos: `_set_query_base()`, `_find_n_pags()`, `_parse_page()`
4. Declarar `schema_entrada` e `schema_saida` (em `src/raspe/schemas/`), registrar em `tests/<pasta>/registro.py` e regerar `docs/colunas.md` com `python -m raspe.schemas.documentacao`. A única exceção é `camara_arquivos`, sem schema de saída (ver "A exceção: `camara_arquivos`" no `CONTRIBUTING.md`)
5. Não declarar `colunas`: a base as tira do schema de saída. Usar `self.colunas` no
   `_parse_page()`; a busca sem resultados devolve um `DataFrame` vazio com essas colunas
6. No `_find_n_pags()`, quando a página não traz o marcador de contagem, devolver
   `self._confirmar_busca_vazia(soup)` (de `HTMLScraper`) em vez de 0: ele só aceita 0
   se a página traz o aviso de busca vazia e levanta `ScraperError` em página de
   manutenção ou anti-robô
7. Virar um método no objeto do órgão (seção seguinte). Em mensagem de erro ou aviso, citar a
   coleta com `self._metodo`, que dá o nome público (`camara.votos()`), e não o da classe

## Uma coleta nova num órgão

A API pública tem um objeto por órgão ou fonte e um método por coleta, que já devolve o
`DataFrame`: `raspe.scraper("camara").votos(...)`. Não há função por fonte nem `.raspar()` para
quem usa. As classes de raspador ficam por dentro.

**Onde entra.** O método vai no módulo do órgão, `src/raspe/orgaos/<orgao>.py`, junto dos métodos
afins, sem corpo e só com a docstring:

```python
@coleta(scrapers.ScraperCamaraVotos)
def votos(self):
    """Os votos de cada deputado nas votações nominais, pela API oficial de Dados Abertos.

    Examples:
        >>> camara = raspe.scraper("camara")
        >>> df = camara.votos(id_votacao="2265603-43")
    """
```

O `@coleta` tira do `schema_entrada` a assinatura e as seções `Args` e `Returns`: não as escreva.

**Órgão novo** é um arquivo novo, `src/raspe/orgaos/<orgao>.py`, com uma única subclasse de `Orgao`.
O nome do módulo é o que `raspe.scraper()` recebe.
Não há registro central: nada a editar em `src/raspe/__init__.py`, em `scraper_manager.py` nem em
lista de testes. O que o construtor do raspador aceita além de `debug` (`headless`, `api_key`, a
pasta de um cache) já vale como opção de `raspe.scraper()`, também sem código no órgão.

**Qual é o órgão.** O que publica os dados, e não o sistema em que estão: as três bases da Receita
Federal (normas, texto dos atos e DRJ) são `receita`, e o CARF, que é outro órgão, é `carf`. Fonte
que não é órgão leva o próprio nome (`folha`, `nyt`). Se o órgão já tem módulo, a coleta entra nele.

**Nome do método.** Diz o que a coleta devolve, em snake_case, no plural e sem repetir o órgão:

- busca de atos normativos é `normas`; a busca de legislação federal é `legislacao`;
- a tabela que detalha outra leva o nome dela na frente (`proposicoes`, `proposicoes_autores`);
- órgão com uma coleta só também tem método com nome próprio (`capes.periodicos()`).

**Nome interno.** O `nome` do raspador (que vira `nome_buscador`, o logger e a pasta de download) é
`<ORGAO>_<METODO>`, como `CAMARA_VOTOS`; a coleta principal do órgão pode levar só `<ORGAO>`, uma por
órgão. O `tests/test_orgaos.py` confere isso, a assinatura e a docstring de todo método, sem que se
edite o teste.

## Versionamento e CHANGELOG

- Projeto segue [Versionamento Semântico](https://semver.org/lang/pt-BR/): `MAJOR.MINOR.PATCH`. Versão atual em `pyproject.toml`.
- `CHANGELOG.md` segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).
- **Toda mudança visível ao usuário** (novo scraper, novo parâmetro, mudança de comportamento, correção de bug, breaking change, mudança de dependência mínima) deve adicionar uma linha sob `## [Não lançado]`, na categoria adequada:
  - **Adicionado** — novas funcionalidades
  - **Modificado** — mudanças em funcionalidades existentes
  - **Descontinuado** — funcionalidades que serão removidas em breve
  - **Removido** — funcionalidades removidas
  - **Corrigido** — correções de bugs
  - **Segurança** — correções com impacto de segurança
- Mudanças puramente internas (refatoração sem efeito observável, reorganização de testes, ajuste de hooks de lint) **não** entram no CHANGELOG.
- Ao lançar uma nova versão:
  1. Renomear `## [Não lançado]` para `## [X.Y.Z] - YYYY-MM-DD`
  2. Criar uma nova seção `## [Não lançado]` vazia logo acima
  3. Atualizar `version` em `pyproject.toml`
  4. Atualizar os links de comparação no rodapé do `CHANGELOG.md`
  5. Criar a tag git `vX.Y.Z` apontando para o commit do release
- Escrever em português brasileiro, frases curtas no particípio passado ("Adicionado scraper X", "Corrigido erro Y").

## Desenvolvimento

- Python >= 3.11, gerenciador `uv`
- Criar o ambiente e instalar tudo (dev + browser; o ty precisa do
  Playwright instalado para resolver os imports de `playwright_scraper.py`):

  ```bash
  uv venv -p 3.11 .venv
  uv pip install -e ".[all]"
  source .venv/bin/activate
  ```

- Os hooks locais (ty, pytest) chamam `.venv/bin/...`, então o
  ambiente precisa estar em `.venv/` na raiz do repo.
- Ativar hooks: `pre-commit install`
- Hooks rodam no commit: trailing whitespace, isort, pylint, flake8, ty e pytest
  (suíte offline, ~15 s), cada um só quando o commit traz arquivo do tipo ou pasta que ele
  cobre (o pytest, por exemplo, só com `src/` ou `tests/`). O `gitignore-versionado` roda em
  todo commit e reprova arquivo versionado que o `.gitignore` cobre
- Comprimento máximo de linha: 120
- Para rodar todos os hooks manualmente: `pre-commit run --all-files`
- Comandos isolados (use o hook, não o binário solto: `flake8` e `pylint`
  rodados direto do `.venv` ignoram os args do `.pre-commit-config.yaml` e
  acusam falsos positivos):

  ```bash
  pytest                                   # testes + gate de cobertura (fail_under=80)
  pre-commit run isort --all-files         # lint
  pre-commit run pylint --all-files        # lint (só src/)
  pre-commit run flake8 --all-files        # lint
  pre-commit run ty --all-files            # typecheck (aviso também reprova)
  ```

- CI (`.github/workflows/ci.yml`), em todo PR e em push na `main`: o job `testes` roda
  `pytest` na matriz de Python do workflow, e o job `lint` roda `pre-commit run --all-files` com todos
  os hooks do `.pre-commit-config.yaml`, menos o `pytest`. Sem deploy e sem segredos.
- Os testes de Playwright não abrem navegador; não é preciso `playwright install`.

## Estrutura do repositório

```
src/raspe/
  __init__.py            # API pública: scraper(), utilitários e exceções
  scraper_manager.py     # scraper(nome): acha o órgão pelo nome do módulo em orgaos/
  orgao.py               # a base Orgao e o decorador @coleta
  orgaos/<orgao>.py      # um objeto por órgão ou fonte, um método por coleta
  abstract_scraper.py    # interface mínima
  base_scraper.py        # BaseScraper: paginação, retry, montagem do DataFrame
  html_scraper.py        # HTMLScraper: helpers de parsing com BeautifulSoup
  arquivo_scraper.py     # ArquivoScraper (download de arquivo grande) e ArquivosAnuaisScraper (cache local)
  playwright_scraper.py  # base async para fontes que exigem navegador
  exceptions.py          # ScraperError e derivadas
  utils.py
  scrapers/<fonte>.py    # as classes de raspador, por dentro dos órgãos (presidencia, camara, senado, ipea, capes, ...)
tests/
  <scraper>/test_raspar_contract.py   # contratos offline
  <scraper>/samples/                  # respostas reais commitadas
  <scraper>/registro.py               # os raspadores da pasta, para a suíte de schemas
  test_orgaos.py                      # o que todo órgão e toda coleta cumprem
  fixtures/capture/<scraper>.py       # scripts de captura de samples
  test_<modulo>.py                    # testes dos módulos core
notebooks/               # exemplos de uso por fonte (não são testados)
```

## Git e PRs

- Branch por mudança; nada de push direto na `main`. PRs entram por squash,
  com o número do PR no título do commit.
- Mensagens no estilo Conventional Commits em português:
  `feat: adiciona scraper X`, `fix(base_scraper): ...`, `test(scrapers): ...`, `chore: ...`.

## Testes

A suíte usa `pytest` + `responses` + `pytest-mock` para contratos offline,
sem tocar a rede. Convenção:

- Por scraper: `tests/<scraper>/test_<método>_contract.py`.
- Samples reais commitados em `tests/<scraper>/samples/<endpoint>/<cenario>.<ext>`.
- Helpers: `tests/_helpers.py` expõe `load_sample()` e `load_sample_bytes()`.
- Captura de samples: `tests/fixtures/capture/<scraper>.py` (script ad-hoc).

Comandos úteis:

```bash
pytest                                # padrão (exclui integração via addopts)
pytest -m integration                 # só testes de integração
pytest tests/<scraper>/ -v            # só um scraper
pytest --cov=src/raspe                # com cobertura
```

Markers disponíveis: `slow`, `integration`. `filterwarnings = ["error"]`
está ativo — qualquer warning não capturado vira erro de teste.

### Checklist obrigatória ao adicionar um novo scraper

Todo scraper novo em `src/raspe/scrapers/<xx>.py` deve entrar acompanhado
de **pelo menos um teste de contrato** do `raspar()` da classe (e de
qualquer método adicional dela). O PR fica bloqueado sem isso.

1. **Script de captura** em `tests/fixtures/capture/<xx>.py` que exercita
   o scraper real e salva as respostas cruas em
   `tests/<xx>/samples/<endpoint>/<cenario>.<ext>`. Mínimo 3 cenários por
   endpoint: typical (paginação), single_page, no_results.
2. **Samples commitados** em `tests/<xx>/samples/<endpoint>/`.
   Convenção: `page_01.html`, `page_02.html`, `single_page.html`,
   `no_results.html` (ou extensão apropriada — `.json`, etc.).
3. **Teste de contrato** em `tests/<xx>/test_raspar_contract.py`:
   - `@responses.activate` decorator.
   - `mocker.patch("time.sleep")` em toda função com paginação.
   - `responses.add(..., body=load_sample_bytes("<xx>", "raspar/<cenario>.<ext>"))`
     para cada request esperado.
   - Matcher de payload sempre que possível:
     - `urlencoded_params_matcher(..., strict_match=False)` para POST form.
     - `json_params_matcher(...)` para POST JSON.
     - `query_param_matcher(...)` para GET.
   - Colunas por igualdade: `list(df.columns) == OutputXx.colunas()`, também no no_results.
   - Pelo menos 3 casos: typical, single_page, no_results.
4. **Sem `@pytest.mark.integration`** no contrato.
5. **Sem dependência de rede, relógio ou TLS real**. Adapter custom
   (ex.: SSL desabilitado): testar só configuração (`isinstance`).
6. **Fluxos multi-step com ordem obrigatória** usam
   `responses.registries.OrderedRegistry`.
7. **Captchas, tokens dinâmicos, lazy imports** (ex.: `txtcaptcha`,
   `browser_cookie3`) são **mockados** via `mocker.patch.dict(sys.modules, ...)`,
   nunca invocados de verdade.
8. **Método no órgão** em `src/raspe/orgaos/<orgao>.py`, com `@coleta` e docstring com
   exemplo (ver "Uma coleta nova num órgão").
9. **Registro** em `tests/<xx>/registro.py`, na tupla `REGISTROS` (classe, schemas e samples),
   que a suíte de `tests/schemas/` acha sozinha.
10. **README e `docs/colunas.md`**: linha na tabela de fontes e seção com as regras da fonte;
    `python -m raspe.schemas.documentacao` regera as colunas.
11. **CHANGELOG**: scraper novo é entrada `Adicionado` (ver "Versionamento e CHANGELOG").
