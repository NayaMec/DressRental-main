# pylint: disable=unused-argument

from django.http import FileResponse

from rest_framework import viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action

from common.views import paginate
from common.serializers import EmptySerializer

from item.serializers import ItemSerializer
from aluguel.serializers import AluguelItemCompletoSerializer

from .models import Anunciante
from .serializers import AnuncianteSerializer, AnuncianteContratoSerializer
from .filters import AnuncianteFilterBackend, AnuncianteFilterSet


class AnuncianteViewSet(viewsets.ModelViewSet):

    queryset = Anunciante.objects.all()
    serializer_class = AnuncianteSerializer
    filter_backends = (AnuncianteFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter,)
    filterset_fields = ('ativo',)
    search_fields = ('nome', 'numero')
    ordering_fields = ('numero',)
    filterset_class = AnuncianteFilterSet

    def get_page_size(self, request):
        return 45

    def get_serializer_class(self):  # pragma: no cover
        if self.action in ('ativar', 'desativar', 'cliente'):
            return EmptySerializer
        if self.action == 'contrato':
            return AnuncianteContratoSerializer
        if self.action == 'itens':
            return ItemSerializer
        if self.action in ('pagamentos', 'pendencias'):
            return AluguelItemCompletoSerializer
        return super().get_serializer_class()

    @action(detail=True, methods=['post'])
    def ativar(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.do_ativar()
        serializer = AnuncianteSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def desativar(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.do_desativar()
        serializer = AnuncianteSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cliente(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.do_virar_cliente()
        serializer = AnuncianteSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    def perform_destroy(self, instance):
        instance.do_apagar()

    @paginate
    @action(detail=True, methods=['get'])
    def itens(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_itens_ativos()

    @paginate
    @action(detail=True, methods=['get'])
    def pagamentos(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_alugueis_concretizados_pagos()

    @paginate
    @action(detail=True, methods=['get'])
    def pendencias(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_alugueis_concretizados_nao_pagos()

    @action(detail=True, methods=['get'])
    def total_pendente(self, request, *args, **kwargs):
        instance = self.get_object()
        return Response(instance.get_valor_total_pendente())

    @action(detail=True, methods=['get'])
    def total_pago(self, request, *args, **kwargs):
        instance = self.get_object()
        return Response(instance.get_valor_total_recebido())

    @action(detail=True, methods=['post', 'get'])
    def contrato(self, request, *args, **kwargs):
        instance = self.get_object()
        if self.request.method == 'POST':
            serializer = AnuncianteContratoSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            instance.create_contrato(serializer.validated_data)
            serializer = AnuncianteSerializer(
                instance, context=self.get_serializer_context())
            return Response(serializer.data)
        else:
            if instance.has_contrato():
                return FileResponse(instance.get_contrato_content())
            else:
                return Response({"detail": "Contrato não encontrado"},
                                status=status.HTTP_404_NOT_FOUND)
