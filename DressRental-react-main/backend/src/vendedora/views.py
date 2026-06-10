# pylint: disable=unused-argument
from datetime import datetime
from decimal import Decimal
from hashlib import md5
from django.contrib.auth.models import User

from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions, BasePermission

from django.db.models import Sum

from common.views import paginate
from common.utils import get_nome_mes, filter_periodo


from aluguel.serializers import AluguelSimpleSerializer, AluguelCaixaSerializer
from aluguel.models import Aluguel
from .models import Vendedora


from .serializers import VendedoraSerializer, SenhaSerializer, TotalVendedoraSerializer


class SameUserOrAdminPermissions(BasePermission):
    message = 'Permissão negada.'

    def has_object_permission(self, request, view, obj):
        #print("has_object_permission",view.action, request.user, obj.get_user(), request.user == obj.get_user(), request.user.has_perm('vendedora.change_vendedora'))
        if view.action in ['senha', 'retrieve']:
            return request.user == obj.get_user() or request.user.has_perm('vendedora.change_vendedora')
        return request.user.has_perm('vendedora.change_vendedora')

    def has_permission(self, request, view):
        #print("has_permission", view.action, request.user, request.user.has_perm('vendedora.change_vendedora'))
        if view.action in ['senha', 'list', 'retrieve']:
            return True
        #if view.action in ['list']:
        #    return request.user.has_perm('vendedora.change_vendedora')
        return request.user.has_perm('vendedora.change_vendedora')


#class ConfigPermissions(DjangoModelPermissions):
#    perms_map = {
#        'GET': [],
#        'POST': ['vendedora.change_vendedora'],
#        'PUT': ['vendedora.change_vendedora'],
#        'DELETE': ['vendedora.change_vendedora'],
#    }


class VendedoraViewSet(viewsets.ModelViewSet):

    queryset = Vendedora.objects.all()
    serializer_class = VendedoraSerializer
    permission_classes = (IsAuthenticated, SameUserOrAdminPermissions)

    def get_page_size(self, request):
        return 45

    def get_serializer_class(self):  # pragma: no cover
        if self.action == 'alugueis':
            return AluguelSimpleSerializer
        return super().get_serializer_class()

    def perform_destroy(self, instance):
        instance.do_apagar()
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.has_perm('vendedora.change_vendedora'):
            return queryset
        return queryset.filter(user=self.request.user)

    @paginate
    @action(detail=True, methods=['get'])
    def alugueis(self, request, *args, **kwargs):
        instance = self.get_object()
        return instance.get_alugueis()

    @action(detail=True, methods=['post'])
    def senha(self, request, *args, **kwargs):
        instance = self.get_object()
        if self.request.user.has_perm('vendedora.change_vendedora'):
            admin_user = self.request.user
        else:
            admin_user = instance.get_user()
        user = instance.get_user()
        serializer = SenhaSerializer(
            instance=admin_user,
            data=request.data,
            context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data['senha_nova'])
        user.save()
        if instance.usuario:
            instance.senha = md5(serializer.validated_data['senha_nova'].encode()).hexdigest()
            instance.save()
        serializer = VendedoraSerializer(
            instance, context=self.get_serializer_context())
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def comissao(self, request, *args, **kwargs):
        agora = datetime.now()
        mes = int(request.query_params.get('mes') or agora.month)
        ano = int(request.query_params.get('ano') or agora.year)

        instance = self.get_object()
        alugueis = Aluguel.objects.filter(
            vendedora=instance,
            **filter_periodo('data_retirada', mes, ano)
        ).order_by('data_retirada')

        totais = alugueis.aggregate(
            itens=Sum('aluguel_itens__valor_negociado'), 
            previsto=Sum('aluguel_itens__valor_previsto_vendedora'),
        )
        
        return Response({
            'total': TotalVendedoraSerializer({
                'mes': get_nome_mes(mes, ano),
                'valor_itens': totais.get('itens') or Decimal(0),
                'valor_previsto': totais.get('previsto') or Decimal(0),
            }).data,
            'itens': AluguelCaixaSerializer(alugueis, many=True).data
        })
