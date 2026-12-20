from dataclasses import dataclass


@dataclass(frozen=True)
class CategoryPayload:
    external_id: int | None
    name: str


@dataclass(frozen=True)
class TagPayload:
    external_id: int | None
    name: str


@dataclass(frozen=True)
class PetPayload:
    external_id: int | None
    name: str
    category: CategoryPayload
    photo_urls: tuple[str, ...]
    tags: tuple[TagPayload, ...]
    status: str
