from django import forms
from .models import Review
from django.utils import timezone
from datetime import timedelta


class HotelSearchForm(forms.Form):
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Where are you going?',
            'class': 'form-control search-input',
            'autocomplete': 'off',
        })
    )
    checkin = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    checkout = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    guests = forms.IntegerField(
        min_value=1, max_value=20, initial=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 20})
    )
    rooms = forms.IntegerField(
        min_value=1, max_value=10, initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10})
    )


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'title', 'body', 'pros', 'cons')
        widgets = {
            'rating': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'max': 10, 'step': 0.5
            }),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Summary of your stay'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell us about your experience...'}),
            'pros': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'What did you love?'}),
            'cons': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'What could be improved?'}),
        }
