# Pet Catalog Contracts

## Django HTMX Routes

| Method | Route | Normal response | HTMX response |
|--------|-------|-----------------|---------------|
| GET | `/pets/` | Catalog page | Filtered `_pet_list.html` fragment |
| GET | `/pets/<external_id>/` | Pet detail page | `_pet_detail.html` fragment |
| GET | `/pets/create/` | Create form page | `_pet_form.html` modal fragment |
| POST | `/pets/` | Redirect | Updated list plus success toast |
| GET | `/pets/<external_id>/edit/` | Edit form page | `_pet_form.html` modal fragment |
| PUT/PATCH | `/pets/<external_id>/` | Redirect | Updated detail/list plus success toast |
| DELETE | `/pets/<external_id>/` | Redirect | Empty pet row/card plus success toast |
| POST | `/pets/<external_id>/photos/` | Redirect | Updated detail plus success toast |

All mutations require authentication and staff authorization. HTMX requests include Django
CSRF credentials. Every mutation also supports a normal server-rendered fallback response.

## Input Contract

- `name`: required text, 1-100 characters.
- `category_name`: required text, 1-100 characters.
- `status`: required one of `available`, `pending`, or `sold`.
- `photo_urls`: optional list of valid HTTPS or HTTP URLs.
- `photo`: multipart image file for upload.
- `external_id`: positive signed 64-bit integer.

## Validation Responses

- Invalid form data: status `422` for HTMX and HTML form errors for normal requests.
- Missing pet: status `404` with a user-facing not-found partial.
- Unauthorized action: status `403` with no internal details.
- External API failure: status `502` for mutation or refresh failures, with a generic
  translated message and a correlation identifier in logs.

## Petstore Adapter Contract

| Operation | Remote method and path |
|-----------|------------------------|
| Find by status | `GET /pet/findByStatus?status=<status>` |
| Find by ID | `GET /pet/<external_id>` |
| Create | `POST /pet` |
| Update | `PUT /pet` |
| Delete | `DELETE /pet/<external_id>` |
| Upload photo | `POST /pet/<external_id>/uploadImage` |

The adapter sends JSON for Pet data and multipart form data for images. It rejects malformed
payloads, limits response size, applies 10-second timeouts, and raises typed exceptions for
timeout, validation, not found, authorization, and remote service failures.
