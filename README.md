# Soccer Match Calendar Sync

Sincroniza partidas de futebol da API pública do [SportScore](https://sportscore.com/) com o Google
Calendar ou gera um arquivo `.ics`. O sincronizador aceita a agenda de um time ou descobre as partidas de
uma competição por sua classificação, chaveamento e agendas dos participantes.

## Comportamento da sincronização

- Partidas reagendadas movem o evento existente quando há uma única correspondência segura.
- Partidas adiadas sem nova data permanecem no horário anterior com o prefixo `ADIADO`.
- Partidas canceladas permanecem visíveis com o prefixo `CANCELADO`.
- A ausência de uma partida na resposta não é interpretada como cancelamento.
- Os eventos guardam metadados privados do SportScore para evitar duplicações futuras.
- Horários são lidos com o fuso informado pelo provedor e publicados em `America/Fortaleza`.

## Adicione ao seu calendário

Estes são calendários comunitários e não oficiais, atualizados automaticamente com dados do
[SportScore](https://sportscore.com/). Datas e horários podem mudar; confirme informações críticas
nos organizadores oficiais.

| Calendário              | Google Calendar                                                                                                                                          | Apple Calendar, Outlook e outros                                                                                                                                         |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Champions League        | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=401be6a3ffc7a181b7569f3dfa362cd7bf797ac26d05f5b49ec3e8043a42bad8%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/401be6a3ffc7a181b7569f3dfa362cd7bf797ac26d05f5b49ec3e8043a42bad8%40group.calendar.google.com/public/basic.ics) |
| Copa América            | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=fe1896bb7a29bfc75ceef4e36c22187fa0b3ccb3a60c7275f07bc7dc8b498531%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/fe1896bb7a29bfc75ceef4e36c22187fa0b3ccb3a60c7275f07bc7dc8b498531%40group.calendar.google.com/public/basic.ics) |
| Eurocopa                | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=6c59ceb5c9d3c0d508a7c365fac106b18a2b1f5e8cf61f256b38b19e8c206dc1%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/6c59ceb5c9d3c0d508a7c365fac106b18a2b1f5e8cf61f256b38b19e8c206dc1%40group.calendar.google.com/public/basic.ics) |
| Copa da Liga Inglesa    | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=28df770f8678c4f6890da87576397504c150669c30d8e2ed6d23fd0262a441a7%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/28df770f8678c4f6890da87576397504c150669c30d8e2ed6d23fd0262a441a7%40group.calendar.google.com/public/basic.ics) |
| Ceará                   | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=2229d57329c1589bf08b9a2752fc29be6fcb7139409a300fb9bd63f866d24a60%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/2229d57329c1589bf08b9a2752fc29be6fcb7139409a300fb9bd63f866d24a60%40group.calendar.google.com/public/basic.ics) |
| Brasil masculino        | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=5e4c412c5caba27497079e63dd4f54b4eb50f6dafe409a07a58ec63069199558%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/5e4c412c5caba27497079e63dd4f54b4eb50f6dafe409a07a58ec63069199558%40group.calendar.google.com/public/basic.ics) |
| Copa do Mundo masculina | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=055de4983aede32a642bd40331aeffaa1bf2c0f2e65919a432499464f24f28c0%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/055de4983aede32a642bd40331aeffaa1bf2c0f2e65919a432499464f24f28c0%40group.calendar.google.com/public/basic.ics) |
| Copa do Mundo feminina  | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=a8ab46505d7334594054a6bdc61c7c40c8239961ade4785f164025c2d7cd9996%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/a8ab46505d7334594054a6bdc61c7c40c8239961ade4785f164025c2d7cd9996%40group.calendar.google.com/public/basic.ics) |
| Brasil feminino         | [Adicionar](https://calendar.google.com/calendar/u/0/r?cid=101b0eee6b70857535f94f4fd4cfa5408cd6f1b299094e2d2f29a253fd2fc2ec%40group.calendar.google.com) | [Endereço iCal](https://calendar.google.com/calendar/ical/101b0eee6b70857535f94f4fd4cfa5408cd6f1b299094e2d2f29a253fd2fc2ec%40group.calendar.google.com/public/basic.ics) |

No Google Calendar, use **Adicionar** e confirme a assinatura. Em outros aplicativos, copie o
**Endereço iCal** e escolha a opção de assinar um calendário por URL. Não baixe e importe o arquivo:
a importação cria uma cópia que não recebe atualizações futuras. O aplicativo pode demorar algumas
horas para buscar uma alteração publicada pelo Google.

### Ativação pelo administrador

Antes de divulgar os links, o proprietário deve abrir cada calendário no Google Calendar pelo
computador e acessar **Configurações e compartilhamento → Autorizações de acesso aos eventos →
Disponibilizar ao público**. Selecione a opção que mostra todos os detalhes dos eventos.

Divulgue somente o endereço **Público no formato iCal**. O endereço secreto nunca deve ser publicado,
versionado no repositório nem enviado a terceiros. Depois da ativação, abra o endereço iCal em uma
janela anônima e confirme que ele responde sem login. Em 12 de agosto de 2026, os nove endereços
públicos ainda respondiam `404`; conclua esta ativação antes de divulgar ou mesclar os links.

## Configuração do Google Calendar

1. Habilite a Google Calendar API em um projeto Google Cloud.
2. Crie uma conta de serviço e baixe sua chave JSON como `credentials.json`.
3. Compartilhe cada calendário com o e-mail da conta de serviço, permitindo alterar eventos.
4. No GitHub, salve o conteúdo da chave no secret `GOOGLE_CREDENTIALS_JSON`.

## Instalação e uso

```bash
uv sync --locked

# Agenda de um time
uv run python match_sync.py gcalendar \
  --target-type team \
  --slug ceara \
  --calendar-id "seu-calendario@group.calendar.google.com"

# Partidas de uma competição
uv run python match_sync.py gcalendar \
  --target-type competition \
  --slug fifa-world-cup \
  --calendar-id "seu-calendario@group.calendar.google.com"

# Arquivo ICS
uv run python match_sync.py ics \
  --target-type team \
  --slug brazil-women \
  --output calendar.ics

# Todos os calendários de targets.json
uv run python match_sync.py sync-all

# Validar o SportScore gerando ICS temporários, sem credencial nem acesso ao Google
uv run python match_sync.py sync-all --dry-run
```

O `sync-all` processa os alvos de [`targets.json`](targets.json), no máximo dois ao mesmo tempo.
A falha de um alvo não interrompe os demais: cada linha do log começa pelo nome do alvo e, no fim,
um resumo mostra o resultado de cada um. O código de saída é `1` se algum alvo falhou. O
`--dry-run` grava os arquivos ICS em um diretório temporário, removido ao final.

A credencial é lida de `credentials.json` no diretório atual, ou do caminho definido em
`GOOGLE_CREDENTIALS_FILE`.

## Execução em container

Nenhuma imagem é publicada em registro. O host de produção baixa a `main`, confere se os checks
do commit passaram no GitHub e constrói a imagem localmente. A imagem roda como o usuário sem
privilégios `10001:10001`, funciona com o sistema de arquivos somente leitura e não contém
credenciais. Sem argumentos, executa `sync-all`.

```bash
commit=$(git rev-parse HEAD)
# Os checks do commit precisam ter passado antes do build.
gh api "repos/caiofrota/soccer-match-calendar-sync/commits/$commit/check-runs" \
  --jq '.check_runs[] | "\(.name): \(.conclusion)"'

docker build --platform linux/amd64 -t "soccer-match-calendar-sync:$commit" .
```

O [`deploy/compose.yaml`](deploy/compose.yaml) define o serviço `sync` no perfil `job`: cada
execução sincroniza todos os alvos e termina. Ele não tem `build:` e exige duas variáveis:

- `APP_IMAGE`: a imagem construída localmente, por exemplo `soccer-match-calendar-sync:<commit>`;
- `APP_SECRETS`: o diretório que contém `google-credentials.json`.

```bash
export APP_IMAGE="soccer-match-calendar-sync:$commit" APP_SECRETS=/caminho/dos/segredos

# Validação sem credencial e sem acesso ao Google Calendar
docker compose -f deploy/compose.yaml --profile job run --rm sync sync-all --dry-run

# Sincronização real
docker compose -f deploy/compose.yaml --profile job run --rm sync
```

O serviço roda com sistema de arquivos somente leitura, `/tmp` em memória, sem capabilities,
com `no-new-privileges`, `init` e limite de 512 MiB de memória. A credencial é montada somente
leitura em `/run/secrets/google-credentials.json`, apontada por `GOOGLE_CREDENTIALS_FILE`, e
precisa ser legível pelo UID `10001` (por exemplo, dono `10001` e modo `0400`). Mesmo no
`--dry-run`, o arquivo precisa existir, porque o Compose monta o volume antes de iniciar.

Enquanto o workflow agendado continuar ativo, não agende a sincronização real do container nos
mesmos horários: duas execuções simultâneas no mesmo calendário podem disputar a criação do mesmo
evento.

## Alvos configurados no GitHub Actions

| Calendário              | Tipo       | Slug SportScore               |
| ----------------------- | ---------- | ----------------------------- |
| Champions League        | competição | `uefa-champions-league`       |
| Copa América            | competição | `conmebol-copa-america`       |
| Eurocopa                | competição | `uefa-european-championship`  |
| Copa da Liga Inglesa    | competição | `english-football-league-cup` |
| Ceará                   | time       | `ceara`                       |
| Brasil masculino        | time       | `brazil`                      |
| Copa do Mundo masculina | competição | `fifa-world-cup`              |
| Copa do Mundo feminina  | competição | `fifa-womens-world-cup`       |
| Brasil feminino         | time       | `brazil-women`                |

Os mesmos alvos, com os IDs dos calendários, estão em [`targets.json`](targets.json), usado pelo
`sync-all` e pela imagem. Enquanto o workflow agendado existir, inclua um alvo novo nos dois lugares.

Cada calendário usa uma variável em
`Settings > Secrets and variables > Actions > Variables`:

- `GOOGLE_CALENDAR_ID_CHAMPIONS_LEAGUE`
- `GOOGLE_CALENDAR_ID_COPA_AMERICA`
- `GOOGLE_CALENDAR_ID_EUROCOPA`
- `GOOGLE_CALENDAR_ID_ENGLISH_LEAGUE_CUP`
- `GOOGLE_CALENDAR_ID_CEARA`
- `GOOGLE_CALENDAR_ID_BRAZIL`
- `GOOGLE_CALENDAR_ID_WORLD_CUP`
- `GOOGLE_CALENDAR_ID_WOMENS_WORLD_CUP`
- `GOOGLE_CALENDAR_ID_BRAZIL_WOMEN`

As nove variáveis estão configuradas. O SportScore já reconhece a Copa do Mundo Feminina,
mas só publicará jogos de 2027 quando a programação estiver disponível no provedor.

## Automação

O workflow executa às `08:00` e `20:00` UTC (`05:00` e `17:00` em Fortaleza). Também pode ser
executado manualmente pela aba Actions. Workflows agendados podem iniciar alguns minutos depois do
horário durante períodos de alta demanda do GitHub.
Até dois calendários são processados simultaneamente para reduzir a carga na API pública.

Para validar o acesso ao SportScore no próprio runner sem credenciais nem alterações no Google
Calendar, execute o workflow manualmente com **dry_run** habilitado. Os nove alvos são consultados
e geram arquivos ICS temporários; erros do provedor continuam fazendo o job falhar.

O cliente usa `curl_cffi` com transporte e cabeçalhos compatíveis com Chrome. Desde 9 de setembro
de 2026, o Cloudflare do SportScore responde às requisições do cliente `requests` nos runners do
GitHub com `403` e `CF-Mitigated: challenge`; trocar somente o `User-Agent` não resolve. O transporte
foi validado no mesmo ambiente. Falhas de conexão, `429` e erros temporários do servidor mantêm
tentativas limitadas com backoff e respeito ao `Retry-After`. Se um desafio persistir, o erro inclui
o identificador `CF-Ray` para diagnóstico e a sincronização falha antes de alterar eventos.

## Desenvolvimento

Instale o Python compatível com `pyproject.toml`, o `uv` e o Node.js 22 (a partir de 22.22.1)
ou 24 ou superior com npm. As dependências Python ficam em `uv.lock`; as ferramentas npm
têm versões fixadas em `package-lock.json`.

```bash
uv sync --locked
npm ci

# Lint Python com Ruff
npm run lint

# Corrigir automaticamente os problemas de lint que têm correção segura
npm run lint:fix

# Formatar Python com Ruff e JavaScript, Markdown, JSON e YAML com Prettier
npm run format

# Verificar a formatação sem alterar arquivos
npm run format:check

# Verificar tipos
npm run typecheck
```

As configurações ficam em `pyproject.toml`, `.prettierrc.json` e `.prettierignore`.

### Hook de pre-commit

O `npm ci` executa o script `prepare` e instala os hooks do Husky. Antes de cada commit,
o lint-staged processa apenas os arquivos adicionados ao stage com `git add`:

- JavaScript, JSON, JSONC, Markdown e YAML: formatação com Prettier.
- Python: lint com correções seguras e formatação com Ruff.

As correções são incluídas automaticamente no stage. Erros sem correção automática, como
variáveis indefinidas em Python ou sintaxe inválida, bloqueiam o commit. Em caso de falha, o lint-staged
restaura o estado anterior. Alterações não adicionadas ao stage são preservadas, inclusive
em arquivos parcialmente adicionados.

Para executar o hook manualmente nos arquivos em stage, use `npm run lint-staged`.
Se a instalação tiver usado `--ignore-scripts`, execute `npm run prepare` para ativar os hooks.
Os workflows de validação usam `npm ci --ignore-scripts`, sem instalar hooks.

A configuração segue a documentação oficial do [Husky 9.1.7](https://github.com/typicode/husky/blob/v9.1.7/docs/get-started.md),
do [lint-staged 17.6.2](https://github.com/lint-staged/lint-staged/tree/v17.6.2#configuration)
e do [Prettier](https://prettier.io/docs/precommit).

## Testes

```bash
npm test

# Executar apenas os cenários de geração de ICS, depois do build
npm test -- -k ics

# Gerar o executável sem rodar os testes
npm run build
uv run --locked python dist/soccer-match-calendar-sync.pyz --help
```

O `npm test` primeiro gera `dist/soccer-match-calendar-sync.pyz` e depois executa o pytest
uma única vez, com código de saída diferente de zero se o build ou algum teste falhar.
O arquivo `.pyz` contém os módulos do CLI e seu ponto de entrada; suas dependências continuam
sendo instaladas pelo `uv sync --locked`, inclusive as extensões nativas do `curl_cffi`.

A suíte cobre os testes unitários existentes, o CLI empacotado em arquivo executável, geração de
ICS a partir de um provedor HTTP local e criação/atualização de eventos com o Google Calendar
simulado. Os testes de ICS usam um servidor em `127.0.0.1` com porta dinâmica. Ao final de cada
teste, a fixture encerra o servidor, fecha o socket e aguarda a thread terminar, inclusive quando
o teste falha. Há testes específicos para verificar a liberação da porta nos dois casos.
Os cenários usam dados controlados e não acessam SportScore nem Google Calendar reais.

## CI/CD

O workflow [`Code quality`](.github/workflows/code-quality.yml) roda em pull requests e publica
quatro checks independentes:

- **Ruff**: verifica lint e formatação Python com as dependências de desenvolvimento do `uv.lock`.
- **Prettier**: verifica a formatação dos arquivos suportados com a versão do `package-lock.json`.
- **Pytest**: executa `npm test`, incluindo build do CLI, testes e encerramento dos servidores locais.
- **Mypy**: verifica tipos com `uv run --locked mypy`, também disponível em `npm run typecheck`.

Esses checks executam em paralelo e são independentes do workflow `Security`. As verificações cobrem
todos os arquivos definidos nas configurações do projeto, sem aplicar correções automáticas.

O workflow [`Container`](.github/workflows/container.yml) roda em pull requests e em push na `main`,
sem publicar imagens. Ele valida o `deploy/compose.yaml` (opções de segurança, variáveis
obrigatórias e ausência de `build:`), constrói a imagem `linux/amd64` e executa `--help` no
container. Em push na `main`, também chama o `Code quality`, para que o commit da `main` tenha os
mesmos checks que o host de produção confere antes de construir a própria imagem. O workflow tem
apenas permissão de leitura.

O workflow [`Security`](.github/workflows/security.yml) publica o check **Zizmor**, que audita a
segurança dos workflows em pull requests, pushes para `main` e execuções manuais. O workflow
antigo `CI` foi substituído por essas duas responsabilidades.

Cada job prepara seu próprio ambiente: baixa o código, configura as ferramentas necessárias e
instala as dependências dos lockfiles. O resultado e os logs de cada check aparecem diretamente
no GitHub Actions; um resumo personalizado não é necessário.

Os checks usados pela proteção de `main` devem acompanhar os nomes dos jobs: `Ruff`, `Prettier`,
`Pytest`, `Mypy` e `Zizmor`. A configuração de proteção é mantida no GitHub,
separadamente dos arquivos de workflow.
As actions são fixadas pelo SHA do commit, com a versão correspondente nos comentários.
Os workflows de validação não recebem segredos nem alteram calendários.

O repositório é um worker/CLI Python 3.11. O workflow agendado é a entrega operacional:
usa credenciais de produção para atualizar
os calendários duas vezes ao dia. A imagem construída pelo host de produção é a outra entrega; o CI só a
constrói e não sincroniza nada. Banco de dados, browser, mobile e
monorepo não se aplicam. Testes contra SportScore e Google Calendar reais ficam fora do check porque
dependem de serviços externos ou de produção; a suíte do `Code quality` usa mocks e contratos
determinísticos. As razões, limites e condição de revisão estão registradas em
[`docs/decisions/0001-ci-cd.md`](docs/decisions/0001-ci-cd.md).

## Créditos

Os dados de partidas, competições, times, horários e status utilizados por este projeto são
fornecidos pelo [SportScore](https://sportscore.com/). A disponibilidade e a atualização dessas
informações dependem do provedor.

## Licença

MIT.
