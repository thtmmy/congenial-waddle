from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, ClientProfile, TalentProfile

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

class ClientRegistrationForm(forms.ModelForm):
    class Meta:
        model = ClientProfile
        fields = ['company', 'industry', 'website']

class TalentRegistrationForm(forms.ModelForm):
    class Meta:
        model = TalentProfile
        fields = ['stage_name', 'category', 'bio', 'base_fee', 'location', 
                 'instagram', 'twitter', 'youtube']

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'profile_picture', 'bio']

class ClientProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = ClientProfile
        fields = ['company', 'industry', 'website']

class TalentProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = TalentProfile
        fields = ['stage_name', 'category', 'bio', 'base_fee', 'location', 'is_available',
                 'instagram', 'twitter', 'youtube']