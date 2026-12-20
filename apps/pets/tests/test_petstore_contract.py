import httpx
import pytest

from apps.pets.adapters.petstore import (
    PetNotFoundError,
    PetstoreClient,
    PetstoreError,
    PetstoreValidationError,
)


@pytest.mark.django_db
def test_find_by_status_contract() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["status"] == "available"
        return httpx.Response(
            200,
            json=[
                {
                    "id": 12,
                    "category": {"id": 3, "name": "Dogs"},
                    "name": "Luna",
                    "photoUrls": ["https://example.com/luna.jpg"],
                    "tags": [{"id": 1, "name": "friendly"}],
                    "status": "available",
                }
            ],
            request=request,
        )

    client = PetstoreClient(httpx.MockTransport(handler))
    payloads = client.find_by_status("available")
    client.close()

    assert payloads[0].external_id == 12
    assert payloads[0].category.name == "Dogs"
    assert payloads[0].photo_urls == ("https://example.com/luna.jpg",)


@pytest.mark.django_db
def test_find_by_status_normalizes_malformed_records() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=[
                {"id": 4, "name": "Incomplete", "photoUrls": [], "tags": [], "status": "available"},
                {
                    "id": 12,
                    "category": {"id": 3, "name": "Dogs"},
                    "name": "Luna",
                    "photoUrls": ["relative.jpg", "https://example.com/luna.jpg"],
                    "tags": [],
                    "status": "available",
                },
            ],
            request=request,
        )

    client = PetstoreClient(httpx.MockTransport(handler))
    payloads = client.find_by_status("available")
    client.close()

    assert len(payloads) == 2
    assert payloads[0].external_id == 4
    assert payloads[0].name == "Incomplete"
    assert payloads[0].category.name == ""
    assert payloads[1].external_id == 12
    assert payloads[1].photo_urls == ("https://example.com/luna.jpg",)


@pytest.mark.django_db
def test_find_by_id_contract() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "id": 12,
                "category": {"id": 3, "name": "Dogs"},
                "name": "Luna",
                "photoUrls": [],
                "tags": [],
                "status": "available",
            },
            request=request,
        )

    client = PetstoreClient(httpx.MockTransport(handler))
    payload = client.find_by_id(12)
    client.close()

    assert payload.name == "Luna"


@pytest.mark.django_db
def test_parse_signed_external_ids() -> None:
    client = PetstoreClient()
    payload = client._parse_pet(
        {
            "id": 12,
            "category": {"id": -80998525, "name": "Dogs"},
            "name": "Luna",
            "photoUrls": [],
            "tags": [{"id": -58645271, "name": "friendly"}],
            "status": "sold",
        }
    )
    client.close()

    assert payload.category.external_id == -80998525
    assert payload.tags[0].external_id == -58645271


@pytest.mark.django_db
def test_find_by_id_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"message": "not found"}, request=request)

    client = PetstoreClient(httpx.MockTransport(handler))
    with pytest.raises(PetNotFoundError):
        client.find_by_id(999)
    client.close()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payload",
    [
        "not-a-list",
        [],
        [{"id": 0, "name": "Pet"}],
    ],
)
def test_find_by_status_validation(payload: object) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload, request=request)

    client = PetstoreClient(httpx.MockTransport(handler))
    if payload == []:
        assert client.find_by_status("available") == ()
    elif isinstance(payload, list):
        normalized = client.find_by_status("available")
        assert len(normalized) == 1
        assert normalized[0].external_id is None
        assert normalized[0].category.name == ""
    else:
        with pytest.raises(PetstoreValidationError):
            client.find_by_status("available")
    client.close()


@pytest.mark.django_db
def test_find_by_id_rejects_non_positive_id() -> None:
    client = PetstoreClient()
    with pytest.raises(PetstoreValidationError):
        client.find_by_id(0)
    client.close()


@pytest.mark.django_db
def test_find_by_id_rejects_non_object_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[], request=request)

    client = PetstoreClient(httpx.MockTransport(handler))
    with pytest.raises(PetstoreValidationError):
        client.find_by_id(12)
    client.close()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "exception",
    [
        httpx.TimeoutException("timeout"),
        httpx.ConnectError("connect"),
    ],
)
def test_http_transport_errors(exception: Exception) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise exception

    client = PetstoreClient(httpx.MockTransport(handler))
    with pytest.raises(PetstoreError):
        client.find_by_id(12)
    client.close()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "status_code,content",
    [
        (500, b'{"error": "failure"}'),
        (200, b"not-json"),
    ],
)
def test_http_status_and_json_errors(status_code: int, content: bytes) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, content=content, request=request)

    client = PetstoreClient(httpx.MockTransport(handler))
    with pytest.raises(PetstoreError):
        client.find_by_id(12)
    client.close()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payload",
    [
        "not-an-object",
        {"id": 0, "name": "Luna"},
        {"id": 12, "name": " ", "category": {"id": 1, "name": "Dogs"}},
        {"id": 12, "name": "Luna", "category": "Dogs"},
        {"id": 12, "name": "Luna", "category": {"id": 1, "name": " "}},
        {"id": 12, "name": "Luna", "category": {"id": "1", "name": "Dogs"}},
        {"id": 12, "name": "Luna", "category": {"id": 1, "name": "Dogs"}, "status": "unknown"},
        {
            "id": 12,
            "name": "Luna",
            "category": {"id": 1, "name": "Dogs"},
            "status": "available",
            "photoUrls": "url",
        },
        {
            "id": 12,
            "name": "Luna",
            "category": {"id": 1, "name": "Dogs"},
            "status": "available",
            "photoUrls": [],
            "tags": "tag",
        },
        {
            "id": 12,
            "name": "Luna",
            "category": {"id": 1, "name": "Dogs"},
            "status": "available",
            "photoUrls": [],
            "tags": ["tag"],
        },
        {
            "id": 12,
            "name": "Luna",
            "category": {"id": 1, "name": "Dogs"},
            "status": "available",
            "photoUrls": [],
            "tags": [{"id": 1, "name": ""}],
        },
        {
            "id": 12,
            "name": "Luna",
            "category": {"id": 1, "name": "Dogs"},
            "status": "available",
            "photoUrls": [],
            "tags": [{"id": "1", "name": "friendly"}],
        },
    ],
)
def test_parse_pet_normalization(payload: object) -> None:
    client = PetstoreClient()
    normalized = client._parse_pet(payload)
    assert normalized.external_id is None or isinstance(normalized.external_id, int)
    assert isinstance(normalized.name, str)
    assert isinstance(normalized.category.name, str)
    assert isinstance(normalized.status, str)
    client.close()
