from django import forms
from .models import Velemeny
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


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


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control"}),
        label="Email cím"
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"class": "form-control"})
        self.fields["password1"].widget.attrs.update({"class": "form-control"})
        self.fields["password2"].widget.attrs.update({"class": "form-control"})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
