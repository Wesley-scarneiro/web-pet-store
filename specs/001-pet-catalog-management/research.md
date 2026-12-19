# Research: Pet Catalog Management

## Decision: Django mirror with Petstore adapter

- **Decision**: Use Django PostgreSQL models as a synchronized catalog mirror. Mutations call
  the Petstore API first, then persist or refresh the corresponding local record.
- **Rationale**: This supports database-backed pagination, filtering, and stable Django forms
  without making the remote demo API the only source of rendering data.
- **Alternatives considered**: Direct remote reads for every page would expose latency and
  availability of an external service to every request; a browser-side API client would violate
  server-first and secrets rules.

## Decision: External API isolation

- **Decision**: Implement `PetstoreClient` with typed request and response models, timeouts,
  correlation headers, response validation, structured logging, and configurable base URL.
- **Rationale**: The adapter keeps HTTP details outside views and services and supports contract
  tests and secure environment configuration.
- **Alternatives considered**: Direct `httpx` calls from views would duplicate HTTP logic and
  make testing and security review harder.

## Decision: Server-rendered HTMX mutations

- **Decision**: List/detail pages are full Django responses. Create, update, delete, filter,
  pagination, and photo upload return HTML fragments or redirects for HTMX. Invalid forms
  return status 422 with Bootstrap-marked fields.
- **Rationale**: This satisfies the server-first architecture and preserves modern partial-page
  interactions without an SPA.
- **Alternatives considered**: JSON endpoints were rejected because the requested frontend
  architecture requires HTML fragments.

## Decision: Status and category handling

- **Decision**: Use the Petstore status values `available`, `pending`, and `sold`.
- **Rationale**: These values are supplied by the integration contract and are more complete
  than the specification's binary available/unavailable assumption.
- **Alternatives considered**: A local boolean status would lose the Petstore status
  distinctions and complicate updates.

## Decision: Photo upload

- **Decision**: Implement the standard Petstore photo upload as
  `POST /pet/{petId}/uploadImage` with multipart form data, then refresh and persist the pet.
- **Rationale**: This follows the Swagger Petstore v2 image-upload pattern and keeps the photo
  operation server-side.
- **Alternatives considered**: Adding a photo URL only is not a file upload and would not meet
  the uploaded-photo requirement.

## Decision: Package and quality tooling

- **Decision**: Manage dependencies with uv and add Ruff, pytest-django, factory_boy,
  django-stubs, mypy, and pre-commit.
- **Rationale**: The stack explicitly requires these tools and Python 3.13+ compatibility.
- **Alternatives considered**: Pip and ad-hoc environment setup are prohibited.

## Remaining operational assumptions

- The production base URL is `PETSTORE_BASE_URL=https://petstore.swagger.io/v2`.
- Development integrations use SQLite while production uses PostgreSQL.
- Staff catalog permissions use django-allauth plus host authorization rules.
- Photo upload limits use a 5 MB default and JPEG/PNG/WebP allowlist.
