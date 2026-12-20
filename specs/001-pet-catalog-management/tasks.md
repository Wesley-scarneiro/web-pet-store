# Tasks: Pet Catalog Management

**Input**: Design documents from `/specs/001-pet-catalog-management/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md),
[research.md](./research.md), [data-model.md](./data-model.md),
[contracts/pet-catalog.md](./contracts/pet-catalog.md),
[quickstart.md](./quickstart.md)

**Organization**: Tasks are grouped by user story so each story can be implemented,
tested, and delivered independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US4)
- Every task includes an exact repository-relative file path

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Initialize Python 3.13+ project dependencies with uv in `pyproject.toml`
- [ ] T002 [P] Create Django project structure for `config/` and `apps/pets/` per `plan.md`
- [ ] T003 [P] Configure Ruff, mypy, django-stubs, pytest-django, factory_boy, and pre-commit in `pyproject.toml`
- [ ] T004 [P] Configure Django settings for base, development, and production in `config/settings/`
- [ ] T005 [P] Configure django-environ variables and `.env.example` in `config/settings/`
- [ ] T006 [P] Configure WhiteNoise, Django messages, and static directories in `config/settings/`
- [ ] T007 [P] Create base templates and global partials in `templates/base.html` and `templates/partials/`
- [ ] T008 [P] Add fixed Bootstrap 5.3 and HTMX vendor assets and custom CSS in `static/css/custom.css`
- [ ] T009 [P] Add Alpine.js and local JavaScript bootstrap in `static/js/`
- [ ] T010 [P] Add Docker, Gunicorn, and Caddy/Nginx deployment configuration in `Dockerfile` and `deploy/`
- [ ] T011 [P] Configure test settings and pytest discovery in `pytest.ini` and `config/settings/test.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared infrastructure that MUST be complete before any user story starts.

**CRITICAL**: No user story work can begin until this phase is complete.

- [ ] T012 Add Petstore environment configuration and base URL in `config/settings/base.py`
- [ ] T013 [P] Define typed Petstore request/response models and domain exceptions in `apps/pets/adapters/models.py`
- [ ] T014 [P] Implement the Petstore HTTP client with timeout, validation, and logging in `apps/pets/adapters/petstore.py`
- [ ] T015 [P] Add structured request and exception logging middleware in `config/middleware.py`
- [ ] T016 [P] Configure django-allauth and staff authorization helpers in `config/settings/base.py` and `apps/pets/permissions.py`
- [ ] T017 [P] Create Category and Pet entities in `apps/pets/models.py` with fields from `data-model.md`:
  - `Pet.external_id`, `Pet.name`, `Pet.category`, `Pet.status`, and `Pet.synced_at`
  - `Category.external_id` and `Category.name`
- [ ] T018 [P] Create PetPhoto and PetTag entities in `apps/pets/models.py` with fields from `data-model.md`:
  - `PetPhoto.pet`, `PetPhoto.url`, and `PetPhoto.position`
  - `PetTag.external_id` and `PetTag.name`
- [ ] T019 Create migrations and add the indexes from `data-model.md` in `apps/pets/migrations/`
- [ ] T020 [P] Implement base forms for pet category, name, status, and photo values in `apps/pets/forms.py`
- [ ] T021 [P] Add reusable list, detail, form, empty, toast, and modal partial templates in `apps/pets/templates/pets/`
- [ ] T022 [P] Register the pets app and routes in `apps/pets/apps.py`, `apps/pets/urls.py`, and `config/urls.py`
- [ ] T023 [P] Add shared Petstore and Django factories in `apps/pets/tests/factories.py`
- [ ] T024 [P] Add 99% coverage configuration and enforce it in `pyproject.toml` and `.github/workflows/`
- [ ] T025 [P] Add contract fixtures for Petstore success and failure payloads in `apps/pets/tests/fixtures/`

**Checkpoint**: Foundation ready; all user stories can begin.

---

## Phase 3: User Story 1 - Browse and Find Pets (Priority: P1) - MVP

**Goal**: Staff users can view the catalog and retrieve one pet by ID.

**Independent Test**: A catalog containing multiple pets shows category, name, photo links,
and status; search by ID returns the expected pet and unknown IDs return a not-found result.

### Tests for User Story 1

- [ ] T026 [P] [US1] Add Petstore find-by-status and find-by-ID contract tests in `apps/pets/tests/test_petstore_contract.py`
- [ ] T027 [P] [US1] Add catalog list, status filter, ID search, and not-found integration tests in `apps/pets/tests/test_catalog.py`
- [ ] T028 [P] [US1] Add selector unit tests for 1,000-pet pagination and no-N+1 query behavior in `apps/pets/tests/test_selectors.py`

### Implementation for User Story 1

- [ ] T029 [P] [US1] Implement catalog and detail selectors in `apps/pets/selectors.py`, including
  `Pet.status`, `Pet.category`, and `PetPhoto.url` references from `data-model.md`
