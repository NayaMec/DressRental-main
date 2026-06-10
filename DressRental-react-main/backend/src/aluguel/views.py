# pylint: disable=unused-argument
from datetime import datetime, timedelta
from rest_framework import viewsets, status, filters
from rest_framework.response import Response
from rest_framework.decorators import action

from django.http import FileResponse

from django_filters import rest_framework as df
from anymail.exceptions import AnymailError

from common.serializers import EmptySerializer
from common.views import paginate
from lavanderia.models import Lavanderia
from .filters import AlugueFilterSet
from .models import Aluguel, AluguelItem, error_messages
from .serializers import (AluguelSerializer, AluguelListSerializer, RetiradaAluguelSerializer,
                          DevolucaoAluguelSerializer, AluguelContratoSerializer,
                          AluguelItemCompletoSerializer, PagamentoAluguelItemSerializer,
                          AluguelLavanderiaSerializer, CancelarAluguelSerializer)


class AluguelViewSet(viewsets.ModelViewSet):
    queryset = Aluguel.objects.all()
    serializer_class = AluguelSerializer
    filter_backends = (df.DjangoFilterBackend, filters.SearchFilter,)
    search_fields = ('cliente__nome', 'id')
    filterset_class = AlugueFilterSet

    def get_serializer_class(self):  # pragma: no cover
        if self.action in ('list', 'retiradas', 'devolucoes'):
            return AluguelListSerializer
        if self.action in ('cancelar',):
            return CancelarAluguelSerializer
        if self.action == 'efetuar_retirada':
            return RetiradaAluguelSerializer
        if self.action == 'efetuar_devolucao':
            return DevolucaoAluguelSerializer
        if self.action == 'contrato':
            return AluguelContratoSerializer
        if self.action == 'lavanderias':
            return AluguelLavanderiaSerializer
        return super().get_serializer_class()
    
    def get_page_size(self, request):
        if self.action in ('retiradas', 'devolucoes'):
            return 100
        else:
            return 50

    @action(detail=True, methods=['post'])
    def efetuar_retirada(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = RetiradaAluguelSerializer(
            data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        instance.efetuar_retirada(serializer.validated_data)
        serializer = AluguelSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def efetuar_devolucao(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = DevolucaoAluguelSerializer(
            data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        instance.efetuar_devolucao(serializer.validated_data)
        serializer = AluguelSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cancelar(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = CancelarAluguelSerializer(
            data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        instance.cancelar(serializer.validated_data)
        serializer = AluguelSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post', 'get'])
    def contrato(self, request, *args, **kwargs):
        instance = self.get_object()
        if self.request.method == 'POST':
            serializer = AluguelContratoSerializer(
                data=request.data, context=self.get_serializer_context())
            serializer.is_valid(raise_exception=True)
            instance.create_contrato(serializer.validated_data)
            serializer = AluguelSerializer(
                instance, context=self.get_serializer_context())
            return Response(serializer.data)
        else:
            if instance.has_contrato():
                return FileResponse(instance.get_contrato_content())
            else:
                return Response({"detail": "Contrato não encontrado"},
                                status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get', 'post'])
    def lavanderias(self, request, *args, **kwargs):
        instance = self.get_object()
        if self.request.method == 'POST':
            serializer = AluguelLavanderiaSerializer(
                instance,
                data=request.data,
                context=self.get_serializer_context())
            serializer.is_valid(raise_exception=True)
            for lavanderia in serializer.validated_data.get('lavanderias'):
                l = Lavanderia.objects.get(id=lavanderia.get('id'))
                l.empresa = lavanderia.get('empresa')
                l.data_inicio = lavanderia.get('data_inicio')
                l.data_fim = lavanderia.get('data_fim')
                l.valor = lavanderia.get('valor')
                l.status = lavanderia.get('status')
                l.save()
        else:
            serializer = AluguelLavanderiaSerializer(
                instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @paginate
    @action(detail=False, methods=['get'])
    def retiradas(self, request, *args, **kwargs):
        data_referencia = datetime.now() + timedelta(days=7)
        return Aluguel.objects.filter(
            status='RESERVA',
            data_retirada__lte=data_referencia
            ).order_by('data_retirada')

    @paginate
    @action(detail=False, methods=['get'])
    def devolucoes(self, request, *args, **kwargs):
        data_referencia = datetime.now() + timedelta(days=7)
        return Aluguel.objects.filter(
            status='ANDAMENTO',
            data_devolucao__lte=data_referencia
            ).order_by('data_devolucao')

    def perform_destroy(self, instance):
        instance.do_apagar()


class AluguelItemViewSet(viewsets.GenericViewSet):
    queryset = AluguelItem.objects.all()
    serializer_class = AluguelItemCompletoSerializer

    def get_serializer_class(self):  # pragma: no cover
        if self.action == 'pagamentos_anunciante':
            return PagamentoAluguelItemSerializer
        if self.action == 'email':
            return EmptySerializer
        return super().get_serializer_class()

    @action(detail=True, methods=['get', 'post'])
    def pagamentos_anunciante(self, request, *args, **kwargs):
        instance = self.get_object()
        if self.request.method == 'POST':
            serializer = PagamentoAluguelItemSerializer(
                data=request.data, context=self.get_serializer_context())
            serializer.is_valid(raise_exception=True)
            instance.add_pagamentos_anunciante(serializer.validated_data)
        serializer = AluguelItemCompletoSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def email(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            instance.send_email()
        except AnymailError:
            return Response(
                [error_messages['email_exception']],
                status=status.HTTP_400_BAD_REQUEST)
        serializer = AluguelItemCompletoSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)
