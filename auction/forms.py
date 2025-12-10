from django import forms
from .models import Velemeny
from django.contrib.auth.models import User


class VelemenyForm(forms.ModelForm):
    csillag = forms.ChoiceField(
        choices=[(i, f"{i} ⭐") for i in range(1, 6)],
        widget=forms.Select(attrs={"class": "form-select"})
    )

    class Meta:
        model = Velemeny
        fields = ["uzenet", "csillag"]
        widgets = {
            "uzenet": forms.Textarea(attrs={"class": "form-control"}),
        }


class LicitForm(forms.Form):
    osszeg = forms.IntegerField(
        label="Licit összege (Ft)",
        min_value=1,
        widget=forms.NumberInput(attrs={"class": "form-control"})
    )


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        label="Jelszó"
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        label="Jelszó ismét"
    )

    class Meta:
        model = User
        fields = ("username", "email")
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password")
        p2 = cleaned_data.get("password2")

        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("A két jelszó nem egyezik.")
        return cleaned_data
