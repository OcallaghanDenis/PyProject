from django.contrib import admin
from .models import Mutargy, Licit, Velemeny, Munkatars


@admin.register(Mutargy)
class MutargyAdmin(admin.ModelAdmin):
    list_display = (
        "megnevezes",
        "tipus",
        "indulo_ar",
        "arveres_ideje",
        "lezarva",
        "vevo",
        "leuto_ar",
    )
    list_filter = ("tipus", "lezarva")
    search_fields = ("megnevezes",)


@admin.register(Licit)
class LicitAdmin(admin.ModelAdmin):
    list_display = ('targy', 'felhasznalo', 'osszeg', 'idopont')
    list_filter = ('targy', 'felhasznalo')
    search_fields = ('targy__megnevezes', 'felhasznalo__username')


@admin.register(Velemeny)
class VelemenyAdmin(admin.ModelAdmin):
    list_display = ('nev', 'email', 'kuldve')
    search_fields = ('nev', 'email')


@admin.register(Munkatars)
class MunkatarsAdmin(admin.ModelAdmin):
    list_display = ('nev', 'beosztas')
    search_fields = ('nev', 'beosztas')
