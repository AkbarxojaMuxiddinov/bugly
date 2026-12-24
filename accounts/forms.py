from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import RecoveryEmail


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(max_length=254)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if RecoveryEmail.objects.filter(address=email).exists():
            raise forms.ValidationError("Bu email band.", code="unique")
        return email


class RecoveryForm(forms.Form):
    email = forms.EmailField(max_length=254)
