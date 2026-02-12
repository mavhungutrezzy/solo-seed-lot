from hashlib import sha256

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse


class SeedLot(models.Model):
    """Single saved seed batch for a solo gardener."""

    class SeedType(models.TextChoices):
        VEGETABLE = "vegetable", "Vegetable"
        FRUIT = "fruit", "Fruit"
        HERB = "herb", "Herb"
        FLOWER = "flower", "Flower"

    class Source(models.TextChoices):
        SELF_SAVED = "self_saved", "Self-saved"
        PURCHASED = "purchased", "Purchased"
        GIFTED = "gifted", "Gifted"

    class Season(models.TextChoices):
        JANUARY = "january", "January"
        FEBRUARY = "february", "February"
        MARCH = "march", "March"
        APRIL = "april", "April"
        MAY = "may", "May"
        JUNE = "june", "June"
        JULY = "july", "July"
        AUGUST = "august", "August"
        SEPTEMBER = "september", "September"
        OCTOBER = "october", "October"
        NOVEMBER = "november", "November"
        DECEMBER = "december", "December"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seed_lots",
    )
    name = models.CharField(max_length=150)
    seed_type = models.CharField(max_length=20, choices=SeedType.choices)
    quantity = models.PositiveIntegerField()
    collection_date = models.DateField()
    source = models.CharField(max_length=20, choices=Source.choices)
    storage_location = models.CharField(max_length=120)
    treatment = models.CharField(max_length=200, blank=True)
    germination_notes = models.TextField(blank=True)
    sowing_months = models.CharField(
        max_length=120,
        help_text="Comma-separated months, e.g. March, April",
        blank=True,
    )
    season = models.CharField(max_length=20, choices=Season.choices)
    qr_code = models.FileField(upload_to="seed_qr_codes/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("owner", "name", "collection_date")

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("seedlots:seedlot_detail", kwargs={"pk": self.pk})

    def _build_qr_payload(self):
        return (
            f"Seed Lot: {self.name}\n"
            f"Type: {self.get_seed_type_display()}\n"
            f"Season: {self.get_season_display()}\n"
            f"Qty: {self.quantity}\n"
            f"Stored: {self.storage_location}"
        )

    def _build_qr_svg(self):
        """Create a tiny QR-like SVG fingerprint without external dependencies."""
        digest = sha256(self._build_qr_payload().encode("utf-8")).hexdigest()
        bits = bin(int(digest, 16))[2:].zfill(256)

        cell = 8
        size = 21
        margin = 4
        view = (size + margin * 2) * cell
        rects = []

        for y in range(size):
            for x in range(size):
                idx = (y * size + x) % len(bits)
                if bits[idx] == "1":
                    rects.append(
                        f'<rect x="{(x + margin) * cell}" y="{(y + margin) * cell}" width="{cell}" height="{cell}" fill="#000"/>'
                    )

        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{view}" height="{view}" viewBox="0 0 {view} {view}">'
            f'<rect width="{view}" height="{view}" fill="#fff"/>{"".join(rects)}</svg>'
        )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        file_name = f"seedlot-{self.pk}.svg"
        svg = self._build_qr_svg()
        self.qr_code.save(file_name, ContentFile(svg.encode("utf-8")), save=False)
        super().save(update_fields=["qr_code", "updated_at"])
