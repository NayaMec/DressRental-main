from datetime import datetime
from decimal import Decimal
import csv
from dateutil.relativedelta import relativedelta
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from django.http import HttpResponse
from django.db.models import Sum
from pagamento.models import PagamentoCliente, PagamentoAnunciante
from lavanderia.models import Lavanderia
from aluguel.models import Aluguel, AluguelItem
from vendedora.models import Vendedora
from common.utils import get_nome_mes, filter_periodo


from .serializers import (
    PagamentoClienteSerializer,
    PagamentoAnuncianteSerializer,
    LavanderiaSerializer,
    PendenciaAluguelSerializer,
    VendedoraSerializer,
    PendenteSerializer,
    TotalSerializer,
    TotalRealSerializer
)






def list_entradas_clientes(mes, ano):
    return PagamentoCliente.objects.filter(**filter_periodo('data', mes, ano)).order_by('data')

def serialize_entradas_clientes(mes, ano):
    return PagamentoClienteSerializer(list_entradas_clientes(mes, ano), many=True).data

def total_entradas_clientes(mes, ano):
    nome_mes = get_nome_mes(mes, ano)
    total = list_entradas_clientes(mes, ano).aggregate(total=Sum('valor')).get('total')
    return TotalSerializer({'mes': nome_mes, 'valor': total or Decimal(0)}).data

def list_saidas_anunciantes(mes, ano):
    return PagamentoAnunciante.objects.filter(**filter_periodo('data', mes, ano)).order_by('data')

def serialize_saidas_anunciantes(mes, ano):
    return PagamentoAnuncianteSerializer(list_saidas_anunciantes(mes, ano), many=True).data

def total_saidas_anunciantes(mes, ano):
    nome_mes = get_nome_mes(mes, ano)
    total = list_saidas_anunciantes(mes, ano).aggregate(total=Sum('valor')).get('total')
    return TotalSerializer({'mes': nome_mes, 'valor': total or Decimal(0)}).data

def list_saidas_lavanderias(mes, ano):
    lavanderias = Lavanderia.objects.filter(**filter_periodo('data_inicio', mes, ano)).order_by('data_inicio')
    lavanderias = lavanderias.exclude(empresa=None)
    lavanderias = lavanderias.exclude(empresa__id=1)
    return lavanderias

def serialize_saidas_lavanderias(mes, ano):
    nome_mes = get_nome_mes(mes, ano)

    lavanderias = list_saidas_lavanderias(mes, ano)
    empresas = lavanderias.values_list(
        'empresa_id', 'empresa__nome'
    ).distinct().order_by('empresa_id')

    itens = []
    for (id_empresa, nome_empresa) in empresas:
        lavanderias_empresa = lavanderias.filter(empresa_id=id_empresa)
        total_empresa = lavanderias_empresa.aggregate(total=Sum('valor')).get('total')
        itens.append({
            'total': TotalSerializer({
                'mes': nome_mes,
                'nome': nome_empresa,
                'valor': total_empresa or Decimal(0)
            }).data,
            'itens': LavanderiaSerializer(lavanderias_empresa, many=True).data
        })
    return itens


def total_saidas_lavanderias(mes, ano):
    nome_mes = get_nome_mes(mes, ano)
    total = list_saidas_lavanderias(mes, ano).aggregate(total=Sum('valor')).get('total')
    return TotalSerializer({'mes': nome_mes, 'valor': total or Decimal(0)}).data

# FIXME agrupar por empresa
def list_economia_lavanderias(mes, ano):
    lavanderias = Lavanderia.objects.filter(empresa__id=1, **filter_periodo('data_inicio', mes, ano)).order_by('data_inicio')
    return lavanderias

def serialize_economia_lavanderias(mes, ano):
    return LavanderiaSerializer(list_economia_lavanderias(mes, ano), many=True).data


def total_economia_lavanderias(mes, ano):
    nome_mes = get_nome_mes(mes, ano)
    total = list_economia_lavanderias(mes, ano).aggregate(total=Sum('valor')).get('total')
    return TotalSerializer({'mes': nome_mes, 'valor': total or Decimal(0)}).data

def total_real(mes, ano):
    nome_mes = get_nome_mes(mes, ano)
    total_clientes = list_entradas_clientes(mes, ano).aggregate(total=Sum('valor')).get('total') or Decimal(0)
    total_anunciantes = list_saidas_anunciantes(mes, ano).aggregate(total=Sum('valor')).get('total') or Decimal(0)
    total_lavanderias = list_saidas_lavanderias(mes, ano).aggregate(total=Sum('valor')).get('total') or Decimal(0)
    valor_liquido = total_clientes - total_lavanderias - total_anunciantes
    return TotalRealSerializer({
        'mes': nome_mes,
        'clientes': total_clientes,
        'anunciantes': total_anunciantes,
        'lavanderias': total_lavanderias,
        'valor_liquido': valor_liquido,
    }).data

