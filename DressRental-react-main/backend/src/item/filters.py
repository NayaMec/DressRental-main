# pylint: disable=unused-argument, protected-access, no-member
import operator
from functools import reduce

from django_filters import rest_framework as df
from rest_framework import filters

from django.db.models import Q, OuterRef, Exists

from aluguel.models import AluguelItem
from lavanderia.models import Lavanderia
from .models import Item


TIPOS = (
    ('VESTIDO_LONGO', 'Vestidos Longos'),
    ('VESTIDO_CURTO', 'Vestidos Curtos'),
    ('ACESSORIO', 'Acessórios'),
    ('INATIVOS', 'Itens Inativos'),
)


VALORES = (
    (250, 'R$ 250,00'),
    (500, 'R$ 500,00'),
    (750, 'R$ 750,00'),
    (1000, 'R$ 1000,00'),
    (1250, 'R$ 1250,00'),
    (1500, 'R$ 1500,00'),
    (2000, 'R$ 2000,00'),
    (2500, 'R$ 2500,00'),
    (3000, 'R$ 3000,00'),
    (3500, 'R$ 3500,00'),
    (4000, 'R$ 4000,00'),
    (5000, 'R$ 5000,00'),
)


TAMANHOS = (
    ('34', 'Tamanho 34'),
    ('36', 'Tamanho 36'),
    ('38', 'Tamanho 38'),
    ('40', 'Tamanho 40'),
    ('42', 'Tamanho 42'),
    ('44', 'Tamanho 44'),
    ('46', 'Tamanho 46'),
    ('48', 'Tamanho 48'),
    ('50', 'Tamanho 50'),
)

"""
class TamanhoValuesFilter(df.ChoiceFilter):
    @property
    def field(self):
        qs = self.model._default_manager.distinct()
        qs = qs.order_by(self.field_name).values_list(
            self.field_name, flat=True)
        self.extra['choices'] = [(o, o) for o in qs if o]
        return super().field

    def filter(self, qs, value):
        if value != self.null_value:
            return super().filter(qs, value)
        qs = self.get_method(qs)(Q(tamanho__isnull=True) | Q(tamanho=''))
        return qs.distinct() if self.distinct else qs
"""

class ItemFilterSet(df.FilterSet):
    tipo = df.ChoiceFilter(method='filter_tipo',
                           choices=TIPOS, label='Tipo', empty_label="Todos",)
    #tamanho = TamanhoValuesFilter(field_name='tamanho', lookup_expr='eq',
    #                              label='Tamanho', empty_label="Todos", null_label="Em branco")
    tamanho = df.ChoiceFilter(choices=TAMANHOS, label='Tamanho', empty_label="Todos")
    cor = df.CharFilter(field_name='cor', lookup_expr='iexact', label='Cor')
    valor_limite = df.NumberFilter(field_name='valor_aluguel', #choices=VALORES,
                                   lookup_expr='lte',
                                   label='Valor', #empty_label="Todos",
                                   )
    data = df.DateFilter(method='filter_data', label='Data')
    lavanderia = df.BooleanFilter(method='filter_lavanderia', label='Lavanderia')

    class Meta:
        model = Item
        fields = ['tamanho', 'tipo', 'cor']

    def filter_tipo(self, queryset, name, value):
        if value == 'VESTIDO_LONGO':
            return queryset.filter(tipo='V', longo=1)
        if value == 'VESTIDO_CURTO':
            return queryset.filter(tipo='V', longo=0)
        if value == 'ACESSORIO':
            return queryset.filter(tipo='A')
        return queryset
    
    def filter_lavanderia(self, queryset, name, value):
        if value:
            return queryset.filter(tipo='V')
        return queryset

    def filter_data(self, queryset, name, value):
        if value: # pragma: no branch
            alugueis = AluguelItem.objects.filter(
                ~Q(aluguel__status='CANCELADO'), item=OuterRef('pk'),
                aluguel__data_retirada__lte=value, aluguel__data_devolucao__gte=value).values('id')
            lavanderias = Lavanderia.objects.filter(
                item=OuterRef('pk'), data_inicio__lte=value, data_fim__gte=value).values('id')
            queryset = queryset.filter(~Exists(alugueis), ~Exists(lavanderias))
        return queryset


class ItemSearchFilter(filters.SearchFilter):
    def filter_queryset(self, request, queryset, view):
        search_terms = self.get_search_terms(request)
        tipo = request.query_params.get('tipo', '')

        if not search_terms:
            return queryset

        referencia_condition = Q(referencia__icontains=" ".join(search_terms))

        descricao_condition = reduce(operator.and_, [
            Q(descricao__icontains=word)
            for word in search_terms
        ])

        marca_condition = Q(marca__icontains=" ".join(search_terms))
        cor_condition = Q(cor__icontains=" ".join(search_terms))

        condition = referencia_condition | descricao_condition

        if tipo != 'ACESSORIO':
            condition |= marca_condition
        condition |= cor_condition

        queryset = queryset.filter(condition)
        return queryset


class ItemFilterBackend(df.DjangoFilterBackend):
    def filter_queryset(self, request, queryset, view):
        queryset = super().filter_queryset(request, queryset, view)
        if view.action == 'list': # pragma: no branch
            tipo = request.query_params.get('tipo', '')

            if tipo == 'INATIVOS':
                return queryset.filter(ativo=0).order_by('cor', '-id')
            else:
                return queryset.filter(ativo=1).order_by('cor', '-id')
        return queryset # pragma: no cover
