from django.contrib import admin
from nested_inline.admin import NestedStackedInline, NestedModelAdmin

from pagamento.models import PagamentoCliente, PagamentoAnunciante
from .models import Aluguel, AluguelItem, AluguelItemLavanderia
#from .models import EmpresaLavanderia, Lavanderia, AluguelItemLavanderia


class AluguelItemLavanderiaInline(NestedStackedInline):
    model = AluguelItemLavanderia
    extra = 1


class PagamentoAnuncianteInline(NestedStackedInline):
    model = PagamentoAnunciante
    extra = 1


class AluguelItemInline(NestedStackedInline):
    model = AluguelItem
    inlines = [
        AluguelItemLavanderiaInline,
        PagamentoAnuncianteInline,
    ]
    extra = 1


class PagamentoClienteInline(NestedStackedInline):
    model = PagamentoCliente
    extra = 1
    #fields = ( 'valor', 'tipo', 'data', )


@admin.register(Aluguel)
class AluguelAdmin(NestedModelAdmin):
    list_display = ('id', 'cliente', 'data_retirada',
                    'data_devolucao', 'status')
    list_filter = ('status',)
    search_fields = ('cliente__nome',)
    inlines = [
        AluguelItemInline,
        PagamentoClienteInline,
    ]

# @admin.register(AluguelItem)


class AluguelItemAdmin(admin.ModelAdmin):
    list_display = ('aluguel', 'item', 'valor_negociado',)
    list_filter = ('aluguel__status',)
    search_fields = ('item__referencia',)
    inlines = [
        AluguelItemLavanderiaInline,
        PagamentoAnuncianteInline,
    ]

# @admin.register(PagamentoAnunciante)
# class PagamentoAnuncianteAdmin(admin.ModelAdmin):
#    list_display = ('aluguel_item', 'valor', 'tipo','data')
    #list_filter = ('status',)
    #search_fields = ('cliente__nome',)
