import logging

from django.core.paginator import Page
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from apps.pets.adapters.petstore import (
    PetNotFoundError,
    PetstoreClient,
    PetstoreError,
    PetstoreValidationError,
)
from apps.pets.selectors import paginate_pets, pet_catalog
from apps.pets.services import synchronize_pet

logger = logging.getLogger("pets.views")


def _render_template(
    request: HttpRequest, full_template: str, partial_template: str, context: dict
) -> HttpResponse:
    template = partial_template if getattr(request, "htmx", False) else full_template
    return render(request, template, context)


def pet_list(request: HttpRequest) -> HttpResponse:
    status = request.GET.get("status", "available")
    if status not in {"available", "pending", "sold"}:
        status = "available"

    client = PetstoreClient()
    try:
        payloads = client.find_by_status(status)
        for payload in payloads:
            synchronize_pet(payload)
    except PetstoreError as exc:
        logger.warning(
            "Unable to refresh pet catalog",
            extra={"status": status, "error_type": type(exc).__name__},
        )
    finally:
        client.close()

    page: Page = paginate_pets(pet_catalog(status=status), request.GET.get("page"))
    context = {
        "page": page,
        "status": status,
        "statuses": ("available", "pending", "sold"),
    }
    return _render_template(
        request,
        "pets/list.html",
        "pets/partials/_pet_list.html",
        context,
    )


def pet_search(request: HttpRequest) -> HttpResponse:
    raw_id = request.GET.get("id", "").strip()
    if not raw_id.isdigit():
        context = {"error": "Informe um ID válido."}
        return _render_template(
            request,
            "pets/search.html",
            "pets/partials/_pet_detail_error.html",
            context,
        )

    return pet_detail(request, int(raw_id))


def pet_detail(request: HttpRequest, external_id: int) -> HttpResponse:
    client = PetstoreClient()
    try:
        payload = client.find_by_id(external_id)
        pet = synchronize_pet(payload)
    except PetNotFoundError:
        context = {"error": "Pet não encontrado."}
        response = _render_template(
            request,
            "pets/detail.html",
            "pets/partials/_pet_detail_error.html",
            context,
        )
        response.status_code = 404
        return response
    except (PetstoreValidationError, PetstoreError):
        context = {"error": "Não foi possível consultar o pet no momento."}
        response = _render_template(
            request,
            "pets/detail.html",
            "pets/partials/_pet_detail_error.html",
            context,
        )
        response.status_code = 502
        return response
    finally:
        client.close()

    context = {"pet": pet}
    return _render_template(
        request,
        "pets/detail.html",
        "pets/partials/_pet_detail.html",
        context,
    )
