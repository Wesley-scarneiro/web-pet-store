import logging

from django.core.paginator import Page, Paginator
from django.db.models import Prefetch, QuerySet

from apps.pets.models import Pet, PetPhoto

logger = logging.getLogger("pets.selectors")


def pet_catalog(status: str | None = None) -> QuerySet[Pet]:
    queryset = Pet.objects.select_related("category").prefetch_related(
        Prefetch("photos", queryset=PetPhoto.objects.order_by("position"))
    )
    if status:
        queryset = queryset.filter(status=status)
    logger.info(
        "Prepared pet catalog query",
        extra={"pet_status": status, "queryset_model": queryset.model.__name__},
    )
    return queryset


def paginate_pets(queryset: QuerySet[Pet], page_number: str | int | None) -> Page:
    return Paginator(queryset, 20).get_page(page_number)
