from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

def home(request):
    return render(request, 'auction/home.html')



def mutargyak(request):
    return render(request, 'auction/mutargyak.html')

def elerhetoseg(request):
    return render(request, 'auction/elerhetoseg.html')

from .models import Mutargy

def mutargyak(request):
    lista = Mutargy.objects.all()
    return render(request, 'auction/mutargyak.html', {'mutargyak': lista})

from .forms import VelemenyForm
from .models import Velemeny

def velemeny(request):
    if request.method == 'POST':
        form = VelemenyForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'auction/velemeny_koszonjuk.html')
    else:
        form = VelemenyForm()

    velemenyek = Velemeny.objects.order_by('-kuldve')
    return render(request, 'auction/velemeny.html', {'form': form, 'velemenyek': velemenyek})

from .models import Munkatars

def munkatarsak(request):
    lista = Munkatars.objects.all()
    return render(request, 'auction/munkatarsak.html', {'munkatarsak': lista})
