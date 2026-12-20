from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.pets.adapters.models import CategoryPayload, PetPayload


@pytest.fixture
def pet_payload() -> PetPayload:
    return PetPayload(
        external_id=12,
        name="Luna",
        category=CategoryPayload(external_id=3, name="Dogs"),
        photo_urls=("https://example.com/luna.jpg",),
        tags=(),
        status="available",
    )


@pytest.mark.django_db
def test_catalog_list_shows_pet(pet_payload: PetPayload) -> None:
    class FakeClient:
        def __init__(self) -> None:
            pass

        def close(self) -> None:
            pass

        def find_by_status(self, status: str) -> tuple[PetPayload, ...]:
            assert status == "available"
            return (pet_payload,)

    with patch("apps.pets.views.PetstoreClient", FakeClient):
        response = Client().get(reverse("pets:list"))

    assert response.status_code == 200
    assert b"Luna" in response.content
    assert b"Dogs" in response.content
    assert b"Disponivel" not in response.content


@pytest.mark.django_db
def test_search_by_id_returns_pet(pet_payload: PetPayload) -> None:
    class FakeClient:
        def __init__(self) -> None:
            pass

        def close(self) -> None:
            pass

        def find_by_id(self, external_id: int) -> PetPayload:
            assert external_id == 12
            return pet_payload

    with patch("apps.pets.views.PetstoreClient", FakeClient):
        response = Client().get(reverse("pets:search"), {"id": "12"})

    assert response.status_code == 200
    assert b"Luna" in response.content


@pytest.mark.django_db
def test_search_with_unknown_id_returns_not_found(pet_payload: PetPayload) -> None:
    from apps.pets.adapters.petstore import PetNotFoundError

    class FakeClient:
        def __init__(self) -> None:
            pass

        def close(self) -> None:
            pass

        def find_by_id(self, external_id: int) -> PetPayload:
            raise PetNotFoundError("missing")

    with patch("apps.pets.views.PetstoreClient", FakeClient):
        response = Client().get(reverse("pets:search"), {"id": "999"})

    assert response.status_code == 404
    assert b"Pet" in response.content


@pytest.mark.django_db
def test_invalid_search_id_returns_validation_error() -> None:
    response = Client().get(reverse("pets:search"), {"id": "abc"})

    assert response.status_code == 200
    assert "Informe um ID v\u00e1lido" in response.content.decode("utf-8")


@pytest.mark.django_db
def test_catalog_remote_failure_returns_empty_catalog() -> None:
    from apps.pets.adapters.petstore import PetstoreError

    class FakeClient:
        def __init__(self) -> None:
            pass

        def close(self) -> None:
            pass

        def find_by_status(self, status: str) -> tuple[PetPayload, ...]:
            raise PetstoreError("unavailable")

    with patch("apps.pets.views.PetstoreClient", FakeClient):
        response = Client().get(reverse("pets:list"), {"status": "invalid"})

    assert response.status_code == 200
    assert b"Nenhum pet" in response.content


@pytest.mark.django_db
def test_detail_remote_validation_failure(pet_payload: PetPayload) -> None:
    from apps.pets.adapters.petstore import PetstoreValidationError

    class FakeClient:
        def __init__(self) -> None:
            pass

        def close(self) -> None:
            pass

        def find_by_id(self, external_id: int) -> PetPayload:
            raise PetstoreValidationError("invalid")

    with patch("apps.pets.views.PetstoreClient", FakeClient):
        response = Client().get(
            reverse("pets:detail", args=[12]),
            HTTP_HX_REQUEST="true",
        )

    assert response.status_code == 502


@pytest.mark.django_db
def test_detail_htmx_success(pet_payload: PetPayload) -> None:
    class FakeClient:
        def __init__(self) -> None:
            pass

        def close(self) -> None:
            pass

        def find_by_id(self, external_id: int) -> PetPayload:
            return pet_payload

    with patch("apps.pets.views.PetstoreClient", FakeClient):
        response = Client().get(
            reverse("pets:detail", args=[12]),
            HTTP_HX_REQUEST="true",
        )

    assert response.status_code == 200
    assert b"Luna" in response.content
