from django import forms
from django.core.exceptions import ValidationError
from models.models import Category, Webinar
class WebinarForm(forms.ModelForm):
    category = forms.CharField()
    class Meta:
        model = Webinar
        fields = ['name', 'description', 'title_image',"hosted_at","link",
                  "ticket_expiration","price",
                  "stock","category"]

    def clean_category(self):
        raw_ids = self.cleaned_data["category"]
        ids = [item.strip() for item in raw_ids.split(",") if item.strip()]

        if not ids or any(not item.isdigit() for item in ids):
            raise ValidationError("Choose valid categories.")

        found_ids = set(
            Category.objects.filter(id__in=ids).values_list("id", flat=True)
        )
        expected_ids = {int(item) for item in ids}

        if found_ids != expected_ids:
            raise ValidationError("One or more selected categories do not exist.")

        return ",".join(ids)