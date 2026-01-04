from django import forms
from .models import Booking, BookingMessage, Membership

class BookingForm(forms.ModelForm):
    event_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M']
    )
    
    class Meta:
        model = Booking
        fields = [
            'event_type', 
            'event_date', 
            'client_name',
            'email',
            'event_location', 
            'event_duration',
            'audience_size', 
            'additional_requirements'
        ]
        widgets = {
            'additional_requirements': forms.Textarea(attrs={'rows': 4}),
        }

class BookingMessageForm(forms.ModelForm):
    class Meta:
        model = BookingMessage
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Type your message here...'}),
        }

class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['status', 'quoted_price', 'final_price']


class Membership (forms.ModelForm):
    class Meta:
        model = Membership
        fields = '__all__'