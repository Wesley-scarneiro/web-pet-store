# Quickstart: Pet Catalog Management

## Prerequisites

- Python 3.13 or newer
- uv
- PostgreSQL for production-style validation
- Docker for optional container validation
- Access to the configured Petstore API base URL

## Development setup

```powershell
uv sync --dev
uv run python manage.py migrate
uv run python manage.py runserver
```

Configure the environment:

```text
PETSTORE_BASE_URL=https://petstore.swagger.io/v2
DATABASE_URL=sqlite:///db.sqlite3
DJANGO_DEBUG=true
```

Use PostgreSQL for final integration testing and set `DJANGO_DEBUG=false` in production.

## Validation scenarios

1. Open `/pets/` and confirm category, name, photo links, and status appear.
2. Filter by `available`, `pending`, or `sold` and confirm the URL remains shareable.
3. Search for a known Petstore ID and confirm the detail fragment or page.
4. Search for an unknown ID and confirm a clear not-found result.
5. Create a pet and confirm success, persisted values, and a visible toast.
6. Update the pet and confirm changed values after refresh.
7. Upload a supported image and confirm the photo link appears in detail.
8. Upload an unsupported file and confirm validation without modifying the pet.
9. Delete a pet, cancel once to preserve it, then confirm deletion and verify removal.
10. Repeat critical flows with JavaScript disabled to verify server-rendered fallback.

## Automated tests

```powershell
uv run pytest
uv run pytest --cov=apps --cov-report=term-missing --cov-fail-under=99
uv run ruff check .
uv run ruff format --check .
uv run mypy apps config
uv run pre-commit run --all-files
```

Contract tests must mock Petstore success, not-found, malformed JSON, timeout, and remote
failure responses. Integration tests must verify CSRF, authorization, HTMX fragment responses,
status 422 form validation, toast behavior, and PostgreSQL indexes.
