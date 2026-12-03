
from django import forms

from .models import Movie


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = [
            "title",
            "description",
            "release_year",
            "category",
            "age_rating",
            "cast",
            "featured_image",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={"placeholder": "Enter movie title"}
            ),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Write a short movie summary...",
                    "rows": 5,
                }
            ),
            "release_year": forms.NumberInput(
                attrs={"placeholder": "e.g. 2024"}
            ),
            "cast": forms.CheckboxSelectMultiple(),
            "featured_image": forms.FileInput(
                attrs={"accept": "image/*"}
            ),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if len(title) < 2:
            raise forms.ValidationError(
                "Movie title must contain at least 2 characters."
            )

        return title
