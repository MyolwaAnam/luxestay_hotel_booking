from django import forms
from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            'guest_first_name', 'guest_last_name', 'guest_email', 'guest_phone',
            'checkin_date', 'checkout_date', 'num_guests', 'num_rooms', 'special_requests'
        ]
        widgets = {
            'checkin_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'checkout_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'special_requests': forms.Textarea(attrs={'rows': 3, 'class': 'form-control',
                                                       'placeholder': 'Any special requirements or preferences?'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.hotel = kwargs.pop('hotel', None)
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if not field.widget.attrs.get('class'):
                field.widget.attrs['class'] = 'form-control'
        if self.user:
            self.fields['guest_first_name'].initial = self.user.first_name
            self.fields['guest_last_name'].initial = self.user.last_name
            self.fields['guest_email'].initial = self.user.email
            self.fields['guest_phone'].initial = self.user.phone

    def clean(self):
        cleaned_data = super().clean()
        checkin = cleaned_data.get('checkin_date')
        checkout = cleaned_data.get('checkout_date')
        if checkin and checkout:
            if checkout <= checkin:
                raise forms.ValidationError('Check-out must be after check-in.')
            from django.utils import timezone
            if checkin < timezone.now().date():
                raise forms.ValidationError('Check-in cannot be in the past.')
        return cleaned_data
