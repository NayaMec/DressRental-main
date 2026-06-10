from django.contrib import admin

from .models import Vendedora


@admin.register(Vendedora)
class VendedoraAdmin(admin.ModelAdmin):
    search_fields = ('nome',)
    list_display = ('nome', 'comissionavel', 'usuario', 'senha')
