# Web Pet Store

Aplicacao web server-first para consultar e gerenciar o catalogo de pets integrado ao
Petstore Swagger. A entrega atual implementa a historia de usuario P1: navegacao do
catalogo, filtros por status, paginacao, busca por ID e sincronizacao com a API.

## Stack tecnologica

- Python 3.13+
- Django 5.2 LTS
- uv para ambientes e dependencias
- PostgreSQL em producao; SQLite para desenvolvimento rapido
- Django templates
- Bootstrap 5.3
- HTMX 2
- Alpine.js para estado local de interface
- django-bootstrap5 e django-cotton
- django-allauth para autenticacao
- django-environ para configuracao
- WhiteNoise para arquivos estaticos
- httpx para integracao HTTP
- Ruff, pytest, pytest-django, factory_boy, mypy e django-stubs

## Objetos principais

### Category

Representa a categoria de um pet.

- `external_id`: identificador externo opcional
- `name`: nome da categoria, ate 100 caracteres

### Pet

Representa um registro sincronizado com a Petstore.

- `external_id`: identificador externo positivo unico, com suporte a valores unsigned de 64 bits
- `name`: nome do pet, ate 100 caracteres
- `category`: relacao com `Category`
- `status`: `available`, `pending` ou `sold`
- `synced_at`: data da ultima sincronizacao

### PetPhoto

Representa uma URL de foto associada ao pet.

- `pet`: relacao em cascata com `Pet`
- `url`: URL valida
- `position`: ordem de apresentacao

### PetTag

Representa uma etiqueta opcional retornada pela Petstore.

- `external_id`: identificador externo
- `name`: nome da etiqueta, ate 100 caracteres

## Estrutura do projeto

```text
config/
  settings.py
  urls.py
apps/
  pets/
    adapters/
    migrations/
    templates/pets/
    tests/
    models.py
    selectors.py
    services.py
    urls.py
    views.py
templates/
static/
specs/
  001-pet-catalog-management/
```

As especificacoes, plano, modelo de dados, contratos e tarefas ficam em
`specs/001-pet-catalog-management/`. Decisoes arquiteturais e alternativas
consideradas ficam em `research.md`.

## Integracao

A integracao com a Petstore esta isolada em `apps/pets/adapters/petstore.py`.
Ela usa timeout de 10 segundos, validacao de payload, logs estruturados e
tratamento para timeout, erros HTTP, payload invalido e pet inexistente.

Endpoints externos utilizados:

- `GET /pet/findByStatus?status=<status>`
- `GET /pet/<id>`

Os registros da Petstore com formato incompleto nao sao descartados. Campos
nao identificaveis sao normalizados como vazio ou nulo, inclusive nome, categoria,
status, fotos e etiquetas. Fotos sao armazenadas apenas quando usam uma URL HTTP ou HTTPS valida.

Os mutadores POST, PUT, DELETE e upload nao fazem parte da entrega P1, mas
estao previstos no plano e nas tarefas das historias P2-P4.

## Configuracao

No Windows PowerShell:

```powershell
uv sync --dev
Copy-Item .env.example .env
uv run python manage.py migrate
uv run python manage.py runserver
```

Copie `.env.example` para `.env` e ajuste as variaveis:

```text
DJANGO_SECRET_KEY=replace-in-production
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
PETSTORE_BASE_URL=https://petstore.swagger.io/v2
DATABASE_ENGINE=django.db.backends.sqlite3
DATABASE_NAME=db.sqlite3
```

Use PostgreSQL em producao. Nunca registre segredos no codigo ou no controle
de versao.

## Uso

Com o servidor ativo:

```text
http://127.0.0.1:8000/
```

A rota raiz redireciona automaticamente para `http://127.0.0.1:8000/pets/`.

Na pagina:

- selecione `available`, `pending` ou `sold`;
- navegue pelas paginas do catalogo;
- informe um ID para abrir o detalhe;
- use HTMX para atualizar filtros e fragmentos sem recarregar toda a pagina.

## Qualidade e testes

Execute:

```powershell
uv run pytest
uv run ruff check apps config
uv run ruff format --check apps config
uv run mypy apps config
uv run pre-commit run --all-files
uv run python manage.py check
```

Cobertura minima constitucional: 99% das linhas. A entrega P1 possui testes
para contrato da Petstore, catalogo, busca por ID, estados de erro, seletores,
sincronizacao e paginacao.

## Documentacao e manutencao

Este README e um artefato obrigatorio da aplicacao. Ao alterar arquitetura,
stack, dependencias, entidades, rotas, contratos, requisitos ou procedimentos
operacionais, atualize em conjunto:

- este `README.md`;
- `specs/001-pet-catalog-management/spec.md`;
- `specs/001-pet-catalog-management/plan.md`;
- `specs/001-pet-catalog-management/data-model.md`;
- `specs/001-pet-catalog-management/contracts/`;
- `specs/001-pet-catalog-management/tasks.md`, quando houver novas entregas.

Esses arquivos devem permanecer consistentes para servir como fonte rastreavel
das decisoes do projeto.
