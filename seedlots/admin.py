from django.contrib import admin

from .models import SeedLot


@admin.register(SeedLot)
class SeedLotAdmin(admin.ModelAdmin):
    list_display = ("name", "seed_type", "season", "quantity", "storage_location")
    list_filter = ("seed_type", "season", "source")
    search_fields = ("name", "storage_location", "germination_notes")
