from django.contrib import admin
from .models import Mutargy, Licit, Velemeny, Munkatars


@admin.register(Mutargy)
class MutargyAdmin(admin.ModelAdmin):
    list_display = (
        'megnevezes',
        'tipus',
        'indulo_ar_euro',
        'legmagasabb_licit_euro',
        'aktiv_aukcio',
        'nyertes',
        'nyertes_licit_euro',
    )
    list_filter = ('tipus', 'aktiv_aukcio')
    search_fields = ('megnevezes',)

    # Szép euró formázó
    def format_euro(self, value):
        if value is None:
            return "-"
        return f"{value:,.0f} €".replace(",", " ")

    def indulo_ar_euro(self, obj):
        return self.format_euro(obj.indulo_ar)
    indulo_ar_euro.short_description = "Induló ár (€)"

    def legmagasabb_licit_euro(self, obj):
        return self.format_euro(obj.legmagasabb_licit)
    legmagasabb_licit_euro.short_description = "Legmagasabb licit (€)"

    def nyertes_licit_euro(self, obj):
        return self.format_euro(obj.nyertes_licit)
    nyertes_licit_euro.short_description = "Nyertes licit (€)"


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
