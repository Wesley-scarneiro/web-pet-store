# Data Model: Pet Catalog Management

## Pet

| Field | Type | Rules |
|-------|------|-------|
| `external_id` | 64-bit integer | Unique; required; Petstore identifier |
| `name` | string | 1-100 characters; required |
| `category` | foreign key | Required |
| `status` | enum | `available`, `pending`, or `sold`; required |
| `synced_at` | datetime | Set after each successful Petstore synchronization |

- Reject whitespace-only names.
- Reject unknown status values.
- Reject identifiers outside the signed 64-bit positive range.
- Preserve status unless an explicit status update is submitted.

State transitions:

- **Create**: Petstore success -> local Pet created -> catalog available.
- **Update**: Petstore success -> local Pet fields synchronized.
- **Delete**: Petstore success -> local Pet and associated photos removed.
- **Remote refresh**: Petstore response -> local Pet and related data synchronized.

## Category

| Field | Type | Rules |
|-------|------|-------|
| `external_id` | 64-bit integer | Unique when supplied; nullable |
| `name` | string | 1-100 characters; required |

## PetPhoto

| Field | Type | Rules |
|-------|------|-------|
| `pet` | foreign key | Required; cascade delete |
| `url` | URL | Required; validated and sanitized |
| `position` | positive integer | Determines display order |

## PetTag

| Field | Type | Rules |
|-------|------|-------|
| `external_id` | 64-bit integer | Unique within the tag set |
| `name` | string | 1-100 characters |

Pet and PetTag have a many-to-many relationship. Tags are retained for Petstore API fidelity
and do not require dedicated maintenance UI.

## Relationships and indexes

- Category 1 -> many Pets.
- Pet 1 -> many PetPhotos.
- Pet many -> many PetTags.
- Unique index on `Pet.external_id`.
- Index on `Pet.status`.
- Composite index on `Pet.status, name`.
- Index on `PetPhoto.pet_id, position`.
