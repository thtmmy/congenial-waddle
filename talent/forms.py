from django import forms
from .models import Category

class TalentFilterForm(forms.Form):
    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(is_active=True),
        required=False,
        empty_label="All Categories"
    )
    location = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Enter location...'}))
    min_price = forms.DecimalField(required=False, min_value=0, decimal_places=2, widget=forms.NumberInput(attrs={'placeholder': 'Min price'}))
    max_price = forms.DecimalField(required=False, min_value=0, decimal_places=2, widget=forms.NumberInput(attrs={'placeholder': 'Max price'}))
    is_available = forms.BooleanField(required=False, initial=True)
    is_featured = forms.BooleanField(required=False)