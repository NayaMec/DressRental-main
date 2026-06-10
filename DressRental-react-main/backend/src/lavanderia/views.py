# pylint: disable=unused-argument, invalid-name
from datetime import datetime, timedelta
from rest_framework import viewsets, filters
from rest_framework.response import Response
from rest_framework.decorators import action

from django_filters import rest_framework as df

from common.serializers import EmptySerializer
from common.views import paginate

from .models import Lavanderia, EmpresaLavanderia
from .serializers import LavanderiaSerializer, EmpresaLavanderiaSerializer, IrSerializer
from .filters import LavanderiaFilterSet


class LavanderiaViewSet(viewsets.ModelViewSet):
    queryset = Lavanderia.objects.all()
    serializer_class = LavanderiaSerializer
    filter_backends = (df.DjangoFilterBackend, filters.SearchFilter,)
    search_fields = ('item__referencia',)
    filterset_class = LavanderiaFilterSet

    def get_serializer_class(self):  # pragma: no cover
        if self.action == 'voltar':
            return EmptySerializer
        if self.action == 'ir':
            return IrSerializer
        return super().get_serializer_class()
    
    def get_page_size(self, request):
        if self.action in ('indo', 'voltando'):
            return 100
        else:
            return 50

    @action(detail=True, methods=['post'])
    def ir(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = IrSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance.ir(serializer.validated_data.get('empresa'))
        serializer = LavanderiaSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def voltar(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.voltar()
        serializer = LavanderiaSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @paginate
    @action(detail=False, methods=['get'])
    def indo(self, request, *args, **kwargs):
        data_referencia = datetime.now() + timedelta(days=7)
        return Lavanderia.objects.filter(
            status='AGENDADO',
            data_inicio__lte=data_referencia
            ).order_by('data_inicio')

    @paginate
    @action(detail=False, methods=['get'])
    def voltando(self, request, *args, **kwargs):
        data_referencia = datetime.now() + timedelta(days=7)
        return Lavanderia.objects.filter(
            status='ANDAMENTO',
            data_fim__lte=data_referencia
            ).order_by('data_fim')


class EmpresaLavanderiaViewSet(viewsets.ModelViewSet):
    queryset = EmpresaLavanderia.objects.all()
    serializer_class = EmpresaLavanderiaSerializer

    def perform_destroy(self, instance):
        instance.do_apagar()
