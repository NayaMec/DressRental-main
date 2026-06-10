# pylint: disable=unused-argument
from rest_framework import viewsets, filters
from rest_framework.response import Response
from rest_framework.decorators import action

from django_filters import rest_framework as df

from common.views import paginate

from aluguel.serializers import AluguelSimpleSerializer

from .models import Cliente
from .serializers import ClienteSerializer


class ClienteViewSet(viewsets.ModelViewSet):

    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = (df.DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter,)
    search_fields = ('nome',)
    ordering_fields = ('nome',)

    def get_page_size(self, request):
        return 60

    def get_serializer_class(self):  # pragma: no cover
        if self.action == 'alugueis':
            return AluguelSimpleSerializer
        return super().get_serializer_class()

    def perform_destroy(self, instance):
        instance.do_apagar()

    @action(detail=True, methods=['post'])
    def anunciante(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.do_virar_anunciante()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @paginate
    @action(detail=True, methods=['get'])
    def alugueis(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_alugueis().order_by('-data_retirada')
