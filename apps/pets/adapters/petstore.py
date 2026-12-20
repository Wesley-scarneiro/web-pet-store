import logging
from collections.abc import Sequence

import httpx
from django.conf import settings

from apps.pets.adapters.models import CategoryPayload, PetPayload, TagPayload

logger = logging.getLogger("pets.petstore")


class PetstoreError(Exception):
    pass


class PetNotFoundError(PetstoreError):
    pass


class PetstoreValidationError(PetstoreError):
    pass


class PetstoreClient:
    def __init__(self, transport: httpx.BaseTransport | None = None) -> None:
        self.base_url = settings.PETSTORE_BASE_URL.rstrip("/")
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=httpx.Timeout(10.0),
            transport=transport,
        )

    def close(self) -> None:
        self._client.close()

    def find_by_status(self, status: str) -> Sequence[PetPayload]:
        response = self._get("/pet/findByStatus", params={"status": status})
        payload = response
        if not isinstance(payload, list):
            raise PetstoreValidationError("The Petstore response was not a list")
        return tuple(self._parse_pet(item) for item in payload)

    def find_by_id(self, external_id: int) -> PetPayload:
        if external_id < 1:
            raise PetstoreValidationError("Pet ID must be positive")
        response = self._get(f"/pet/{external_id}")
        if not isinstance(response, dict):
            raise PetstoreValidationError("The Petstore response was not an object")
        return self._parse_pet(response)

    def _get(self, path: str, params: dict[str, str] | None = None) -> object:
        try:
            response = self._client.get(path, params=params, headers={"Accept": "application/json"})
        except httpx.TimeoutException as exc:
            logger.exception("Petstore request timed out", extra={"petstore_path": path})
            raise PetstoreError("Petstore request timed out") from exc
        except httpx.HTTPError as exc:
            logger.exception("Petstore request failed", extra={"petstore_path": path})
            raise PetstoreError("Petstore request failed") from exc

        if response.status_code == 404:
            raise PetNotFoundError("Pet not found")
        if response.status_code >= 400:
            logger.error(
                "Petstore returned an error",
                extra={"petstore_path": path, "status_code": response.status_code},
            )
            raise PetstoreError("Petstore request failed")
        try:
            return response.json()
        except ValueError as exc:
            raise PetstoreValidationError("Petstore returned invalid JSON") from exc

    def _parse_pet(self, payload: object) -> PetPayload:
        if not isinstance(payload, dict):
            raise PetstoreValidationError("Pet payload must be an object")
        external_id = payload.get("id")
        name = payload.get("name")
        category = payload.get("category")
        status = payload.get("status")
        photo_urls = payload.get("photoUrls")
        tags = payload.get("tags", [])

        if not isinstance(external_id, int) or external_id < 1:
            raise PetstoreValidationError("Pet id is invalid")
        if not isinstance(name, str) or not name.strip() or len(name) > 100:
            raise PetstoreValidationError("Pet name is invalid")
        if not isinstance(category, dict):
            raise PetstoreValidationError("Pet category is invalid")
        category_name = category.get("name")
        if (
            not isinstance(category_name, str)
            or not category_name.strip()
            or len(category_name) > 100
        ):
            raise PetstoreValidationError("Pet category name is invalid")
        category_id = category.get("id")
        if category_id is not None and not isinstance(category_id, int):
            raise PetstoreValidationError("Pet category id is invalid")
        if status not in {"available", "pending", "sold"}:
            raise PetstoreValidationError("Pet status is invalid")
        if not isinstance(photo_urls, list) or not all(isinstance(url, str) for url in photo_urls):
            raise PetstoreValidationError("Pet photo URLs are invalid")
        if not isinstance(tags, list):
            raise PetstoreValidationError("Pet tags are invalid")

        tag_payloads: list[TagPayload] = []
        for tag in tags:
            if not isinstance(tag, dict):
                raise PetstoreValidationError("Pet tag is invalid")
            tag_name = tag.get("name")
            tag_id = tag.get("id")
            if not isinstance(tag_name, str) or not tag_name.strip() or len(tag_name) > 100:
                raise PetstoreValidationError("Pet tag name is invalid")
            if tag_id is not None and not isinstance(tag_id, int):
                raise PetstoreValidationError("Pet tag id is invalid")
            tag_payloads.append(TagPayload(tag_id, tag_name))

        return PetPayload(
            external_id=external_id,
            name=name.strip(),
            category=CategoryPayload(category_id, category_name.strip()),
            photo_urls=tuple(photo_urls),
            tags=tuple(tag_payloads),
            status=status,
        )
