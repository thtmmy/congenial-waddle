from django import forms
from .models import Payment, PaymentMethod

class PaymentForm(forms.ModelForm):
    payment_method = forms.ModelChoiceField(
        queryset=PaymentMethod.objects.filter(is_active=True),
        empty_label=None
    )
    
    class Meta:
        model = Payment
        fields = ['payment_method', 'transaction_id', 'payer_name', 'payer_email', 'proof_file', 'proof_description']
        widgets = {
            'proof_description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe your payment proof...'}),
        }

class PaymentVerificationForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['status']