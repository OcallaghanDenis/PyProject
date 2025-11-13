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
