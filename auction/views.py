# Create your views here.
from django.shortcuts import render, redirect
from .models import Mutargy
from .forms import LicitForm
from django.shortcuts import render
from .models import Mutargy
from .forms import VelemenyForm
from .models import Velemeny
from django.contrib.auth.decorators import login_required
from .models import Munkatars
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import RegisterForm
from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator

def home(request):
    return render(request, 'auction/home.html')

def mutargyak(request):
    return render(request, 'auction/mutargyak.html')

def elerhetoseg(request):
    return render(request, 'auction/elerhetoseg.html')

def mutargyak(request):
    queryset = Mutargy.objects.all().order_by('arveres_ideje')

    paginator = Paginator(queryset, 6)  # 6 tárgy / oldal, nyugodtan átírhatod
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'auction/mutargyak.html', {
        'page_obj': page_obj,
    })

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

def munkatarsak(request):
    lista = Munkatars.objects.all()
    return render(request, 'auction/munkatarsak.html', {'munkatarsak': lista})

@login_required(login_url='/login/')
def licit(request, id):
    targy = Mutargy.objects.get(id=id)
    uzenet = ""

    if request.method == 'POST':
        form = LicitForm(request.POST)
        if form.is_valid():
            osszeg = form.cleaned_data['osszeg']

            # Licit ellenőrzés
            if osszeg > targy.legmagasabb_licit and osszeg >= targy.indulo_ar:
                targy.legmagasabb_licit = osszeg
                targy.save()
                uzenet = "Sikeres licit!"
            else:
                uzenet = "A licitnek magasabbnak kell lennie, mint a jelenlegi ajánlat."
    else:
        form = LicitForm()

    return render(request, 'auction/licit.html', {
        'targy': targy,
        'form': form,
        'uzenet': uzenet,
    })

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            pwd = form.cleaned_data['password']
            user.set_password(pwd)  # jelszó titkosítása
            user.save()
            messages.success(request, "Sikeres regisztráció! Most már bejelentkezhet.")
            return redirect('login')  # ezt majd elkészítjük
    else:
        form = RegisterForm()

    return render(request, 'auction/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Sikeres bejelentkezés!")
            return redirect('/')  # főoldal
        else:
            messages.error(request, "Hibás felhasználónév vagy jelszó.")

    return render(request, 'auction/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, "Sikeresen kijelentkeztél.")
    return redirect('/')
