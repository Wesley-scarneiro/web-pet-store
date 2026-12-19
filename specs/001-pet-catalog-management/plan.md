# Implementation Plan: Pet Catalog Management

**Branch**: `001-pet-catalog-management` | **Date**: 2026-12-19 | **Spec**: [spec.md](./spec.md)

## Summary

The feature provides a server-rendered Django catalog for listing, finding, creating,
updating, deleting, and uploading photos for pets. The Petstore API is isolated behind an
HTTP adapter and mirrored to PostgreSQL for efficient Django rendering and predictable
catalog operations.

## Technical Context

**Language/Version**: Python 3.13+

**Primary Dependencies**: Django 5.x LTS, django-allauth, django-bootstrap5, django-htmx,
django-cotton or django-template-partials, django-environ, WhiteNoise, HTMX 2.x,
Bootstrap 5.3, Alpine.js, httpx

**Storage**: PostgreSQL in deployed environments; SQLite only for rapid development

**Testing**: pytest, pytest-django, factory_boy, Ruff, mypy, django-stubs, pre-commit

**Target Platform**: Linux web application deployed with Docker and Gunicorn behind Caddy or Nginx

**Project Type**: Server-rendered Django web application

**Performance Goals**: Render catalog pages in under 1 second for 1,000 records;
return HTMX mutations in under 2 seconds under normal network conditions

**Constraints**: CSRF protection; sanitized input; secrets exclusively in environment variables;
HTML partial responses for HTMX; no browser-side business logic

**Scale/Scope**: One `pets` domain app with catalog list, detail, create, update, delete,
photo upload, and status filtering

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Result | Evidence |
|------|--------|----------|
| English code and Portuguese UI | Pass | Django/Python names remain English; templates use `gettext` |
| Security and input protection | Pass | ModelForms, CSRF, environment secrets, escaping, and authorization |
| SOLID and thin views | Pass | HTTP adapter plus `services.py` and `selectors.py`; views coordinate |
| Testability and coverage | Pass | Unit, integration, contract, and HTMX tests with at least 99% line coverage |
| Observability | Pass | Structured logs for requests, external calls, database operations, and exceptions |
| Server-first architecture | Pass | Django templates and HTMX partials; no SPA framework |

## Project Structure

### Documentation (this feature)

```text
specs/001-pet-catalog-management/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md
```

### Source Code (repository root)

```text
config/
├── settings/
├── urls.py
├── asgi.py
└── wsgi.py

apps/
└── pets/
    ├── models.py
    ├── forms.py
    ├── views.py
    ├── services.py
    ├── selectors.py
    ├── urls.py
    ├── adapters/petstore.py
    ├── templates/pets/
    │   ├── list.html
    │   ├── detail.html
    │   ├── form.html
    │   └── partials/
    └── tests/

templates/
├── base.html
└── partials/

static/
├── css/custom.css
└── js/

tests/
└── integration/
```

**Structure Decision**: Use the requested Django monolith layout with one `pets` app.
The external Petstore API is accessed only through `adapters/petstore.py`. Views remain thin,
business mutations run through `services.py`, and reads run through `selectors.py`.

## Complexity Tracking

No constitution violations require justified complexity. The local database mirror avoids
repeated external calls for list and detail rendering while the Petstore API remains the
mutating system of record.
