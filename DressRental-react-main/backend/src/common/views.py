# pylint: disable=unused-argument
from functools import wraps
from os.path import join
import hashlib
import base64
import csv

from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions
from rest_framework_simplejwt.views import TokenObtainPairView

from django.db.models import QuerySet
from django.conf import settings
from django.views.static import serve
from django.http import HttpResponse
from django.contrib.auth.models import Permission
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from .models import Configuracoes
from .serializers import (
    ConfiguracoesSerializer,
    NameTokenObtainPairSerializer,
    UserSerializer,
    )
from .enums import (
    UFS,
    STATUS_ALUGUEL,
    TIPO_EVENTO,
    PEPEL_EVENTO,
    ESTADO_CIVIL,
    TIPO_ITEM,
    STATUS_LAVANDERIA,
    STATUS_EMAIL,
    TIPO_PAGAMENTO_ANUNCIANTE,
)


def paginate(func):
    @wraps(func)
    def inner(self, *args, **kwargs):
        queryset = func(self, *args, **kwargs)
        assert isinstance(queryset, (list, QuerySet)
                          ), "apply_pagination expects a List or a QuerySet"

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    return inner


class ConfigPermissions(DjangoModelPermissions):
    perms_map = {
        'GET': ['common.change_configuracoes'],
        'POST': ['common.change_configuracoes'],
    }


class ConfiguracoesViewSet(viewsets.GenericViewSet):
    queryset = Configuracoes.objects.all()
    serializer_class = ConfiguracoesSerializer
    permission_classes = (IsAuthenticated, ConfigPermissions)

    def list(self, request, *args, **kwargs):
        instance = self.get_queryset().first()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        instance = self.get_queryset().first()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PermissionViewSet(viewsets.GenericViewSet):
    queryset = Permission.objects.none()

    def list(self, request, *args, **kwargs):
        permissions = [
            permissions for permissions in request.user.get_all_permissions()]
        return Response(permissions)


