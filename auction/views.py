# Create your views here.
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from .models import Mutargy, Velemeny, Munkatars, Licit
from .forms import LicitForm, VelemenyForm, RegisterForm


def home(request):
    return render(request, 'auction/home.html')

def mutargyak(request):
    return render(request, 'auction/mutargyak.html')

def elerhetoseg(request):
    return render(request, 'auction/elerhetoseg.html')

def mutargyak(request):

    # 🔍 Kereső mező
    keres = request.GET.get('keres', '')  

    # 🔽 Szűrő (típus)
    tipus_szuro = request.GET.get('tipus', '')

    queryset = Mutargy.objects.all().order_by('arveres_ideje')

    # Ha van keresőkifejezés → szűrünk névre
    if keres:
        queryset = queryset.filter(megnevezes__icontains=keres)

    # Ha van típus szűrés → szűrünk típusra
    if tipus_szuro:
        queryset = queryset.filter(tipus=tipus_szuro)

    # LAPOZÁS
    paginator = Paginator(queryset, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'auction/mutargyak.html', {
        'page_obj': page_obj,
        'keres': keres,
        'tipus_szuro': tipus_szuro,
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

                # 🔥 Licit mentése adatbázisba
                Licit.objects.create(
                    targy=targy,
                    felhasznalo=request.user,
                    osszeg=osszeg
                )

                # 🔥 Legmagasabb licit frissítése gyors megjelenítéshez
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

def start_auction(request, id):
    # Csak árverező csoport tagjai indíthatják
    if not request.user.groups.filter(name="arverezok").exists():
        return HttpResponse("Nincs jogosultságod az aukció indításához!", status=403)

    targy = Mutargy.objects.get(id=id)
    targy.aktiv_aukcio = True
    targy.save()

    return redirect('/mutargyak/')

@login_required
def stop_auction(request, id):
    # Csak árverező csoport tagjai zárhatják le
    if not request.user.groups.filter(name="arverezok").exists():
        return HttpResponse("Nincs jogosultságod az aukció lezárásához!", status=403)

    targy = Mutargy.objects.get(id=id)

    # Megkeressük a legmagasabb licitet
    utolso_licit = targy.licitek.order_by('-osszeg').first()

    if not utolso_licit:
        # nincs licit
        targy.aktiv_aukcio = False
        targy.nyertes = None
        targy.nyertes_licit = None
        targy.save()
        return redirect('/mutargyak/')

    # 🔥 Valódi nyertes mentése
    targy.nyertes = utolso_licit.felhasznalo
    targy.nyertes_licit = utolso_licit.osszeg
    targy.aktiv_aukcio = False
    targy.save()

    return redirect('/mutargyak/')


    # Ha volt licit, keressük meg a legmagasabb licitálót
    # (egyszerűsített megoldás – csak azt a USER-t írjuk be, aki a legutóbbi licitet adta)
    targy.aktiv_aukcio = False
    targy.nyertes = request.user      # helyettesítjük a következő lépésben licitálóra
    targy.nyertes_licit = targy.legmagasabb_licit
    targy.save()

    return redirect('/mutargyak/')
def custom_404(request, exception):
    return render(request, "404.html", status=404)

def home(request):
    kiemeltek = Mutargy.objects.filter(kiemelt=True)[:5]  # max 5 kiemelt tétel
    return render(request, 'auction/home.html', {
        'kiemeltek': kiemeltek
    })
