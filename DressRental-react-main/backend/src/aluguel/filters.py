# pylint: disable=unused-argument, no-self-use
from datetime import datetime, timedelta
from django_filters import rest_framework as df

ALUGUEL_STATUS = (
    ('reserva', 'Reserva'),
    ('andamento', 'Andamento'),
    ('finalizado', 'Finalizado'),
    ('cancelado', 'Cancelado'),
)


class AlugueFilterSet(df.FilterSet):
    status = df.ChoiceFilter(
        method='filter_status', choices=ALUGUEL_STATUS, label='Status', empty_label="Todos",)
    home = df.BooleanFilter(method='filter_home', label='Home')

    def filter_status(self, queryset, name, value):
        if value == 'reserva':
            return queryset.filter(status='RESERVA').order_by('data_retirada')
        if value == 'andamento':
            return queryset.filter(status='ANDAMENTO').order_by('-data_devolucao')
        if value == 'finalizado':
            return queryset.filter(status='FINALIZADO').order_by('data_devolucao')
        return queryset.filter(status='CANCELADO').order_by('id')
    
    def filter_home(self, queryset, name, value):
        data_referencia = datetime.now() + timedelta(days=7)
        if value:
            if self.data.get('status') == 'reserva':
                return queryset.filter(data_retirada__lte=data_referencia)
            if self.data.get('status') == 'andamento':
                return queryset.filter(data_devolucao__lte=data_referencia)
        return queryset
