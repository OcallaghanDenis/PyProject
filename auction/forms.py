from django import forms
from .models import Velemeny

class VelemenyForm(forms.ModelForm):
    class Meta:
        model = Velemeny
        fields = ['nev', 'email', 'uzenet']
        widgets = {
            'nev': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'uzenet': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
class LicitForm(forms.Form):
    osszeg = forms.IntegerField(
        label="Licit összege (Ft)",
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
from django import forms
from django.contrib.auth.models import User

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Jelszó")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Jelszó ismét")

    class Meta:
        model = User
        fields = ('username', 'email')

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password2')

        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("A két jelszó nem egyezik.")
        return cleaned_data
