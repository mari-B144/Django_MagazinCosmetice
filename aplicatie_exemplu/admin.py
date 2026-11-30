from django.contrib import admin
from .models import Categorie, Brand, SpecificatieProdus, Produs, Contract, Eveniment, Departament, TipMesaj

admin.site.register(Categorie)
admin.site.register(Brand)
admin.site.register(SpecificatieProdus)
admin.site.register(Produs)
admin.site.register(Contract)
admin.site.register(Eveniment)
admin.site.register(Departament)


@admin.register(TipMesaj)
class TipMesajAdmin(admin.ModelAdmin):
    list_display = ("nume_tip", "zile_min_asteptare")
    filter_horizontal = ("departamente",)
