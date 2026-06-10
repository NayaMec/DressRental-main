from django.contrib import admin
from nested_inline.admin import NestedModelAdmin
from .models import Anunciante


@admin.register(Anunciante)
class AnuncianteAdmin(NestedModelAdmin):
    search_fields = ('nome', 'numero')
    list_display = ('nome', 'numero', 'ativo')
    list_filter = ('ativo',)
