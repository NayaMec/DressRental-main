# pylint: disable=unused-argument
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import filters
from rest_framework.decorators import action

from common.views import paginate
from common.serializers import EmptySerializer

from aluguel.serializers import AluguelItemCompletoSerializer
from lavanderia.serializers import LavanderiaSerializer

from .models import Item
from .serializers import ItemSerializer
from .filters import ItemFilterBackend, ItemFilterSet, ItemSearchFilter


class ItemViewSet(viewsets.ModelViewSet):

    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    filter_backends = (ItemFilterBackend, ItemSearchFilter,
                       filters.OrderingFilter,)

    search_fields = ('nome', 'numero')

    ordering_fields = ('id', 'referencia')
    filterset_class = ItemFilterSet

    def get_page_size(self, request):
        return 60

    def get_serializer_class(self):  # pragma: no cover
        if self.action == 'reservas':
            return AluguelItemCompletoSerializer
        if self.action == 'historico':
            return AluguelItemCompletoSerializer
        if self.action == 'lavanderias':
            return LavanderiaSerializer
        if self.action in ('ativar', 'desativar'):
            return EmptySerializer
        return super().get_serializer_class()

    @action(detail=True, methods=['post'])
    def ativar(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.do_ativar()
        serializer = ItemSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def desativar(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.do_desativar()
        serializer = ItemSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    def perform_destroy(self, instance):
        instance.do_apagar()

    @paginate
    @action(detail=True, methods=['get'])
    def reservas(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_reservas()

    @paginate
    @action(detail=True, methods=['get'])
    def historico(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_historico()

    @paginate
    @action(detail=True, methods=['get'])
    def lavanderias(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_lavanderias()

    @action(detail=False, methods=['get'])
    def tamanhos(self, request, *args, **kwargs):
        qs = self.get_queryset()\
            .exclude(tamanho="")\
            .exclude(tamanho__isnull=True)\
            .values_list('tamanho', flat=True)\
            .distinct()\
            .order_by('tamanho')
        return Response(qs)

    @action(detail=False, methods=['get'])
    def total(self, request, *args, **kwargs):
        itens_ativos = Item.objects.filter(ativo=1)
        data = {
            'DressRental': itens_ativos.filter(anunciante__id=1).count(),
            'anunciantes': itens_ativos.exclude(anunciante__id=1).count()
        }
        return Response(data)
