from django.contrib import admin

from .models import Item


class ValorListFilter(admin.SimpleListFilter):
    title = 'Valor'
    parameter_name = 'valor'

    def lookups(self, request, model_admin):
        return (
            (250, 'R$ 250,00'),
            (500, 'R$ 500,00'),
        )

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(valor_aluguel__lte=self.value())


class TipoListFilter(admin.SimpleListFilter):
    title = 'Tipo'
    parameter_name = 'tipo'

    def lookups(self, request, model_admin):
        return (
            ('L', 'Vestidos Longos'),
            ('C', 'Vestidos Curtos'),
            ('A', 'Acessórios'),
            ('I', 'Itens Inativos'),
        )

    def queryset(self, request, queryset):
        value = self.value()
        if value == 'L':
            return queryset.filter(tipo='V', longo=1)
        if value == 'C':
            return queryset.filter(tipo='V', longo=0)
        if value == 'A':
            return queryset.filter(tipo='A')
        if value == 'I':
            return queryset.filter(ativo=0)
        return queryset.filter(ativo=1)


# class FotoItemInline(admin.TabularInline):
#    model = FotoItem

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'referencia', 'descricao', 'valor_aluguel')
    list_filter = ('ativo', 'tamanho', ValorListFilter, TipoListFilter)
    search_fields = ('referencia', 'descricao')
    # inlines = [
    #    FotoItemInline,
    # ]
