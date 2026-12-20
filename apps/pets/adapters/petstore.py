import logging
from collections.abc import Sequence
from urllib.parse import urlsplit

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
        return tuple(self._parse_pet(item, default_status=status) for item in payload)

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

    def _parse_pet(self, payload: object, default_status: str | None = None) -> PetPayload:
        if not isinstance(payload, dict):
            return PetPayload(
                external_id=None,
                name="",
                category=CategoryPayload(None, ""),
                photo_urls=(),
                tags=(),
                status=default_status or "",
            )
        external_id = payload.get("id")
        name = payload.get("name")
        category = payload.get("category")
        status = payload.get("status")
        photo_urls = payload.get("photoUrls")
        tags = payload.get("tags", [])

        normalized_external_id = (
            external_id
            if isinstance(external_id, int) and 1 <= external_id <= 18446744073709551615
            else None
        )
        normalized_name = name.strip()[:100] if isinstance(name, str) else ""

        if isinstance(category, dict):
            category_name = category.get("name")
            category_id = category.get("id")
            normalized_category_name = (
                category_name.strip()[:100] if isinstance(category_name, str) else ""
            )
            normalized_category_id = (
                category_id
                if isinstance(category_id, int) and -(2**63) <= category_id < 2**63
                else None
            )
        else:
            normalized_category_name = ""
            normalized_category_id = None

        normalized_status = (
            status if status in {"available", "pending", "sold"} else (default_status or "")
        )
        normalized_photo_urls = photo_urls if isinstance(photo_urls, list) else []
        normalized_tags = tags if isinstance(tags, list) else []

        tag_payloads: list[TagPayload] = []
        for tag in normalized_tags:
            if not isinstance(tag, dict):
                tag_payloads.append(TagPayload(None, ""))
                continue
            tag_name = tag.get("name")
            tag_id = tag.get("id")
            normalized_tag_name = tag_name.strip()[:100] if isinstance(tag_name, str) else ""
            normalized_tag_id = (
                tag_id if isinstance(tag_id, int) and -(2**63) <= tag_id < 2**63 else None
            )
            tag_payloads.append(TagPayload(normalized_tag_id, normalized_tag_name))

        valid_photo_urls = tuple(
            url
            for url in normalized_photo_urls
            if isinstance(url, str)
            and url.startswith(("http://", "https://"))
            and bool(urlsplit(url).netloc)
        )

        return PetPayload(
            external_id=normalized_external_id,
            name=normalized_name,
            category=CategoryPayload(
                normalized_category_id,
                normalized_category_name,
            ),
            photo_urls=valid_photo_urls,
            tags=tuple(tag_payloads),
            status=normalized_status,
        )