def list_pendencias(mes, ano):
    return Aluguel.objects.filter(
        **filter_periodo('data_retirada', mes, ano)
    ).order_by('data_retirada')

def serialize_pendencias(mes, ano):
    return PendenciaAluguelSerializer(list_pendencias(mes, ano), many=True).data

def total_pendencias(mes, ano):
    total_cliente = Decimal(0)
    total_vendedora = Decimal(0)
    total_anunciantes = Decimal(0)
    total_lavanderia = Decimal(0)
    total_DressRental = Decimal(0)
    for aluguel in list_pendencias(mes, ano):
        total_cliente += aluguel.total_previsto_cliente
        total_vendedora += aluguel.total_previsto_vendedora
        total_anunciantes += aluguel.total_previsto_anunciantes
        total_lavanderia += aluguel.total_previsto_lavanderia
        total_DressRental += aluguel.total_previsto_DressRental

    return PendenciaAluguelSerializer({
        'total_previsto_cliente': total_cliente,
        'total_previsto_vendedora': total_vendedora,
        'total_previsto_anunciantes': total_anunciantes,
        'total_previsto_lavanderia': total_lavanderia,
        'total_previsto_DressRental': total_DressRental,
    }).data

def list_vendedoras(mes, ano):
    return Aluguel.objects.filter(
        **filter_periodo('data_retirada', mes, ano)
    ).values('vendedora__id', 'vendedora__nome'
    ).annotate(
        itens=Sum('aluguel_itens__valor_negociado'),
        previsto=Sum('aluguel_itens__valor_previsto_vendedora'),
    ).order_by('vendedora__nome')

def serialize_vendedoras(mes, ano):
    vendedoras = list_vendedoras(mes, ano)
    return VendedoraSerializer(vendedoras, many=True).data

def list_pendente():
    itens = AluguelItem.objects.filter(
        aluguel__status__in=('ANDAMENTO', 'FINALIZADO'),
        pagamentos_anunciante=None,
    ).exclude(
        item__anunciante__id=1
    ).order_by('aluguel__data_retirada')
    return itens

def serialize_pendente():
    return PendenteSerializer(list_pendente(), many=True).data

def total_pendente():
    total = list_pendente().aggregate(total=Sum('valor_previsto_anunciante'))
    total = total.get('total') or Decimal(0)
    return TotalSerializer({'valor': total}).data

class CaixaViewSet(viewsets.ViewSet):
    
    @action(detail=False, methods=['get'])
    def real(self, request, *args, **kwargs):
        agora = datetime.now()
        mes = int(request.query_params.get('mes') or agora.month)
        ano = int(request.query_params.get('ano') or agora.year)

        return Response({
            'total': total_real(mes, ano),
            'entradas_clientes':{
                'total': total_entradas_clientes(mes, ano),
                'itens': serialize_entradas_clientes(mes, ano)
            }, 
            'saidas_anunciantes':{
                'total': total_saidas_anunciantes(mes, ano),
                'itens': serialize_saidas_anunciantes(mes, ano)
            },
            'saidas_lavanderias':{
                'total': total_saidas_lavanderias(mes, ano),
                'itens': serialize_saidas_lavanderias(mes, ano),
            },
            'economia_lavanderias':{
                'total': total_economia_lavanderias(mes, ano),
                'itens': serialize_economia_lavanderias(mes, ano),
            },
        })

    @action(detail=False, methods=['get'])
    def real_csv(self, request, *args, **kwargs):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="export.csv"'
        writer = csv.DictWriter(response, fieldnames=['emp_name', 'dept', 'birth_month'])
        writer.writeheader()
        writer.writerow({'emp_name': 'John Smith', 'dept': 'Accounting', 'birth_month': 'November'})
        writer.writerow({'emp_name': 'Erica Meyers', 'dept': 'IT', 'birth_month': 'March'})
        return response
    
    @action(detail=False, methods=['get'])
    def previsto(self, request, *args, **kwargs):
        agora = datetime.now()
        mes = int(request.query_params.get('mes') or agora.month)
        ano = int(request.query_params.get('ano') or agora.year)
        return Response({
            'total': total_pendencias(mes, ano),
            'itens': serialize_pendencias(mes, ano),
        })

    @action(detail=False, methods=['get'])
    def vendedoras(self, request, *args, **kwargs):
        agora = datetime.now()
        mes = int(request.query_params.get('mes') or agora.month)
        ano = int(request.query_params.get('ano') or agora.year)

        return Response({
            'itens': serialize_vendedoras(mes, ano)
        })

    @action(detail=False, methods=['get'])
    def pendente(self, request, *args, **kwargs):
        return Response({
            'total': total_pendente(),
            'itens':serialize_pendente()
        })
