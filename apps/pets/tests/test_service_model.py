import pytest

from apps.pets.adapters.models import CategoryPayload, PetPayload, TagPayload
from apps.pets.services import synchronize_pet


@pytest.mark.django_db
def test_synchronize_pet_with_category_without_id_and_tags() -> None:
    payload = PetPayload(
        external_id=44,
        name="Milo",
        category=CategoryPayload(external_id=None, name="Cats"),
        photo_urls=("https://example.com/milo.jpg",),
        tags=(
            TagPayload(external_id=7, name="calm"),
            TagPayload(external_id=None, name="indoor"),
        ),
        status="pending",
    )

    pet = synchronize_pet(payload)

    assert pet.name == "Milo"
    assert pet.category.name == "Cats"
    assert pet.photos.count() == 1
    assert pet.tags.count() == 2
    assert str(pet) == "Milo"
    assert str(pet.category) == "Cats"
    assert synchronize_pet(payload).external_id == 44


@pytest.mark.django_db
def test_synchronize_pet_without_external_id() -> None:
    payload = PetPayload(
        external_id=None,
        name="",
        category=CategoryPayload(external_id=None, name=""),
        photo_urls=(),
        tags=(),
        status="available",
    )

    pet = synchronize_pet(payload)

    assert pet.external_id is None
    assert pet.name == ""
    assert pet.category.name == ""