- [ ] T030 [P] [US1] Implement find-by-status and find-by-ID adapter methods in `apps/pets/adapters/petstore.py`
- [ ] T031 [US1] Implement synchronization service for remote Pet payloads in `apps/pets/services.py`
- [ ] T032 [US1] Implement list, filter, detail, and ID-search views in `apps/pets/views.py`
- [ ] T033 [P] [US1] Add full catalog and detail templates in `apps/pets/templates/pets/list.html` and `apps/pets/templates/pets/detail.html`
- [ ] T034 [P] [US1] Add HTMX list, pagination, filter, and empty-state partials in `apps/pets/templates/pets/partials/`
- [ ] T035 [US1] Add safe not-found, remote-failure, and loading states in `apps/pets/views.py` and `apps/pets/templates/pets/partials/`
- [ ] T036 [US1] Add catalog routes for list, status filter, detail, and search in `apps/pets/urls.py`
- [ ] T037 [US1] Add request, query, and adapter logs for US1 operations in `apps/pets/selectors.py` and `apps/pets/adapters/petstore.py`

**Checkpoint**: User Story 1 is independently functional and demonstrates the MVP.

---

## Phase 4: User Story 2 - Add and Update Pets (Priority: P2)

**Goal**: Staff users can create and update pet records with validated data.

**Independent Test**: A valid pet is created or updated and appears immediately in the catalog;
invalid values are rejected with field errors and no mutation occurs.

### Tests for User Story 2

- [ ] T038 [P] [US2] Add create and update Petstore contract tests in `apps/pets/tests/test_petstore_contract.py`
- [ ] T039 [P] [US2] Add create/update ModelForm validation tests in `apps/pets/tests/test_forms.py`
- [ ] T040 [P] [US2] Add HTMX create/update integration and authorization tests in `apps/pets/tests/test_pet_mutations.py`

### Implementation for User Story 2

- [ ] T041 [P] [US2] Add create/update form fields and validation for
  `Pet.name`, `Category.name`, `Pet.status`, and `Pet.external_id` in `apps/pets/forms.py`
- [ ] T042 [US2] Implement create and update Petstore adapter methods in `apps/pets/adapters/petstore.py`
- [ ] T043 [US2] Implement create and update domain services in `apps/pets/services.py`
- [ ] T044 [US2] Implement create and edit HTMX views with status 422 validation in `apps/pets/views.py`
- [ ] T045 [P] [US2] Add create/edit modal and form partial templates in `apps/pets/templates/pets/form.html` and `apps/pets/templates/pets/partials/`
- [ ] T046 [US2] Add create/edit routes and CSRF handling in `apps/pets/urls.py`
- [ ] T047 [US2] Add success toasts and HTMX out-of-band list refresh behavior in `apps/pets/templates/pets/partials/`
- [ ] T048 [US2] Add mutation logs and generic external-failure responses in `apps/pets/services.py`

**Checkpoint**: User Stories 1 and 2 work independently and remain integrated.

---

## Phase 5: User Story 3 - Upload Pet Photos (Priority: P3)

**Goal**: Staff users can upload a supported photo and associate it with an existing pet.

**Independent Test**: A valid JPEG, PNG, or WebP under 5 MB associates a photo; invalid
uploads return actionable errors and leave the pet unchanged.

### Tests for User Story 3

- [ ] T049 [P] [US3] Add photo upload adapter contract tests in `apps/pets/tests/test_petstore_contract.py`
- [ ] T050 [P] [US3] Add photo validation and upload integration tests in `apps/pets/tests/test_photo_upload.py`
- [ ] T051 [P] [US3] Add authorization test for unauthorized photo uploads in `apps/pets/tests/test_permissions.py`

### Implementation for User Story 3

- [ ] T052 [P] [US3] Implement photo multipart handling and `PetstoreClient` upload method in `apps/pets/adapters/petstore.py`
- [ ] T053 [P] [US3] Implement photo form validation using the task-specific 5 MB and JPEG/PNG/WebP allowlist in `apps/pets/forms.py`
- [ ] T054 [US3] Implement photo persistence for `PetPhoto.pet`, `PetPhoto.url`, and `PetPhoto.position` from `data-model.md` in `apps/pets/services.py`
- [ ] T055 [US3] Implement photo upload HTMX and normal fallback views in `apps/pets/views.py`
- [ ] T056 [P] [US3] Add photo upload modal and updated detail partials in `apps/pets/templates/pets/partials/`
- [ ] T057 [US3] Add photo upload route and CSRF handling in `apps/pets/urls.py`
- [ ] T058 [US3] Add photo upload success, validation, timeout, and exception logs in `apps/pets/services.py`

**Checkpoint**: User Story 3 is independently functional.

---

## Phase 6: User Story 4 - Delete Pets (Priority: P4)

**Goal**: Staff users can delete obsolete pets only after confirming the action.

**Independent Test**: Confirmed deletion removes the pet; cancellation preserves it; an unknown
ID returns a not-found response.

