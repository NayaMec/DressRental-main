from django.contrib import admin

from .models import Lavanderia, EmpresaLavanderia


@admin.register(Lavanderia)
class LavanderiaAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'empresa',
                    'data_inicio', 'data_fim', 'status')
    list_filter = ('status',)
    search_fields = ('item__referencia', 'item__descricao')
    # inlines = [
    #    AluguelItemLavanderiaInline,
    # ]


@admin.register(EmpresaLavanderia)
class EmpresaLavanderiaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome', )
    search_fields = ('nome',)
