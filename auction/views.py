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

def elerhetoseg(request):
    return render(request, 'auction/elerhetoseg.html')

def mutargyak(request):

    # 🔍 Kereső mező
    keres = request.GET.get('keres', '')  

    queryset = Mutargy.objects.all().order_by('arveres_ideje')
    tipus = request.GET.get('tipus', '')  

    if keres:
        queryset = queryset.filter(megnevezes__icontains=keres)
    if tipus:
        queryset = queryset.filter(tipus=tipus)

    # LAPOZÁS
    paginator = Paginator(queryset, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'auction/mutargyak.html', {
        'page_obj': page_obj,
        'keres': keres,
        'tipus': tipus,
    })

@login_required(login_url='/login/')
def velemeny(request):
    if request.method == "POST":
        form = VelemenyForm(request.POST)

        print("POST érkezett:", request.POST)  # DEBUG

        if form.is_valid():
            print("FORM VALID")  # DEBUG
            velemeny = form.save(commit=False)
            velemeny.nev = request.user.username
            velemeny.email = request.user.email
            velemeny.save()
            return redirect("velemeny")
        else:
            print("FORM HIBÁS:", form.errors)  # DEBUG
    else:
        form = VelemenyForm()

    return render(request, "auction/velemeny.html", {"form": form})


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
            pwd = form.cleaned_data["password"]
            user.set_password(pwd)    # <-- HASH ELKÉSZÜL !!!
            user.save()

            messages.success(request, "Sikeres regisztráció! Most már bejelentkezhet.")
            return redirect('login')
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

def custom_404(request, exception):
    return render(request, "404.html", status=404)

def home(request):
    kiemeltek = Mutargy.objects.filter(kiemelt=True)[:5]  # max 5 kiemelt tétel
    return render(request, 'auction/home.html', {
        'kiemeltek': kiemeltek
    })
def munkatarsak(request):
    lista = Munkatars.objects.all()
    return render(request, 'auction/munkatarsak.html', {'munkatarsak': lista})
from django.contrib.auth.decorators import login_required
from .models import Licit  # ha más a neve, szólj

@login_required
def profil(request):
     # Ha admin felhasználó → automatikus átirányítás az admin felületre
    if request.user.is_staff or request.user.is_superuser:
        return redirect('/admin/')
    user = request.user

    # Felhasználó licitjei
    licitjei = Licit.objects.filter(felhasznalo=user).select_related('targy')

    # Ki vezet a liciteknél?
    eredmenyek = []
    for l in licitjei:
        highest = Licit.objects.filter(targy=l.targy).order_by('-osszeg').first()
        eredmenyek.append({
            'licit': l,
            'targy': l.targy,
            'en_vezetem': highest and highest.felhasznalo == user,
        })

    return render(request, "auction/profil.html", {
        "user": user,
        "eredmenyek": eredmenyek,
    })
