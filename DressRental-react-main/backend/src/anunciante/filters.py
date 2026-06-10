# pylint: disable=unused-argument
from django_filters import rest_framework as df

ANUNCIANTE_ATIVO = (
    ('all', 'Todas'),
    ('false', 'Inativas'),
)


class AnuncianteFilterSet(df.FilterSet):
    ativo = df.ChoiceFilter(
        method='filter_ativo', choices=ANUNCIANTE_ATIVO, label='Ativa', empty_label="Ativas",)

    def filter_ativo(self, queryset, name, value):
        # filtro no backend pela listagem
        return queryset.all()


class AnuncianteFilterBackend(df.DjangoFilterBackend):
    def filter_queryset(self, request, queryset, view):
        queryset = super().filter_queryset(request, queryset, view)
        if view.action == 'list':
            ativo = request.query_params.get('ativo', '')
            if not ativo:
                return queryset.filter(ativo=1)
            if ativo == 'false':
                return queryset.filter(ativo=0)
            else:
                return queryset
        return queryset
