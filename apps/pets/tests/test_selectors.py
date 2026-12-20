import pytest

from apps.pets.models import Category, Pet
from apps.pets.selectors import paginate_pets, pet_catalog


@pytest.mark.django_db
def test_catalog_selector_filters_status_and_supports_pagination() -> None:
    category = Category.objects.create(external_id=1, name="Dogs")
    Pet.objects.bulk_create(
        [
            Pet(
                external_id=index,
                name=f"Pet {index}",
                category=category,
                status="available" if index % 2 else "sold",
            )
            for index in range(1, 1002)
        ]
    )

    available = pet_catalog(status="available")
    page = paginate_pets(available, 1)

    assert available.count() == 501
    assert len(page.object_list) == 20
    assert page.paginator.count == 501