class UserViewSet(viewsets.GenericViewSet):
    queryset = get_user_model().objects.none()
    serializer_class = UserSerializer

    def list(self, request, *args, **kwargs):
        instance = request.user
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class CaixaViewSet(viewsets.ViewSet):
    #def list(self, request, *args, **kwargs):

    @action(detail=False, methods=['get'])
    def real(self, request, *args, **kwargs):
        return Response({
            'total': {
                'mes': 'Abril 2020',
                'clientes': '100.02',
                'anunciantes': '20.00',
                'lavanderias': '10.00',
                'valor_liquido': '70.02',
            },
            'entradas_clientes':{
                'total': {
                    'mes': 'Abril 2020',
                    'valor': '20.02',
                },
                'itens':[
                    {
                        'id': 1,
                        'data': '2020-04-04',
                        'nome': 'Nome CLiente',
                        'valor': '10.01',
                    },
                    {
                        'id': 2,
                        'data': '2020-04-05',
                        'nome': 'Outra Cliente',
                        'valor': '10.01',
                    },
                ]
            }, 
            'saidas_anunciantes':{
                'total': {
                    'mes': 'Abril 2020',
                    'valor': '20.02',
                },
                'itens':[
                    {
                        'id': 1,
                        'data': '2020-04-04',
                        'nome': 'Nome Anunciante',
                        'valor': '10.01',
                    },
                    {
                        'id': 2,
                        'data': '2020-04-05',
                        'nome': 'Outra Anunciante',
                        'valor': '10.01',
                    },
                ]
            },
            'saidas_lavanderias':{
                'total': {
                    'mes': 'Abril 2020',
                    'valor': '20.02',
                },
                'itens':[
                    {
                        'id': 1,
                        'data': '2020-04-04',
                        'nome': 'Empresa',
                        'valor': '10.01',
                    },
                    {
                        'id': 2,
                        'data': '2020-04-05',
                        'nome': 'Empresa',
                        'valor': '10.01',
                    },
                ]
            },
            'economia_lavanderias':{
                'total': {
                    'mes': 'Abril 2020',
                    'valor': '20.02',
                },
                'itens':[
                    {
                        'id': 1,
                        'data': '2020-04-04',
                        'nome': 'Empresa',
                        'valor': '10.01',
                    },
                    {
                        'id': 2,
                        'data': '2020-04-05',
                        'nome': 'Empresa',
                        'valor': '10.01',
                    },
                ]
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
        return Response({
            'total': {
                'mes': 'Abril 2020',
                'cliente': '20.02',
                'vendedora': '20000.00',
                'anunciantes': '0.00',
                'lavanderia': '0.00',
                'DressRental': '0.01',
            },
            'itens':[
                {
                    'id': 1,
                    'status': 'FINALIZADO',
                    'cliente': '20.02',
                    'vendedora': '200.00',
                    'anunciantes': '0.00',
                    'lavanderia': '0.00',
                    'DressRental': '0.01',
                },
                {
                    'id': 2,
                    'status': 'ANDAMENTO',
                    'cliente': '20.02',
                    'vendedora': '200.00',
                    'anunciantes': '0.00',
                    'lavanderia': '0.00',
                    'DressRental': '0.01',
                },
                {
                    'id': 3,
                    'status': 'CANCELADO',
                    'cliente': '20.02',
                    'vendedora': '200.00',
                    'anunciantes': '0.00',
                    'lavanderia': '0.00',
                    'DressRental': '0.01',
                },
            ]
        })

    @action(detail=False, methods=['get'])
    def vendedoras(self, request, *args, **kwargs):
        return Response({
            'itens': [
                {
                    'id':1,
                    'nome': 'Vendedora 1',
                    'valor_itens': '100.00',
                    'valor_previsto': '33.33',
                },
                {
                    'id':2,
                    'nome': 'Vendedora 2',
                    'valor_itens': '0.00',
                    'valor_previsto': '0.00',
                }
            ]
        })

    @action(detail=False, methods=['get'])
    def pendente(self, request, *args, **kwargs):
        return Response({
            'total': {
                'valor':'20.02',
            },
            'itens':[
                {
                    'id': 1,
                    'data': '2020-04-04',
                    'nome': 'Anunciante 1',
                    'valor': '10.01',
                },
                {
                    'id': 2,
                    'data': '2020-04-04',
                    'nome': 'Anunciante 2',
                    'valor': '10.01',
                },
            ]
        })


class UFViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        default_uf = 'ES'  # FIXME config
        if settings.BASE_TEMPLATE == 'saopaulo':
            default_uf = 'SP'
        ufs = [default_uf] + \
            [sigla for (sigla, _) in UFS if sigla != default_uf]
        return Response(ufs)

from rest_framework import serializers
class IdNomeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nome = serializers.CharField()

from cliente.models import Cliente
class ClienteOptionsViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        l = Cliente.objects.all().order_by('nome').values('id', 'nome')
        return Response(IdNomeSerializer(l, many=True).data)

from anunciante.models import Anunciante
class AnuncianteOptionsViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        l = Anunciante.objects.filter(ativo=True).order_by('nome').values('id', 'nome')
        return Response(IdNomeSerializer(l, many=True).data)

from vendedora.models import Vendedora
class VendedoraOptionsViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        l = Vendedora.objects.all().order_by('nome').values('id', 'nome')
        return Response(IdNomeSerializer(l, many=True).data)


class ItemOptionsViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        from item.models import Item
        from item.serializers import ItemSerializer
        l = Item.objects.filter(ativo=True).order_by('referencia')
        return Response(ItemSerializer(l, many=True).data)

class ItemLavanderiaOptionsViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        from item.models import Item
        from item.serializers import ItemSerializer
        l = Item.objects.filter(ativo=True).filter(tipo='V').order_by('referencia')
        return Response(ItemSerializer(l, many=True).data)

class EmpresaOptionsViewSet(viewsets.ViewSet):
    def list(self, request, *args, **kwargs):
        from lavanderia.models import EmpresaLavanderia
        l = EmpresaLavanderia.objects.all().order_by('nome').values('id', 'nome')
        return Response(IdNomeSerializer(l, many=True).data)

class EnumViewSet(viewsets.ViewSet):
    enums = {
        'uf': UFS,
        'status_aluguel': STATUS_ALUGUEL,
        'tipo_evento': TIPO_EVENTO,
        'papel_evento': PEPEL_EVENTO,
        'estado_civil': ESTADO_CIVIL,
        'tipo_item': TIPO_ITEM,
        'status_lavanderia': STATUS_LAVANDERIA,
        'status_email': STATUS_EMAIL,
        'tipo_pagamento_anunciante': TIPO_PAGAMENTO_ANUNCIANTE,
    }

    def list(self, request, *args, **kwargs):
        return Response(self.enums.keys())

    @method_decorator(cache_page(60*60*12))
    def retrieve(self, request, pk=None):  # pylint: disable=invalid-name
        data = self.enums.get(pk)
        lista = [{'value': k, 'label': v} for (k, v) in data]
        return Response(lista)


KEY = settings.SECRET_KEY


def get_path_hash(path):
    hasher = hashlib.sha1((KEY + path).encode())
    return base64.urlsafe_b64encode(hasher.digest())[:10].decode()


USE_X_ACCEL_REDIRECT = getattr(settings, 'USE_X_ACCEL_REDIRECT', False)
X_ACCEL_REDIRECT_PREFIX = getattr(settings, 'X_ACCEL_REDIRECT_PREFIX', '')


def serve_media(request, file_hash, file_path):
    if file_hash != get_path_hash("/" + file_path):
        return HttpResponse(status=404)

    if USE_X_ACCEL_REDIRECT:
        response = HttpResponse('')
        response['X-Accel-Redirect'] = join('/',
                                            X_ACCEL_REDIRECT_PREFIX, file_path)
        response['Content-Type'] = ''

    else:
        response = serve(request, file_path, settings.MEDIA_ROOT)

    return response


class NameTokenObtainPairView(TokenObtainPairView):
    serializer_class = NameTokenObtainPairSerializer

from django.http import StreamingHttpResponse
import zipstream

# FIXME permissões
def zipball(request):
    from item.models import Item
    z = zipstream.ZipFile(mode='w', compression=zipstream.ZIP_DEFLATED)
    for i in Item.objects.all():
        print(i.url)
        if (i.url != '/img/item/default.png'):
            url = str(i.url).replace('/upload', '')
            z.write(settings.MEDIA_ROOT + url, url)
            #z.write('/path/to/file')
    response = StreamingHttpResponse(z, content_type='application/zip')
    response['Content-Disposition'] = 'attachment; filename={}'.format('fotos.zip')
    return response

from io import StringIO
from django.core.management import call_command
from django.http import HttpResponse

def serialize_to_response(
    app_labels=None,
    exclude=None,
    response=None,
    format='xml',
    indent=2,
):
    app_labels = app_labels or []
    exclude = exclude or []
    response = response or HttpResponse(content_type="text/plain")
    stream = StringIO()
    error_stream = StringIO()
    response['Content-Disposition'] = 'attachment; filename={}'.format('dados.xml')
    call_command(
        "dumpdata",
        *app_labels,
        **{
            "stdout": stream,
            "stderr": error_stream,
            "exclude": exclude,
            "format": format,
            "indent": indent,
            "use_natural_foreign_keys": True,
            "use_natural_primary_keys": True,
        }
    )
    response.write(stream.getvalue())
    
    return response

def backup_xml(request):
    return serialize_to_response()

from django.http import HttpResponse
import csv
from django.db import connection
from django.conf import settings

REPORT_SELECT = """
select DISTINCT A.ID as ID_ALUGUEL, A.STATUS, DATE_FORMAT(A.DATA_RETIRADA, '%Y-%m-%d') as DATA_RETIRADA, DATE_FORMAT(A.DATA_DEVOLUCAO, '%Y-%m-%d') as DATA_DEVOLUCAO, DATE_FORMAT(A.DATA_RESERVA, '%Y-%m-%d') as DATA_RESERVA, A.TIPO_EVENTO, A.PAPEL_EVENTO, DATE_FORMAT(A.DATA_EVENTO, '%Y-%m-%d') as DATA_EVENTO, A.LOCAL_EVENTO, A.E_CIDADE as CIDADE, A.E_UF as UF, P.NOME as CLIENTE, V.NOME as VENDEDORA, I.REFERENCIA as REFERENCIA_ITEM, CASE when I.TIPO = 'V' THEN CASE when I.LONGO = 1 then 'VESTIDO_LONGO' else 'VESTIDO_CURTO' end else 'ACESSORIO' end as TIPO, IFNULL(I.MARCA, '') as MARCA, REPLACE(REPLACE(REPLACE(I.DESCRICAO, '\r', ''), '\n', ' '), ',', '.') as DESCRICAO, I.VALOR_ALUGUEL AS VALOR_ITEM, AI.VALOR_NEGOCIADO as VALOR_ITEM_ALUGUEL, IFNULL(L.VALOR, 0.00) AS VALOR_LAVANDERIA_ALUGUEL
from ALUGUELITEM AI
JOIN ALUGUEL A on A.ID = AI.ID_ALUGUEL
JOIN PESSOA P ON P.ID = A.ID_PESSOA
JOIN PESSOA V ON V.ID = A.ID_VENDEDORA
JOIN ITEM I on I.ID = AI.ID_ITEM
LEFT JOIN ALUGUELITEM_LAVANDERIA AIL ON AI.ID = AIL.ID_ALUGUELITEM
LEFT JOIN LAVANDERIA L on L.ID = AIL.ID_LAVANDERIA
WHERE A.STATUS NOT IN ('FINALIZADO', 'CANCELADO')
AND exists (select 1 from ALUGUELITEM AII where AII.ID_ALUGUEL=A.ID and AII.VALOR_NEGOCIADO > 0)
"""

REPORT_SELECT_V2 = """
select DISTINCT
    A.ID as ID_ALUGUEL,
    A.STATUS, 
    A.DATA_RETIRADA,
    A.DATA_DEVOLUCAO,
    A.DATA_RESERVA,
    A.TIPO_EVENTO,
    A.PAPEL_EVENTO,
    A.DATA_EVENTO,
    A.LOCAL_EVENTO,
    A.E_CIDADE as CIDADE,
    A.E_UF as UF,
    P.NOME as CLIENTE,
    P.DATA_NASCIMENTO,
    P.CPF,
    P.TELEFONE,
    P.CELULAR,
    P.EMAIL,
    V.NOME as VENDEDORA,
    I.REFERENCIA as REFERENCIA_ITEM,
    CASE when I.TIPO = 'V' THEN CASE when I.LONGO = 1 then 'VESTIDO_LONGO' else 'VESTIDO_CURTO' end else 'ACESSORIO' end as TIPO,
    IFNULL(I.MARCA, '') as MARCA,
    REPLACE(REPLACE(REPLACE(I.DESCRICAO, '\r', ''), '\n', ' '), ',', '.') as DESCRICAO,
    I.VALOR_ALUGUEL AS VALOR_ITEM,
    AI.VALOR_NEGOCIADO as VALOR_ITEM_ALUGUEL,
    IFNULL(L.VALOR, 0.00) AS VALOR_LAVANDERIA_ALUGUEL,
    (SELECT max(AM.DATA_RESERVA) FROM ALUGUEL AM WHERE AM.ID_PESSOA = P.ID and AM.STATUS NOT IN ('CANCELADO')) AS ULTIMO_ALUGUEL
from ALUGUELITEM AI
JOIN ALUGUEL A on A.ID = AI.ID_ALUGUEL
JOIN PESSOA P ON P.ID = A.ID_PESSOA
JOIN PESSOA V ON V.ID = A.ID_VENDEDORA
JOIN ITEM I on I.ID = AI.ID_ITEM
LEFT JOIN ALUGUELITEM_LAVANDERIA AIL ON AI.ID = AIL.ID_ALUGUELITEM
LEFT JOIN LAVANDERIA L on L.ID = AIL.ID_LAVANDERIA
WHERE A.STATUS NOT IN ('CANCELADO')
AND A.DATA_RESERVA > curdate() - INTERVAL 5 YEAR
AND exists (select 1 from ALUGUELITEM AII where AII.ID_ALUGUEL=A.ID and AII.VALOR_NEGOCIADO > 0)
"""


TOP_VESTIDOS_SELECT = """
select
    I.REFERENCIA as REFERENCIA_ITEM,
    COUNT(DISTINCT A.ID) as TOTAL
from ALUGUELITEM AI
JOIN ALUGUEL A on A.ID = AI.ID_ALUGUEL
JOIN PESSOA P ON P.ID = A.ID_PESSOA
JOIN PESSOA V ON V.ID = A.ID_VENDEDORA
JOIN ITEM I on I.ID = AI.ID_ITEM
LEFT JOIN ALUGUELITEM_LAVANDERIA AIL ON AI.ID = AIL.ID_ALUGUELITEM
LEFT JOIN LAVANDERIA L on L.ID = AIL.ID_LAVANDERIA
WHERE A.STATUS NOT IN ('CANCELADO')
AND I.TIPO = 'V'
AND A.DATA_RESERVA > curdate() - INTERVAL 1 YEAR
AND exists (select 1 from ALUGUELITEM AII where AII.ID_ALUGUEL=A.ID and AII.VALOR_NEGOCIADO > 0)
GROUP BY I.REFERENCIA
ORDER BY COUNT(DISTINCT A.ID) DESC
LIMIT 10
"""


def csv_report(request):
    token = request.GET.get('token', None)
    if token == settings.CSV_TOKEN and settings.CSV_TOKEN:
        response = HttpResponse(content_type='text/csv')
        writer = csv.writer(response)
        writer.writerow(['UNIDADE', 'ID_ALUGUEL', 'STATUS', 'DATA_RETIRADA', 'DATA_DEVOLUCAO', 'DATA_RESERVA', 'TIPO_EVENTO', 'PAPEL_EVENTO', 'DATA_EVENTO', 'LOCAL_EVENTO', 'CIDADE', 'UF', 'CLIENTE', 'VENDEDORA', 'REFERENCIA_ITEM', 'TIPO', 'MARCA', 'DESCRICAO', 'VALOR_ITEM', 'VALOR_ITEM_ALUGUEL', 'VALOR_LAVANDERIA_ALUGUEL'])
        with connection.cursor() as cursor:
            cursor.execute(REPORT_SELECT);
            for x in cursor.fetchall():
                writer.writerow([settings.BASE_TEMPLATE] + list(x))
        return response
    else:
        return HttpResponse(status=403)


def csv_report_v2(request):
    # TODO check auth
    response = HttpResponse(content_type='text/csv')
    writer = csv.writer(response)
    writer.writerow(['UNIDADE', 'ID_ALUGUEL', 'STATUS', 'DATA_RETIRADA', 'DATA_DEVOLUCAO', 'DATA_RESERVA', 'TIPO_EVENTO', 'PAPEL_EVENTO', 'DATA_EVENTO', 'LOCAL_EVENTO', 'CIDADE', 'UF', 'CLIENTE', 'VENDEDORA', 'REFERENCIA_ITEM', 'TIPO', 'MARCA', 'DESCRICAO', 'VALOR_ITEM', 'VALOR_ITEM_ALUGUEL', 'VALOR_LAVANDERIA_ALUGUEL'])
    with connection.cursor() as cursor:
        cursor.execute(REPORT_SELECT_V2);
        for x in cursor.fetchall():
            writer.writerow([settings.BASE_TEMPLATE] + list(x))
    return response

def csv_itens_report(request):
    from item.models import Item
    token = request.GET.get('token', None)
    if token == settings.CSV_TOKEN:
        response = HttpResponse(content_type='text/csv')
        writer = csv.writer(response)
        writer.writerow(['UNIDADE', 'REFERENCIA_ITEM', 'TIPO', 'MARCA', 'DESCRICAO', 'VALOR_ITEM', 'VALOR_CAUCAO', 'URL_IMAGEM'])
        for item in Item.objects.filter(ativo=True):
            writer.writerow([settings.BASE_TEMPLATE, item.referencia, item.tipo_item, item.marca, item.descricao.replace('\r', '').replace('\n', ' ').replace(',', '.'), item.valor_aluguel, item.valor_caucao,item.abs_url_thumbnail])
        return response
    else:
        return HttpResponse(status=403)
    

from drf_excel.mixins import XLSXFileMixin
from drf_excel.renderers import XLSXRenderer
from rest_framework_csv import renderers as renderers_csv

from rest_framework import serializers


class DemoSerializer(serializers.Serializer):
    ID_ALUGUEL = serializers.CharField()
    STATUS = serializers.CharField()
    DATA_RETIRADA = serializers.DateField(format=None)
    DATA_DEVOLUCAO = serializers.DateField()
    DATA_RESERVA = serializers.DateField()
    TIPO_EVENTO = serializers.CharField()
    PAPEL_EVENTO = serializers.CharField()
    DATA_EVENTO = serializers.DateField()
    DATA_RETIRADA = serializers.DateField()
    LOCAL_EVENTO = serializers.CharField()
    CIDADE = serializers.CharField()
    UF = serializers.CharField()
    CLIENTE = serializers.CharField()
    DATA_NASCIMENTO = serializers.DateField()
    CPF = serializers.CharField()
    TELEFONE = serializers.CharField()
    CELULAR = serializers.CharField()
    EMAIL = serializers.CharField()
    VENDEDORA = serializers.CharField()
    REFERENCIA_ITEM = serializers.CharField()
    TIPO = serializers.CharField()
    DESCRICAO = serializers.CharField()
    VALOR_ITEM = serializers.DecimalField(max_digits=20, decimal_places=2)
    VALOR_ITEM_ALUGUEL = serializers.DecimalField(max_digits=20, decimal_places=2)
    VALOR_LAVANDERIA_ALUGUEL = serializers.DecimalField(max_digits=20, decimal_places=2)
    ULTIMO_ALUGUEL = serializers.DateField()


###
def dictfetchall(cursor):
    """
    Return all rows from a cursor as a dict.
    Assume the column names are unique.
    """
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]
###
#from django_pandas.io import read_frame

from rest_pandas import (
    PandasMixin,
    PandasSimpleView,
    PandasView,
    PandasViewSet,
    PandasUnstackedSerializer,
    PandasScatterSerializer,
    PandasBoxplotSerializer,
)
from rest_pandas import renderers as pandas_renderers
import pandas


class CustomExcelRenderer(pandas_renderers.PandasExcelRenderer):
    def get_pandas_kwargs(self, data, renderer_context=None):
        return {
            'index': False,
        }
    def get_pandas_args(self, data):
        writer = pd.ExcelWriter(self.filename)  # Initialize with temp file
        # (Custom chart commands...)
        return [writer]

from datetime import datetime
class ExcelViewSet(XLSXFileMixin, viewsets.ViewSet):
    renderer_classes = (XLSXRenderer,)
    filename = 'informacoes.xlsx'
    def list(self, request, *args, **kwargs):
        with connection.cursor() as cursor:
            #print("Date and time is:", datetime.now())
            cursor.execute(REPORT_SELECT_V2)
            columns = [col[0] for col in cursor.description]
            data = [dict(zip(columns, row)) for row in cursor.fetchall()]
            #print("Date and time is:", datetime.now())
            #print (len(data))
            #print(data)
            return Response(data)
    def get_serializer(self):
        return DemoSerializer()



def xlsx_itens_report(request):
    #from item.models import Item
    #token = request.GET.get('token', None)
    #if token == settings.CSV_TOKEN:
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        df = pandas.read_sql_query(REPORT_SELECT_V2, connection)
        df.to_excel(response, index=False, index_label="#")
        return response
    #else:
    #    return HttpResponse(status=403)