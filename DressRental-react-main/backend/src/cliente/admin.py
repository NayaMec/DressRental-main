from django.contrib import admin
from .models import Cliente, PreferenciaCor


class PreferenciaCorInline(admin.TabularInline):
    model = PreferenciaCor
    fields = ('cor',)

# @admin.register(Pessoa)
# class PessoaAdmin(admin.ModelAdmin):
#    search_fields = ('nome',)
#    list_display = ('nome',)


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    search_fields = ('nome',)
    list_display = ('nome',)
    inlines = [
        PreferenciaCorInline,
    ]
