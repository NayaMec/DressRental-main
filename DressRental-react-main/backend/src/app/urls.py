from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import path, include

from rest_framework import routers


from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.urlpatterns import format_suffix_patterns

from anunciante.views import AnuncianteViewSet
from cliente.views import ClienteViewSet
from vendedora.views import VendedoraViewSet
from item.views import ItemViewSet
from aluguel.views import AluguelViewSet, AluguelItemViewSet

from lavanderia.views import LavanderiaViewSet, EmpresaLavanderiaViewSet

from common.views import (
    ConfiguracoesViewSet,
    PermissionViewSet,
    serve_media, EnumViewSet,
    NameTokenObtainPairView,
    UserViewSet,
    #CaixaViewSet,
    )
from common.views import UFViewSet, ClienteOptionsViewSet, AnuncianteOptionsViewSet, VendedoraOptionsViewSet, ItemOptionsViewSet, ItemLavanderiaOptionsViewSet, EmpresaOptionsViewSet
from common.views import zipball, backup_xml, csv_report, csv_itens_report, ExcelViewSet, xlsx_itens_report
from caixa.views import CaixaViewSet


####
from django.contrib.auth import get_user_model
from rest_framework import exceptions
from rest_framework_simplejwt.state import token_backend
from rest_framework_simplejwt.serializers import TokenRefreshSerializer


class CustomTokenRefreshSerializer(TokenRefreshSerializer):
    """
    Inherit from `TokenRefreshSerializer` and touch the database
    before re-issuing a new access token and ensure that the user
    exists and is active.
    """

    error_msg = 'No active account found with the given credentials'

    def validate(self, attrs):
        #token_payload = token_backend.decode(attrs['refresh'])
        token_payload = self.token_class(attrs["refresh"])
        try:
            user = get_user_model().objects.get(pk=token_payload['user_id'])
        except get_user_model().DoesNotExist:
            raise exceptions.AuthenticationFailed(
                self.error_msg, 'no_active_account'
            )

        if not user.is_active:
            raise exceptions.AuthenticationFailed(
                self.error_msg, 'no_active_account'
            )

        return super().validate(attrs)

# views.py


class CustomTokenRefreshView(TokenRefreshView):
    """
    Refresh token generator view.
    """
    serializer_class = CustomTokenRefreshSerializer
####

router = routers.DefaultRouter(trailing_slash=False)

router.register(r'anunciantes', AnuncianteViewSet)
router.register(r'clientes', ClienteViewSet)
router.register(r'vendedoras', VendedoraViewSet)
router.register(r'itens', ItemViewSet)
router.register(r'alugueis', AluguelViewSet)
router.register(r'aluguel_itens', AluguelItemViewSet)
router.register(r'lavanderias', LavanderiaViewSet)
router.register(r'empresas', EmpresaLavanderiaViewSet)
router.register(r'configuracoes', ConfiguracoesViewSet)
router.register(r'permissoes', PermissionViewSet)
router.register(r'me', UserViewSet)
router.register(r'ufs', UFViewSet, basename='ufs')

router.register(r'options/clientes', ClienteOptionsViewSet, basename='cliente_options')
router.register(r'options/anunciantes', AnuncianteOptionsViewSet, basename='anunciante_options')
router.register(r'options/vendedoras', VendedoraOptionsViewSet, basename='vendedora_options')
router.register(r'options/itens', ItemOptionsViewSet, basename='item_options')
router.register(r'options/itens_lavanderia', ItemLavanderiaOptionsViewSet, basename='itens_lavanderia_options')
router.register(r'options/empresas', EmpresaOptionsViewSet, basename='empresa_options')
#router.register(r'options/clientes', ClienteOptionsViewSet, basename='cliente_options')



router.register(r'caixa', CaixaViewSet, basename='caixa')
router.register(r'enums', EnumViewSet, basename='enums')

#urlpatterns = [
#    path('api/dados.xlsx', ExcelViewSet.as_view({'get': 'list', 'format':'xlsx'}), name='excel_report'),
#]
#//urlpatterns = format_suffix_patterns(urlpatterns, allowed=['xlsx'])

urlpatterns = [
    path('api/item.csv', csv_itens_report, name='csv_item_report'),
    path('api/', include(router.urls)),
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls')),
    path('api/token', NameTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh', CustomTokenRefreshView.as_view(), name='token_refresh'),

    path('api/dados.xlsx', ExcelViewSet.as_view({'get': 'list'}), name='excel_report'),
    #path('api/dados.xlsx', xlsx_itens_report, name='excel_report'),

    path('api/fotos.zip', zipball, name='zip'),
    path('api/dados.xml', backup_xml, name='backup_xml'),
    path('api/dados.csv', csv_report, name='csv_report'),
    path('media/<file_hash>/<path:file_path>', serve_media),
    path('api/anymail/', include('anymail.urls')),
    # TODO trocar senha vendedora/usuario
]

urlpatterns += staticfiles_urlpatterns()
