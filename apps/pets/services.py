import logging

from django.db import transaction

from apps.pets.adapters.models import PetPayload
from apps.pets.models import Category, Pet, PetPhoto, PetTag

logger = logging.getLogger("pets.service")


@transaction.atomic
def synchronize_pet(payload: PetPayload) -> Pet:
    category_external_id = payload.category.external_id
    if category_external_id is not None:
        category, _ = Category.objects.update_or_create(
            external_id=category_external_id,
            defaults={"name": payload.category.name},
        )
    else:
        category, _ = Category.objects.get_or_create(
            external_id=None,
            name=payload.category.name,
        )

    pet_defaults = {
        "name": payload.name,
        "category": category,
        "status": payload.status,
    }
    if payload.external_id is not None:
        pet, _ = Pet.objects.update_or_create(
            external_id=payload.external_id,
            defaults=pet_defaults,
        )
    else:
        pet, _ = Pet.objects.update_or_create(
            name=payload.name,
            category=category,
            status=payload.status,
            defaults=pet_defaults,
        )

    pet.photos.all().delete()
    PetPhoto.objects.bulk_create(
        [
            PetPhoto(pet=pet, url=url, position=position)
            for position, url in enumerate(payload.photo_urls)
        ]
    )

    pet.tags.clear()
    for tag_payload in payload.tags:
        if tag_payload.external_id is not None:
            tag, _ = PetTag.objects.update_or_create(
                external_id=tag_payload.external_id,
                name=tag_payload.name,
                defaults={"name": tag_payload.name},
            )
        else:
            tag, _ = PetTag.objects.get_or_create(
                external_id=0,
                name=tag_payload.name,
            )
        pet.tags.add(tag)

    logger.info(
        "Synchronized pet",
        extra={"pet_external_id": pet.external_id, "pet_status": pet.status},
    )
    return pet
