from django.contrib import admin

from apps.pets.models import Category, Pet, PetPhoto, PetTag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "external_id")


class PetPhotoInline(admin.TabularInline):
    model = PetPhoto
    extra = 0


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "status", "external_id")
    list_filter = ("status", "category")
    search_fields = ("name",)
    inlines = (PetPhotoInline,)


@admin.register(PetTag)
class PetTagAdmin(admin.ModelAdmin):
    list_display = ("name", "external_id")
