from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView
from django.db.models import Count

from .forms import LicitForm, RegisterForm, VelemenyForm
from .models import Licit, Munkatars, Mutargy, Velemeny


def is_arverező(user):
    """Helper a jogosultság ellenőrzésére."""
    return user.is_authenticated and (user.is_staff or user.groups.filter(name="arverezok").exists())


class MutargyListView(ListView):
    model = Mutargy
    template_name = "auction/mutargyak.html"
    context_object_name = "mutargyak"
    paginate_by = 6

    def get_queryset(self):
        queryset = Mutargy.objects.all().order_by("arveres_ideje")
        keres = self.request.GET.get("keres", "")
        tipus = self.request.GET.get("tipus", "")
        if keres:
            queryset = queryset.filter(megnevezes__icontains=keres)
        if tipus:
            queryset = queryset.filter(tipus=tipus)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["keres"] = self.request.GET.get("keres", "")
        context["tipus"] = self.request.GET.get("tipus", "")
        return context


def home(request):
    kiemeltek = Mutargy.objects.filter(kiemelt=True)[:5]
    return render(request, "auction/home.html", {"kiemeltek": kiemeltek})


def elerhetoseg(request):
    return render(request, "auction/elerhetoseg.html")


@login_required(login_url="login")
def velemeny(request):
    if request.method == "POST":
        form = VelemenyForm(request.POST)
        if form.is_valid():
            velemeny = form.save(commit=False)
            velemeny.nev = request.user.username
            velemeny.email = request.user.email or "ismeretlen@bid.hu"
            velemeny.save()
            messages.success(request, "Köszönjük a visszajelzést!")
            return redirect("velemeny")
    else:
        form = VelemenyForm()

    velemenyek = Velemeny.objects.order_by("-kuldve")
    return render(request, "auction/velemeny.html", {"form": form, "velemenyek": velemenyek})


def munkatarsak(request):
    lista = Munkatars.objects.all()
    return render(request, "auction/munkatarsak.html", {"munkatarsak": lista})


@login_required(login_url="login")
def licitalas(request, mutargy_id):
    targy = get_object_or_404(Mutargy, pk=mutargy_id)
    licitek = targy.licitek.select_related("felhasznalo").order_by("-osszeg", "-idopont")
    aktualis_licit = licitek.first().osszeg if licitek else targy.indulo_ar

    if request.method == "POST":
        form = LicitForm(request.POST)
        if targy.lezarva or not targy.arveres_folyamatban:
            messages.error(request, "A licitálás ehhez a tárgyhoz nem aktív.")
            return redirect("mutargyak")
        if form.is_valid():
            osszeg = form.cleaned_data["osszeg"]
            minimum = targy.legmagasabb_licit or targy.indulo_ar
            if osszeg > minimum:
                Licit.objects.create(targy=targy, felhasznalo=request.user, osszeg=osszeg)
                targy.legmagasabb_licit = osszeg
                targy.save(update_fields=["legmagasabb_licit"])
                messages.success(request, "Sikeres licit!")
                return redirect("licitalas", mutargy_id=targy.id)
            form.add_error("osszeg", f"A licitnek nagyobbnak kell lennie mint {minimum} Ft.")
    else:
        form = LicitForm()

    return render(
        request,
        "auction/licit.html",
        {
            "targy": targy,
            "form": form,
            "licitek": licitek,
            "aktualis_licit": aktualis_licit,
        },
    )


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Sikeres regisztráció! Üdvözlünk az aukciós házban.")
            return redirect("mutargyak")
    else:
        form = RegisterForm()
    return render(request, "auction/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "Sikeres bejelentkezés!")
            return redirect("mutargyak")
        messages.error(request, "Hibás felhasználónév vagy jelszó.")
    return render(request, "auction/login.html")


@login_required(login_url="login")
def logout_view(request):
    logout(request)
    messages.info(request, "Sikeresen kijelentkeztél.")
    return redirect("mutargyak")


@login_required(login_url="login")
def arverezoi_panel(request):
    if not is_arverező(request.user):
        return HttpResponseForbidden("Nincs jogosultságod az árverezői felülethez.")
    keres = request.GET.get("keres", "")
    tipus = request.GET.get("tipus", "")
    mutargyak = Mutargy.objects.all()
    if keres:
        mutargyak = mutargyak.filter(megnevezes__icontains=keres)
    if tipus:
        mutargyak = mutargyak.filter(tipus=tipus)
    mutargyak = mutargyak.annotate(licit_db=Count("licitek")).order_by("-arveres_ideje")
    return render(
        request,
        "auction/arverezoi_panel.html",
        {"mutargyak": mutargyak, "keres": keres, "tipus": tipus},
    )


@login_required(login_url="login")
def start_auction(request, mutargy_id):
    if not is_arverező(request.user):
        return HttpResponseForbidden("Nincs jogosultságod az aukció indításához.")
    if request.method != "POST":
        return redirect("arverezoi_panel")
    targy = get_object_or_404(Mutargy, pk=mutargy_id)
    targy.arveres_folyamatban = True
    targy.lezarva = False
    targy.vevo = None
    targy.leuto_ar = None
    targy.save(update_fields=["arveres_folyamatban", "lezarva", "vevo", "leuto_ar"])
    messages.success(request, f"A(z) {targy.megnevezes} aukciója elindult.")
    return redirect("arverezoi_panel")


@login_required(login_url="login")
def close_auction(request, mutargy_id):
    if not is_arverező(request.user):
        return HttpResponseForbidden("Nincs jogosultságod az aukció lezárásához.")
    if request.method != "POST":
        return redirect("arverezoi_panel")
    targy = get_object_or_404(Mutargy, pk=mutargy_id)
    max_licit = targy.licitek.order_by("-osszeg", "-idopont").first()
    targy.arveres_folyamatban = False
    targy.lezarva = True
    if max_licit:
        targy.vevo = max_licit.felhasznalo
        targy.leuto_ar = max_licit.osszeg
        targy.legmagasabb_licit = max_licit.osszeg
        uzenet = f"A tárgy vevője: {max_licit.felhasznalo.username}."
    else:
        targy.vevo = None
        targy.leuto_ar = None
        targy.legmagasabb_licit = 0
        uzenet = "A tárgy nem kelt el."
    targy.save(update_fields=["arveres_folyamatban", "lezarva", "vevo", "leuto_ar", "legmagasabb_licit"])
    messages.info(request, uzenet)
    return redirect("arverezoi_panel")


@login_required(login_url="login")
def profil(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect("/admin/")
    licitjei = Licit.objects.filter(felhasznalo=request.user).select_related("targy")
    eredmenyek = []
    for licit in licitjei:
        highest = licit.targy.licitek.order_by("-osszeg").first()
        if licit.targy.lezarva:
            status = "lezarva"
        elif licit.targy.arveres_folyamatban:
            status = "fut"
        else:
            status = "varakozik"
        eredmenyek.append(
            {
                "licit": licit,
                "targy": licit.targy,
                "en_vezetem": highest and highest.felhasznalo == request.user,
                "status": status,
                "aktualis_licit": highest.osszeg if highest else licit.targy.indulo_ar,
            }
        )
    nyert_targyak = Mutargy.objects.filter(vevo=request.user, lezarva=True)
    return render(
        request,
        "auction/profil.html",
        {
            "eredmenyek": eredmenyek,
            "nyert_targyak": nyert_targyak,
            "user": request.user,
        },
    )


def custom_404(request, exception):
    return render(request, "auction/404.html", status=404)