### Tests for User Story 4

- [ ] T059 [P] [US4] Add delete Petstore contract tests in `apps/pets/tests/test_petstore_contract.py`
- [ ] T060 [P] [US4] Add confirmed cancellation, success, not-found, and authorization integration tests in `apps/pets/tests/test_pet_mutations.py`

### Implementation for User Story 4

- [ ] T061 [P] [US4] Implement delete adapter method and typed not-found handling in `apps/pets/adapters/petstore.py`
- [ ] T062 [US4] Implement delete domain service and local cascade behavior in `apps/pets/services.py`
- [ ] T063 [US4] Implement confirmed-delete HTMX and normal fallback views in `apps/pets/views.py`
- [ ] T064 [P] [US4] Add Bootstrap confirmation modal and removed-row partial in `apps/pets/templates/pets/partials/`
- [ ] T065 [US4] Add delete route and CSRF handling in `apps/pets/urls.py`
- [ ] T066 [US4] Add deletion audit and exception logs in `apps/pets/services.py`

**Checkpoint**: All four user stories are independently functional.

---

## Phase 7: Polish & Cross-Cutting Concerns

- [ ] T067 [P] Add API and database observability dashboards or structured log fields in `config/logging.py`
- [ ] T068 [P] Add Portuguese translations for all visible strings in `locale/pt_BR/`
- [ ] T069 [P] Add accessibility attributes and semantic labels in `apps/pets/templates/pets/` and `templates/`
- [ ] T070 [P] Add responsive Bootstrap 5.3 and custom CSS overrides in `static/css/custom.css`
- [ ] T071 [P] Add N+1 query, pagination, and 1,000-record performance tests in `apps/pets/tests/test_performance.py`
- [ ] T072 [P] Add security tests for CSRF, authorization, sanitization, and secret disclosure in `apps/pets/tests/test_security.py`
- [ ] T073 Run the 99% coverage gate and all quality tools from `quickstart.md`
- [ ] T074 Run the complete quickstart validation guide in `specs/001-pet-catalog-management/quickstart.md`
- [ ] T075 Add deployment health checks and environment validation in `config/settings/production.py`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks every user story.
- **User Stories (Phase 3+)**: All depend on Foundational completion.
  - They may proceed in parallel after the foundation is complete.
  - Recommended delivery order is P1 -> P2 -> P3 -> P4.
- **Polish (Final Phase)**: Depends on all selected user stories.

### User Story Dependencies

- **US1**: None beyond the foundational Pet and adapter infrastructure.
- **US2**: Uses US1 catalog and shared Pet entities, but remains independently testable.
- **US3**: Uses an existing Pet and shared PetPhoto entity, but remains independently testable.
- **US4**: Uses shared Pet entities and adapter infrastructure, but remains independently testable.

### Within Each User Story

- Tests are written before implementation and must fail before implementation.
- Models and migrations precede selectors and services.
- Services precede views.
- Views and templates precede integration verification.
- Each story completes before advancing only in sequential delivery.

---

## Parallel Opportunities

- Setup tasks marked [P] can run in separate files.
- Foundational models, adapter, logging, authorization, templates, and test infrastructure
  can run in parallel after configuration tasks.
- After Foundational, US1-US4 can run in parallel across different developers.
- Test tasks within a story can run in parallel.
- Templates and views should be assigned separately only after contracts and form fields exist.

---

## Parallel Example: User Story 1

```text
Task: T026 - Contract tests in apps/pets/tests/test_petstore_contract.py
Task: T027 - Catalog integration tests in apps/pets/tests/test_catalog.py
Task: T029 - Selectors in apps/pets/selectors.py
Task: T033 - Full list/detail templates in apps/pets/templates/pets/
Task: T034 - HTMX partials in apps/pets/templates/pets/partials/
```

---

## Parallel Example: User Story 2

```text
Task: T038 - Create/update contract tests
Task: T039 - ModelForm tests
Task: T041 - Form implementation
Task: T045 - Create/edit templates
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational.
3. Complete Phase 3: User Story 1.
4. Stop and validate browse/filter/search/not-found behavior independently.
5. Deploy or demo the MVP if ready.

### Incremental Delivery

1. Complete Setup and Foundational.
2. Add US1 and validate it independently.
3. Add US2 and validate create/update.
4. Add US3 and validate photo upload.
5. Add US4 and validate delete confirmation.
6. Finish cross-cutting quality and deployment validation.

### Parallel Team Strategy

1. Team completes Setup and Foundational together.
2. Once the foundation is complete:
   - Developer A: US1
   - Developer B: US2
   - Developer C: US3
   - Developer D: US4
3. Reconcile shared templates and run the final coverage/security gate together.

---

## Notes

- Tasks marked [P] use different files or independent work units.
- The [US1]-[US4] labels map tasks to specification user stories.
- Commit after each task or logical group.
- Verify test tasks fail before implementing the corresponding behavior.
- Stop at checkpoints to validate each increment independently.
