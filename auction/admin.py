from django.contrib import admin
from .models import Mutargy, Velemeny, Munkatars

class MutargyAdmin(admin.ModelAdmin):
    list_display = ('megnevezes', 'tipus', 'indulo_ar', 'arveres_ideje')
    search_fields = ('megnevezes',)

admin.site.register(Mutargy, MutargyAdmin)
admin.site.register(Velemeny)
admin.site.register(Munkatars)