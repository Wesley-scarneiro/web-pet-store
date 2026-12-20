from django.db import models
from django.db.models import Index


class Category(models.Model):
    external_id = models.BigIntegerField(unique=True, null=True)
    name = models.CharField(max_length=100, blank=True)

    def __str__(self) -> str:
        return self.name


class Pet(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        PENDING = "pending", "Pending"
        SOLD = "sold", "Sold"

    external_id = models.DecimalField(max_digits=20, decimal_places=0, unique=True, null=True)
    name = models.CharField(max_length=100, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="pets")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        blank=True,
    )
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)
        indexes = [
            Index(fields=("status",), name="pet_status_idx"),
            Index(fields=("status", "name"), name="pet_status_name_idx"),
        ]

    def __str__(self) -> str:
        return self.name


class PetPhoto(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="photos")
    url = models.URLField()
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("position",)
        indexes = [Index(fields=("pet", "position"), name="pet_photo_order_idx")]


class PetTag(models.Model):
    external_id = models.BigIntegerField(null=True)
    name = models.CharField(max_length=100, blank=True)
    pets = models.ManyToManyField(Pet, related_name="tags")

    class Meta:
        unique_together = ("external_id", "name")
