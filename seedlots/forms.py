from django import forms

from .models import SeedLot


class SeedLotForm(forms.ModelForm):
    """Centralized form customizations for consistent UX."""

    class Meta:
        model = SeedLot
        exclude = ("owner", "qr_code", "created_at", "updated_at")
        widgets = {
            "collection_date": forms.DateInput(attrs={"type": "date"}),
            "germination_notes": forms.Textarea(attrs={"rows": 3}),
            "treatment": forms.TextInput(
                attrs={"placeholder": "Optional: cold stratified 2 weeks"}
            ),
            "sowing_months": forms.TextInput(
                attrs={"placeholder": "March, April"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
