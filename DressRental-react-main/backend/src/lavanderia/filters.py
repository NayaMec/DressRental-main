# pylint: disable=unused-argument
from datetime import datetime, timedelta
from django_filters import rest_framework as df

LAVANDERIA_STATUS = (
    ('agendado', 'Agendado'),
    ('andamento', 'Andamento'),
    ('finalizado', 'Finalizado'),
)


class LavanderiaFilterSet(df.FilterSet):
    status = df.ChoiceFilter(
        method='filter_status', choices=LAVANDERIA_STATUS, label='Status', empty_label="Todos",)
    home = df.BooleanFilter(method='filter_home', label='Home')

    def filter_status(self, queryset, name, value):
        if value == 'agendado':
            return queryset.filter(status='AGENDADO').order_by('-data_inicio')
        elif value == 'andamento':
            return queryset.filter(status='ANDAMENTO').order_by('-data_fim')
        else:
            return queryset.filter(status='FINALIZADO').order_by('-data_fim')

    def filter_home(self, queryset, name, value):
        data_referencia = datetime.now() + timedelta(days=7)
        if value:
            if self.data.get('status') == 'agendado':
                return queryset.filter(data_inicio__lte=data_referencia)
            if self.data.get('status') == 'andamento':
                return queryset.filter(data_fim__lte=data_referencia)
        return queryset
