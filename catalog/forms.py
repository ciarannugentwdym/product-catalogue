from django import forms

from .models import Category, Tag


class ProductFilterForm(forms.Form):
    """Checks the search and filter values that arrive in the URL."""

    # The length limit stops an enormous search from crashing the database query.
    q = forms.CharField(label="Search descriptions", required=False, max_length=200)
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(), required=False, empty_label="All categories"
    )
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    match = forms.ChoiceField(
        label="Show products with",
        choices=[("any", "any ticked tag"), ("all", "every ticked tag")],
        required=False,
    )
